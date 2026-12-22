"""Hold every family to its measured budget of size, work, load time and layout time."""
import argparse
from fractions import Fraction
import io
import json
import math
from pathlib import Path
import random
import sys
import time

import freetype as ft
from fontTools import unicodedata
from fontTools.ttLib import TTCollection, TTFont
import uharfbuzz as hb

import rebuild

ROOT = Path(__file__).resolve().parents[1]
BUDGET = ROOT / "tests/fixtures/speed.json"
REFERENCE = ROOT / "tests/fixtures/symbols/Iodine-Regular.ttf"
COUNTS = ("installed_bytes", "web_bytes", "glyphs", "lookups", "points", "instructions")
TIMES = ("load", "layout")
ROUNDS, RUNS, LETTERS, SCRIPT = 3, 7, 400, 20


class Unusable(ValueError):
    """An input that cannot be measured or compared."""


def read(path):
    path = rebuild.child(path.parent, path.name)
    if not path.is_file():
        raise Unusable(f"missing file {path.name}")
    return path.read_bytes()


def files(root):
    """The installed files and the web fonts of each family, from the catalogue and the pack."""
    pack = json.loads(read(root / "pack/families.json"), object_pairs_hook=rebuild.unique)
    result = {}
    for family in pack["families"]:
        slug = family["slug"]
        home = root / "families" / slug / "fonts"
        fonts = [p for p in rebuild.tree(home) if p.suffix in (".ttf", ".otf", ".ttc", ".woff2")]
        web = sorted(p for p in fonts if p.suffix == ".woff2")
        names = {p.name for p in fonts} - {p.name for p in web}
        installed = sorted(p for p in rebuild.tree(root / "system") if p.name in names)
        if not installed:
            raise Unusable(f"no installed font of {slug}")
        result[slug] = installed, web
    return result


def outlines(font):
    """Where the outlines stand in the file. The faces of a collection often share them."""
    return next((font.reader.tables[tag].offset for tag in ("glyf", "CFF2", "CFF ") if tag in font.reader.tables), None)


def points(data, index):
    """The points of the largest glyph as FreeType builds it, with the points of its components."""
    face = ft.Face.from_bytes(data, index)
    if not face.is_scalable:
        return 0
    most = 0
    for glyph in range(face.num_glyphs):
        face.load_glyph(glyph, ft.FT_LOAD_NO_SCALE)
        most = max(most, face.glyph.outline.n_points)
    return most


def instructions(font):
    total = sum(len(font[tag].program.getBytecode()) for tag in ("fpgm", "prep") if tag in font)
    if "glyf" in font:
        for name in font.getGlyphOrder():
            program = getattr(font["glyf"][name], "program", None)
            total += len(program.getBytecode()) if program else 0
    return total


def lookups(font):
    return sum(len(font[tag].table.LookupList.Lookup) for tag in ("GSUB", "GPOS")
               if tag in font and font[tag].table.LookupList)


def faces(path):
    data = read(path)
    stream = io.BytesIO(data)
    return data, TTCollection(stream).fonts if data[:4] == b"ttcf" else [TTFont(stream)]


def mapped(font):
    """The characters of a font. A symbol font has them in its symbol map alone."""
    return font.getBestCmap() or {cp: name for table in font["cmap"].tables for cp, name in table.cmap.items()}


