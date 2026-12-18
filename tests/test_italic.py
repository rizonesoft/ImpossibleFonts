"""Selenium UI drawn italics and the complete 1.103 advance contract."""
import hashlib
import io
import json
import string
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import freetype as ft
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen

from test_cyrillic import drawing, face, FONTS, shape, TTFont


LETTERS = "efkvwxyz"
DEPENDENTS = "æœęéèêëēėěķẁẃŵẅýÿŷỳźżžªº"
PAIRS = sorted({p for c in LETTERS for d in string.ascii_letters + ".,:;!?“”‘’()"
                for p in (c + d, d + c)})


def geometry(font):
    pen = RecordingPen()
    for c in LETTERS + DEPENDENTS:
        font.draw_glyph_with_pen(font.get_nominal_glyph(ord(c)), pen)
    return pen.value


def positions(font, **features):
    records = []
    for text in PAIRS + ["ffi", "ffl", "e\u0301", "k\u0327", "w\u0302", "y\u0308", "z\u030c"]:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, features)
        records.append([(g.codepoint, p.x_advance, p.x_offset, p.y_offset)
                        for g, p in zip(buf.glyph_infos, buf.glyph_positions)])
    return records


def islands(bitmap):
    """Count connected strokes on the 200 px proof, including diagonal edges."""
    ink = {(i % bitmap.pitch, i // bitmap.pitch) for i, alpha in enumerate(bitmap.buffer) if alpha >= 128}
    count = 0
    while ink:
        count += 1
        todo = [ink.pop()]
        while todo:
            x, y = todo.pop()
            for i in range(x - 1, x + 2):
                for j in range(y - 1, y + 2):
                    if (i, j) in ink:
                        ink.remove((i, j))
                        todo.append((i, j))
    return count


def offset(f, c):
    pen = RecordingPen()
    f.draw_glyph_with_pen(f.get_nominal_glyph(ord(c)), pen)
    boxes = []
    for op, args in pen.value:
        if op == "moveTo":
            curve = BoundsPen(None)
        getattr(curve, op)(*args)
        if op == "closePath":
            boxes.append(curve.bounds)
    line, *body = sorted(boxes, key=lambda b: b[1])
    assert line[3] < min(b[1] for b in body)
    return (line[0] + line[2] - min(b[0] for b in body) - max(b[2] for b in body)) / 2


def digest(value):
    return hashlib.sha256(json.dumps(value).encode()).hexdigest()


def advances(font, codes):
    return digest([(cp, font.get_glyph_h_advance(font.get_nominal_glyph(cp))) for cp in sorted(codes)])


class Italic(unittest.TestCase):
    def test_faces(self):
        old = json.loads(Path(__file__).with_name("selenium_1103.json").read_text())
        self.assertEqual(len(old), 20)
        for key, expected in old.items():
            style, weight = key.split("@")
            for ext in ("ttf", "woff2"):
                path, = FONTS.glob(f"*/{style}.{ext}")
                with TTFont(path) as tt:
                    font = face(tt)
                    if int(weight):
                        font.set_variations({"wght": int(weight)})
                    codes = tt.getBestCmap()
                    with self.subTest(key=key, ext=ext):
                        self.assertEqual(len(codes), 578)
                        self.assertEqual(advances(font, codes), expected["advances"])
                    if "Italic" in style:
                        for c in "efkvwxyz":
                            with self.subTest(key=key, ext=ext, letter=c):
                                gid = font.get_nominal_glyph(ord(c))
                                self.assertNotEqual(digest(drawing(font, gid)), expected["old"][c])
                        for text in ("fi", "fl", "ff", "ffi", "ffl"):
                            self.assertEqual([g for g, _ in shape(font, text, "")],
                                             [font.get_nominal_glyph(ord(c)) for c in text])
                        for c in "ªº":
                            with self.subTest(key=key, ext=ext, ordinal=c):
                                self.assertLess(abs(offset(font, c)), 1)
                    with self.subTest(key=key, ext=ext, version=True):
                        self.assertAlmostEqual(tt["head"].fontRevision, 1.104, places=3)

    def test_proof(self):
        import ramp
        import rebuild
        root = FONTS.parents[2]
        bases = json.loads((root / "pack/bases.json").read_text())["selenium-ui"]
        item, = [row for row in bases if row["name"] == "SourceSans3-Italic[wght].ttf"]
        self.assertEqual(item["sha256"], ramp.SOURCE_ITALIC)
        source = root / "build/bases" / item["sha256"]
        with tempfile.TemporaryDirectory() as tmp:
            if not source.exists():
                source = rebuild.base(Path(tmp), item, root)
            result = ramp.italic(root / "system", source)
            review = root / "docs/reviews/02-fonts/italic"
            for name in ("roles.png", "regional.png", "italic.csv"):
                self.assertEqual(result[name], (review / name).read_bytes())
            with patch.object(ramp, "SILICON_ITALIC", "0" * 64), self.assertRaisesRegex(ValueError, "wrong reference"):
                ramp.italic(root / "system", source)
            with patch.object(ramp, "ROOT", Path(tmp)), self.assertRaisesRegex(ValueError, "OFL.txt"):
                ramp.italic(root / "system", source)
        self.assertTrue(result["roles.png"].startswith(b"\x89PNG"))
        self.assertEqual(len(result["italic.csv"].splitlines()), 9)
        with self.assertRaises(ValueError):
            ramp.regional(ramp.selenium_faces(FONTS.parents[2] / "system")["Regular"], "sr")

    def test_stems(self):
        # Below the crossbar, f should carry the same weight as the adjacent l.
        import ramp
        for path in FONTS.glob("ttf/*Italic.ttf"):
            face = ramp.Face(path.read_bytes())

            def thickness(c):
                (_, _, top, *_), mask = face.draw(c, 256)
                row = -top - 35
                return sum(mask.crop((0, row, mask.width, row + 1)).tobytes()) / 255

            with self.subTest(path=path.name):
                self.assertAlmostEqual(thickness("f"), thickness("l"), delta=1)

    def test_reviewed_forms(self):
        approved = json.loads(Path(__file__).with_name("selenium_1104.json").read_text())
        self.assertEqual(len(approved), 14)
        for key, expected in approved.items():
            style, weight = key.split("@")
            for ext in ("ttf", "woff2"):
                path, = FONTS.glob(f"*/{style}.{ext}")
                with self.subTest(path=path, weight=weight), TTFont(path) as tt:
                    font = face(tt)
                    if int(weight):
                        font.set_variations({"wght": int(weight)})
                    self.assertEqual(digest(geometry(font)), expected["geometry"])
                    self.assertEqual(digest(positions(font)), expected["positions"])
                    stream = io.BytesIO()
                    tt.save(stream)
                    stream.seek(0)
                    render = ft.Face(stream)
                    if int(weight):
                        render.set_var_design_coords([int(weight)])
                    render.set_pixel_sizes(0, 200)
                    for c in LETTERS + DEPENDENTS:
                        render.load_char(c, ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_HINTING | ft.FT_LOAD_NO_BITMAP)
                        self.assertTrue(any(render.glyph.bitmap.buffer), c)
                        if c in "æœ":
                            self.assertEqual(islands(render.glyph.bitmap), 1, c)

    def test_spacing(self):
        import ramp
        for size, _, style in ramp.ROLES.values():
            name = ("Italic" if style == "Regular" else style + "Italic")
            f = ramp.Face((FONTS / "ttf" / f"SeleniumUI-{name}.ttf").read_bytes())
            ink = {}
            for c in set("".join(PAIRS)):
                (_, lsb, top, *_), mask = f.draw(c, size)
                ink[c] = {(x + lsb, y + top) for y in range(mask.height) for x in range(mask.width)
                          if mask.getpixel((x, y)) >= 128}
            for text in PAIRS + ["ffi", "ffl"]:
                buf = hb.Buffer()
                buf.add_str(text)
                buf.guess_segment_properties()
                hb.shape(f.font, buf)
                self.check_run(f.font, text, ink, buf)
            collision = hb.Buffer()
            collision.add_str("ee")
            collision.guess_segment_properties()
            hb.shape(f.font, collision)
            with self.assertRaisesRegex(AssertionError, "collision"):
                self.check_run(f.font, "ee", ink, collision, collapse=True)

    def check_run(self, font, text, ink, buf, collapse=False):
        pen = 0
        occupied = set()
        for c, glyph, pos in zip(text, buf.glyph_infos, buf.glyph_positions, strict=True):
            self.assertEqual(glyph.codepoint, font.get_nominal_glyph(ord(c)))
            dx = round((pen + pos.x_offset) / 64)
            dy = -round(pos.y_offset / 64)
            current = {(x + dx, y + dy) for x, y in ink[c]}
            self.assertTrue(occupied.isdisjoint(current), f"collision in {text} at {font.scale}")
            occupied.update(current)
            if not collapse:
                pen += pos.x_advance

    def test_negative_controls(self):
        path = FONTS / "ttf/SeleniumUI-Italic.ttf"
        with TTFont(path) as tt:
            font = face(tt)
            codes = tt.getBestCmap()
            expected = advances(font, codes)
            self.assertNotEqual(expected, advances(font, set(codes) - {ord("ę")}))
            original = digest(geometry(font))
            spaced = digest(positions(font))
            self.assertNotEqual(spaced, digest(positions(font, kern=False)))
            wide = positions(font)
            wide[0][0] = (wide[0][0][0], 4096, 0, 0)
            self.assertNotEqual(spaced, digest(wide))
            glyphs = tt["glyf"]
            glyphs["e"], glyphs["k"] = glyphs["k"], glyphs["e"]
            self.assertNotEqual(original, digest(geometry(face(tt))))
            glyphs["e"], glyphs["k"] = glyphs["k"], glyphs["e"]
            glyphs["e"].coordinates.transform(((1, 0), (0.1763, 1)))
            self.assertNotEqual(original, digest(geometry(face(tt))))
        with TTFont(path) as tt:
            tt["glyf"]["eacute"] = tt["glyf"]["e"]
            self.assertNotEqual(original, digest(geometry(face(tt))))
        with TTFont(path) as tt:
            name = tt.getBestCmap()[0x0301]
            w, lsb = tt["hmtx"][name]
            tt["hmtx"][name] = w + 1, lsb
            self.assertNotEqual(expected, advances(face(tt), tt.getBestCmap()))

    def test_delivery(self):
        root = FONTS.parents[2]
        family = FONTS.parent
        resources = list(FONTS.glob("*/*"))
        self.assertEqual(len(resources), 24)
        for path in resources:
            italic = "Italic" in path.name
            variable = "Variable" in path.name
            postscript = path.stem
            if variable:
                postscript = "SeleniumUIVariable-" + ("Italic" if italic else "Regular")
            with TTFont(path) as tt:
                self.assertEqual(tt["name"].getDebugName(3), "1.104;RZNT;" + postscript)
                self.assertEqual(tt["name"].getDebugName(5), "Version 1.104")
                self.assertEqual(tt["name"].getDebugName(6), postscript)
                self.assertEqual(bool(tt["OS/2"].fsSelection & 1), italic)
                self.assertEqual("fvar" in tt, variable)
            if variable and path.suffix == ".woff2":
                for folder in (family / "specimen", root / "site/selenium-ui"):
                    self.assertEqual(path.read_bytes(), (folder / "fonts" / path.name).read_bytes())
                    self.assertIn(path.name, (folder / "index.html").read_text())
            if not variable and path.suffix == ".ttf":
                self.assertEqual(path.read_bytes(), (root / "system" / path.name).read_bytes())
