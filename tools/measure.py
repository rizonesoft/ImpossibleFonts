"""Read licensed layout numbers only, into a private immutable snapshot on WSL."""
import csv
import fcntl
import hashlib
import io
import importlib.util
import json
import logging
import warnings
import os
import stat
import sys
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

from fontTools.misc.fixedTools import otRound
from fontTools.ttLib import TTFont
from fontTools.varLib.varStore import VarStoreInstancer
from fontTools.varLib.mvar import MVAR_ENTRIES

ROOT = Path(__file__).resolve().parents[1]
INSTALLED_FONTS = Path("/mnt/c/Windows/Fonts")
WINDOWS = INSTALLED_FONTS
SKILL = ROOT / ".codex/skills/font-family-builder/scripts/read_metrics.py"
EXCLUDED = {"iodine", "neodymium", "neon", "tellurium-mono", "molybdenum", "bismuth", "indium"}


REFERENCE_FAMILIES = {
    "argon": "Arial", "argon-narrow": "Arial Narrow", "argon-rounded": "Arial Rounded MT",
    "titanium": "Times New Roman", "cobalt-mono": "Courier New", "carbon": "Calibri",
    "calcium": "Cambria", "manganese-math": "Cambria Math", "germanium": "Georgia",
    "vanadium": "Verdana", "selenium-ui": "Segoe UI", "nickel-mono": "Consolas",
    "platinum": "Palatino Linotype", "gold": "Garamond", "cesium": "Century Gothic",
    "copper": "Comic Sans MS", "rhodium-web": "Webdings", "sulfur-symbol": "Symbol",
    "thallium": "Tahoma", "terbium": "Trebuchet MS", "lutetium-mono": "Lucida Console",
    "iridium": "Impact", "boron": "Bookman Old Style", "cerium": "Century Schoolbook",
    "francium": "Franklin Gothic", "tungsten-dings": "Wingdings", "barium": "Bahnschrift",
    "silicon": "Sitka Text",
}


def expected_name(slug, name):
    family = REFERENCE_FAMILIES[slug]
    stem, _, style = name.partition("-")
    if slug == "tungsten-dings":
        return family + stem.removeprefix("TungstenDings")
    if slug == "barium":
        return family
    if slug == "silicon":
        return family + (" Italic" if "Italic" in name else "")
    style = style.replace("Oblique", "Italic")
    return family if style == "Regular" else family + " " + style


def expected_location(slug, name):
    if slug == "barium":
        return name.removeprefix("Barium-")
    if slug == "silicon":
        if "[" in name:
            return "default"
        return name.removeprefix("Silicon").removesuffix("-Regular")
    return None


def normal(label):
    return label.casefold().replace(" ", "")


class InvalidReference(ValueError):
    def __init__(self, filename, face, detail):
        super().__init__(f"{filename} face {face}: {detail}")
        self.filename = filename
        self.face = face


class MissingDirectory(ValueError):
    pass


class ReadbackError(ValueError):
    pass


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


class Reference(TTFont):
    """Limit the skill reader to layout numbers, including lazy dependencies."""
    permitted = {"head", "maxp", "name", "hhea", "hmtx", "OS/2", "cmap", "post",
                 "MATH", "fvar", "avar", "HVAR", "MVAR"}

    def __getitem__(self, tag):
        if tag not in self.permitted:
            raise ValueError(f"unapproved table {tag}")
        return super().__getitem__(tag)


