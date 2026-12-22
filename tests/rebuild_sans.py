"""Run real isolated recipes with paired measurements derived only from open fonts."""

import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import measure as m
import rebuild as rb
from widths import DISPLAY, DISPLAY_LETTERS, DISPLAY_SIGNS


# A letter whose measurement is removed. Bahnschrift alone has the letters with a grave, so Barium may not guess one.
REFUSED = {"barium": "щЍ", "iridium": "щИ", "francium": "ω"}


def display_characters(style):
    upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
    return DISPLAY_LETTERS + DISPLAY_SIGNS + ("" if style.startswith("Francium") else upper + upper.lower() + "\u02bc")


def display_widths(font, style, shift):
    """Open widths for the Greek and Cyrillic that the original has, each moved by another amount."""
    cmap = font.getBestCmap()
    return {str(ord(c)): font["hmtx"][cmap[ord(c)]][0] + shift + i % 7
            for i, c in enumerate(display_characters(style)) if c not in DISPLAY[style][1]}


def check_display(font, style, widths):
    cmap, metrics = font.getBestCmap(), font["hmtx"]
    for c in display_characters(style):
        base = DISPLAY[style][1].get(c)
        expected = metrics[cmap[ord(base)]][0] if base else widths[str(ord(c))]
        assert metrics[cmap[ord(c)]][0] == expected, (style, c)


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


def fixture(change):
    records = {}
    for f in json.loads((ROOT / "pack/families.json").read_text())["families"]:
        slug = f["slug"]
        if slug not in rb.SANS:
            continue
        records[slug] = {}
        for name, metadata in f["measured_from"].items():
            if not metadata:
                continue
            source = metadata.get("borrowed_from", name)
            with TTFont(
                ROOT / "families" / slug / "fonts/ttf" / (source + ".ttf")
            ) as font:
                h = font["hhea"]
                o = font["OS/2"]
                widths = {
                    str(c): font["hmtx"][g][0]
                    for c, g in font.getBestCmap().items()
                    if 32 <= c < 127
                }
                if name in DISPLAY:
                    widths.update(display_widths(font, name, change))
                widths["65"] += change
                records[slug][name] = dict(
                    widths=widths,
                    hhea=[
                        h.ascent,
                        h.descent,
                        change + 7 + sorted(f["measured_from"]).index(source),
                    ],
                    win=[o.usWinAscent, o.usWinDescent],
                    typo=[o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap],
                    cap=getattr(o, "sCapHeight", 0),
                    upm=font["head"].unitsPerEm,
                    fixture=921567832,
                )
    return dict(private_metrics=1, families=records)


# Tables affected by the paired width and line changes, including rehinting
# and the recompiled variable masters. Every other diagnostic is unexpected.
AFFECTED = {
    "argon": "GDEF GPOS HVAR OS/2 cvt glyf gvar hhea hmtx loca",
    "argon-rounded": "GPOS OS/2 cvt glyf hhea hmtx loca",
    "barium": "GDEF GPOS GSUB OS/2 cmap cvt post glyf head hhea hmtx loca maxp",
    "francium": "GDEF GPOS GSUB OS/2 cmap cvt post glyf head hhea hmtx loca maxp",
    "iridium": "GDEF GPOS GSUB OS/2 cmap cvt post glyf head hhea hmtx loca maxp",
    "selenium-ui": "GDEF GPOS GSUB HVAR OS/2 cmap cvt glyf gvar head hhea hmtx loca maxp post",
    "terbium": "GPOS OS/2 glyf head hhea hmtx loca",
    "thallium": "GPOS OS/2 glyf head hhea hmtx kern loca",
    "vanadium": "GPOS OS/2 glyf hhea hmtx kern loca",
}


def expected_changes(slug, diagnostics):
    allowed = AFFECTED[slug].split()
    found = set()
    for line in diagnostics.splitlines():
        _, _, detail = line.partition(": ")
        if detail.startswith("glyph ") and "glyf" in allowed:
            continue
        if detail.strip() not in allowed:
            return False
        found.add(detail.strip())
    return {"hhea", "hmtx"} <= found


