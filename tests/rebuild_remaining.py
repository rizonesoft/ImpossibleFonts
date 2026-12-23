"""Open layout checks for the math, symbol and monospaced recipes."""

import fcntl
import hashlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from rebuild_sans import ROOT, m, rb
from rebuild_serif import check_web as check_metrics
from rebuild_serif import copy_inputs
from test_symbol_assets import check_assets

SYMBOLS = {"tungsten-dings", "rhodium-web"}
MONO = {"nickel-mono", "lutetium-mono"}
FAMILIES = sorted(SYMBOLS | MONO | {"manganese-math", "sulfur-symbol"})


def records_for(slug, delta):
    family = next(f for f in json.loads((ROOT / "pack/families.json").read_text())["families"]
                  if f["slug"] == slug)
    records = {}
    for i, (name, mapped) in enumerate(family["measured_from"].items()):
        if not mapped:
            continue
        slots = m.slots_for(slug, name)
        path = ROOT / "families" / slug / "fonts/ttf" / (name + ".ttf")
        r = m.read(path, slots=slots, math_fields=m.MATH_FIELDS if slug == "manganese-math" else ())
        shift = delta + i
        r["hhea"][0] += shift
        r["typo"][0] += 2 * shift
        r["win"][0] += 3 * shift
        if slug in MONO:
            r["widths"] = {k: v + shift if v else 0 for k, v in r["widths"].items()}
            r["avg"] += shift
            r["italicAngle"] = -8 - delta % 7 if "Italic" in name else 0
            for field in ("underline", "strike"):
                r[field] = [r[field][0] + shift, (30 if delta == 11 else 65) + i + delta // 2]
        elif slug in SYMBOLS:
            r["widths"] = {k: v + shift + int(k) % 17 for k, v in r["widths"].items()}
        else:
            r["upm"] *= 2
            for field in ("hhea", "typo", "win"):
                r[field] = [2 * v for v in r[field]]
            for key, value in r.get("math", {}).items():
                r["math"][key] = value + shift if "Percent" in key else 2 * (value + shift)
        records[name] = r
    return records


def check_symbol(font, slug, record):
    table = font["cmap"].getcmap(3, 0).cmap
    widths = {int(k): v for k, v in record["widths"].items()}
    if slug == "sulfur-symbol":
        rows = m.adobe_slots(ROOT / "families/sulfur-symbol/source/symbol-slots.csv")
        widths = {slot: round(w * font["head"].unitsPerEm / 1000) for slot, _, _, w in rows}
    assert {k - 0xF000 for k in table if k >= 0xF000} == set(widths)
    glyphs = font.getGlyphSet()
    asc, desc = record["hhea"][:2]
    for slot, width in widths.items():
        name = table[slot + 0xF000]
        mirror = font["cmap"].getcmap(1, 0).cmap if slug == "sulfur-symbol" else table
        assert mirror[slot] == name and font["hmtx"][name][0] == width, (slug, slot)
        if slug in SYMBOLS:
            pen = BoundsPen(glyphs)
            glyphs[name].draw(pen)
            if slot == 32:
                assert pen.bounds is None
                continue
            x0, y0, x1, y1 = pen.bounds
            assert 0 <= x0 < x1 <= width and desc <= y0 < y1 <= asc, (slug, slot)
            assert abs(x1 + x0 - width) <= 3 and abs(y1 + y0 - asc - desc) <= 3, (slug, slot)
            assert abs(max((x1 - x0) / width, (y1 - y0) / (asc - desc)) - .96) <= .01


def check_mono(font, slug, name, records, *, instance=False):
    r = records[slug.title().replace("-", "") + "-Regular"]
    width = r["widths"]["32"]
    for glyph, (advance, _) in font["hmtx"].metrics.items():
        cells = len(glyph.split("_")) if glyph.endswith(".dlig") else 1
        if advance:
            assert advance == width * cells, (name, glyph)
    cmap = font.getBestCmap()
    assert font["hmtx"][cmap[0x301]][0] == r["widths"]["769"]
    o = font["OS/2"]
    for cp in (0x2500, 0x2502, 0x253C, 0x2588):
        g = font["glyf"][cmap[cp]]
        g.recalcBounds(font["glyf"])
        if cp != 0x2502:
            assert g.xMin <= 0 and g.xMax >= width, (name, hex(cp), "width")
        if cp != 0x2500:
            assert g.yMin <= -o.usWinDescent and g.yMax >= o.usWinAscent, (name, hex(cp), "height")
        if slug == "nickel-mono" and cp in (0x2502, 0x2588):
            assert len({x for x, _ in g.coordinates}) == 2, (name, hex(cp), "slanted grid")
    if slug == "nickel-mono":
        # FontTools recalculates the mean advance when it creates a static instance.
        expected = r["avg"]
        if instance:
            advances = [w for w, _ in font["hmtx"].metrics.values() if w]
            expected = int(sum(advances) / len(advances) + 0.5)
        assert font["OS/2"].xAvgCharWidth == expected
        italic = records["NickelMono-Italic"]["italicAngle"]
        assert font["post"].italicAngle == (italic if "Italic" in name else 0)
        if "fvar" not in font:
            weight = font["OS/2"].usWeightClass
            for field, position, size in (("underline", font["post"].underlinePosition, font["post"].underlineThickness),
                                          ("strike", font["OS/2"].yStrikeoutPosition, font["OS/2"].yStrikeoutSize)):
                for index, actual in enumerate((position, size)):
                    first = r[field][index]
                    last = records["NickelMono-Bold"][field][index]
                    # MVAR interpolates between the rounded masters. The minimum applies at each master.
                    limit = 200 if weight < 400 else 900
                    outer = round(first + (last - first) * (limit - 400) / 300)
                    if index:
                        first, outer = max(40, first), max(40, outer)
                        assert actual >= 40, (name, field)
                    expected = first + (outer - first) * (weight - 400) / (limit - 400)
                    assert abs(actual - expected) <= 0.51, (name, field, index)
        if "fvar" in font:
            for weight in range(200, 901, 100):
                check_mono(instantiateVariableFont(font, {"wght": weight}), slug, name, records, instance=True)


def check_layout(font, slug, name, records, base):
    record = records.get(name) if slug not in MONO else records[slug.title().replace("-", "") + "-Regular"]
    scale = font["head"].unitsPerEm / record["upm"]
    h, o = font["hhea"], font["OS/2"]
    hh, typo, win = [[round(v * scale) for v in record[k]] for k in ("hhea", "typo", "win")]
    if slug == "manganese-math":
        with TTFont(base / "STIXTwoMath_400Regular.ttf") as stix:
            win = [stix["OS/2"].usWinAscent, stix["OS/2"].usWinDescent]
            for g, (width, _) in stix["hmtx"].metrics.items():
                assert font["hmtx"][g][0] == width, (name, g)
        for k, v in record["math"].items():
            item = getattr(font["MATH"].table.MathConstants, k)
            assert getattr(item, "Value", item) == (v if "Percent" in k else round(v * scale)), k
    elif slug in MONO:
        if slug == "nickel-mono":
            typo = hh
        check_mono(font, slug, name, records)
    else:
        hh = [win[0], -win[1], 0] if slug == "sulfur-symbol" else [hh[0], hh[1], 0]
        typo = hh
        check_symbol(font, slug, record)
    assert [h.ascent, h.descent, h.lineGap] == hh, name
    assert [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap] == typo, name
    assert [o.usWinAscent, o.usWinDescent] == win, name


def check_upright(work):
    # Every upright terminal glyph must retain the same ink at the matching italic weight.
    for directory, pattern in (("ttf", "*.ttf"), ("variable", "*.ttf"), ("woff2", "*.woff2")):
        for italic in sorted((work / "fonts" / directory).glob(pattern)):
            if "Italic" not in italic.name:
                continue
            roman = italic.with_name(italic.name.replace("-Italic[", "[").replace("-Italic.", "-Regular.")
                                      .replace("VariableItalic", "Variable").replace("Italic", ""))
            with TTFont(roman) as upright, TTFont(italic) as sloped:
                weights = range(200, 901, 100) if "fvar" in upright else [None]
                for weight in weights:
                    pair = [instantiateVariableFont(f, {"wght": weight}) if weight else f for f in (upright, sloped)]
                    a, b = pair
                    cmap, other = a.getBestCmap(), b.getBestCmap()
                    for cp, glyph in cmap.items():
                        if (0x2500 <= cp <= 0x259F or 0x2800 <= cp <= 0x28FF or
                                0x1FB00 <= cp <= 0x1FBFF or 0xE0A0 <= cp <= 0xE0D4):
                            assert a["glyf"][glyph].getCoordinates(a["glyf"]) == (
                                b["glyf"][other[cp]].getCoordinates(b["glyf"])), (italic.name, weight, hex(cp))


def check_drawings(work, slug, report):
    source = ROOT / "families/tungsten-dings/source"
    recipe = runpy.run_path(str(source / "build_dings.py"))
    bases = recipe["Bases"](work / "base", slug)
    overrides = json.loads((source / "data/overrides.json").read_text())
    for key, rows in report.items():
        mapping = m.dings_map(source / "data" / (key + ".txt"), key)
        path = work / "fonts/ttf" / (recipe["FAMILIES"][key]["ps"] + ".ttf")
        with TTFont(path) as font:
            cmap = font["cmap"].getcmap(3, 0).cmap
            assert {int(row["slot"], 16) for row in rows} == {k for k in cmap if 32 < k < 256}
            for row in rows:
                slot = int(row["slot"], 16)
                override = overrides.get(key, {}).get(row["slot"], {})
                if override.get("draw"):
                    drawing = recipe["draw_four_pane_window"]()
                else:
                    base, name, drawing = bases.record(mapping[slot], override.get("prefer"))
                    assert (base, name) == (row["source"], row["source_glyph"])
                    if "embolden" in override:
                        drawing = recipe["embolden"](drawing, override["embolden"])
                # Compare point order, curves and proportions independent of placement and scale.
                pen = TTGlyphPen(None)
                drawing.replay(pen)
                expected = pen.glyph()
                actual = font["glyf"][cmap[slot]]
                assert actual.endPtsOfContours == expected.endPtsOfContours, (key, slot)
                assert list(actual.flags) == list(expected.flags), (key, slot)
                x, y = zip(*expected.coordinates)
                u, v = zip(*actual.coordinates)
                ratio = max(max(u) - min(u), max(v) - min(v)) / max(max(x) - min(x), max(y) - min(y))
                for old, new in ((x, u), (y, v)):
                    origin = min(new) - ratio * min(old)
                    assert all(abs(a * ratio + origin - b) <= 3 * (1 + ratio)
                               for a, b in zip(old, new)), (key, slot)


def verify_lutetium(work, records):
    import contextlib

    script = ROOT / "families/lutetium-mono/source/tools/verify_respace.py"
    final = work / "fonts/ttf/LutetiumMono-Regular.ttf"
    start = work / "build/stage1" / final.name

    def verify(path, success):
        with (patch.object(m, "selected", return_value=records),
              patch.object(sys, "path", sys.path.copy()),
              patch.object(sys, "argv", [str(script), str(start), str(path), "--skip-shaping"]),
              contextlib.redirect_stdout(io.StringIO())):
            try:
                runpy.run_path(str(script), run_name="__main__")
            except SystemExit as exit_status:
                assert exit_status.code == int(not success), (exit_status.code, success)
            else:
                assert success, "verifier accepted a damaged font"

    verify(final, True)
    for kind in ("width", "outline", "hint"):
        with TTFont(final) as font:
            glyph = font["glyf"]["A"]
            if kind == "width":
                advance, left = font["hmtx"]["A"]
                font["hmtx"]["A"] = (advance + 1, left)
            elif kind == "outline":
                x, y = glyph.coordinates[0]
                glyph.coordinates[0] = x + 10, y
            else:
                glyph.program.fromBytecode([0x00, 0x01])
            with tempfile.TemporaryDirectory() as temp:
                bad = Path(temp) / (kind + ".ttf")
                font.save(bad)
                verify(bad, False)


def check_web(desktop, web):
    check_metrics(desktop, web)
    with TTFont(desktop) as a, TTFont(web) as b:
        for tag in ("MATH", "post", "cmap", "GSUB", "GPOS", "GDEF"):
            if tag in a or tag in b:
                assert tag in a and tag in b and a.getTableData(tag) == b.getTableData(tag), (web.name, tag)
        assert a.getGlyphOrder() == b.getGlyphOrder(), web.name
        for name in a.getGlyphOrder():
            original, rebuilt = a["glyf"][name], b["glyf"][name]
            assert original.getCoordinates(a["glyf"]) == rebuilt.getCoordinates(b["glyf"]), (web.name, name)
            assert getattr(original, "program", None) == getattr(rebuilt, "program", None), (web.name, name)


def exercise(root, slug, delta):
    print("starting", slug, delta, flush=True)
    private = root / "fixtures"
    private.mkdir(mode=0o700, exist_ok=True)
    records = records_for(slug, delta)
    data = {"private_metrics": 1, "families": {slug: records}}
    path = m.publish(private, m.encode(data))
    recipes, bases = rb.catalogue(ROOT)
    with (
        patch.object(m, "directory", return_value=private),
        patch.object(m, "collect", return_value=data),
        patch.dict(os.environ, IMPOSSIBLE_METRICS=path.stem),
        patch.object(rb.runpy, "run_path", return_value={"selected": m.selected, "directory": m.directory}),
    ):
        try:
            rb.rebuild(root, slug, recipes[slug], bases[slug])
        except ValueError as error:
            if not any(l.endswith(": hhea") for l in str(error).splitlines()):
                raise
        else:
            raise AssertionError("no layout change")
    work = root / "build/rebuild" / slug
    if slug == "lutetium-mono":
        verify_lutetium(work, records)
    paths = {p.relative_to(work) for p in rb.tree(work / "fonts")}
    assert paths == {p.relative_to(ROOT / "families" / slug)
                     for p in rb.tree(ROOT / "families" / slug / "fonts")}
    for p in sorted(paths):
        if p.suffix != ".ttf":
            continue
        stem = p.stem
        if p.parent.name == "variable":
            stem = "NickelMono-Variable" + ("Italic" if "Italic" in stem else "")
        web = work / "fonts/woff2" / (stem + ".woff2")
        check_web(work / p, web)
        for path in (work / p, web):
            with TTFont(path) as font:
                check_layout(font, slug, p.stem, records, work / "base")
    if slug == "nickel-mono":
        check_upright(work)
        assert "params" not in json.loads((work / "build/stage2/stage2-report.json").read_text())
    if slug in SYMBOLS:
        report = json.loads((work / "build/build-report.json").read_text())
        check_drawings(work, slug, report)
        assert all("scale" not in row for rows in report.values() for row in rows)
        with tempfile.TemporaryDirectory() as tmp:
            for script in ("make_docs", "make_samples", "gen_specimen"):
                subprocess.run([sys.executable, "-I", ROOT / "families/tungsten-dings/source" / (script + ".py"),
                                work / "build", tmp, slug], check=True)
            assert [p.name for p in Path(tmp).iterdir()] == [slug]
            check_assets(Path(tmp) / slug, slug)
    print("verified", slug, delta, flush=True)




def check_indium(work):
    def shape(font, text, **features):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(font, buffer, features)
        return [(info.codepoint, pos.x_advance, pos.x_offset, pos.y_offset)
                for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions)]

    reverse = {"cv05": "l", "cv08": "I", "ss01": "3469", "cv02": "4",
               "cv03": "6", "cv04": "9", "cv09": "3"}
    defaults = {"cv05": True, "cv08": True, "ss01": True}
    for path in sorted(work.glob("fonts/*/*.ttf")):
        base = work / "base" / path.name.replace("Indium", "Inter", 1)
        web = work / "fonts/woff2" / (path.stem + ".woff2")
        check_web(path, web)
        with TTFont(web) as font:
            stream = io.BytesIO()
            font.flavor = None
            font.save(stream)
        for binary in (path.read_bytes(), stream.getvalue()):
            old, new = hb.Font(hb.Face(base.read_bytes())), hb.Font(hb.Face(binary))
            locations = [{}]
            if path.parent.name == "variable":
                locations += [{"wght": w, "opsz": size} for w in range(100, 901, 100) for size in (14, 32)]
            for location in locations:
                old.set_variations(location)
                new.set_variations(location)
                for feature, text in reverse.items():
                    plain = shape(old, text)
                    alternate = shape(old, text, **{feature: True})
                    assert plain != alternate, (path.name, location, feature)
                    assert alternate == shape(new, text), (path.name, location, feature)
                    assert plain == shape(new, text, **{feature: True}), (path.name, location, feature)
                for text, features in (("Il3469", {}), ("AVATAR", {}), ("AVATAR", {"kern": False}),
                                       ("1/2 3/4 6/9", {"frac": True}), ("3469", {"tnum": True})):
                    assert shape(old, text, **defaults, **features) == shape(new, text, **features), (
                        path.name, location, text, features)
                assert shape(new, "3/4", frac=True) != shape(new, "3/4")
                assert shape(new, "AVATAR", kern=True) != shape(new, "AVATAR", kern=False)


