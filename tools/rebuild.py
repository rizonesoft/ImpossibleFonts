"""Rebuild named families or --all in build/rebuild, comparing every font."""

import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from contextlib import ExitStack
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 512 * 1024 * 1024


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate {key}")
        result[key] = value
    return result


def relative(name):
    if (
        not name
        or "\\" in name
        or any(part in ("", ".", "..") for part in name.split("/"))
    ):
        raise ValueError(f"unsafe path {name}")


def safe(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    if not (
        stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    ):
        raise ValueError(f"unsafe entry {path}")
    return path


def child(root, name):
    relative(name)
    for part in name.split("/"):
        root = safe(root / part)
    return root


def tree(path):
    safe(path)
    if not path.is_dir():
        raise ValueError(f"missing directory {path}")
    for entry in path.iterdir():
        if safe(entry).is_dir():
            yield from tree(entry)
        else:
            yield entry


def validate(item):
    required = {"name", "version", "address", "sha256"}
    if isinstance(item, dict) and "member" in item:
        required.update(("member", "archive_sha256"))
    if (
        not isinstance(item, dict)
        or set(item) != required
        or not all(isinstance(x, str) and x.strip() for x in item.values())
    ):
        raise ValueError(f"invalid base record {item!r}")
    relative(item["name"])
    if "/" in item["name"]:
        raise ValueError("expected base filename")
    for key in required & {"sha256", "archive_sha256"}:
        if not re.fullmatch("[0-9a-f]{64}", item[key]):
            raise ValueError(f"{item['name']}: invalid {key}")
    if "member" in item:
        relative(item["member"])
    address = item["address"]
    if not address.startswith("https://"):
        relative(address)
        if not address.startswith("families/") or "member" in item:
            raise ValueError(f"invalid address {address}")


def catalogue(root):
    # Delay duplicate checks until the owning family is known, even when
    # the slug follows the bad field or the duplicate is in a nested record.
    def decode(value, context):
        if isinstance(value, tuple):
            try:
                fields = unique(value)
            except ValueError as error:
                raise ValueError(f"{context}: {error}") from error
            return {key: decode(item, context) for key, item in fields.items()}
        if isinstance(value, list):
            return [decode(item, context) for item in value]
        return value

    def read(name):
        path = child(root, "pack/" + name)
        try:
            raw = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=tuple)
            if not isinstance(raw, tuple):
                raise ValueError("expected a catalogue object")
            return unique(raw)
        except ValueError as e:
            raise ValueError(f"{path}: {e}") from e

    metadata = read("families.json")
    families = metadata.pop("families", None)
    if not isinstance(families, list):
        raise ValueError("pack/families.json: expected a families list")
    for value in metadata.values():
        decode(value, "pack/families.json")
    recipes = {}
    for i, fields in enumerate(families):
        where = f"pack/families.json: families[{i}]"
        if not isinstance(fields, tuple):
            raise ValueError(f"{where}: expected family record with slug")
        slugs = [v for k, v in fields if k == "slug"]
        if len(slugs) > 1:
            raise ValueError(f"{where}: {slugs!r}: duplicate slug")
        if not slugs or not isinstance(slugs[0], str) or not re.fullmatch("[a-z0-9-]+", slugs[0]):
            raise ValueError(f"{where}: invalid slug {slugs!r}")
        slug = slugs[0]
        if slug in recipes:
            raise ValueError(f"{where}: duplicate {slug}")
        recipes[slug] = decode(fields, slug).get("build")
    bases = {slug: decode(items, slug) for slug, items in read("bases.json").items()}
    if recipes.keys() != bases.keys():
        missing = sorted(recipes.keys() - bases.keys())
        extra = sorted(bases.keys() - recipes.keys())
        raise ValueError(f"pack/bases.json: missing {missing}, unexpected {extra}")
    for slug, items in bases.items():
        if (
            not re.fullmatch("[a-z0-9-]+", slug)
            or not isinstance(items, list)
            or (not items) != (slug == "molybdenum")
        ):
            raise ValueError(f"{slug}: invalid base list")
        try:
            for item in items:
                validate(item)
            unique((i["name"], i) for i in items)
        except ValueError as error:
            raise ValueError(f"{slug}: {error}") from error
    return recipes, bases


def verify(path, digest, name):
    if safe(path).stat().st_size > LIMIT:
        raise ValueError(f"{name}: size limit exceeded")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"{name}: wrong sha256 at {path}")
    return path


