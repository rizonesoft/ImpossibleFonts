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
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parents[1]
INSTALLED = ("fonts/ttf/*.ttf", "fonts/otc/*.ttc", "fonts/fon/*.fon")
DESTINATION = "C:\\Impossible\\Fonts"
REGISTRY = "impossible-os-font-substitutes.reg"
PAIR = re.compile(r'^"([^"]+)"="([^"]+)"$', re.MULTILINE)
DEFAULTS = {"ui": "Selenium UI", "mono": "Tellurium Mono", "emoji": "Neon", "icons": "Iodine", "math": "Manganese Math",
            "console": "Bismuth 8x12", "cjk": {"ja": "Neodymium JP", "ko": "Neodymium KR", "zh-Hans": "Neodymium SC",
                                               "zh-Hant-TW": "Neodymium TC", "zh-Hant-HK": "Neodymium HK"}}


class PackError(ValueError):
    pass


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def face(font):
    name, os2 = font["name"], font["OS/2"]

    def text(*ids):
        return next((value for value in map(name.getDebugName, ids) if value), None)
    return {"family": text(16, 1), "style": text(17, 2), "gdi_family": text(1), "full_name": text(4), "postscript_name": text(6),
            "weight": os2.usWeightClass, "width": os2.usWidthClass, "italic": bool(os2.fsSelection & 1),
            "characters": len(font.getBestCmap() or {}), "embedding": os2.fsType}


def faces(path):
    if path.suffix == ".fon":
        return []  # a Windows bitmap library: Windows reads it, fontTools does not
    if path.suffix == ".ttc":
        with TTCollection(path, lazy=True) as collection:
            return [face(font) for font in collection.fonts]
    with TTFont(path, lazy=True) as font:
        return [face(font)]


def catalogue(root):
    listed = json.loads((root / "pack/families.json").read_text(encoding="utf-8"))["families"]
    slugs = [family["slug"] for family in listed]
    present = {path.name for path in (root / "families").iterdir() if path.is_dir()}
    if len(slugs) != len(set(slugs)) or set(slugs) != present:
        raise PackError(f"pack/families.json and families/ differ: {sorted(set(slugs) ^ present) or 'a family is listed twice'}")
    return sorted(listed, key=lambda family: family["slug"])


def substitutes(root):
    return dict(PAIR.findall((root / "substitution" / REGISTRY).read_text(encoding="utf-8")))


def build(root, out):
    """Write the whole folder into the empty folder `out`, and refuse a pack that breaks a rule."""
    fonts, families, used, names = [], [], {}, set()
    for family in catalogue(root):
        home = root / "families" / family["slug"]
        files = sorted(path for pattern in INSTALLED for path in home.glob(pattern))
        if not files:
            raise PackError(f"{family['slug']}: no installable font")
        if not family["licence_files"]:
            raise PackError(f"{family['slug']}: no licence file is listed")
        for licence in family["licence_files"]:
            if not (home / licence).is_file():
                raise PackError(f"{family['slug']}: the licence file {licence} is missing")
            target = out / "licences" / family["slug"] / licence
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(home / licence, target)
        for path in files:
            if path.name.lower() in used:
                raise PackError(f"{path.name} is in both {used[path.name.lower()]} and {family['slug']}: one folder holds them all")
            used[path.name.lower()] = family["slug"]
            shutil.copyfile(path, out / path.name)
            found = faces(path)
            for item in found:
                if not item["family"] or not item["full_name"] or not item["postscript_name"]:
                    raise PackError(f"{path.name}: a face has no family, full or PostScript name")
                if item["embedding"]:
                    raise PackError(f"{path.name}: fsType {item['embedding']} restricts embedding")
                names |= {item["family"], item["gdi_family"], item["full_name"]}
            fonts.append({"file": path.name, "slug": family["slug"], "bytes": path.stat().st_size, "sha256": digest(path), "faces": found})
        families.append({key: family[key] for key in ("slug", "name", "role", "replaces", "version", "licence")})
    postscript = [item["postscript_name"] for font in fonts for item in font["faces"]]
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
    shutil.copyfile(root / "substitution" / REGISTRY, out / REGISTRY)
    manifest = {"schema": 1, "destination": DESTINATION, "defaults": DEFAULTS, "families": families, "fonts": sorted(fonts, key=lambda font: font["file"]),
                "substitutes": dict(sorted(mapped.items()))}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return manifest


def listing(folder):
    return {path.relative_to(folder).as_posix(): digest(path) for path in folder.rglob("*") if path.is_file()} if folder.is_dir() else {}


def main(arguments=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("build", "check"))
    command = parser.parse_args(arguments).command
    system = root / "system"
    with tempfile.TemporaryDirectory(prefix=".system-", dir=root) as scratch:
        fresh = Path(scratch) / "system"
        fresh.mkdir()
        manifest = build(root, fresh)
        new, old = listing(fresh), listing(system)
        changed = sorted(name for name in new.keys() | old.keys() if new.get(name) != old.get(name))
        if command == "check" and changed:
            raise PackError(f"system/ is not what its sources build ({len(changed)} files, first {changed[0]}): run python3 tools/pack.py build")
        if changed:
            retired = Path(scratch) / "old"
            if system.exists():
                os.replace(system, retired)
            os.replace(fresh, system)
    size = sum(font["bytes"] for font in manifest["fonts"])
    print(f"{len(manifest['families'])} families, {len(manifest['fonts'])} files, {sum(len(font['faces']) for font in manifest['fonts'])} faces, "
          f"{size / 1e6:.1f} MB, {len(manifest['substitutes'])} substitutes" + (f"; {len(changed)} files written" if changed else "; current"))


if __name__ == "__main__":
    try:
        main()
    except (PackError, OSError, KeyError) as error:
        sys.exit(f"pack: {error}")
