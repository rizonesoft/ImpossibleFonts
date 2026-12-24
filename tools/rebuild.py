"""Rebuild named families or --all in build/rebuild, comparing every font."""

import fcntl
import hashlib
import json
import os
import re
import pwd
import resource
import runpy
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from contextlib import ExitStack, contextmanager
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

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


SANS = frozenset(
    "argon argon-rounded vanadium thallium terbium barium francium iridium selenium-ui".split()
)
MEASURED = SANS.union(
    {"argon-narrow"},
    "calcium germanium platinum boron cerium cesium copper gold silicon".split(),
    "manganese-math sulfur-symbol nickel-mono lutetium-mono tungsten-dings rhodium-web".split(),
)
WIDTH_FAMILIES = MEASURED | {"carbon", "cobalt-mono", "titanium"}
ISOLATED = MEASURED | {"indium", "bismuth", "iodine", "neodymium", "tellurium-mono"}
DONORS = {
    "argon-rounded": ("Regular", "Medium", "SemiBold", "Bold"),
    "barium": ("Regular", "Medium", "SemiBold", "Bold"),
    "francium": ("SemiBold", "Bold"),
    "iridium": ("Bold",),
}


def ordered(selected, edges):
    result = []
    active = set()

    def visit(slug):
        if slug in active or slug not in edges:
            raise ValueError(f"{slug}: cycle or unknown dependency in after")
        if slug not in result:
            active.add(slug)
            for before in edges[slug]:
                visit(before)
            active.remove(slug)
            result.append(slug)

    for slug in selected:
        visit(slug)
    return result


class Recipes(dict):
    def __init__(self):
        super().__init__()
        self.after = {}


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
    recipes = Recipes()
    for i, fields in enumerate(families):
        where = f"pack/families.json: families[{i}]"
        if not isinstance(fields, tuple):
            raise ValueError(f"{where}: expected family record with slug")
        slugs = [v for k, v in fields if k == "slug"]
        if len(slugs) > 1:
            raise ValueError(f"{where}: {slugs!r}: duplicate slug")
        if (
            not slugs
            or not isinstance(slugs[0], str)
            or not re.fullmatch("[a-z0-9-]+", slugs[0])
        ):
            raise ValueError(f"{where}: invalid slug {slugs!r}")
        slug = slugs[0]
        if slug in recipes:
            raise ValueError(f"{where}: duplicate {slug}")
        record = decode(fields, slug)
        recipes[slug] = record.get("build")
        after = record.get("after", [])
        if (
            not isinstance(after, list)
            or not all(isinstance(key, str) for key in after)
            or len(set(after)) != len(after)
            or (slug in DONORS and after != ["argon"])
        ):
            raise ValueError(f"{slug}: invalid after list")
        recipes.after[slug] = after
    ordered(recipes, recipes.after)
    bases = {slug: decode(items, slug) for slug, items in read("bases.json").items()}
    if recipes.keys() != bases.keys():
        missing = sorted(recipes.keys() - bases.keys())
        extra = sorted(bases.keys() - recipes.keys())
        raise ValueError(f"pack/bases.json: missing {missing}, unexpected {extra}")
    for slug, items in bases.items():
        if (
            not re.fullmatch("[a-z0-9-]+", slug)
            or not isinstance(items, list)
            or (not items) != (slug in ("molybdenum", "argon-rounded"))
        ):
            raise ValueError(f"{slug}: invalid base list")
        try:
            for item in items:
                validate(item)
                if slug in DONORS and (
                    item["name"].startswith("Argon-") or "/argon/" in item["address"]
                ):
                    raise ValueError("stale Argon donor record")
            unique((i["name"], i) for i in items)
        except ValueError as error:
            raise ValueError(f"{slug}: {error}") from error
    return recipes, bases


