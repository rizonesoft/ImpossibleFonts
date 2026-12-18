#!/usr/bin/env python3
"""Build and check the font pack Impossible OS installs.

    python3 tools/pack.py build     write system/ from families/, substitution/ and pack/{families,fallback}.json
    python3 tools/pack.py check     fail when system/ is not exactly that, or a font breaks a pack rule

system/ is what belongs in C:\\Impossible\\Fonts, flat, with the licences beside it. A consumer imports that one
folder, so git's tree id for it is the pack's identity: an equal id means equal names and equal bytes. Static
fonts only, because the variable ones share family names with them and only one of the two may be installed.
Needs fontTools, unicodedata2 and uharfbuzz (tools/requirements.txt).
"""
import argparse
from contextlib import contextmanager, ExitStack, nullcontext
import ctypes
from collections import Counter
from functools import cache
import runpy
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import struct
import uuid
import sys
from pathlib import Path

import uharfbuzz as hb
import unicodedata2 as ucd
from fontTools import unicodedata as unicode_data
from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parents[1]
INSTALLED = ("fonts/ttf/*.ttf", "fonts/otc/*.ttc", "fonts/fon/*.fon")
DESTINATION = "C:\\Impossible\\Fonts"
REGISTRY = "impossible-os-font-substitutes.reg"
PAIR = re.compile(r'"([^"]+)"="([^"]+)"')
NOT_A_PAIR = re.compile(r"\s*(;.*)?|\[.*\]|Windows Registry Editor Version 5\.00|REGEDIT4")
DEFAULTS = {"ui": "Selenium UI", "mono": "Tellurium Mono", "emoji": "Neon", "icons": "Iodine", "math": "Manganese Math",
            "console": "Bismuth 8x12", "cjk": {"ja": "Neodymium JP", "ko": "Neodymium KR", "zh-Hans": "Neodymium SC",
                                               "zh-Hant-TW": "Neodymium TC", "zh-Hant-HK": "Neodymium HK"}}


class PackError(ValueError):
    pass


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.read_bytes()).hexdigest()


def plain(path):
    """The path, when it is an ordinary file: a link would be imported as a link, not as the font it names."""
    if path.is_symlink() or not path.is_file() or any(parent.is_symlink() for parent in path.parents):
        raise PackError(f"{path.name} is missing or not an ordinary file")
    return path


@cache
def assigned_letters():
    return Counter(unicode_data.block(chr(cp)) for cp in range(0x110000)
                   if ucd.category(chr(cp)).startswith("L"))


@cache
def letter(cp):
    char = chr(cp)
    if ucd.category(char).startswith("L"):
        return unicode_data.block(char), unicode_data.script(char)


def coverage(points, encoding, bits=0):
    counts, scripts = Counter(), set()
    for cp in points:
        if pair := letter(cp):
            block, script = pair
            counts[block] += 1
            scripts.add(script)
    totals = assigned_letters()
    return {"encoding": encoding, "code_page_bits": [i for i in range(64) if bits & (1 << i)],
            "scripts": sorted(scripts - {"Zyyy", "Zinh", "Zzzz"}),
            "blocks": [{"name": name, "mapped": n, "assigned": totals[name]}
                       for name, n in sorted(counts.items()) if 2 * n >= totals[name]]}


@cache
def graphic_map():
    return runpy.run_path(str(ROOT / "families/bismuth/source/cp437.py"))["CP437"]


def face(font):
    if "hhea" not in font or "head" not in font or not 16 <= font["head"].unitsPerEm <= 16384:
        raise PackError("missing or invalid line metrics")
    name, os2 = font["name"], font["OS/2"]
    cmap = font.getBestCmap()
    if not cmap and not font["cmap"].getcmap(3, 0):
        raise PackError("no Unicode or Windows symbol cmap")
    bits = os2.ulCodePageRange1 | (os2.ulCodePageRange2 << 32) if os2.version >= 1 else 0
    hhea = font["hhea"]
    suffix = "OpenType" if font.sfntVersion == "OTTO" else "TrueType"

    def text(*ids):
        return next((value for value in map(name.getDebugName, ids) if value), None)
    return {"family": text(16, 1), "style": text(17, 2), "gdi_family": text(1), "full_name": text(4), "postscript_name": text(6),
            "registry_name": f"{text(4)} ({suffix})", "units_per_em": font["head"].unitsPerEm,
            "ascent": hhea.ascent, "descent": hhea.descent, "line_gap": hhea.lineGap,
            "weight": os2.usWeightClass, "width": os2.usWidthClass, "italic": bool(os2.fsSelection & 1),
            **coverage(cmap or {}, "unicode" if cmap else "symbol", bits),
            "characters": len(cmap or {}), "embedding": os2.fsType}


