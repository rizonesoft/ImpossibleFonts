"""Build or verify the downloads for the checked-out Git commit on Linux or WSL."""
import argparse
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import sys
import tempfile
import zipfile

private = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/private_fonts.py"))["private"]
CATALOGUE = "pack/families.json"
PARTS = {"fonts", "docs", "substitution", "config"}


def require(ok, path, message):
    if not ok:
        raise ValueError(f"{path}: {message}")


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def plain(path, directory=False, optional=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        if optional:
            return False
        raise
    require(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
            path, "expected plain directory" if directory else "expected unlinked regular file")
    return True


def portable(name):
    require(re.fullmatch(r"[a-zA-Z0-9_.,\[\]-]{1,255}", name) and not name.endswith(".") and
            not re.fullmatch(r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", name.split(".")[0], re.I),
            name, "unsafe release name")


def files(path):
    plain(path, True)
    seen = set()
    for item in path.iterdir():
        portable(item.name)
        require(item.name.lower() not in seen, item, "duplicate Windows name")
        seen.add(item.name.lower())
        if stat.S_ISDIR(item.lstat().st_mode):
            yield from files(item)
        else:
            plain(item)
            yield item


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), CATALOGUE, "duplicate key")
    return result


def catalogue(root):
    plain(root / "pack", True)
    plain(root / CATALOGUE)
    data = json.loads((root / CATALOGUE).read_bytes(), object_pairs_hook=unique)
    families = data["families"]
    require(data["schema"] == 1 and isinstance(families, list) and len(families) == 35,
            CATALOGUE, "expected 35 families")
    result = {}
    for family in families:
        slug = family["slug"]
        require(re.fullmatch("[a-z][a-z0-9-]*", slug) and slug not in result and slug != "system",
                CATALOGUE, "invalid or repeated slug")
        portable(slug)
        licences = family["licence_files"]
        require(isinstance(licences, list) and licences and len({name.lower() for name in licences}) == len(licences),
                slug, "missing or duplicate licences")
        for name in licences:
            portable(name)
        require(re.fullmatch(r"[0-9]+\.[0-9]{3}", family["version"]) and
                re.fullmatch(r"[A-Za-z0-9 -]+", family["name"]), slug, "invalid family metadata")
        result[slug] = family
    return result


def tracked(root, commit, families):
    """Derive exact archive membership from committed paths, independently of directory traversal."""
    head = git(root, "rev-parse", "HEAD").decode().strip()
    require(commit is None or head == commit, "HEAD", "expected selected commit")
    require(git(root, "rev-parse", "--show-prefix") == b"\n", root, "run from repository root")
    records = git(root, "ls-tree", "-rz", head, "--", CATALOGUE, "system", "families")
    blobs = {}
    groups = {slug: {} for slug in [*families, "system"]}
    for record in records.rstrip(b"\0").split(b"\0"):
        header, path = record.decode().split("\t", 1)
        mode, kind, oid = header.split()
        parts = path.split("/")
        if parts[0] == "families":
            slug = parts[1]
            if len(parts) > 3 and parts[2] not in PARTS:
                continue
            require(slug in families, path, "unknown family")
            member = path.removeprefix("families/")
        elif parts[0] == "system":
            slug, member = "system", path
        else:
            slug = None
        require(mode in ("100644", "100755") and kind == "blob", path, "invalid Git entry")
        blobs[path] = (oid, mode)
        if slug:
            groups[slug][member] = path
    require(CATALOGUE in blobs and groups["system"], "HEAD", "incomplete release tree")
    for slug, family in families.items():
        names = [member.split("/") for member in groups[slug]]
        roots = {p[1] for p in names if len(p) == 2}
        dirs = {p[1] for p in names if len(p) > 2}
        require(roots == set(family["licence_files"]) and
                dirs in (PARTS - {"config"}, PARTS - {"substitution"}) and
                slug + "/docs/README.md" in groups[slug], slug, "incomplete licence or family inventory")
    return blobs, groups