@contextmanager
def stable_input(path, expected=None):
    """Keep the same single-link file open through hashing or transfer."""
    before = safe(path).lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > LIMIT:
        raise ValueError(f"{path.name}: size limit exceeded or invalid input")
    if expected and (not os.path.samestat(before, expected) or before.st_ctime_ns != expected.st_ctime_ns):
        raise ValueError(f"changed input {path}")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        for current in (os.fstat(stream.fileno()), safe(path).lstat()):
            if not os.path.samestat(before, current) or before.st_ctime_ns != current.st_ctime_ns:
                raise ValueError(f"changed input {path}")
        yield stream
        after = safe(path).lstat()
        if not os.path.samestat(before, after) or before.st_ctime_ns != after.st_ctime_ns:
            raise ValueError(f"changed input {path}")


def verify(path, digest, name):
    with stable_input(path) as stream:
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
# Seconds before each new try when a server is busy. The limit of a whole download holds for them too.
WAITS = 5, 20, 60


def urlopen(address, timeout):
    waits = iter(WAITS)
    for _ in range(10):
        if urlsplit(address).scheme != "https":
            raise ValueError("expected HTTPS download")
        try:
            return OPENER.open(address, timeout=timeout)
        except HTTPError as error:
            with error:
                if error.code in {429, 503} and (seconds := next(waits, None)):
                    asked = error.headers.get("Retry-After") or ""
                    time.sleep(min(max(int(asked) if asked.isdecimal() else 0, seconds), 120))
                    continue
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


# Clock time for one recipe. Other work on a shared machine can leave a recipe a fifth of one processor.
SECONDS = 3600


def command(argv, work, seconds=SECONDS, *, label=None, **options):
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
        proc = subprocess.Popen(argv, cwd=work, start_new_session=True, **options)
        try:
            deadline = time.monotonic() + seconds
            while not cancelled:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ValueError(f"{label or argv}: timed out")
                try:
                    status = proc.wait(timeout=min(remaining, 0.25))
                except subprocess.TimeoutExpired:
                    continue
                if status:
                    raise ValueError(f"{label or argv}: exit {status}")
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
        raise InterruptedError(f"{label or argv}: cancelled")


def complete(font):
    # FontTools decodes tables even when the final SFNT alignment bytes are missing.
    if font.flavor is None:
        stream = font.reader.file
        size = stream.seek(0, os.SEEK_END)
        for entry in font.reader.tables.values():
            if entry.offset + ((entry.length + 3) & ~3) > size:
                raise ValueError("truncated SFNT table or padding")


def differences(a, b):
    complete(a)
    complete(b)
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


def inventory(folder, paths):
    result = set()
    for path in paths:
        if path.is_relative_to(folder):
            if not path.stat().st_mode & 0o444:
                raise ValueError(f"unreadable {path}")
            result.add(path.relative_to(folder))
    return result


def compare(expected, actual, *, work=None):
    # Keep the system Python launcher independent of the pinned build packages.
    from fontTools.ttLib import TTCollection, TTFont

    errors = []
    left = inventory(expected, tree(expected))
    right = inventory(actual, tree(work or actual))
    if not actual.is_dir():
        raise ValueError(f"missing directory {actual}")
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


def check_mounts(runtime, private):
    private = private.resolve()
    for folder in runtime:
        mount = Path(folder).resolve()
        if mount.is_relative_to(private) or private.is_relative_to(mount):
            raise ValueError("private measurements overlap a runtime mount")


FONTFORGE = {
    "name": "FontForge-2025-10-09-Linux-x86_64.AppImage",
    "address": "https://github.com/fontforge/fontforge/releases/download/20251009/FontForge-2025-10-09-Linux-x86_64.AppImage",
    "version": "20251009",
    "sha256": "bf72ec45305c663da7d2288822b7d2cfc37846716322bdca4075273c0cef8294",
}


def runtime_digest(folder):
    # AppImages contain intentional links. Hash the links themselves, never their targets.
    def entries(path):
        for entry in sorted(path.iterdir()):
            info = entry.lstat()
            name = str(entry.relative_to(folder))
            if stat.S_ISDIR(info.st_mode):
                yield name, "directory"
                yield from entries(entry)
            elif stat.S_ISLNK(info.st_mode):
                yield name, "link", os.readlink(entry)
            elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                with entry.open("rb") as stream:
                    yield name, "file", bool(info.st_mode & 0o111), hashlib.file_digest(stream, "sha256").hexdigest()
            else:
                raise ValueError("invalid FontForge runtime")

    return hashlib.sha256(json.dumps(list(entries(safe(folder)))).encode()).hexdigest()


