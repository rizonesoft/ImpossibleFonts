"""Exercise measured serif and handwriting builds with two open layout samples."""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fontTools.misc.roundTools import otRound
from fontTools.misc.fixedTools import floatToFixedToFloat
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from rebuild_sans import ROOT, m, rb

FAMILIES = "calcium germanium platinum boron cerium cesium copper gold silicon".split()
LINE_ONLY = {"gold", "silicon"}
CYRILLIC = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
CYRILLIC += CYRILLIC.lower()
GRAVE = {"Ѝ": "И", "ѝ": "и"}
# The donor of each style. Palatino Linotype has every letter. The other two originals lack the letters with grave.
DONORS = {
    "platinum": dict(Regular="P052-Roman", Italic="P052-Italic", Bold="P052-Bold", BoldItalic="P052-BoldItalic"),
    "boron": dict(Regular="URWBookman-Light", Italic="URWBookman-LightItalic", Bold="URWBookman-Demi",
                  BoldItalic="URWBookman-DemiItalic"),
    "cerium": dict(Regular="C059-Roman", Italic="C059-Italic", Bold="C059-Bold", BoldItalic="C059-BdIta"),
}
SIZES = dict(Small=8, Text=11, Subheading=16.739, Heading=21.043, Display=24.63, Banner=27.5)


def cyrillic_widths(slug, name, shift):
    """Open widths for the letters that the original has, moved by a different amount in every style."""
    with TTFont(ROOT / f"families/{slug}/source/base/{DONORS[slug][name.split('-')[1]]}.otf") as donor:
        cmap, metrics = donor.getBestCmap(), donor["hmtx"]
        return {str(ord(c)): round(metrics[cmap[ord(c)]][0] * 2.048) + shift + i % 7
                for i, c in enumerate(CYRILLIC) if slug == "platinum" or c not in GRAVE}