def vary(font, location):
    if location == "default":
        return
    axes = font["fvar"].axes
    # The named styles use the registered Windows instance coordinates.
    for instance in font["fvar"].instances:
        label = font["name"].getDebugName(instance.subfamilyNameID)
        if label and label.replace(" ", "").casefold() == location.replace("-", "").casefold():
            coords = instance.coordinates
            break
    else:
        raise ValueError(f"missing variable style {location}")
    normalized = font.normalizeLocation(coords)
    if "HVAR" in font:
        table = font["HVAR"].table
        store = VarStoreInstancer(table.VarStore, axes, normalized)
        metrics = font["hmtx"].metrics
        for gid, name in enumerate(font.getGlyphOrder()):
            index = table.AdvWidthMap.mapping[name] if table.AdvWidthMap else gid
            width, bearing = metrics[name]
            metrics[name] = width + otRound(store[index]), bearing
    elif "gvar" in font and any(normalized.values()):
        raise ValueError("variable widths unavailable without outlines")
    if "MVAR" in font:
        table = font["MVAR"].table
        store = VarStoreInstancer(table.VarStore, axes, normalized)
        for record in table.ValueRecord:
            tag, attr = MVAR_ENTRIES.get(record.ValueTag, (None, None))
            if tag in ("OS/2", "hhea", "post"):
                setattr(font[tag], attr, getattr(font[tag], attr) + otRound(store[record.VarIdx]))


_collection = ContextVar("validated_inventory", default=None)


def installed_reference(path, face, location, expected):
    if path.parent != INSTALLED_FONTS or not expected:
        return False
    records = _collection.get()
    if records is None:
        records = inventory()
    for slug, styles in records.items():
        for name, record in styles.items():
            if (record and record["file"] == path.name and record.get("face", 0) == face
                    and record.get("location") == location
                    and expected_name(slug, record.get("borrowed_from", name)) == expected):
                return True
    return False


def regular_input(path, *, reference=None):
    """Check each component before reading from a stable local input tree."""
    path = path.absolute()
    if ".." in path.parts:
        raise ValueError("unsafe input path")
    for parent in reversed(path.parents):
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError("unsafe input directory")
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("unsafe input file")
    # Windows manages shared links for installed fonts. Only the restricted,
    # read-only reference reader consumes those files. Public inputs never share.
    if reference is not None and path.parent == INSTALLED_FONTS:
        if not installed_reference(path, *reference):
            raise ValueError("unapproved installed reference")
    elif info.st_nlink != 1:
        raise ValueError("shared input file")
    return path


class LayoutView:
    """Expose the selected layout tables and only the full name to the skill reader."""

    def __init__(self, font):
        self._font = font
        self._identity = {4: font["name"].getDebugName(4)}

    def getBestCmap(self):
        return self._font.getBestCmap()

    def __getitem__(self, tag):
        return self if tag == "name" else self._font[tag]

    def getDebugName(self, name_id):
        return self._identity.get(name_id)


@contextmanager
def private_diagnostics():
    # This single-threaded reader must not forward library log arguments or
    # Python warning text from private tables to any configured handler.
    previous = logging.root.manager.disable
    try:
        logging.disable(logging.CRITICAL)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            yield
    finally:
        logging.disable(previous)


@private_diagnostics()
def read(path, face=0, slots=None, math_fields=(), location=None, expected=None):
    try:
        path = regular_input(path, reference=(face, location, expected))
        with path.open("rb") as stream:
            collection = stream.read(4) == b"ttcf"
        if type(face) is not int or face < 0 or (face != 0 and not collection):
            raise ValueError("invalid face")
        with Reference(path, fontNumber=face, lazy=True) as font:
            if "fvar" in font:
                if not isinstance(location, str) or not location.strip():
                    raise ValueError("missing variable location")
                vary(font, location)
            elif location is not None:
                raise ValueError("variable location on static face")
            if slots is not None:
                table = font["cmap"].getcmap(3, 0)
                if table is None:
                    raise ValueError("missing symbol cmap")
                # Only public slots are queried. No proprietary slot list is emitted.
                public = {cp: table.cmap[0xf000 + cp] for cp in slots if 0xf000 + cp in table.cmap}
                if public.keys() != slots:
                    raise ValueError("missing required public slot")
                font.getBestCmap = lambda: public
            # Each call owns a private module instance. Its only font handle
            # is the restricted, face-selected reader above.
            reader = module(SKILL)
            reader.TTFont = lambda *args, **kwargs: LayoutView(font)
            values = reader.read(path)
            if expected and normal(values["name"] or "") != normal(expected):
                raise ValueError("reference identity mismatch")
            if not values["widths"]:
                raise ValueError("empty required coverage")
            result = {k: v for k, v in values["vert"].items() if v is not None}
            os2 = font["OS/2"]
            result.update(upm=values["upm"], widths=values["widths"], avg=os2.xAvgCharWidth,
                          strike=[os2.yStrikeoutPosition, os2.yStrikeoutSize])
            if math_fields:
                constants = font["MATH"].table.MathConstants
                result["math"] = {}
                for key in math_fields:
                    value = getattr(constants, key)
                    result["math"][key] = getattr(value, "Value", value)
            return result
    except Exception as exc:
        reason = str(exc) if isinstance(exc, ValueError) and str(exc).startswith(
            ("missing ", "empty ", "unapproved ", "variable ", "reference identity ")) else "invalid reference"
        raise InvalidReference(path.name, face, reason) from exc