def download_cache(root, folder):
    cache = child(root, folder)
    cache.mkdir(parents=True, exist_ok=True)
    for partial in cache.glob(".rebuild-*"):
        safe(partial).unlink()
    return cache


@contextmanager
def fontforge(root, launcher):
    if os.uname().machine != "x86_64":
        raise ValueError("FontForge requires Linux x86-64")
    cache = download_cache(root, "build/tools")
    with tempfile.TemporaryDirectory(dir=cache) as temp:
        folder = Path(temp)
        image = folder / "image"
        stage(base(cache, FONTFORGE, root), image, "FontForge", FONTFORGE["sha256"])
        image.chmod(0o500)
        output = folder / "extracted"
        output.mkdir()
        command(
            [launcher, "--unshare-all", "--die-with-parent", "--clearenv", "--dev", "/dev",
             "--proc", "/proc", "--bind", str(output), "/extract", "--chdir", "/extract",
             "--ro-bind", str(image), "/image", "/image", "--appimage-extract"],
            folder, env={}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, label="FontForge extraction",
        )
        runtime = child(output, "squashfs-root")
        if runtime_digest(runtime) != "f770b65be7049593f78991d436439ae74c3efe5213de7279dd83d4d57f51331f":
            raise ValueError("incomplete FontForge extraction")
        yield runtime