def publish(stream, path, digest, name):
    deadline = time.monotonic() + 300
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".rebuild-")
    try:
        with os.fdopen(fd, "wb", buffering=0) as out:
            remaining = LIMIT
            while True:
                data = stream.read(min(remaining + 1, 1024 * 1024))
                if time.monotonic() > deadline:
                    raise TimeoutError(f"{name}: transfer timed out")
                if not data:
                    break
                remaining -= len(data)
                if remaining < 0:
                    raise ValueError(f"{name}: size limit exceeded")
                if os.write(out.fileno(), data) != len(data):
                    raise OSError(f"{name}: short write")
        verify(Path(tmp), digest, name)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return path


class ManualRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        # urllib otherwise consumes the entire intermediate body before following.
        return None


OPENER = build_opener(ManualRedirect())


def urlopen(address, timeout):
    for _ in range(10):
        if urlsplit(address).scheme != "https":
            raise ValueError("expected HTTPS download")
        try:
            return OPENER.open(address, timeout=timeout)
        except HTTPError as error:
            with error:
                if error.code not in {301, 302, 303, 307, 308} or not error.headers.get(
                    "Location"
                ):
                    raise
                address = urljoin(address, error.headers["Location"])
    raise ValueError("too many redirects")


class Archives(ExitStack):
    """Hold verified archive handles for one locked family build."""

    def __init__(self):
        super().__init__()
        self.handles = {}

    def open(self, cache, item, root):
        digest = item["archive_sha256"]
        if digest not in self.handles:
            source = {
                "name": item["name"],
                "address": item["address"],
                "sha256": digest,
            }
            path = base(cache, source, root)
            opener = zipfile.ZipFile if zipfile.is_zipfile(path) else tarfile.open
            self.handles[digest] = self.enter_context(opener(path))
        z = self.handles[digest]
        member = item["member"]
        try:
            if isinstance(z, zipfile.ZipFile):
                return z.open(member)
            entry = z.getmember(member)
            if entry.isfile():
                return z.extractfile(entry)
        except KeyError as e:
            raise ValueError(f"missing member {member}") from e
        raise ValueError(f"invalid member {member}")


def base(cache, item, root, archives=None):
    name, digest, address = item["name"], item["sha256"], item["address"]
    if not address.startswith("https://"):
        return verify(child(root, address), digest, name)
    path = safe(cache / digest)
    if path.exists():
        return verify(path, digest, name)
    if "member" not in item:

        def expired(*_):
            raise TimeoutError(f"{name}: download exceeded 300 seconds")

        previous = signal.signal(signal.SIGALRM, expired)
        signal.alarm(300)
        try:
            with urlopen(address, timeout=30) as response:
                return publish(response, path, digest, name)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)
    if archives is None:
        with Archives() as opened:
            return base(cache, item, root, opened)
    with archives.open(cache, item, root) as stream:
        return publish(stream, path, digest, name)


def command(argv, work, seconds=900):
    # Defer cancellation through process creation and teardown so the lock
    # cannot be released while a recipe still owns its work directory.
    cancelled = False

    def cancel(*_):
        nonlocal cancelled
        cancelled = True

    handlers = {
        sig: signal.signal(sig, cancel)
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
    }
    try:
        proc = subprocess.Popen(argv, cwd=work, start_new_session=True)
        try:
            deadline = time.monotonic() + seconds
            while not cancelled:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ValueError(f"{argv}: timed out")
                try:
                    status = proc.wait(timeout=min(remaining, 0.25))
                except subprocess.TimeoutExpired:
                    continue
                if status:
                    raise ValueError(f"{argv}: exit {status}")
                break
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
    finally:
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
    if cancelled:
        raise InterruptedError(f"{argv}: cancelled")


def differences(a, b):
    if (a.flavor, a.sfntVersion) != (b.flavor, b.sfntVersion):
        yield "container differs"
    for tag in sorted(set(a.reader.keys()) | set(b.reader.keys())):
        if tag not in a or tag not in b:
            yield f"{tag} missing on one side"
            continue
        x, y = a.getTableData(tag), b.getTableData(tag)
        if tag == "head":
            x, y = (raw[:8] + raw[12:28] + raw[36:] for raw in (x, y))
        if x != y:
            yield str(tag)
            if tag == "glyf":
                for name in sorted(set(a.getGlyphOrder()) | set(b.getGlyphOrder())):
                    if (
                        name not in a["glyf"]
                        or name not in b["glyf"]
                        or a["glyf"][name].compile(a["glyf"])
                        != b["glyf"][name].compile(b["glyf"])
                    ):
                        yield f"glyph {name}"