def directory():
    settings = module(ROOT / ".conclave/local_settings.py").read_local_settings(ROOT)
    paths = settings.get("paths", {})
    if not isinstance(paths, dict):
        raise ValueError("invalid paths configuration")
    value = paths.get("metrics")
    if not isinstance(value, str) or not value.strip():
        raise MissingDirectory("configure paths.metrics outside the repository")
    try:
        return Path(value).expanduser()
    except RuntimeError as exc:
        raise ValueError("cannot expand paths.metrics") from exc


@contextmanager
def locked(folder):
    if (not folder.is_absolute() or ".." in folder.parts or folder.resolve(strict=True) != folder
            or folder.is_relative_to(ROOT) or ROOT.is_relative_to(folder)):
        raise ValueError("unsafe paths.metrics")
    fd = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("paths.metrics must be private and owned by this user")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield fd
    finally:
        os.close(fd)


def verify(path, data):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1
            or info.st_mode & 0o077 or info.st_size != len(data) or path.read_bytes() != data):
        raise ValueError("unowned, damaged or stale private snapshot")


def filename(data):
    return hashlib.sha256(data).hexdigest() + ".json"


def publish(folder, data):
    with locked(folder) as fd:
        return publish_locked(folder, fd, data)


def publish_locked(folder, fd, data):
    path = folder / filename(data)
    if not os.path.lexists(path):
        tmp = os.open(folder, os.O_TMPFILE | os.O_RDWR, 0o600)
        with os.fdopen(tmp, "wb") as stream:
            if stream.write(data) != len(data):
                raise OSError("short snapshot write")
            stream.flush()
            os.fsync(tmp)
            os.link(f"/proc/self/fd/{tmp}", path.name, dst_dir_fd=fd, follow_symlinks=True)
    os.fsync(fd)
    try:
        verify(path, data)
    except (OSError, ValueError) as exc:
        raise ReadbackError("unowned, damaged or stale private snapshot") from exc
    return path


MATH_FIELDS = (
    'ScriptPercentScaleDown',
    'ScriptScriptPercentScaleDown',
    'DelimitedSubFormulaMinHeight',
    'DisplayOperatorMinHeight',
    'SubscriptShiftDown',
    'SubscriptTopMax',
    'SubscriptBaselineDropMin',
    'SuperscriptShiftUp',
    'SuperscriptShiftUpCramped',
    'SuperscriptBottomMin',
    'SuperscriptBaselineDropMax',
    'SubSuperscriptGapMin',
    'SuperscriptBottomMaxWithSubscript',
    'SpaceAfterScript',
    'UpperLimitGapMin',
    'UpperLimitBaselineRiseMin',
    'LowerLimitGapMin',
    'LowerLimitBaselineDropMin',
    'StackTopShiftUp',
    'StackTopDisplayStyleShiftUp',
    'StackBottomShiftDown',
    'StackBottomDisplayStyleShiftDown',
    'StackGapMin',
    'StackDisplayStyleGapMin',
    'StretchStackTopShiftUp',
    'StretchStackBottomShiftDown',
    'FractionNumeratorShiftUp',
    'FractionNumeratorDisplayStyleShiftUp',
    'FractionDenominatorShiftDown',
    'FractionDenominatorDisplayStyleShiftDown',
    'FractionNumDisplayStyleGapMin',
    'FractionDenomDisplayStyleGapMin',
    'SkewedFractionHorizontalGap',
    'OverbarVerticalGap',
    'UnderbarVerticalGap',
    'RadicalVerticalGap',
    'RadicalDisplayStyleVerticalGap',
    'RadicalKernAfterDegree',
    'RadicalDegreeBottomRaisePercent',
)


