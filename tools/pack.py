#!/usr/bin/env python3
"""Build and check the font pack Impossible OS installs.

    python3 tools/pack.py build     write system/ from families/, substitution/ and pack/families.json
    python3 tools/pack.py check     fail when system/ is not exactly that, or a font breaks a pack rule

system/ is what belongs in C:\\Impossible\\Fonts, flat, with the licences beside it. A consumer imports that one
folder, so git's tree id for it is the pack's identity: an equal id means equal names and equal bytes. Static
fonts only, because the variable ones share family names with them and only one of the two may be installed.
Needs fontTools (tools/requirements.txt).
"""
import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import struct
import sys
from pathlib import Path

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
    if path.is_symlink() or not path.is_file():
        raise PackError(f"{path.name} is missing or not an ordinary file")
    return path


def face(font):
    if "hhea" not in font or "head" not in font or not 16 <= font["head"].unitsPerEm <= 16384:
        raise PackError("missing or invalid line metrics")
    name, os2 = font["name"], font["OS/2"]
    hhea = font["hhea"]
    suffix = "OpenType" if font.sfntVersion == "OTTO" else "TrueType"

    def text(*ids):
        return next((value for value in map(name.getDebugName, ids) if value), None)
    return {"family": text(16, 1), "style": text(17, 2), "gdi_family": text(1), "full_name": text(4), "postscript_name": text(6),
            "registry_name": f"{text(4)} ({suffix})", "units_per_em": font["head"].unitsPerEm,
            "ascent": hhea.ascent, "descent": hhea.descent, "line_gap": hhea.lineGap,
            "weight": os2.usWeightClass, "width": os2.usWidthClass, "italic": bool(os2.fsSelection & 1),
            "characters": len(font.getBestCmap() or {}), "embedding": os2.fsType}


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
                found.append({"family": family, "style": "Regular", "weight": weight, "charset": charset, "cell": [width, height],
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


def catalogue(root):
    listed = json.loads((root / "pack/families.json").read_text(encoding="utf-8"))["families"]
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
    manifest = {"schema": 1, "destination": DESTINATION, "defaults": DEFAULTS, "families": families,
                "fonts": sorted(fonts, key=lambda font: font["file"]), "substitutes": dict(sorted(mapped.items()))}
    holds["manifest.json"] = (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode()
    return manifest, holds


def listing(folder):
    """Every path under the folder: its hash, or "link" for a link, which no source ever builds."""
    return {path.relative_to(folder).as_posix(): "link" if path.is_symlink() else digest(path)
            for path in folder.rglob("*") if path.is_symlink() or not path.is_dir()}


def replace(root, holds):
    """Put the new folder in place. The old one stays in build/ until the new one stands, and comes back if it cannot."""
    work, system = root / "build/pack", root / "system"
    fresh, retired = work / "new", work / "old"
    if retired.exists() and not system.exists():
        os.replace(retired, system)  # an earlier run was stopped between the two renames
    shutil.rmtree(work, ignore_errors=True)
    for name, source in holds.items():
        target = fresh / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source if isinstance(source, bytes) else source.read_bytes())
    if system.exists():
        os.replace(system, retired)
    try:
        os.replace(fresh, system)
    except OSError:
        if retired.exists():
            os.replace(retired, system)
        raise
    shutil.rmtree(work, ignore_errors=True)


def main(arguments=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("build", "check"))
    command = parser.parse_args(arguments).command
    manifest, holds = plan(root)
    known = {font["file"]: font["sha256"] for font in manifest["fonts"]}
    new, old = {name: known.get(name) or digest(source) for name, source in holds.items()}, listing(root / "system")
    changed = sorted(name for name in new.keys() | old.keys() if old.get(name) != new.get(name))
    if command == "check" and changed:
        raise PackError(f"system/ is not what its sources build ({len(changed)} files, first {changed[0]}): run python3 tools/pack.py build")
    if changed:
        (root / "build").mkdir(exist_ok=True)
        with open(root / "build/pack.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)  # one build at a time: they share the work folder
            replace(root, holds)
    size = sum(font["bytes"] for font in manifest["fonts"])
    print(f"{len(manifest['families'])} families, {len(manifest['fonts'])} files, {sum(len(font['faces']) for font in manifest['fonts'])} faces, "
          f"{size / 1e6:.1f} MB, {len(manifest['substitutes'])} substitutes" + (f"; {len(changed)} files written" if changed else "; current"))


if __name__ == "__main__":
    try:
        main()
    except (PackError, OSError, KeyError) as error:
        sys.exit(f"pack: {error}")