def bitmap_faces(path):
    """The sizes in a Windows bitmap library (a 16-bit NE file whose FONT resources are FNT 2.0 or 3.0 records)."""
    data, found = path.read_bytes(), []
    try:
        header = struct.unpack_from("<I", data, 0x3C)[0]
        if data[:2] != b"MZ" or data[header:header + 2] != b"NE":
            raise PackError(f"{path.name} is no Windows bitmap library")
        at = header + struct.unpack_from("<H", data, header + 0x24)[0]
        shift, at = struct.unpack_from("<H", data, at)[0], at + 2
        while (kind := struct.unpack_from("<H", data, at)[0]):
            count = struct.unpack_from("<H", data, at + 2)[0]
            for number in range(count):
                offset, length = struct.unpack_from("<HH", data, at + 8 + 12 * number)
                if (offset + length) << shift > len(data):
                    raise PackError(f"{path.name} is cut short")
                if kind != 0x8008:
                    continue
                offset <<= shift
                size = struct.unpack_from("<I", data, offset + 2)[0]
                record = data[offset:offset + size]
                if len(record) != size:
                    raise PackError(f"{path.name} is cut short")
                ascent, gap = struct.unpack_from("<H2xH", record, 74)
                weight, charset, width, height = struct.unpack_from("<HBHH", record, 83)
                name = struct.unpack_from("<I", record, 105)[0]
                family = record[name:record.index(b"\0", name)].decode("ascii")
                if not width or not height or not 0 < ascent <= height:
                    raise PackError(f"{path.name}: invalid bitmap metrics")
                first, last = record[95:97]
                if first > last:
                    raise PackError(f"{path.name}: invalid FNT character range")
                found.append({**coverage(graphic_map()[first:last + 1], "cp437"), "family": family, "style": "Regular", "weight": weight, "charset": charset, "cell": [width, height],
                              "registry_name": f"{family} {width}x{height} (Raster)", "units_per_em": height,
                              "ascent": ascent, "descent": ascent - height, "line_gap": gap})
            at += 8 + 12 * count
    except (struct.error, ValueError) as error:
        if isinstance(error, PackError):
            raise
        raise PackError(f"{path.name} is cut short or damaged") from None
    if not found:
        raise PackError(f"{path.name} holds no font")
    return found


def faces(path):
    if path.suffix == ".fon":
        return bitmap_faces(path)
    if path.suffix == ".ttc":
        with TTCollection(path, lazy=True) as collection:
            fonts = collection.fonts
            variable, found = any("fvar" in font for font in fonts), [face(font) for font in fonts]
    else:
        with TTFont(path, lazy=True) as font:
            variable, found = "fvar" in font, [face(font)]
    if variable:
        raise PackError(f"{path.name} is a variable font: only static ones are installed")
    for item in found:
        if not item["family"] or not item["full_name"] or not item["postscript_name"]:
            raise PackError(f"{path.name}: a face has no family, full or PostScript name")
        if item["embedding"]:
            raise PackError(f"{path.name}: fsType {item['embedding']} restricts embedding")
    return found


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise PackError("duplicate key in pack configuration")
    return obj


def catalogue(root):
    listed = json.loads(plain(root / "pack/families.json").read_text(encoding="utf-8"),
                        object_pairs_hook=unique)["families"]
    slugs = [family["slug"] for family in listed]
    present = {path.name for path in (root / "families").iterdir() if path.is_dir()}
    if len(slugs) != len(set(slugs)) or set(slugs) != present:
        raise PackError(f"pack/families.json and families/ differ: {sorted(set(slugs) ^ present) or 'a family is listed twice'}")
    return sorted(listed, key=lambda family: family["slug"])


