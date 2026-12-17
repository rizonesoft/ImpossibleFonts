"""Monotonic Greek coverage in every Selenium UI desktop and web face."""
import hashlib
import io
import json
import os
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path
import unicodedata
import unittest

from fontTools.ttLib import TTFont
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ramp
import widths

FONTS = ROOT / "families/selenium-ui/fonts"
LETTERS = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"
GREEK = LETTERS + ";΄΅·"
WEIGHTS = dict(Light=300, Semilight=350, Regular=400, Semibold=600, Bold=700)


def shape(font, text, kern=True):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script, buf.language = "ltr", "Grek", "el"
    hb.shape(font, buf, {"kern": kern})
    return [(g.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


def face(tt):
    buf = io.BytesIO()
    tt.flavor = None
    tt.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


class Greek(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len(set(LETTERS)), 69)
        paths = sorted(FONTS.glob("*/*"))
        self.assertEqual(len(paths), 24)
        for path in paths:
            with self.subTest(path=path.name), TTFont(path) as tt:
                cmap = tt.getBestCmap()
                self.assertEqual("".join(c for c in GREEK if ord(c) not in cmap), "")
                self.assertEqual(len({cmap[ord(c)] for c in LETTERS}), 69)
                for c in GREEK:
                    name = cmap[ord(c)]
                    self.assertTrue(tt["glyf"][name].numberOfContours, c)
                    self.assertGreater(tt["hmtx"][name][0], 0, c)
                font = face(tt)
                for weight in WEIGHTS.values() if "fvar" in tt else [None]:
                    if weight:
                        font.set_variations({"wght": weight})
                    for c in LETTERS:
                        run = shape(font, c)
                        self.assertEqual(len(run), 1, c)
                        self.assertEqual(run[0][0], tt.getGlyphID(cmap[ord(c)]))
                        self.assertEqual(shape(font, unicodedata.normalize("NFD", c)), run, c)
                    self.assertNotEqual(shape(font, "ΑΤΥΑ"), shape(font, "ΑΤΥΑ", False))

    def test_retained_advances(self):
        # Captured from the unmodified 1.101 desktop fonts at eb18770.
        expected = json.loads(Path(__file__).with_name("selenium_1101.json").read_text())
        self.assertEqual(len(expected), 20)
        for key, digest in expected.items():
            style, weight = key.split("@")
            for ext in ("ttf", "woff2"):
                path, = FONTS.glob(f"*/{style}.{ext}")
                with self.subTest(key=key, ext=ext), TTFont(path) as tt:
                    font = face(tt)
                    if int(weight):
                        font.set_variations({"wght": int(weight)})
                    row = [(c, font.get_glyph_h_advance(font.get_nominal_glyph(c)))
                           for c in sorted(tt.getBestCmap()) if chr(c) not in GREEK]
                    self.assertEqual(len(row), 408)
                    self.assertEqual(hashlib.sha256(json.dumps(row).encode()).hexdigest(), digest)
                    index = next(i for i, entry in enumerate(row) if entry[0] == ord("Ł"))
                    row[index] = (ord("Ł"), row[index][1] + 1)
                    self.assertNotEqual(hashlib.sha256(json.dumps(row).encode()).hexdigest(), digest)

    def test_script_audit(self):
        for style in WEIGHTS:
            for italic in (False, True):
                key = "SeleniumUI-" + ("Italic" if italic and style == "Regular" else style + "Italic" * italic)
                with TTFont(FONTS / "ttf" / (key + ".ttf")) as tt:
                    layout = widths.layout(tt)
                reference = dict(layout, widths=layout["widths"].copy())
                self.assertEqual(widths.greek_count(layout, reference), 69)
                reference["widths"][str(ord("β"))] += 1
                with self.assertRaises(ValueError):
                    widths.greek_count(layout, reference)
                del reference["widths"][str(ord("β"))]
                with self.assertRaises(ValueError):
                    widths.greek_count(layout, reference)

    def test_role_bounds(self):
        for baseline, bounds in ((30, (-21, 7)), (20, (-21, 7))):
            with self.assertRaisesRegex(ValueError, "clipped"):
                ramp.check_ink(36, baseline, *bounds)
        ramp.check_ink(36, 29, -21, 7)

    def test_credits(self):
        for path in FONTS.glob("*/*"):
            with TTFont(path) as tt:
                names = tt["name"]
                self.assertIn("Reserved Font Name Selawik", names.getDebugName(0))
                self.assertIn("Copyright 2022 The Noto Project Authors", names.getDebugName(0))
                self.assertIn("The Noto Project Authors", names.getDebugName(9))
                self.assertIn("monotonic Greek", names.getDebugName(10))
                for record in names.names:
                    if record.nameID != 0:
                        self.assertNotIn("Selawik", record.toUnicode())

    def test_reviewed_drawings(self):
        review = ROOT / "docs/reviews/02-fonts/greek"
        original = ramp.greek(FONTS / "ttf")
        self.assertEqual(set(original), {"menu.png", "alphabet.png", "greek.csv"})
        for name, data in original.items():
            self.assertEqual(data, (review / name).read_bytes())
        regular = FONTS / "ttf/SeleniumUI-Regular.ttf"
        for wrong, other in (("ς", "σ"), ("ά", "α"), ("β", "θ")):
            with self.subTest(wrong=wrong), TTFont(regular) as tt:
                cmap = tt.getBestCmap()
                tt["glyf"][cmap[ord(wrong)]] = tt["glyf"][cmap[ord(other)]]
                stream = io.BytesIO()
                tt.save(stream)
                with patch.object(ramp, "font_bytes", side_effect=lambda p: stream.getvalue()
                                  if p == regular else p.read_bytes()):
                    self.assertNotEqual(ramp.greek(FONTS / "ttf")["alphabet.png"], original["alphabet.png"])

    def test_linked_proof_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SeleniumUI-Light.ttf"
            path.write_bytes((FONTS / "ttf" / path.name).read_bytes())
            second = path.with_suffix(".link")
            os.link(path, second)
            with self.assertRaisesRegex(ValueError, "regular font"):
                ramp.font_bytes(path)
            second.unlink()
            self.assertEqual(ramp.font_bytes(path), path.read_bytes())

    def test_named_advances(self):
        for italic in (False, True):
            for ext in ("ttf", "woff2"):
                path, = FONTS.glob(f"*/SeleniumUI-Variable{'Italic' if italic else ''}.{ext}")
                with TTFont(path) as tt:
                    variable = face(tt)
                    for style, weight in WEIGHTS.items():
                        variable.set_variations({"wght": weight})
                        suffix = "Italic" if italic and style == "Regular" else style + "Italic" * italic
                        static, = FONTS.glob(f"*/SeleniumUI-{suffix}.{ext}")
                        with TTFont(static) as fixed:
                            for c in GREEK:
                                self.assertEqual(variable.get_glyph_h_advance(variable.get_nominal_glyph(ord(c))),
                                                 fixed["hmtx"][fixed.getBestCmap()[ord(c)]][0],
                                                 (path.name, weight, c))