# Public drawing assignments and Adobe widths must survive even a syntactically valid truncation.
PUBLIC_MAPS = {
    "symbol-slots.csv": "3d42a6f4e269feb15784d64f189e1eba721a0062a136205d83c5d14a98d9b2bd",
    "overrides.json": "0259cd378f6e20ed9d69b9c54a45f001edb59f0db03daaae30542dd6f5ccaadb",
    "webdings.txt": "a339d07319d6fd91906f9f772ce3845fc6ce6d8d361a7d5d37026a2fcaaed3cc",
    "wingdings.txt": "a57aea9f40c2907140357572773c31fb25163b1939d320c159c637b12c051497",
    "wingdings2.txt": "8e4feb4ef5516ba31a07f5cbeaea336effd14876845261b6c6cf3dec3d78bc09",
    "wingdings3.txt": "67b9284298b8ec1ac7e6f9fe174cffbb26b12ec507dc40ecabd9d4c46493b6cb",
}


def public_map(path, name):
    text = regular_input(path).read_text(encoding="utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != PUBLIC_MAPS[name]:
        raise ValueError(f"unexpected public symbol map {name}")
    return text


def dings_map(path, stem):
    text = public_map(path, stem + ".txt")
    mapping = {}
    for pair in text.replace("\n", "|").split("|"):
        if pair.strip():
            code, point = pair.split()
            slot, uni = int(code, 16), int(point, 16)
            if slot in mapping or not chr(uni).isprintable():
                raise ValueError("invalid symbol assignment")
            mapping[slot] = uni
    return mapping


def checked_slots(codes, expected):
    if len(codes) != len(expected) or set(codes) != expected:
        raise ValueError("incomplete or duplicate public slots")
    return expected


def adobe_slots(path):
    """Read the same complete Adobe Symbol records for the builder and measurement."""
    slots = []
    names, points = set(), set()
    with io.StringIO(public_map(path, "symbol-slots.csv")) as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != ["code", "symbol_pua", "adobe_glyph_name", "unicode",
                                "character", "adobe_width_per_1000"]:
            raise ValueError("invalid public symbol header")
        for code, pua, name, point, character, width in rows:
            slot = int(code, 16)
            uni = int(point[2:], 16)
            expected = "" if 0xE000 <= uni <= 0xF8FF else chr(uni)
            if (code != f"0x{slot:02X}" or pua != f"U+{0xF000 + slot:04X}"
                    or point != f"U+{uni:04X}" or character != expected or uni in points
                    or not name.isascii() or not name.isalnum() or name in names
                    or not width.isascii() or not width.isdecimal() or not 100 <= int(width) <= 2000):
                raise ValueError("invalid Adobe Symbol record")
            names.add(name)
            points.add(uni)
            slots.append((slot, name, uni, int(width)))
    coverage = set(range(0x20, 0x7F)) | (set(range(0xA0, 0xFF)) - {0xF0})
    checked_slots([row[0] for row in slots], coverage)
    return slots


def slots_for(slug, name):
    if slug == "sulfur-symbol":
        rows = adobe_slots(ROOT / "families/sulfur-symbol/source/symbol-slots.csv")
        # Adobe Symbol adds a Euro at A0. Windows Symbol has no such slot.
        return {row[0] for row in rows} - {0xA0}
    if slug in {"tungsten-dings", "rhodium-web"}:
        stem = {"TungstenDings": "wingdings", "TungstenDings2": "wingdings2",
                "TungstenDings3": "wingdings3", "RhodiumWeb": "webdings"}[name.split("-")[0]]
        folder = ROOT / "families/tungsten-dings/source/data"
        mapping = dings_map(folder / (stem + ".txt"), stem)
        overrides = json.loads(public_map(folder / "overrides.json", "overrides.json"))
        codes = list(mapping)
        for key, item in overrides.get(stem, {}).items():
            if not isinstance(item, dict):
                raise ValueError("invalid override entry")
            if "draw" in item:
                codes.append(int(key, 16))
        last = {"wingdings": 0xFF, "wingdings2": 0xF9, "wingdings3": 0xF0, "webdings": 0xFF}
        return checked_slots(codes, set(range(0x20, last[stem] + 1)) - {0x7F})
    return None


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate inventory field {key}")
        result[key] = value
    return result


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def needs_reference(slug, name):
    """Only the supported desktop styles have Windows counterparts."""
    style = name.partition("-")[2]
    if slug in {"argon", "germanium", "nickel-mono", "copper", "terbium"}:
        return style in {"Regular", "Bold", "Italic", "BoldItalic"}
    if slug == "vanadium":
        return name.startswith("Vanadium-")
    if slug == "selenium-ui":
        return not style.startswith("Variable")
    if slug == "francium":
        return not name.startswith("FranciumVariable")
    if slug == "gold":
        return style in {"Regular", "Bold", "Italic"}
    if slug == "thallium":
        return style in {"Regular", "Bold"}
    if slug == "lutetium-mono":
        return style == "Regular"
    if slug == "argon-rounded":
        return style == "Bold"
    return True


# Pin the reviewed public assignments, including collection faces and variable locations.
EXPECTED_INVENTORY = "c7b33cf896669c7f7de87bba2bc4d9e514cca4bf893a94ca1ea0ec8761710853"


def inventory():
    source = json.loads(regular_input(ROOT / "pack/families.json").read_text(), object_pairs_hook=unique)["families"]
    records = unique((f["slug"], f["measured_from"]) for f in source if "measured_from" in f)
    if (records.keys() != REFERENCE_FAMILIES.keys() or len(source) != len(records) + len(EXCLUDED)
            or {f["slug"] for f in source} != records.keys() | EXCLUDED):
        raise ValueError("incomplete reference inventory")
    for slug, styles in records.items():
        folder = ROOT / "families" / slug / "fonts"
        for parent in (folder.parent.parent, folder.parent, folder):
            if not stat.S_ISDIR(parent.lstat().st_mode):
                raise ValueError("unsafe desktop font directory")
        expected = {regular_input(p).stem for p in folder.rglob("*.ttf")}
        if not isinstance(styles, dict) or set(styles) != expected or not any(styles.values()):
            raise ValueError(f"{slug}: incorrect reference styles")
        for name, record in styles.items():
            borrowed = "Vanadium-Regular" if name == "Vanadium-ExtraLight" else None
            if (record is not None) != needs_reference(slug, name):
                raise ValueError(f"{slug}/{name}: incorrect reference assignment")
            if record is None:
                continue
            if (not isinstance(record, dict) or record.keys() - {"file", "face", "location", "borrowed_from"}
                    or record.get("borrowed_from") != borrowed
                    or ("borrowed_from" in record and not borrowed)
                    or (borrowed and styles[borrowed] != {"file": record.get("file")})
                    or not isinstance(record.get("file"), str) or Path(record["file"]).name != record["file"]
                    or Path(record["file"]).suffix.lower() not in {".ttf", ".ttc"}
                    or type(record.get("face", 0)) is not int or record.get("face", 0) < 0
                    or record.get("location") != expected_location(slug, name)
                    or ("location" in record and record["location"] is None)):
                raise ValueError(f"{slug}/{name}: malformed reference")
    if hashlib.sha256(encode(records)).hexdigest() != EXPECTED_INVENTORY:
        raise ValueError("unexpected reference inventory")
    return records


def collect():
    records = inventory()
    token = _collection.set(records)
    try:
        return measure_records(records)
    finally:
        _collection.reset(token)


def measure_records(records):
    result = {}
    for slug, styles in records.items():
        result[slug] = {}
        for name, ref in styles.items():
            if ref is None:
                continue
            source = ref.get("borrowed_from", name)
            result[slug][name] = read(
                WINDOWS / ref["file"], face=ref.get("face", 0), slots=slots_for(slug, name),
                location=ref.get("location"), expected=expected_name(slug, source),
                math_fields=MATH_FIELDS if slug == "manganese-math" else ())
            if source != name:
                result[slug][name]["borrowed"] = 1
    return {"private_metrics": 1, "inventory": list(hashlib.sha256(encode(records)).digest()), "families": result}


class MissingSnapshot(FileNotFoundError):
    """A missing selected file, distinct from an unavailable input or directory."""


def select(path, slug):
    def records(data, *_):
        if isinstance(slug, tuple):
            return {style: record for name in slug for style, record in data["families"][name].items()}
        return data["families"][slug]
    return with_selection(path, records)


def with_selection(path, action, *, allow_absent=False):
    if path is None:
        digest = os.environ.get("IMPOSSIBLE_METRICS", "")
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("set IMPOSSIBLE_METRICS to the digest printed by tools/measure.py")
    try:
        folder = directory()
    except (ValueError, OSError):
        raise ValueError("check private measurement configuration") from None
    if path is None:
        path = folder / (digest + ".json")
    try:
        with locked(folder) as fd:
            try:
                data = collect()
            except InvalidReference:
                raise
            except (OSError, ValueError, TypeError, KeyError, csv.Error, OverflowError):
                raise ValueError("check reference inventory and public slot maps") from None
            raw = encode(data)
            if Path(path) != folder / filename(raw):
                raise ValueError("stale snapshot or wrong inventory")
            try:
                verify(Path(path), raw)
            except FileNotFoundError:
                if allow_absent:
                    sync_retirement(fd)
                    return None
                raise MissingSnapshot("private snapshot unavailable, repeat measurement") from None
            except OSError:
                raise ValueError("cannot access private snapshot, check storage and retry") from None
            return action(data, Path(path), fd)
    except MissingSnapshot:
        raise
    except BlockingIOError:
        raise ValueError("private directory busy, retry later") from None
    except OSError:
        raise ValueError("check private directory and permissions") from None


class RetirementError(ValueError):
    """Public storage status for the full rebuild command."""


def sync_retirement(fd):
    try:
        os.fsync(fd)
    except OSError:
        raise RetirementError("snapshot absent, directory sync uncertain, retry retirement") from None


def retire_after(build, audit):
    """Called under the full rebuild lock. Keep the original file open across worker selections."""
    original = with_selection(None, lambda data, path, fd: path.open("rb"), allow_absent=True)
    if original is None:
        return False
    with original:
        build()

        def finish(data, path, fd):
            if original.name != str(path) or not os.path.samestat(os.fstat(original.fileno()), path.lstat()):
                raise ValueError("selection changed during build")
            audit(unique((name, record) for styles in data["families"].values()
                         for name, record in styles.items()))
            verify(path, encode(data))
            try:
                os.unlink(path.name, dir_fd=fd)
            except OSError:
                raise RetirementError("cannot retire selection, check private storage and retry") from None
            sync_retirement(fd)
            return True

        return with_selection(None, finish)


def selected(slug):
    return select(None, slug)


def main():
    message = "check local settings and paths.metrics"
    try:
        folder = directory()
        message = "check private directory location, ownership and permissions"
        with locked(folder) as fd:
            message = "check the reference inventory and public slot maps"
            data = collect()
            message = "cannot publish snapshot, check storage and retry"
            path = publish_locked(folder, fd, encode(data))
        count = sum(map(len, data["families"].values()))
        print(f"{len(data['families'])} families, {count} reference styles, private snapshot {path.name}")
        return 0
    except KeyboardInterrupt:
        print("measure: interrupted, retry measurement", file=sys.stderr)
        return 130
    except MissingDirectory:
        message = "configure paths.metrics outside the repository"
    except BlockingIOError:
        message = "private directory busy, retry later"
    except InvalidReference as exc:
        message = f"check reference {exc.filename} face {exc.face}"
    except ReadbackError:
        message = "cannot verify snapshot, check private storage"
    except (OSError, ValueError, TypeError, KeyError, csv.Error, OverflowError):
        # Report the failing operation without an exception's private payload.
        pass
    print(f"measure: {message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