def substitutes(root):
    """Every mapping of the registry file. A line that is neither one nor known furniture is refused, never skipped."""
    found = {}
    for number, line in enumerate(plain(root / "substitution" / REGISTRY).read_text(encoding="utf-8-sig").splitlines(), 1):
        pair = PAIR.fullmatch(line.strip())
        if not pair:
            if not NOT_A_PAIR.fullmatch(line.strip()):
                raise PackError(f"{REGISTRY} line {number} is not a substitution: {line.strip()}")
            continue
        if pair[1].lower() in {name.lower() for name in found}:
            raise PackError(f"{REGISTRY} line {number} replaces {pair[1]} a second time")
        found[pair[1]] = pair[2]
    return found


WORDS = {"Latn": "Hello", "Arab": "سلام", "Hebr": "שלום", "Armn": "Հայ", "Grek": "κόσμος",
         "Cyrl": "мир", "Geor": "ენა", "Cans": "ᐃᓄᒃ", "Copt": "ϣϥ", "Ital": "𐌑𐌉", "Nkoo": "ߒߞߏ",
         "Ogam": "᚛ᚋᚐᚊᚔ᚜", "Tfng": "ⴰⵎⴰⵏ", "Laoo": "ລາວ", "Lisu": "ꓡꓲꓢꓴ",
         "Hani": "中文", "Bopo": "ㄓㄨ", "Hira": "さくら", "Kana": "カナ", "Hang": "한글"}
CJK = {"Bopo": "zh-Hant-TW", "Hang": "ko", "Hani": "zh-Hans", "Hira": "ja", "Kana": "ja"}


def fallback(root, fonts, families, sources):
    regular = {}

    @cache
    def load(file):
        return sources[file].read_bytes()

    def draws(name, word):
        if name not in regular:
            return False
        file, index = regular[name]
        buf = hb.Buffer()
        buf.add_str(word)
        buf.guess_segment_properties()
        hb.shape(hb.Font(hb.Face(load(file), index)), buf)
        return bool(buf.glyph_infos) and all(g.codepoint for g in buf.glyph_infos)

    path = plain(root / "pack/fallback.json")
    if path.stat().st_nlink != 1:
        raise PackError("fallback.json: hard link")
    try:
        routes = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except (ValueError, RecursionError) as error:
        raise PackError(f"fallback.json: {error}") from None
    if not isinstance(routes, list):
        raise PackError("fallback.json: expected a list")
    installed = {}
    symbols = set()
    roles = {family["slug"]: family["role"] for family in families}
    for font in fonts:
        for item in font["faces"]:
            name = item["family"]
            if item["style"] == "Regular" and item["encoding"] == "unicode":
                regular[name] = font["file"], item["index"]
            installed.setdefault(name, set()).update(item["scripts"])
            if roles[font["slug"]] in ("symbols", "window-symbols"):
                symbols.add(name)
    scripts = set().union(*installed.values())
    needed = {(script, None) for script in scripts | {"default"}}
    cjk = DEFAULTS["cjk"]
    needed.update((script, locale) for script in scripts & CJK.keys() for locale in cjk)
    tail = [DEFAULTS[key] for key in ("emoji", "math", "icons") if key in DEFAULTS]
    for route in routes:
        if not isinstance(route, dict) or set(route) != {"script", "locale", "families"}:
            raise PackError("fallback.json: invalid route")
        script, locale, order = route["script"], route["locale"], route["families"]
        if not isinstance(script, str) or (locale is not None and not isinstance(locale, str)) or (script, locale) not in needed:
            raise PackError(f"fallback.json: duplicate or unexpected route {script}/{locale}")
        needed.remove((script, locale))
        if not isinstance(order, list) or not all(isinstance(name, str) for name in order):
            raise PackError(f"fallback.json: invalid families for {script}")
        if len(set(order)) != len(order) or not set(order) <= installed.keys():
            raise PackError(f"fallback.json: duplicate or uninstalled family for {script}: {order}")
        boundary = len(order) - len(symbols) - len(tail)
        if (boundary < 1 or order[0] != DEFAULTS["ui"] or order[boundary:boundary + len(tail)] != tail
                or set(order[boundary + len(tail):]) != symbols):
            raise PackError(f"fallback.json: invalid UI, emoji or symbol order for {script}")
        choices = order[1:boundary]
        if script in CJK:
            if set(choices) != set(cjk.values()) or not choices or choices[0] != cjk[locale or CJK[script]]:
                raise PackError(f"fallback.json: wrong CJK order for {script}/{locale}")
        # The UI face covers monotonic Greek. Keep the installed Argon face
        # first for polytonic letters even when another family can draw them.
        if script == "Grek" and "Argon" in installed:
            winner = next((name for name in order[:boundary] if draws(name, "ἀ")), None)
            if winner != "Argon":
                raise PackError("fallback.json: expected Argon for polytonic Greek")
        if script == "default":
            if choices:
                raise PackError("fallback.json: unexpected script family on default route")
        elif (script not in WORDS or any(script not in installed[name] for name in choices)
              or not any(draws(name, WORDS[script]) for name in order[:boundary])):
            raise PackError(f"fallback.json: invalid family or unresolved sample for {script}/{locale}")
    if needed:
        raise PackError(f"fallback.json: missing routes {sorted(needed, key=str)}")
    return routes