def check_styles(root, private, delta):
    data = fixture(delta)
    path = m.publish(private, m.encode(data))
    recipes, bases = rb.catalogue(ROOT)
    for slug in [
        "argon",
        "argon-rounded",
        "barium",
        "francium",
        "iridium",
        "thallium",
        "terbium",
        "vanadium",
        "selenium-ui",
    ]:
        target = root / "build/rebuild" / slug
        print("starting", slug, delta, flush=True)
        for letter in REFUSED.get(slug, "") if delta == 11 else "":
            refuse_incomplete(root, slug, data, recipes[slug], bases[slug], letter)
        with (
            patch.object(m, "directory", return_value=private),
            patch.object(m, "collect", return_value=data),
            patch.dict(os.environ, IMPOSSIBLE_METRICS=path.stem),
            patch.object(
                rb.runpy,
                "run_path",
                return_value={"selected": m.selected, "directory": m.directory},
            ),
        ):
            try:
                rb.rebuild(root, slug, recipes[slug], bases[slug])
            except ValueError as e:
                if not expected_changes(slug, str(e)):
                    raise
            else:
                raise AssertionError("test measurements did not change the output")
        assert {
            p.relative_to(target) for p in rb.tree(target / "fonts")
        } == {
            p.relative_to(ROOT / "families" / slug)
            for p in rb.tree(ROOT / "families" / slug / "fonts")
        }
        for p in rb.tree(target):
            raw = p.read_bytes()
            assert path.stem.encode() not in raw and b"921567832" not in raw, p
        rec = data["families"][slug]
        for style, r in rec.items():
            with TTFont(target / "fonts/ttf" / (style + ".ttf")) as f:
                assert f["hhea"].lineGap == r["hhea"][2], style
                assert f["hmtx"][f.getBestCmap()[65]][0] == r["widths"]["65"], style
                assert f["hmtx"][f.getBestCmap()[66]][0] == r["widths"]["66"], style
                if style in DISPLAY:
                    check_display(f, style, r["widths"])
        for p in rb.tree(target / "fonts"):
            if p.parent != target / "fonts/variable" or p.suffix != ".ttf":
                continue
            style = {
                "francium": "Francium-Medium",
                "argon": "Argon-",
                "selenium-ui": "SeleniumUI-",
            }[slug]
            if slug != "francium":
                style += "Italic" if "Italic" in p.name else "Regular"
            with TTFont(p) as vf:
                assert vf["hhea"].lineGap == rec[style]["hhea"][2], p
        print("verified", slug, len(rec), flush=True)
        shutil.copytree(target / "fonts", root / str(delta) / slug / "fonts")
        if slug == "terbium":
            shutil.copytree(
                target / "build/stage1", root / str(delta) / slug / "build/stage1"
            )

    def read(slug, name, staged=False):
        folder = "build/stage1" if staged else "fonts/ttf"
        with TTFont(root / str(delta) / slug / folder / (name + ".ttf")) as f:
            return f["hmtx"][f.getBestCmap()[65]][0], f["hhea"].lineGap

    def control(slug, name):
        with TTFont((ROOT / "families") / slug / "fonts/ttf" / (name + ".ttf")) as f:
            return f["hmtx"][f.getBestCmap()[65]][0], f["hhea"].lineGap

    assert read("vanadium", "VanadiumCondensed-Regular") == control(
        "vanadium", "VanadiumCondensed-Regular"
    )
    assert read("vanadium", "Vanadium-ExtraLight") == read(
        "vanadium", "Vanadium-Regular"
    )
    for weight in ("Regular", "Bold"):
        assert read(
            "thallium",
            "Thallium-" + ("Oblique" if weight == "Regular" else "BoldOblique"),
        ) == read("thallium", "Thallium-" + weight)
    for weight in ["Regular", "Medium", "SemiBold"]:
        assert read("argon-rounded", "ArgonRounded-" + weight) == (
            read("argon", "Argon-" + weight)[0],
            data["families"]["argon-rounded"]["ArgonRounded-Bold"]["hhea"][2],
        )
    for weight, t in [("Medium", 1 / 3), ("SemiBold", 2 / 3)]:
        ratio = lambda style: (
            read("terbium", "Terbium-" + style)[0]
            / read("terbium", "Terbium-" + style, True)[0]
        )
        n = "Terbium-" + weight
        expected = round(
            read("terbium", n, True)[0]
            * ((1 - t) * ratio("Regular") + t * ratio("Bold"))
        )
        source = "Terbium-Regular" if weight == "Medium" else "Terbium-Bold"
        assert read("terbium", n) == (
            expected,
            data["families"]["terbium"][source]["hhea"][2],
        ), n
    print(delta, "unmatched, borrowed, inherited, interpolated passed")


class OpenSamples(unittest.TestCase):
    def test_measured_recipes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            private = root / "fixtures"
            private.mkdir(mode=0o700)
            for slug in rb.SANS:
                shutil.copytree(ROOT / "families" / slug, root / "families" / slug)
            shutil.copytree(ROOT / "tools", root / "tools", ignore=shutil.ignore_patterns("node_modules"))
            if (ROOT / "build/bases").is_dir():
                shutil.copytree(ROOT / "build/bases", root / "build/bases")
            for delta in (11, 42):
                check_styles(root, private, delta)


if __name__ == "__main__":
    unittest.main()