def measured(root, slug, work, step):
    """Give the recipe one family of numbers on stdin and only its own open inputs."""
    launcher = shutil.which("bwrap", path=os.defpath)
    if not launcher:
        raise ValueError("install bubblewrap to isolate the recipe")
    if sys.version_info[:2] != (3, 13):
        raise ValueError("expected an isolated Python 3.13 recipe")
    records = {}
    if slug in MEASURED:
        reader = runpy.run_path(str(child(root, "tools/measure.py")))
        records = reader["selected"](slug)
    args = [
        launcher,
        "--unshare-all",
        "--die-with-parent",
        "--clearenv",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",
        "--bind",
        str(work),
        "/work",
        "--chdir",
        "/work",
        "--setenv",
        "HOME",
        "/tmp",
        "--setenv",
        "PATH",
        str(Path(sys.executable).parent) + ":/usr/bin",
        "--setenv",
        "LANG",
        "C.UTF-8",
    ]
    python = Path(sys.executable)
    runtime = ["/usr", "/lib", "/lib64", sys.base_prefix, sys.prefix]
    if python.is_symlink() and python.readlink().is_absolute():
        runtime.append(str(python.readlink().parent.parent))
    runtime.extend(
        p
        for p in sys.path
        if Path(p).name == "site-packages" and not Path(p).is_relative_to(sys.prefix)
    )
    if slug in MEASURED:
        check_mounts(runtime, reader["directory"]())
    elif any((root / folder / "local.toml").exists() for folder in (".conclave", ".private")):
        # Open recipes need no selection, but their runtime must never include a configured snapshot.
        reader = runpy.run_path(str(child(root, "tools/measure.py")))
        try:
            private = reader["directory"]()
        except reader["MissingDirectory"]:
            pass
        except (OSError, ValueError, RuntimeError):
            raise ValueError("check private measurement configuration") from None
        else:
            check_mounts(runtime, private)
    for folder in dict.fromkeys(runtime):
        if Path(folder).is_dir():
            args.extend(["--ro-bind", folder, folder])
    args.extend(["--ro-bind", str(child(root, "tools/sans.py")), "/recipe.py"])
    with ExitStack() as resources:
        if slug in ("argon-narrow", "bismuth"):
            if slug == "bismuth" and not shutil.which("bdftopcf", path="/usr/bin"):
                raise ValueError("install bdftopcf from xfonts-utils")
            tool = resources.enter_context(fontforge(root, launcher))
            args.extend(["--symlink", "usr/bin", "/bin", "--ro-bind", str(tool), "/fontforge"])
            for folder in ("/usr/share/fonts", "/usr/local/share/fonts"):
                if Path(folder).is_dir():
                    args.extend(["--tmpfs", folder])
        stream = resources.enter_context(os.fdopen(os.memfd_create("layout"), "w+b"))
        payload = json.dumps(records).encode()
        if stream.write(payload) != len(payload):
            raise ValueError("incomplete layout input")
        stream.seek(0)
        # Third-party tools can echo the input on exceptions. Keep their streams private.
        try:
            command(
                [*args, sys.executable, *step[1:]],
                work,
                stdin=stream,
                env={},
                label="isolated recipe",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except (ValueError, OSError) as exc:
            phase = "launch"
            marker = child(work, "build/phase")
            if marker.is_file():
                with marker.open("rb") as handle:
                    status = handle.read(32)
                if status in (
                    b"intermediate",
                    b"generation",
                    b"desktop transfer",
                    b"web transfer",
                    b"compression",
                    b"bitmap conversion",
                ):
                    phase = status.decode()
            raise ValueError(f"{phase}: {exc}") from exc


def compare_family(home, work, slug):
    errors = compare(home / "fonts", work / "fonts", work=work)
    if errors:
        raise ValueError("\n".join(errors))
    if slug == "francium":
        # The recipe fixes both dates and the compressed representation.
        for path in tree(work / "fonts"):
            name = path.relative_to(work / "fonts")
            if path.read_bytes() != (home / "fonts" / name).read_bytes():
                raise ValueError(f"{name}: bytes differ")
    if slug in WIDTH_FAMILIES:
        root = home.parents[1]
        widths = runpy.run_path(str(child(root, "tools/widths.py")))
        family = widths["catalogue"](root)[slug]
        widths["check_public"](work / "fonts", family)
    print(f"{slug}: equal")


def stage(src, dest, kind, digest=None, expected=None):
    """Never start a consumer on a partial copy, even after a silent short write."""
    try:
        with stable_input(src, expected) as stream:
            if digest is None:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            shutil.copyfile(Path(f"/proc/self/fd/{stream.fileno()}"), dest)
            verify(dest, digest, dest.name)
    except (ValueError, OSError) as exc:
        raise ValueError(f"{kind} transfer failed for {dest.name}: {exc}") from exc


def rebuild(root, slug, steps, items):
    home = child(root, "families/" + slug)
    src = child(root, "families/tungsten-dings/source") if slug == "rhodium-web" else child(home, "source")
    list(tree(src))
    outputs = list(tree(home / "fonts"))
    cache = download_cache(root, "build/bases")
    work = child(root, "build/rebuild/" + slug)
    if work.exists():
        list(tree(work))
        shutil.rmtree(work)
    for output in outputs:
        (work / output.relative_to(home)).parent.mkdir(parents=True, exist_ok=True)
    for folder in ("build", "docs", "base"):
        (work / folder).mkdir(parents=True)
    if slug in ISOLATED:
        # Only verified bases and fresh predecessor outputs belong in the input set.
        for path in tree(src):
            if path.suffix != ".py" and not (
                slug == "argon-narrow" and path == src / "tools/small_figures.pe"
                or slug == "iodine" and (
                    path.parent == src / "data" and path.suffix in (".json", ".csv")
                    or path in (src / "symbols.json", src / "approvals.json")
                    or src / "sdk" in path.parents and (path.suffix in (".svg", ".json") or path.name == "LICENSE")
                )
                or slug == "bismuth" and path == src / "COPYRIGHT.txt"
                or slug == "sulfur-symbol" and path == src / "symbol-slots.csv"
                or slug in ("tungsten-dings", "rhodium-web") and path.parent == src / "data"
                and path.suffix in (".txt", ".json")
            ):
                continue
            target = work / "source" / path.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            stage(path, target, "source")
        if slug == "germanium":
            stage(child(root, "families/calcium/source/alphabets.py"), work / "source/alphabets.py", "source")
        if slug in ("boron", "cerium"):
            stage(child(root, "families/platinum/source/cyrillic_urw.py"), work / "source/cyrillic_urw.py", "source")
        if slug in ("copper", "iridium", "francium"):
            stage(child(root, "families/barium/source/display_scripts.py"), work / "source/display_scripts.py", "source")
        if slug == "iodine":
            stage(child(root, "docs/reviews/02-fonts/iodine/receipts.json"), work / "source/receipts.json", "receipts")
        if slug in ("tungsten-dings", "rhodium-web", "sulfur-symbol"):
            stage(child(root, "tools/measure.py"), work / "source/measure.py", "map reader")
    else:
        shutil.copytree(src, work / "source")
    with Archives() as archives:
        for item in items:
            try:
                address = item["address"]
                expected = None if address.startswith("https://") else child(root, address).lstat()
                stage(
                    base(cache, item, root, archives),
                    work / "base" / item["name"],
                    "base",
                    item["sha256"],
                    expected,
                )
            except Exception as e:
                raise ValueError(f"{item['name']}: {e}") from e
    for style in DONORS.get(slug, ()):
        filename = f"Argon-{style}.ttf"
        src = child(root, "build/rebuild/argon/fonts/ttf/" + filename)
        stage(src, work / "base" / filename, "donor")
    for step in steps:
        if slug in ISOLATED:
            measured(root, slug, work, step)
        else:
            command([sys.executable, *step[1:]] if step[0] == "python3" else step, work)
    with cancellable("comparison"):
        compare_family(home, work, slug)


def validate_recipe(slug, steps):
    if not isinstance(steps, list) or not steps:
        raise ValueError(f"{slug}: invalid recipe")
    if slug in ISOLATED and steps != [["python3", "-I", "/recipe.py", slug]]:
        raise ValueError(f"{slug}: invalid measured command")
    for step in steps:
        if (
            not isinstance(step, list)
            or not step
            or not all(
                isinstance(arg, str) and arg and "\x00" not in arg for arg in step
            )
        ):
            raise ValueError(f"{slug}: invalid command")


def processor():
    """The processor seconds of this process and of every command that it has waited for."""
    return sum(sum(resource.getrusage(who)[:2]) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))