def plan(root):
    """What system/ must hold: the manifest, and each path with its source file or its bytes."""
    fonts, families, holds, used, names = [], [], {}, {}, set()
    file_values, face_values = set(), set()

    def register(value, known, namespace):
        if value.casefold() in known:
            raise PackError(f"duplicate {namespace} registry name: {value}")
        known.add(value.casefold())
        return value

    for family in catalogue(root):
        if not isinstance(family.get("protected"), bool):
            raise PackError(f"{family['slug']}: protected must be a boolean")
        home = root / "families" / family["slug"]
        files = sorted(path for pattern in INSTALLED for path in home.glob(pattern))
        if not files:
            raise PackError(f"{family['slug']}: no installable font")
        if not family["licence_files"]:
            raise PackError(f"{family['slug']}: no licence file is listed")
        for licence in family["licence_files"]:
            if Path(licence).is_absolute() or ".." in Path(licence).parts:
                raise PackError("invalid licence path")
            holds[f"licences/{family['slug']}/{licence}"] = plain(home / licence)
        for path in map(plain, files):
            if path.name.lower() in used:
                raise PackError(f"{path.name} is in both {used[path.name.lower()]} and {family['slug']}: one folder holds them all")
            used[path.name.lower()] = family["slug"]
            holds[path.name] = path
            found = faces(path)
            for index, item in enumerate(found):
                item["index"] = index
                register(item["registry_name"], face_values, "face")
            if path.suffix == ".fon":
                if any(item["charset"] != 255 or item["family"] != found[0]["family"] for item in found):
                    raise PackError(f"{path.name}: expected one OEM bitmap family")
                sizes = " ".join(f"{w}x{h}" for w, h in (item["cell"] for item in found))
                value = f"{found[0]['family']} {sizes} (OEM 437)"
            elif path.suffix == ".ttc":
                # Windows Shell uses a 260-WCHAR buffer including the terminator,
                # even for CFF collections. The OS face names remain complete.
                joined = " & ".join(item["full_name"] for item in found) + " (TrueType)"
                value = joined.encode("utf-16-le")[:259 * 2].decode("utf-16-le")
            else:
                value = found[0]["registry_name"]
            names |= {item.get(key) for item in found for key in ("family", "gdi_family", "full_name")}
            fonts.append({"file": path.name, "slug": family["slug"], "bytes": path.stat().st_size, "sha256": digest(path), "faces": found,
                          "registry_name": register(value, file_values, "file")})
        families.append({key: family[key] for key in ("slug", "name", "role", "replaces", "version", "licence", "protected")})
    postscript = [item["postscript_name"] for font in fonts for item in font["faces"] if "postscript_name" in item]
    twice = sorted({name for name in postscript if postscript.count(name) > 1})
    if twice:
        raise PackError(f"PostScript names used twice: {', '.join(twice)}")
    mapped = substitutes(root)
    wanted = {f"{old} is replaced by {new}": new for old, new in mapped.items()}
    wanted |= {f"the default {role} is {name}": name for role, name in DEFAULTS.items() if isinstance(name, str)}
    wanted |= {f"the default for {language} is {name}": name for language, name in DEFAULTS["cjk"].items()}
    absent = sorted(what for what, name in wanted.items() if name not in names)
    if absent:
        raise PackError("no installed font has that name: " + "; ".join(absent))
    holds[REGISTRY] = plain(root / "substitution" / REGISTRY)
    manifest = {"schema": 1, "fallback": fallback(root, fonts, families, holds), "destination": DESTINATION, "defaults": DEFAULTS, "families": families,
                "fonts": sorted(fonts, key=lambda font: font["file"]), "substitutes": dict(sorted(mapped.items()))}
    holds["manifest.json"] = (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode()
    return manifest, holds


def listing(folder):
    """Every path under the folder: its hash, or "link" for a link, which no source ever builds."""
    return {path.relative_to(folder).as_posix(): "link" if path.is_symlink() else digest(plain(path))
            for path in folder.rglob("*") if path.is_symlink() or not path.is_dir()}


def inventory(folder):
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise PackError(f"unexpected pack path {folder.name}")
    return listing(folder) if folder.exists() else None


def discard(work):
    # Remove the exchange from the recovery path before deleting its contents.
    # A killed cleanup can leave scratch files but cannot corrupt the journal.
    garbage = work.parent / f"pack-finished-{uuid.uuid4().hex}"
    os.replace(work, garbage)
    shutil.rmtree(garbage)


def directory_id(folder):
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise PackError(f"unexpected pack directory {folder.name}")
    return [info.st_dev, info.st_ino]


def rollback_slot(work, key):
    if not isinstance(key, str) or not re.fullmatch("[a-f0-9]{32}", key):
        raise PackError("invalid rollback slot")
    return work.parent / f"pack-conflict-{key}"


def recover(root):
    """Resolve an interrupted directory exchange under the publication lock."""
    work, system = root / "build/pack", root / "system"
    retired, journal = work / "old", work / "exchange.json"
    if work.is_symlink():
        raise PackError("unexpected pack work link")
    if not work.exists():
        return
    if journal.exists():
        record = json.loads(plain(journal).read_bytes())
        if not isinstance(record, list) or len(record) not in (2, 3, 4):
            raise PackError("unknown pack recovery record")
        old, new = record[:2]
        # The earliest records contain only hashes. Later publishers added
        # directory identity, then the reserved rollback destination.
        staged = record[2] if len(record) >= 3 else None
        saved = rollback_slot(work, record[3] if len(record) == 4 else uuid.uuid4().hex)
        current, backup = inventory(system), inventory(retired)
        if backup is not None and backup != old:
            raise PackError("intervening edit to retired pack")
        if len(record) == 2 and current is not None and current == new and current != old:
            # Only a complete digest match identifies a two-field candidate.
            # Preserve it separately and restore the prior state before planning.
            staged = directory_id(system)
        if current is not None and directory_id(system) == staged and (backup is not None or old is None):
            # The journal is still live, so final input verification never committed.
            # Roll back even byte-perfect output when source stability is unknown.
            # Only move our own staged directory. Keep the edited bytes for inspection.
            # Current publishers reserve the empty destination before retirement.
            os.replace(system, saved)
            current = None
        if current is None and backup is not None:
            os.replace(retired, system)
            current = inventory(system)
        if current not in (old, new):
            raise PackError("intervening edit during pack exchange")
        if saved.exists() and directory_id(saved) != staged:
            saved.rmdir()
    elif inventory(retired) is not None:
        # Pre-journal builds moved system/ to old/ first. Restore a missing
        # installation and retain all unverified bytes outside the exchange.
        if inventory(system) is None:
            os.replace(retired, system)
        os.replace(work, work.parent / f"pack-legacy-{uuid.uuid4().hex}")
        return
    discard(work)


def inputs(root):
    """Bind planning and staging to the same regular files, including the registry."""
    paths = [root / "pack/fallback.json", root / "pack/families.json", root / "substitution" / REGISTRY]
    for family in catalogue(root):
        home = root / "families" / family["slug"]
        paths.extend(path for pattern in INSTALLED for path in home.glob(pattern))
        paths.extend(home / licence for licence in family["licence_files"])
    snapshot = {}
    for path in paths:
        if not path.is_relative_to(root) or ".." in path.parts:
            raise PackError("invalid pack source")
        info = plain(path).stat()
        if info.st_nlink != 1:
            raise PackError(f"{path.name}: hard link")
        snapshot[path] = info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns
    return snapshot


@contextmanager
def publication_watch(root, snapshot):
    """Keep a Linux change queue open across the entire exchange and final scan."""
    libc = ctypes.CDLL(None, use_errno=True)
    fd = libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "cannot monitor pack inputs")
    with ExitStack() as stack:
        stack.callback(os.close, fd)
        watch = fd, [], stack
        protect(root, snapshot, watch)
        yield watch