def texts(cmap):
    """One text of 400 characters for each script of the font, half of them from its first and commonest 60."""
    scripts = {}
    for cp in sorted(cmap):
        letter = chr(cp)
        if unicodedata.category(letter)[0] in "LNPS" and unicodedata.category(letter) != "Co":
            scripts.setdefault(unicodedata.script(letter), []).append(letter)
    scripts = {k: v for k, v in scripts.items() if len(v) >= SCRIPT and k not in ("Zyyy", "Zinh", "Zzzz")}
    if not scripts:
        scripts = {"Zyyy": [chr(cp) for cp in sorted(cmap)]}
    chosen = {}
    for script, letters in scripts.items():
        order = random.Random(0)
        chosen[script] = "".join(order.choices(letters[:60], k=LETTERS // 2) + order.choices(letters, k=LETTERS // 2))
    return chosen


def shape(font, script, text, features=None):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.script = script
    buffer.direction = unicodedata.script_horizontal_direction(script, "LTR")
    buffer.language = "en"
    hb.shape(font, buffer, features)
    return buffer


def load(data, index):
    face = ft.Face.from_bytes(data, index)
    if face.is_scalable:
        face.set_pixel_sizes(0, 16)
    else:
        face.select_size(0)
    for _, (_, glyph) in zip(range(13), face.get_chars()):
        face.load_glyph(glyph, ft.FT_LOAD_RENDER | ft.FT_LOAD_COLOR)


def layout(data, index, samples):
    font = hb.Font(hb.Face(data, index))
    for script, text in samples.items():
        shape(font, script, text)


def least(work):
    """The least processor time of several runs."""
    best = math.inf
    for _ in range(RUNS):
        begin = time.process_time()
        work()
        best = min(best, time.process_time() - begin)
    return best


def jobs(installed):
    """The two timed tasks for every face, prepared once."""
    result = []
    for path in installed:
        data, fonts = faces(path)
        for index, font in enumerate(fonts):
            samples = texts(mapped(font))
            result.append({"load": lambda d=data, i=index: load(d, i),
                           "layout": lambda d=data, i=index, s=samples: layout(d, i, s)})
    return result


def slowest(prepared, clock=least):
    """Each time as a multiple of the same task on the reference font, which runs beside it."""
    result = {}
    for kind in TIMES:
        unit = clock(jobs([REFERENCE])[0][kind])
        result[kind] = round(max(clock(job[kind]) for job in prepared) / unit, 3)
    return result


def counted(installed, web):
    found = dict.fromkeys(COUNTS, 0)
    found["installed_bytes"] = sum(len(read(p)) for p in installed)
    found["web_bytes"] = sum(len(read(p)) for p in web)
    for path in installed:
        data, fonts = faces(path)
        shared = {}
        for index, font in enumerate(fonts):
            place = outlines(font)
            if place not in shared:
                shared[place] = points(data, index)
            for key, value in (("glyphs", font["maxp"].numGlyphs), ("lookups", lookups(font)),
                               ("points", shared[place]), ("instructions", instructions(font))):
                found[key] = max(found[key], value)
    return found


def measure(root):
    return {slug: {**counted(installed, web), **slowest(jobs(installed))}
            for slug, (installed, web) in files(root).items()}


def number(value, whole):
    kinds = int if whole else (int, float)
    return isinstance(value, kinds) and not isinstance(value, bool) and math.isfinite(value) \
        and (value >= 0 if whole else value > 0)


def budget(path, slugs):
    record = json.loads(read(path), object_pairs_hook=rebuild.unique)
    families = record.get("families") if isinstance(record, dict) else None
    if not isinstance(families, dict) or families.keys() != set(slugs):
        raise Unusable("the budget does not name exactly the families of the catalogue")
    for slug, values in families.items():
        if not isinstance(values, dict) or values.keys() != {*COUNTS, *TIMES}:
            raise Unusable(f"{slug}: the budget needs {', '.join((*COUNTS, *TIMES))}")
        for key, value in values.items():
            if not number(value, key in COUNTS):
                raise Unusable(f"{slug}: {key} is no usable number")
    return record


def limit(key, value):
    """A count may grow by a tenth, and a zero stays zero. A time may double, and half of the reference is noise."""
    return math.ceil(Fraction(value) * Fraction(11, 10)) if key in COUNTS else round(2 * value + 0.5, 3)


def over(slug, found, allowed):
    return [f"{slug}: {key} {found[key]} is over {limit(key, allowed[key])}"
            for key in found if found[key] > limit(key, allowed[key])]


def judge(slug, installed, web, allowed, clock=least):
    """Every value over its limit. A time counts only when it is over in each of three rounds."""
    problems = over(slug, counted(installed, web), allowed)
    prepared = jobs(installed)
    slow = {}
    for _ in range(ROUNDS):
        found = slowest(prepared, clock)
        late = {k: v for k, v in found.items() if v > limit(k, allowed[k]) and (not slow or k in slow)}
        slow = late
        if not slow:
            break
    return problems + over(slug, slow, allowed)


def check(root, path):
    inventory = files(root)
    families = budget(path, inventory)["families"]
    return [line for slug, (installed, web) in inventory.items() for line in judge(slug, installed, web, families[slug])]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("measure", "check"))
    args = parser.parse_args(argv)
    try:
        if args.action == "measure":
            print(json.dumps({"families": measure(ROOT)}, indent=2))
            return 0
        problems = check(ROOT, BUDGET)
    except Exception as exc:  # Font libraries raise many kinds of errors, and each one means the same here.
        print(f"speed: cannot measure: {str(exc)[:200] or type(exc).__name__}", file=sys.stderr)
        return 2
    for line in problems:
        print(line)
    print(f"speed: {len(problems)} over their limit" if problems else "speed: every family is within its budget")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