def sample(delta):
    result = {}
    for family in json.loads((ROOT / "pack/families.json").read_text())["families"]:
        slug = family["slug"]
        if slug not in FAMILIES:
            continue
        styles = result[slug] = {}
        for i, (name, source) in enumerate(family["measured_from"].items()):
            if source is None:
                continue
            folder = "variable" if "[" in name else "ttf"
            with TTFont(ROOT / "families" / slug / "fonts" / folder / (name + ".ttf")) as font:
                shift = delta + i
                widths = {str(c): font["hmtx"][g][0] for c, g in font.getBestCmap().items() if 32 <= c < 127 or slug in ("boron", "cerium", "cesium")}
                if slug in ("calcium", "germanium"):
                    for point, glyph in font.getBestCmap().items():
                        if point == 0x02BC or 0x370 <= point < 0x500:
                            widths[str(point)] = font["hmtx"][glyph][0] + shift
                if slug in DONORS:
                    widths = {k: v for k, v in widths.items() if chr(int(k)) not in CYRILLIC and k != "700"}
                    widths.update(cyrillic_widths(slug, name, shift))
                widths["65"] += shift
                scale = 2 if slug in LINE_ONLY else 1
                upm = font["head"].unitsPerEm
                styles[name] = dict(
                    widths=widths, upm=upm * scale, useTypoMetrics=bool(shift % 2),
                    hhea=[scale * v for v in (upm + shift, -upm // 4 - shift, shift)],
                    typo=[scale * v for v in (upm + shift + 1, -upm // 4 - shift - 1, shift + 1)],
                    win=[scale * v for v in (upm * 2 + shift, upm + shift)],
                    fixture=921567832,
                )
    assert set(result) == set(FAMILIES)
    return dict(private_metrics=1, families=result)


def check_lines(font, slug, record, name):
    def scaled(key):
        return tuple(round(v * font["head"].unitsPerEm / record["upm"]) for v in record[key])

    h, o = font["hhea"], font["OS/2"]
    assert (h.ascent, h.descent, h.lineGap) == scaled("hhea"), name
    typo, win, flag = scaled("typo"), scaled("win"), record["useTypoMetrics"]
    if slug == "gold":
        # Gold uses the same line box for modern applications and extra space for GDI.
        typo, win, flag = scaled("hhea"), (890, 320), True
    assert (o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap) == typo, name
    assert (o.usWinAscent, o.usWinDescent) == win, name
    assert bool(o.fsSelection & 128) == flag, name


def style_record(slug, name, records):
    italic = "Italic" in name
    if slug == "germanium" or slug == "gold" and name not in records:
        return records[slug.title() + ("-Italic" if italic else "-Regular")]
    if name.startswith("Copper-Light"):
        return records["Copper-Italic" if italic else "Copper-Regular"]
    return records[name]


def check_widths(font, slug, name, records, work):
    record = style_record(slug, name, records)
    check_lines(font, slug, record, name)
    if slug in LINE_ONLY:
        return
    codes = (65, 66, 0x391, 0x42F) if slug == "calcium" else (65, 66)
    if slug == "germanium":
        codes += tuple(int(cp) for cp in record["widths"] if int(cp) > 127)
        bold = records["Germanium-Bold" + ("Italic" if "Italic" in name else "")]
        suffix = "-Italic" if "Italic" in name else ""
        with TTFont(work / f"base/Gelasio{suffix}[wght].ttf") as variable:
            fraction = variable.normalizeLocation({"wght": font["OS/2"].usWeightClass})["wght"]
            fraction = floatToFixedToFloat(fraction, 14)
    if slug in DONORS:
        cmap, metrics = font.getBestCmap(), font["hmtx"]
        for c in CYRILLIC:
            key = str(ord(c) if slug == "platinum" else ord(GRAVE.get(c, c)))
            assert metrics[cmap[ord(c)]][0] == record["widths"][key], (name, c)
        assert metrics[cmap[0x2BC]][0] == metrics[cmap[0x2019]][0], (name, "apostrophe")
    for code in codes:
        expected = record["widths"][str(code)]
        if slug == "germanium":
            expected += otRound((bold["widths"][str(code)] - expected) * fraction)
        assert font["hmtx"][font.getBestCmap()[code]][0] == expected, (name, code)


def check_variable(path, slug, records, work):
    italic = "Italic" in path.name
    folder = work / "fonts/ttf"
    if slug in LINE_ONLY:
        prefix = "EBGaramond" if slug == "gold" else "SourceSerif4"
        base = work / "base" / path.name.replace(slug.title(), prefix)
    with TTFont(path) as variable:
        check_widths(variable, slug, path.stem, records, work)
        for static in sorted(rb.tree(folder)):
            if ("Italic" in static.name) != italic:
                continue
            with TTFont(static) as face:
                location = {"wght": face["OS/2"].usWeightClass}
                if slug == "silicon":
                    location["opsz"] = SIZES[static.stem.split("-")[0].removeprefix("Silicon")]
                instance = instantiateVariableFont(variable, location)
                check_widths(instance, slug, path.stem, records, work)
                if slug in LINE_ONLY:
                    with TTFont(base) as original:
                        reference = instantiateVariableFont(original, location, inplace=True)
                        for glyph, (width, _) in reference["hmtx"].metrics.items():
                            assert face["hmtx"][glyph][0] == width, (static.name, glyph)
                            assert instance["hmtx"][glyph][0] == width, (path.name, glyph)


def copy_inputs(source, name, root):
    folder = rb.child(source, name)
    # Stage the isolated recipe runtime. Site dependencies have their own build.
    inputs = ("rebuild.py", "measure.py", "sans.py", "widths.py", "requirements-build.txt")
    files = (rb.child(folder, key) for key in inputs) if name == "tools" else rb.tree(folder)
    for item in files:
        target = root / item.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        rb.stage(item, target, "fixture")


def check_web(desktop, web):
    with TTFont(desktop, lazy=True) as face, TTFont(web, lazy=True) as compressed:
        assert compressed.flavor == "woff2", web.name
        for tag in ("hhea", "OS/2", "fvar", "avar", "MVAR", "HVAR", "gvar"):
            if tag in face or tag in compressed:
                assert tag in face and tag in compressed, (web.name, tag)
                assert face.getTableData(tag) == compressed.getTableData(tag), (web.name, tag)
        assert face.getBestCmap() == compressed.getBestCmap(), web.name
        assert face["hmtx"].metrics == compressed["hmtx"].metrics, web.name


def batch(root, delta):
    private = root / "fixtures"
    private.mkdir(mode=0o700, exist_ok=True)
    data = sample(delta)
    path = m.publish(private, m.encode(data))
    for slug in FAMILIES:
        print("starting", slug, delta, flush=True)
        exercise(root, slug, delta, data, path)


def refuse_incomplete(root, slug, data, recipe, items, letter):
    """The isolated recipe must stop, and name the letter, when the measurements lack one."""
    short = copy.deepcopy(data)
    first = next(iter(short["families"][slug].values()))
    del first["widths"][str(ord(letter))]
    with tempfile.TemporaryDirectory(dir=root) as folder:
        os.chmod(folder, 0o700)
        path = m.publish(Path(folder), m.encode(short))
        command = rb.command
        log = Path(folder) / "log"
        # A rebuild hides what its recipe prints, because that can hold private widths. These widths are made up.
        with (
            log.open("wb") as stream,
            patch.object(rb, "command", lambda *args, **options: command(*args, **{**options, "stderr": stream})),
            patch.object(m, "directory", return_value=Path(folder)),
            patch.object(m, "collect", return_value=short),
            patch.dict(os.environ, IMPOSSIBLE_METRICS=path.stem),
            patch.object(rb.runpy, "run_path", return_value={"selected": m.selected, "directory": m.directory}),
        ):
            try:
                rb.rebuild(root, slug, recipe, items)
            except (ValueError, subprocess.SubprocessError):
                pass
        assert f"no measured width for uni{ord(letter):04X}" in log.read_text(errors="replace"), (slug, letter)


def exercise(root, slug, delta, data, path):
    private = path.parent
    records = data["families"][slug]
    recipes, bases = rb.catalogue(ROOT)
    if slug in DONORS and delta == 11:
        # Palatino Linotype alone has the letters with a grave, so Platinum may not guess their width.
        for letter in "щЍѝ" if slug == "platinum" else "щИ":
            refuse_incomplete(root, slug, data, recipes[slug], bases[slug], letter)
    with (
        patch.object(m, "directory", return_value=private),
        patch.object(m, "collect", return_value=data),
        patch.dict(os.environ, IMPOSSIBLE_METRICS=path.stem),
        patch.object(rb.runpy, "run_path", return_value={"selected": m.selected, "directory": m.directory}),
    ):
        try:
            rb.rebuild(root, slug, recipes[slug], bases[slug])
        except ValueError as error:
            diagnostics = str(error).splitlines()
            assert any(line.endswith(": hhea") for line in diagnostics), diagnostics[:3]
            assert all(line.endswith((": hhea", ": OS/2", ": head", ": name", ": maxp", ": GDEF",
                                      ": GSUB", ": GPOS", ": HVAR", ": hmtx", ": glyf", ": loca",
                                      ": gvar", ": post", ": cvt ", ": fpgm", ": prep", ": gasp"))
                       or ": glyph " in line for line in diagnostics), set(line.split(": ")[-1] for line in diagnostics if ": glyph " not in line)
        else:
            raise AssertionError("fixture measurements had no effect")
    work = root / "build/rebuild" / slug
    for item in rb.tree(work):
        contents = item.read_bytes()
        assert path.stem.encode() not in contents and b"921567832" not in contents, item
    paths = set(rb.tree(work / "fonts"))
    assert {p.relative_to(work) for p in paths} == {
        p.relative_to(ROOT / "families" / slug) for p in rb.tree(ROOT / "families" / slug / "fonts")
    }
    for p in sorted(paths):
        if p.parent.name == "woff2":
            continue
        stem = p.stem.replace("[opsz,wght]", "-VF") if slug == "silicon" else p.stem
        check_web(p, work / "fonts/woff2" / (stem + ".woff2"))
        if p.parent.name == "ttf":
            with TTFont(p) as font:
                check_widths(font, slug, p.stem, records, work)
        elif p.parent.name == "variable":
            check_variable(p, slug, records, work)
    print("verified", slug, delta, flush=True)


class OpenSerif(unittest.TestCase):
    def test_recipes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copy_inputs(ROOT, "tools", root)
            if rb.child(ROOT, "build/bases").exists():
                copy_inputs(ROOT, "build/bases", root)
            for slug in FAMILIES:
                copy_inputs(ROOT, "families/" + slug, root)
            deltas = (11, 42)
            if "OPEN_LAYOUT_DELTA" in os.environ:
                value = int(os.environ["OPEN_LAYOUT_DELTA"])
                self.assertIn(value, deltas)
                deltas = (value,)
            for delta in deltas:
                with self.subTest(delta=delta):
                    batch(root, delta)


if __name__ == "__main__":
    unittest.main()