def protect(root, snapshot, watch, tree=None):
    """Use the same notification queue and read leases for both sides of the exchange."""
    fd, leases, stack = watch
    libc = ctypes.CDLL(None, use_errno=True)
    # Include the ancestor directories for rename-based saves and the files
    # themselves for direct writes. Exclude the checkout root we publish into.
    paths = set(snapshot)
    if tree is not None:
        paths.add(tree)
    tree_watch = None
    for path in snapshot:
        parent = path.parent
        while parent != root:
            paths.add(parent)
            parent = parent.parent
    # MODIFY, ATTRIB, CLOSE_WRITE, MOVE, CREATE, DELETE, DELETE_SELF, MOVE_SELF.
    changes = 0x002 | 0x004 | 0x008 | 0x0C0 | 0x100 | 0x200 | 0x400 | 0x800
    for path in paths:
        descriptor = libc.inotify_add_watch(fd, os.fsencode(path), changes | 0x02000000)  # IN_DONT_FOLLOW
        if path == tree:
            tree_watch = descriptor
        if descriptor < 0:
            raise OSError(ctypes.get_errno(), "cannot monitor pack input", str(path))
    # Shared mappings can dirty pages without notifications. Acquire leases
    # before inspecting the protected bytes and keep them until acceptance.
    for path, identity in snapshot.items():
        handle = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        stack.callback(os.close, handle)
        info = os.fstat(handle)
        if not stat.S_ISREG(info.st_mode) or (info.st_dev, info.st_ino) != identity[:2]:
            raise PackError(f"changed pack input {path.name}")
        # SIGURG is ignored by default. Check break requests synchronously
        # with F_GETLEASE without changing the process signal handlers.
        fcntl.fcntl(handle, fcntl.F_SETSIG, signal.SIGURG)
        try:
            fcntl.fcntl(handle, fcntl.F_SETLEASE, fcntl.F_RDLCK)
        except BlockingIOError as exc:
            raise PackError(f"active writer for pack input {path.name}") from exc
        leases.append(handle)
    return tree_watch