def inputs(root, families, blobs):
    """Use the actual filesystem as the builder's inventory and reject differences in either direction."""
    plain(root / "families", True)
    actual = {"system": list(files(root / "system"))}
    for slug, family in families.items():
        base = root / "families" / slug
        plain(base, True)
        members = []
        for child in base.iterdir():
            if child.name in PARTS:
                members.extend(files(child))
            elif not stat.S_ISDIR(child.lstat().st_mode):
                plain(child)
                members.append(child)
        actual[slug] = members
    paths = {p.relative_to(root).as_posix() for items in actual.values() for p in items} | {CATALOGUE}
    diff = paths ^ blobs.keys()
    if diff:
        raise ValueError(f"{min(diff)}: unexpected or missing release input")
    changed = git(root, "diff", "--cached", "--name-only", "-z", "HEAD", "--", CATALOGUE, "system", "families")
    for path in changed.decode().split("\0"):
        if path and (path in paths or not path.startswith("families/") or
                     len(path.split("/")) <= 3 or path.split("/")[2] in PARTS):
            raise ValueError(f"{path}: staged release change")
    for path, (oid, mode) in blobs.items():
        require(bool((root / path).stat().st_mode & stat.S_IXUSR) == (mode == "100755"), path, "dirty file mode")
        data = (root / path).read_bytes()
        require(hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == oid, path, "dirty input")
        require(not private(data), path, "private material")
        if path.endswith("/docs/README.md") and path.startswith("families/"):
            family = families[path.split("/")[1]]
            heading = re.sub(r"\A<!-- guide: [^\n]* -->\n", "", data.decode()).split("\n")[0]  # The marker of tools/guides.py.
            require(heading == f"# {family['name']} {family['version']}",
                    path, "family version mismatch")
    return actual


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sums(hashes):
    return "".join(f"{hashes[name]}  {name}\n" for name in sorted(hashes)).encode()


def build(root, folder, actual):
    hashes = {}
    for slug, paths in actual.items():
        archive = folder / (slug + ".zip")
        base = root if slug == "system" else root / "families"
        with zipfile.ZipFile(archive, "x") as z:
            for path in sorted(paths, key=lambda p: p.as_posix()):
                info = zipfile.ZipInfo(path.relative_to(base).as_posix())
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, path.read_bytes())
        hashes[archive.name] = digest(archive)
    (folder / "SHA256SUMS").write_bytes(sums(hashes))


def verify(root, folder, groups):
    names = {slug + ".zip" for slug in groups} | {"SHA256SUMS"}
    require({p.name for p in folder.iterdir()} == names, folder, "partial or extra release assets")
    hashes = {}
    for name in sorted(names):
        path = folder / name
        plain(path)
        if name == "SHA256SUMS":
            continue
        members = groups[path.stem]
        # Reconstruct from the independent Git inventory. Compare every header and byte,
        # including the local headers that a central-directory reader would ignore.
        with tempfile.TemporaryFile() as canonical:
            with zipfile.ZipFile(canonical, "w", compression=zipfile.ZIP_STORED) as expected:
                for member, source in sorted(members.items()):
                    info = zipfile.ZipInfo(member, (1980, 1, 1, 0, 0, 0))
                    info.external_attr = 0o100644 << 16
                    info.create_system = 3
                    expected.writestr(info, (root / source).read_bytes())
            canonical.seek(0)
            hashes[name] = hashlib.file_digest(canonical, "sha256").hexdigest()
        require(hashes[name] == digest(path), path, "wrong ZIP inventory, content or metadata")
    require((folder / "SHA256SUMS").read_bytes() == sums(hashes), folder, "incorrect SHA256SUMS")
    hashes["SHA256SUMS"] = digest(folder / "SHA256SUMS")
    return hashes


def run(root, check=False, commit=None):
    parent = root / "build"
    folder = parent / "release"
    with ExitStack() as stack:
        fd = os.open(root, os.O_DIRECTORY)
        stack.callback(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if plain(parent, True, optional=True) and plain(parent / "pack.lock", optional=True):
            lock = stack.enter_context((parent / "pack.lock").open("rb"))
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        families = catalogue(root)
        blobs, groups = tracked(root, commit, families)
        actual = inputs(root, families, blobs)
        if plain(folder, True, optional=True):
            return verify(root, folder, groups)
        if not check:
            parent.mkdir(exist_ok=True)
        stage = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=None if check else parent)))
        build(root, stage, actual)
        hashes = verify(root, stage, groups)
        if not check:
            stage.rename(folder)
        return hashes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--commit", help="require this exact HEAD")
    args = parser.parse_args()
    try:
        result = run(Path.cwd(), args.check, args.commit)
        print(f"{len(result)} release files verified")
    except Exception as error:
        sys.exit(f"release: {Path.cwd()}: {error}")
