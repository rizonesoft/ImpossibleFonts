"""The private reference stays on the Windows host. These controls use open data."""
from pathlib import Path
import sys
import unittest

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import windows_fonts as wf

HOME = ROOT / "families/molybdenum"
TTF = HOME / "fonts/ttf/Molybdenum-Regular.ttf"
WEB = HOME / "fonts/woff2/Molybdenum-Regular.woff2"


class Molybdenum(unittest.TestCase):
    def test_symbol_names(self):
        for path in (TTF, WEB):
            with self.subTest(path=path.name), TTFont(path) as font:
                for key in (1, 2, 3, 4, 5, 6):
                    name = font["name"].getName(key, 3, 0, 0x409)
                    self.assertIsNotNone(name)
                    self.assertEqual(name.toUnicode(), font["name"].getName(key, 3, 1, 0x409).toUnicode())

    def test_drawing(self):
        with TTFont(TTF) as font:
            line = font['glyf']['line']
            self.assertLess(line.xMax - line.xMin, font['head'].unitsPerEm // 2)
            for ch in ("griplight", "gripshadow"):
                self.assertGreater(font["glyf"][ch].xMin, font["head"].unitsPerEm // 5)

    def test_web(self):
        with TTFont(TTF) as tt, TTFont(WEB) as web:
            self.check_web(tt, web)
            cmap = web["cmap"].getcmap(3, 0).cmap
            cmap[0xf030], cmap[0xf031] = cmap[0xf031], cmap[0xf030]
            with self.assertRaises(AssertionError):
                self.check_web(tt, web)

    def check_web(self, tt, web):
        for pair in ((1, 0), (3, 0)):
            self.assertEqual(tt["cmap"].getcmap(*pair).cmap, web["cmap"].getcmap(*pair).cmap)
        for table, fields in (("head", ("unitsPerEm",)), ("hhea", ("ascent", "descent", "lineGap")),
                              ("OS/2", ("sTypoAscender", "sTypoDescender", "sTypoLineGap",
                                        "usWinAscent", "usWinDescent", "fsSelection"))):
            for field in fields:
                self.assertEqual(getattr(tt[table], field), getattr(web[table], field), field)
        self.assertEqual(tt.getGlyphOrder(), web.getGlyphOrder())
        self.assertEqual(tt["hmtx"].metrics, web["hmtx"].metrics)
        for name in tt.getGlyphOrder():
            a, b = tt["glyf"][name], web["glyf"][name]
            self.assertEqual(a.getCoordinates(tt["glyf"]), b.getCoordinates(web["glyf"]))
            if a.numberOfContours:
                self.assertEqual(a.program.getBytecode(), b.program.getBytecode())

    def test_seams(self):
        frame = {(x, y) for x in range(5) for y in range(5)}
        layers = {"a": frame - {(2, 2)}, "b": {(2, 2)}}
        wf.check_join(layers, "ab", 5)
        layers["a"].remove((1, 1))
        with self.assertRaisesRegex(ValueError, "gap"):
            wf.check_join(layers, "ab", 5)
        layers["a"] = frame
        with self.assertRaisesRegex(ValueError, "overlap"):
            wf.check_join(layers, "ab", 5)

    def test_untrusted_input(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "candidate.ttf"
            path.write_bytes(TTF.read_bytes())
            self.assertEqual(wf.stable(root, path.name), TTF.read_bytes())
            (root / "second").hardlink_to(path)
            with self.assertRaises(ValueError):
                wf.stable(root, path.name)
            (root / "link").symlink_to(path)
            with self.assertRaises(ValueError):
                wf.stable(root, "link")

    def test_symbol_raster(self):
        import freetype as ft
        face = ft.Face(str(TTF))
        face.select_charmap(ft.FT_ENCODING_MS_SYMBOL)
        slots = "0123456789Wabcdefghijklmnopqrstuvwxy"
        for size in range(9, 65):
            face.set_pixel_sizes(0, size)
            for ch in slots:
                code = 0xf000 + ord(ch)
                self.assertNotEqual(face.get_char_index(code), 0)
                face.load_char(code, ft.FT_LOAD_RENDER)
                self.assertTrue(any(face.glyph.bitmap.buffer), (size, ch))

    def test_missing_observation(self):
        from copy import deepcopy
        observation = dict(slots=dict.fromkeys("0123456789Wabcdefghijklmnopqrstuvwxy", True),
                           space=True, grips=True, captions=dict.fromkeys("012rs", True))
        wf.check_observations(observation, "13")
        for key in observation:
            broken = deepcopy(observation)
            if isinstance(broken[key], dict):
                del broken[key]["1"]
            else:
                del broken[key]
            with self.assertRaises(ValueError):
                wf.check_observations(broken, "13")
        observation["captions"]["r"] = False
        with self.assertRaises(ValueError):
            wf.check_observations(observation, "16")

    def test_grip_ridges(self):
        for size in (13, 16):
            light = {(x, y) for x in range(size) for y in range(size) if 2 * size - 2 - x - y in (2, 5, 8)}
            shadow = {(x, y) for x in range(size) for y in range(size) if 2 * size - 2 - x - y in (0, 1, 3, 4, 6, 7)}
            # Each ridge must be continuous all the way to the two outside edges.
            wf.check_ridges(light, shadow, size)
            light.remove((size - 5, size - 5))
            with self.assertRaisesRegex(ValueError, "ridge"):
                wf.check_ridges(light, shadow, size)

    def test_scale_and_baseline(self):
        for table, attribute in (("head", "unitsPerEm"), ("hhea", "ascent"), ("OS/2", "sTypoAscender")):
            with TTFont(TTF) as tt, TTFont(WEB) as web:
                setattr(web[table], attribute, 1024)
                with self.assertRaises(AssertionError):
                    self.check_web(tt, web)

    def test_sheet(self):
        source = (HOME / "source/sheet_molyb.py").read_text()
        self.assertIn("012rs", source)
        self.assertIn("xy", source)