def protect_tree(root, folder, watch):
    """Acquire leases before the first hash, retaining them even across retirement."""
    if folder.is_symlink():
        raise PackError("unexpected pack directory link")
    if not folder.exists():
        return None
    directory_id(folder)
    snapshot = {}
    for path in folder.rglob("*"):
        if path.is_symlink() or path.is_dir():
            continue
        info = plain(path).stat()
        snapshot[path] = info.st_dev, info.st_ino
    return protect(root, snapshot, watch, folder)


def require_quiet(watch, retired_watch=None):
    fd, leases, _ = watch
    if any(fcntl.fcntl(handle, fcntl.F_GETLEASE) != fcntl.F_RDLCK for handle in leases):
        raise PackError("competing writer for pack input")
    # The only expected event is MOVE_SELF on the directory we retired.
    # Refuse every other change, including queue overflow and lost watches.
    while True:
        try:
            events = os.read(fd, 4096)
        except BlockingIOError:
            return
        if retired_watch is None or events != struct.pack("iIII", retired_watch, 0x800, 0, 0):
            raise PackError("pack files changed during publication")
        retired_watch = None


def replace(root, holds, old, new, snapshot, watch, prior_watch):
    """Verify the entire staged tree and keep the prior tree through readback."""
    work, system = root / "build/pack", root / "system"
    fresh, retired = work / "new", work / "old"
    work.mkdir()
    for name, source in holds.items():
        target = fresh / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source if isinstance(source, bytes) else plain(source).read_bytes())
    if inventory(fresh) != new or inputs(root) != snapshot:
        raise PackError("pack inputs changed while staging")
    staged = directory_id(fresh)
    key = uuid.uuid4().hex
    with (work / "pending").open("x") as stream:
        json.dump([old, new, staged, key], stream)
        stream.flush()
        os.fsync(stream.fileno())
    if inventory(system) != old:
        raise PackError("intervening edit to installed pack")
    # Reserve the directory entry for an unaccepted candidate while there
    # is still space. Recovery only renames directories into existing slots.
    saved = rollback_slot(work, key)
    saved.mkdir()
    os.replace(work / "pending", work / "exchange.json")
    if old is not None:
        os.replace(system, retired)
    try:
        if inventory(retired) != old or inventory(system) is not None:
            raise PackError("intervening edit during pack exchange")
        os.replace(fresh, system)
    except OSError:
        if old is not None and inventory(system) is None and inventory(retired) == old:
            os.replace(retired, system)
        raise
    try:
        # Start protecting the installed files before reading their bytes.
        # A rename anywhere under system/ then invalidates the same final read.
        protect_tree(root, system, watch)
        if inventory(system) != new:
            raise PackError("intervening edit after pack exchange")
        if inputs(root) != snapshot:
            raise PackError("pack inputs changed during exchange")
        require_quiet(watch, prior_watch)
    except BaseException:
        recover(root)
        raise
    discard(work)
    saved.rmdir()