def yardstick():
    """The least processor time of three runs of a fixed task, so that a build compares between computers."""
    data, times = bytes(2**26), []
    for _ in range(3):
        begin = time.process_time()
        for _ in range(4):
            hashlib.sha256(data).digest()
        times.append(time.process_time() - begin)
    return min(times)


def build_times(root, spent, unit, *, whole):
    """Print the time of each build and return those over their budget: double one family, half more for all.

    A family without a budget is one of them, so a lost record never switches the limit off."""
    path = child(root, "tests/fixtures/speed.json")
    builds = json.loads(path.read_bytes(), object_pairs_hook=unique).get("builds", {}) if path.exists() else {}
    slow = []
    for slug, seconds in spent.items():
        allowed = 2 * builds.get(slug, 0)
        print(f"{slug}: build time {seconds / unit:.1f} " + (f"of {allowed:.1f}" if allowed else "without a budget"))
        if seconds / unit > allowed:
            slow.append(slug)
    if whole:
        total, allowed = sum(spent.values()) / unit, 1.5 * sum(builds.get(slug, 0) for slug in spent)
        print(f"all families: build time {total:.1f} of {allowed:.1f}")
        if total > allowed:
            slow.append("all families")
    return slow


@contextmanager
def cancellable(stage):
    def cancel(*_):
        raise InterruptedError(f"{stage} cancelled")

    handlers = {
        sig: signal.signal(sig, cancel)
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
    }
    try:
        yield
    finally:
        for sig, handler in handlers.items():
            signal.signal(sig, handler)