def compare(expected, actual):
    errors = []
    left, right = (
        {p.relative_to(folder) for p in tree(folder)} for folder in (expected, actual)
    )
    if not left and not right:
        raise ValueError(f"no reference fonts in {expected}")
    for name in sorted(left | right):
        a, b = expected / name, actual / name
        ext = name.suffix.lower()
        if name not in left or name not in right:
            errors.append(
                f"{name}: {'unexpected' if name in right else 'missing'} output"
            )
        elif ext in (".ttc", ".otc"):
            with TTCollection(a) as x, TTCollection(b) as y:
                if len(x) != len(y):
                    errors.append(f"{name}: face count differs")
                for i, (f, g) in enumerate(zip(x, y)):
                    errors.extend(f"{name} face {i}: {d}" for d in differences(f, g))
        elif ext in (".ttf", ".otf", ".woff", ".woff2", ".otb"):
            try:
                with TTFont(b) as y, TTFont(a) as x:
                    errors.extend(f"{name}: {d}" for d in differences(x, y))
            except Exception as e:
                raise ValueError(f"{name}: invalid font: {e}") from e
        elif a.read_bytes() != b.read_bytes():
            errors.append(f"{name}: bytes differ")
    return errors


def rebuild(root, slug, steps, items):
    home = child(root, "families/" + slug)
    src = child(home, "source")
    list(tree(src))
    outputs = list(tree(home / "fonts"))
    cache = child(root, "build/bases")
    cache.mkdir(exist_ok=True)
    for partial in cache.glob(".rebuild-*"):
        safe(partial).unlink()
    work = child(root, "build/rebuild/" + slug)
    if work.exists():
        list(tree(work))
        shutil.rmtree(work)
    for output in outputs:
        (work / output.relative_to(home)).parent.mkdir(parents=True, exist_ok=True)
    for folder in ("build", "docs", "base"):
        (work / folder).mkdir(parents=True)
    shutil.copytree(src, work / "source")
    with Archives() as archives:
        for item in items:
            try:
                shutil.copyfile(
                    base(cache, item, root, archives), work / "base" / item["name"]
                )
            except Exception as e:
                raise ValueError(f"{item['name']}: {e}") from e
    if not isinstance(steps, list):
        raise TypeError("invalid recipe")
    for step in steps:
        if (
            not isinstance(step, list)
            or not step
            or not all(isinstance(arg, str) for arg in step)
        ):
            raise ValueError("invalid command")
        command([sys.executable, *step[1:]] if step[0] == "python3" else step, work)
    list(tree(work))
    errors = compare(home / "fonts", work / "fonts")
    if errors:
        raise ValueError("\n".join(errors))
    print(f"{slug}: equal")


def run(root, args):
    recipes, bases = catalogue(root)
    if not args or len(args) != len(set(args)):
        raise ValueError("supply distinct family slugs or --all")
    selected = list(recipes) if args == ["--all"] else args
    missing = [s for s in selected if not recipes.get(s)]
    if missing:
        raise ValueError(
            "unknown family or missing build command: " + ", ".join(missing)
        )
    build = safe(root / "build")
    build.mkdir(exist_ok=True)
    with safe(build / "rebuild.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("another rebuild holds build/rebuild.lock") from None
        for slug in selected:
            try:
                rebuild(root, slug, recipes[slug], bases[slug])
            except Exception as e:
                raise ValueError(f"{slug}: {e}") from e


def main(args):
    try:
        run(ROOT, args)
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(f"rebuild: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Replace the pack interpreter so each recipe owns its own process group.
    try:
        requirements = child(ROOT, "tools/requirements-build.txt")
        if not shutil.which("uv"):
            raise ValueError(
                "install uv to provide Python 3.13 and the pinned build tools"
            )
        os.execvp(
            "uv",
            [
                "uv",
                "run",
                "--no-project",
                "--python",
                "3.13",
                "--with-requirements",
                str(requirements),
                "python",
                "-I",
                "-c",
                "import runpy,sys; sys.exit(runpy.run_path(sys.argv[1])['main'](sys.argv[2:]))",
                __file__,
                *sys.argv[1:],
            ],
        )
    except (OSError, ValueError) as e:
        sys.exit(f"rebuild: {e}")