def main(arguments=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("build", "check"))
    command = parser.parse_args(arguments).command
    if command == "check":
        return process(root, command)
    # Serialize with release verification even in a fresh checkout with no build directory.
    fd = os.open(root, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        build = root / "build"
        if build.is_symlink():
            raise PackError("unexpected build link")
        build.mkdir(exist_ok=True)
        lockfile = build / "pack.lock"
        if lockfile.is_symlink() or (lockfile.exists() and not lockfile.is_file()):
            raise PackError("invalid pack lock")
        flags = os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(lockfile, flags, 0o600), "a") as lock:
            if os.fstat(lock.fileno()).st_nlink != 1:
                raise PackError("linked pack lock")
            fcntl.flock(lock, fcntl.LOCK_EX)
            recover(root)
            return process(root, command)
    finally:
        os.close(fd)


def process(root, command):
    snapshot = inputs(root)
    guard = publication_watch(root, snapshot) if command == "build" else nullcontext()
    with guard as watch:
        return process_snapshot(root, command, snapshot, watch)


def process_snapshot(root, command, snapshot, watch):
    manifest, holds = plan(root)
    known = {font["file"]: font["sha256"] for font in manifest["fonts"]}
    new = {name: known.get(name) or digest(source) for name, source in holds.items()}
    if inputs(root) != snapshot:
        raise PackError("pack inputs changed during planning")
    prior_watch = protect_tree(root, root / "system", watch) if watch is not None else None
    prior = inventory(root / "system")
    old = prior or {}
    changed = sorted(name for name in new.keys() | old.keys() if old.get(name) != new.get(name))
    if command == "check" and changed:
        raise PackError(f"system/ is not what its sources build ({len(changed)} files, first {changed[0]}): run python3 tools/pack.py build")
    if changed:
        replace(root, holds, prior, new, snapshot, watch, prior_watch)
    elif watch is not None:
        require_quiet(watch)
    size = sum(font["bytes"] for font in manifest["fonts"])
    print(f"{len(manifest['families'])} families, {len(manifest['fonts'])} files, {sum(len(font['faces']) for font in manifest['fonts'])} faces, "
          f"{size / 1e6:.1f} MB, {len(manifest['substitutes'])} substitutes" + (f"; {len(changed)} files written" if changed else "; current"))


if __name__ == "__main__":
    try:
        main()
    except (PackError, OSError, KeyError) as error:
        sys.exit(f"pack: {error}")
