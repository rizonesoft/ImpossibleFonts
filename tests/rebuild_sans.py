"""Run real isolated recipes with paired measurements derived only from open fonts."""

import json
import os
import shutil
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
                widths["65"] += change
                records[slug][name] = dict(
                    widths=widths,
                    hhea=[h.ascent, h.descent, change + 7],
                    win=[o.usWinAscent, o.usWinDescent],
                    typo=[o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap],
                    cap=getattr(o, "sCapHeight", 0),
                    upm=font["head"].unitsPerEm,
                    fixture=921567832,
                )
    return dict(private_metrics=1, families=records)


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
        with (
            patch.object(m, "directory", return_value=private),
            patch.object(m, "collect", return_value=data),
            patch.dict(os.environ, IMPOSSIBLE_METRICS=path.stem),
            patch.object(rb.runpy, "run_path", return_value={"selected": m.selected}),
        ):
            try:
                rb.rebuild(root, slug, recipes[slug], bases[slug])
            except ValueError as e:
                if not any(": " + k in str(e) for k in ["hhea", "glyf", "hmtx"]):
                    raise
            else:
                raise AssertionError("test measurements did not change the output")
        assert {
            p.relative_to(target) for p in (target / "fonts").rglob("*") if p.is_file()
        } == {
            p.relative_to(ROOT / "families" / slug)
            for p in (ROOT / "families" / slug / "fonts").rglob("*")
            if p.is_file()
        }
        for p in target.rglob("*"):
            if p.is_file():
                raw = p.read_bytes()
                assert path.stem.encode() not in raw and b"921567832" not in raw, p
        rec = data["families"][slug]
        for style, r in rec.items():
            with TTFont(target / "fonts/ttf" / (style + ".ttf")) as f:
                assert f["hhea"].lineGap == delta + 7, style
                assert f["hmtx"][f.getBestCmap()[65]][0] == r["widths"]["65"], style
                assert f["hmtx"][f.getBestCmap()[66]][0] == r["widths"]["66"], style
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
        assert read("argon-rounded", "ArgonRounded-" + weight) == read(
            "argon", "Argon-" + weight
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
        assert read("terbium", n) == (expected, delta + 7), n
    print(delta, "unmatched, borrowed, inherited, interpolated passed")


class OpenSamples(unittest.TestCase):
    def test_measured_recipes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            private = root / "fixtures"
            private.mkdir(mode=0o700)
            for slug in rb.SANS:
                shutil.copytree(ROOT / "families" / slug, root / "families" / slug)
            shutil.copytree(ROOT / "tools", root / "tools")
            if (ROOT / "build/bases").is_dir():
                shutil.copytree(ROOT / "build/bases", root / "build/bases")
            for delta in (11, 42):
                check_styles(root, private, delta)


if __name__ == "__main__":
    unittest.main()