class OpenRemaining(unittest.TestCase):
    def test_symbol_update(self):
        from symbol_update import exercise
        recipes, bases = rb.catalogue(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("families/iodine", "docs/reviews/02-fonts/iodine"):
                copy_inputs(ROOT, folder, root)
            (root / "tools").mkdir()
            rb.stage(ROOT / "tools/sans.py", root / "tools/sans.py", "recipe")
            rb.rebuild(root, "iodine", recipes["iodine"], bases["iodine"])
            exercise(self, root, root / "build/rebuild/iodine", recipes["iodine"][0])

    def test_iodine_recipe(self):
        recipes, bases = rb.catalogue(ROOT)
        self.assertIn("iodine", rb.ISOLATED)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("families/iodine", "docs/reviews/02-fonts/iodine"):
                copy_inputs(ROOT, folder, root)
            (root / "tools").mkdir()
            rb.stage(ROOT / "tools/sans.py", root / "tools/sans.py", "recipe")
            rb.rebuild(root, "iodine", recipes["iodine"], bases["iodine"])
            work = root / "build/rebuild/iodine"
            self.assertEqual((work / "docs/iodine-map.json").read_bytes(),
                             (ROOT / "families/iodine/docs/iodine-map.json").read_bytes())
            before = (work / "fonts/ttf/Iodine-Regular.ttf").read_bytes()

            def attempt():
                # Each invocation starts with the same empty intermediate directory.
                with tempfile.TemporaryDirectory(dir=root) as directory:
                    trial = Path(directory)
                    for name in ("source", "base", "fonts"):
                        shutil.copytree(work / name, trial / name)
                    (trial / "build").mkdir()
                    (trial / "docs").mkdir()
                    try:
                        rb.measured(root, "iodine", trial, recipes["iodine"][0])
                    finally:
                        self.assertEqual((trial / "fonts/ttf/Iodine-Regular.ttf").read_bytes(), before)
                    self.assertEqual((trial / "build/ttf/Iodine-Regular.ttf").read_bytes(), before)

            def repeat():
                attempt()
                self.assertEqual((work / "fonts/ttf/Iodine-Regular.ttf").read_bytes(), before)

            repeat()
            for relative in ("sdk/icons/manifest.json", "sdk/icons/regular/Settings.20.svg",
                             "sdk/icons/legacy-aliases.json", "sdk/icons/review/artists.json",
                             "sdk/LICENSE", "symbols.json", "approvals.json", "receipts.json"):
                path = work / "source" / relative
                data = path.read_bytes()
                with self.subTest(path=relative):
                    if relative == "approvals.json":
                        records = json.loads(data)
                        records["Cancel"]["verdict"] = "refuse"
                        path.write_text(json.dumps(records))
                    elif relative == "sdk/icons/review/artists.json":
                        artists = json.loads(data)
                        artists["Cancel"] = "Other"
                        path.write_text(json.dumps(artists))
                    elif relative == "symbols.json":
                        pin = json.loads(data)
                        pin["files"]["icons/regular/Cancel.20.svg"] = "0" * 64
                        path.write_text(json.dumps(pin))
                    elif relative == "receipts.json":
                        path.unlink()
                    else:
                        path.write_bytes(data + b" ")
                    with self.assertRaises(ValueError):
                        attempt()
                    self.assertEqual((work / "fonts/ttf/Iodine-Regular.ttf").read_bytes(), before)
                    path.write_bytes(data)
                    repeat()

            self.outcomes(root, work, recipes["iodine"][0])

    def outcomes(self, root, work, step):
        """Each row of the outcome table of D02 T01 section 10, through the font builder."""
        sys.path.insert(0, str(ROOT))
        from tools import symbols
        source = work / "source"
        evidence = runpy.run_path(str(source / "iodine_inputs.py"))
        generate = runpy.run_path(str(source / "icon_coverage.py"))["generate"]
        pin = json.loads((source / "symbols.json").read_text())
        released = json.loads((source / "approvals.json").read_text())
        receipts = json.loads((source / "receipts.json").read_text())
        # The font before the first SDK drawing: a Fluent glyph at E711 and E83D, nothing at E9AE.
        old = TTFont(ROOT / "tests/fixtures/symbols/Iodine-Regular.ttf")
        cells = {"Cancel": (0xE711, 0xE10A), "DefenderApp": (0xE83D, 0xF08A), "DashKey": (0xE9AE,), "SinglePortrait": (0xF616,)}
        before = {point: old.getBestCmap().get(point) for points in cells.values() for point in points}
        self.assertEqual({point for point, glyph in before.items() if glyph is None}, {0xE9AE, 0xE10A, 0xF616})

        def shape(font, glyph):
            return font["hmtx"][glyph], font["glyf"][glyph].getCoordinates(font["glyf"])

        def build(verdict, drawing=None):
            """Give the four symbols a verdict, and a new drawing first when one is named."""
            records, notes, current = (json.loads(json.dumps(x)) for x in (released, receipts, pin))
            with tempfile.TemporaryDirectory(dir=root) as directory:
                trial = Path(directory)
                for name in ("source", "base"):
                    shutil.copytree(work / name, trial / name)
                for name in ("build", "docs", "fonts/ttf", "fonts/woff2"):
                    (trial / name).mkdir(parents=True)
                for i, name in enumerate(cells):
                    record, path = records[name], evidence["drawing"](name)
                    self.assertEqual(record["verdict"], "approve")
                    if drawing:
                        data = (trial / "source/sdk" / evidence["drawing"](drawing)).read_bytes()
                        (trial / "source/sdk" / path).write_bytes(data)
                        current["files"][path] = record["sha256"] = evidence["digest"](data)
                    if verdict == "refuse":
                        ident = f"000000000000000{i}-abcdef"
                        record.update(verdict="refuse", runner="refuse", reopened="Fixture group veto", message=ident)
                        notes.append({"id": ident, "key": evidence["delivery_key"](name, record), "kind": "finding",
                                      "from": "impossible/fonts", "to": "impossible/apps",
                                      "body": evidence["finding"](name, record)})
                for name, data in (("symbols", current), ("approvals", records), ("receipts", notes)):
                    (trial / f"source/{name}.json").write_text(json.dumps(data))
                if verdict == "refuse":  # No refusal is taken without its message to the artist.
                    (trial / "source/receipts.json").write_text(json.dumps(notes[:-1]))
                    with self.assertRaises(ValueError):
                        evidence["load"](trial / "source", symbols.slots)
                    (trial / "source/receipts.json").write_text(json.dumps(notes))
                rb.measured(root, "iodine", trial, step)
                mapping = json.loads((trial / "docs/iodine-map.json").read_text())
                for name in ("gaps.csv", "iodine.css"):
                    shutil.copyfile(ROOT / "families/iodine/docs" / name, trial / "docs" / name)
                generate(trial / "docs", mapping)
                gaps = (trial / "docs/gaps.csv").read_text()
                fonts = [TTFont(io.BytesIO((trial / f"fonts/{ext}/Iodine-Regular.{ext}").read_bytes()))
                         for ext in ("ttf", "woff2")]
            return records, current, mapping, gaps, fonts

        # Fluent glyph or nothing before, approved: the SDK drawing, at the alias too.
        _, _, _, gaps, drawn = build("approve")
        # An older SDK drawing before, the new one approved: the new drawing. Here it is the one of Settings.
        _, _, _, _, redrawn = build("approve", "Settings")
        for first, second in zip(drawn, redrawn):
            for name, points in cells.items():
                for point in points:
                    self.assertEqual(first.getBestCmap()[point], "sdk." + name)
                    self.assertEqual(second.getBestCmap()[point], "sdk." + name)
                self.assertNotEqual(shape(first, "sdk." + name), shape(first, "sdk.Settings"))
                self.assertEqual(shape(second, "sdk." + name), shape(second, "sdk.Settings"))
        self.assertNotIn("E9AE", gaps)
        self.assertNotIn("F616", gaps)
        # Refused, with and without an older SDK drawing: the Fluent glyph where one was, else empty.
        for drawing in (None, "Settings"):
            records, current, mapping, gaps, fonts = build("refuse", drawing)
            for font in fonts:
                for point, glyph in before.items():
                    with self.subTest(point=f"{point:04X}", drawing=drawing):
                        self.assertEqual(font.getBestCmap().get(point), glyph)
                        if glyph:
                            self.assertEqual(shape(font, glyph), shape(old, glyph))
                        self.assertEqual(mapping.get(f"{point:04X}", {}).get("glyph"), glyph)
                for name in cells:
                    self.assertNotIn("sdk." + name, font.getGlyphOrder())
                self.assertEqual(font.getBestCmap()[0xE94F], "sdk.CalculatorBackspace")
            self.assertIn("E9AE", gaps)
            self.assertIn("F616", gaps)
            self.assertNotIn("F617", gaps)
            self.assertNotIn("E711", gaps)
        # An approved drawing that ends also needs its removal decision.
        with self.assertRaisesRegex(ValueError, "removal"):
            symbols.dispositions(released, records, current)
        current["removals"] = [dict(name=name, previous=released[name]["sha256"], sdk=current["sdk"],
                                    judge=records[name]["judge"], reason="Fixture", verdict="remove") for name in cells]
        symbols.dispositions(released, records, current)

    def test_launcher_recovery(self):
        slug = "rhodium-web"
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp)
            root = top / "copy"
            priv = top / "selection"
            priv.mkdir(mode=0o700)
            for item in ("tools", "pack", "families/rhodium-web", "families/tungsten-dings/source"):
                copy_inputs(ROOT, item, root)
            if rb.child(ROOT, "build/bases").exists():
                copy_inputs(ROOT, "build/bases", root)
            # Replace only the licensed host input with an open record in this disposable checkout.
            f = root / "tools/measure.py"
            f.write_text(
                f.read_text()
                + """
def collect():
    return json.loads((ROOT / "sample.json").read_text())

def directory():
    return ROOT.parent / "selection"
"""
            )
            source = root / "families/tungsten-dings/source"

            read = root / "sample.json"
            read.write_bytes(m.encode({"families": {slug: records_for(slug, 11)}}))
            pick = m.publish(priv, read.read_bytes())
            env = {**os.environ, "IMPOSSIBLE_METRICS": pick.stem}

            def invoke(rc, label):
                p = subprocess.run(
                    ["/bin/sh", "-c", "command -p python3 -I tools/rebuild.py rhodium-web"],
                    check=False,
                    cwd=root,
                    capture_output=True,
                    text=True,
                    env=env,
                )
                out = p.stdout + p.stderr
                assert pick.stem not in out and str(priv) not in out
                assert p.returncode == rc and label in out, (rc, label, p.returncode)

            invoke(1, "rhodium-web: ttf/")
            fonts = root / "families/rhodium-web/fonts"
            staged = root / "build/rebuild/rhodium-web/fonts"
            for p in staged.rglob("*"):
                if p.is_file():
                    shutil.copyfile(p, fonts / p.relative_to(staged))

            # Matching staged and published files still fail against the released layout.
            invoke(1, "public layout changed")
            import widths
            catalogue = root / "pack/families.json"
            manifest = json.loads(catalogue.read_text())
            family = next(row for row in manifest["families"] if row["slug"] == slug)
            layouts = widths.layouts(fonts, slug, family["measured_from"], family["version"])
            family["layout_sha256"] = widths.fingerprint(layouts)
            catalogue.write_text(json.dumps(manifest))

            def snapshot():
                return {
                    p: hashlib.sha256(p.read_bytes()).digest()
                    for top in [fonts, source, priv, root / "pack"]
                    for p in top.rglob("*")
                    if p.is_file()
                }

            invoke(0, "rhodium-web: equal")
            old = snapshot()
            for stale in ("", "0" * 64):
                env["IMPOSSIBLE_METRICS"] = stale
                invoke(1, "IMPOSSIBLE_METRICS" if not stale else "stale")
                env["IMPOSSIBLE_METRICS"] = pick.stem
                assert old == snapshot()
            with (root / "build/rebuild.lock").open("a") as handle:
                fcntl.flock(handle, fcntl.LOCK_EX)
                invoke(1, "another rebuild")
            link = source / "unsafe"
            link.symlink_to(read)
            invoke(1, "unsafe entry")
            link.unlink()
            assert old == snapshot()
            driver = root / "tools/sans.py"
            original = driver.read_text()
            for extra, reason in [
                ("Path('source/data/webdings.txt').write_text('broken')", "generation"),
                ("Path('source/data/webdings.txt').open('a').write(' ')", "generation"),
                ("raise OSError(28, 'no space left')", "generation"),
                ("import signal,os; os.kill(os.getpid(),signal.SIGTERM)", "generation"),
            ]:
                driver.write_text(original.replace('    phase("generation")', '    phase("generation")\n    ' + extra, 1))
                invoke(1, reason)
                assert old == snapshot()
            driver.write_text(original)
            tool = root / "tools/rebuild.py"
            saved = tool.read_text()
            # Inject a short write in the fixture interpreter regardless of
            # whether the source is a pathname or a verified descriptor.
            tool.write_text(saved + """
def partial_copy(src, dest):
    Path(dest).write_bytes(b"partial")
    return dest

shutil.copyfile = partial_copy
""")
            invoke(1, "source transfer failed")
            tool.write_text(saved)
            assert old == snapshot()
            invoke(0, "rhodium-web: equal")
            assert old == snapshot()

    def test_web_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            for slug, name in (("manganese-math", "ManganeseMath-Regular"), ("rhodium-web", "RhodiumWeb-Regular")):
                folder = ROOT / "families" / slug / "fonts"
                desktop = folder / "ttf" / (name + ".ttf")
                altered = Path(temp) / (name + ".woff2")
                with TTFont(folder / "woff2" / altered.name) as font:
                    if slug == "manganese-math":
                        font["MATH"].table.MathConstants.AxisHeight.Value += 10
                    else:
                        symbol = font["cmap"].getcmap(3, 0).cmap[0xF021]
                        font["glyf"][symbol].coordinates.translate((7, 3))
                    font.save(altered)
                with self.subTest(slug=slug), self.assertRaises(AssertionError):
                    check_web(desktop, altered)

    def test_recipes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copy_inputs(ROOT, "tools", root)
            if rb.child(ROOT, "build/bases").exists():
                copy_inputs(ROOT, "build/bases", root)
            for slug in FAMILIES:
                copy_inputs(ROOT, "families/" + slug, root)
            copy_inputs(ROOT, "families/indium", root)
            recipes, bases = rb.catalogue(ROOT)
            with patch.dict(os.environ, IMPOSSIBLE_METRICS="unavailable"):
                rb.rebuild(root, "indium", recipes["indium"], bases["indium"])
            check_indium(root / "build/rebuild/indium")
            for delta in (11, 42):
                for slug in FAMILIES:
                    with self.subTest(slug=slug, delta=delta):
                        exercise(root, slug, delta)


if __name__ == "__main__":
    unittest.main()