def run(root, args):
    retiring = args == ["--all", "--retire"]
    if retiring:
        args = ["--all"]
    recipes, bases = catalogue(root)
    if not args or len(args) != len(set(args)):
        raise ValueError("supply distinct family slugs or --all")
    checking = args[0] == "--compare-only"
    if checking:
        if len(args) != 2 or args[1].startswith("-"):
            raise ValueError("--compare-only requires one family")
        args = args[1:]
    selected = list(recipes) if args == ["--all"] else args
    missing = [s for s in selected if not recipes.get(s)]
    if missing:
        raise ValueError(
            "unknown family or missing build command: " + ", ".join(missing)
        )
    if not checking:
        selected = ordered(selected, recipes.after)
        for slug in selected:
            if not recipes[slug]:
                raise ValueError(f"{slug}: missing dependency recipe")
            validate_recipe(slug, recipes[slug])
    build = safe(root / "build")
    build.mkdir(exist_ok=True)
    with safe(build / "rebuild.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("another rebuild holds build/rebuild.lock") from None
        spent = {}

        def report():
            # Every font is compared before a time counts, so a slow build never hides a wrong font.
            slow = build_times(root, spent, unit, whole=args == ["--all"]) if spent else []
            if slow:
                raise ValueError("over the build time: " + ", ".join(slow))

        def batch():
            for slug in selected:
                begin = processor()
                try:
                    if checking:
                        with cancellable("comparison"):
                            compare_family(
                                child(root, "families/" + slug),
                                child(root, "build/rebuild/" + slug),
                                slug,
                            )
                    else:
                        with cancellable("staging"):
                            rebuild(root, slug, recipes[slug], bases[slug])
                        spent[slug] = processor() - begin
                except Exception as e:
                    if retiring:
                        # The error itself may hold private values, so the retirement below hides it.
                        cause = "timed out" if str(e).endswith("timed out") else "failed"
                        print(f"rebuild: {slug} {cause}", file=sys.stderr)
                    raise ValueError(f"{slug}: {e}") from e

        unit = 1 if checking else yardstick()
        if not retiring:
            batch()
            return report()
        widths = runpy.run_path(str(child(root, "tools/widths.py")))
        reader = widths["measure"]
        if set(selected) != reader.REFERENCE_FAMILIES.keys() | reader.EXCLUDED:
            raise ValueError("retirement requires the complete inventory")
        try:
            # Hold the published inputs stable without excluding other pack readers.
            with ExitStack() as publication:
                fd = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
                publication.callback(os.close, fd)
                fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
                retired = reader.retire_after(batch, lambda records: widths["audit"](root, records))
        except KeyboardInterrupt:
            print("retirement interrupted, retry with the same selection to confirm removal", file=sys.stderr)
            raise
        except reader.RetirementError as exc:
            raise ValueError(str(exc)) from None
        except Exception:
            raise ValueError("retirement incomplete, check the full build, width ledger and private storage, then retry") from None
        print("verified selection retired" if retired else "selection already absent, synced directory, no rebuild")
        report()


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
        home = Path(pwd.getpwuid(os.getuid()).pw_dir)
        trusted = os.pathsep.join(
            [
                str(home / ".local/bin"),
                str(Path(sys.base_prefix) / "bin"),
                "/usr/local/bin",
                os.defpath,
            ]
        )
        uv = shutil.which("uv", path=trusted)
        if not uv:
            raise ValueError(
                "install uv to provide Python 3.13 and the pinned build tools"
            )
        env = {"HOME": str(home), "PATH": trusted, "LANG": "C.UTF-8"}
        if sys.argv[1:] == ["--all", "--retire"] and (
                windows := runpy.run_path(str(child(ROOT, "tools/windows_host.py")))["python"]()):
            env["IMPOSSIBLE_WINDOWS_PYTHON"] = str(Path(windows).resolve(strict=True))
        if "IMPOSSIBLE_METRICS" in os.environ:
            env["IMPOSSIBLE_METRICS"] = os.environ["IMPOSSIBLE_METRICS"]
        os.execve(
            uv,
            [
                uv,
                "run",
                "--no-config",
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
            env,
        )
    except (OSError, ValueError) as e:
        sys.exit(f"rebuild: {e}")
