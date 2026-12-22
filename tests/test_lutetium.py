"""Lutetium Mono: a combining accent stands over its letter in the obliques as it does in the uprights."""

import io
import math
import subprocess
import unicodedata
import unittest
from itertools import product
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "61cf14b860d38899ea4bab78914fc1453fda1610"  # It holds version 1.002.
FONTS = Path(__file__).resolve().parents[1] / "families/lutetium-mono/fonts"
PAIRS = {"": "Oblique", "Bold": "BoldOblique"}
CASES = {"latn": "nqxXKgwijbl7", "cyrl": "\u044b\u044d\u044e\u042f\u0436\u0416\u0456\u0458", "grek": "\u03b2\u03b8\u03c8\u03a9"}


def carriers(font):
    """The letters and marks that the upright's Latin mark lookups join."""
    table, found = font["GPOS"].table, []
    script, = [r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == "latn"]
    for i in script.DefaultLangSys.FeatureIndex:
        record = table.FeatureList.FeatureRecord[i]
        for number in record.Feature.LookupListIndex if record.FeatureTag == "mark" else ():
            for sub in table.LookupList.Lookup[number].SubTable:
                if hasattr(sub, "BaseCoverage"):
                    found.append((set(sub.BaseCoverage.glyphs), set(sub.MarkCoverage.glyphs)))
                else:  # This one takes the cell of the accent away.
                    found.append((set(sub.Coverage.glyphs), {sub.Value.XAdvance}))
    return found


def place(face, text, script, language=None, lean=0):
    """Each glyph with its advance, its offset and the middle of its outline, which is set upright first."""
    font, data = face
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.script, buffer.direction = script, "ltr"
    if language:
        buffer.language = language
    hb.shape(font, buffer)
    result = []
    for info, p in zip(buffer.glyph_infos, buffer.glyph_positions):
        points = data["glyf"][data.getGlyphName(info.codepoint)].getCoordinates(data["glyf"])[0]
        across = [x - lean * y for x, y in points]
        result.append((p.x_advance, p.x_offset + lean * -p.y_offset, p.y_offset, (min(across) + max(across)) / 2))
    return result


def gap(letter, mark, cell):
    """How far the middle of the accent is from the middle of its letter."""
    return cell + mark[1] + mark[3] - letter[3]


def reached(font):
    """The features that text of each Western script gets by itself or in a language, as a shaper finds them."""
    result = {}
    for tag in ("GSUB", "GPOS"):
        table = font[tag].table
        scripts = {r.ScriptTag: r.Script for r in table.ScriptList.ScriptRecord}
        for name in ("latn", "grek", "cyrl", "armn", "geor"):
            script = scripts.get(name, scripts.get("DFLT"))
            systems = {"": script.DefaultLangSys, **{r.LangSysTag: r.LangSys for r in script.LangSysRecord}} if script else {"": None}
            for language, system in systems.items():
                result[tag, name, language] = {table.FeatureList.FeatureRecord[i].FeatureTag for i in system.FeatureIndex} if system else set()
    return result


def ordered(font):
    """A browser refuses a font whose coverage is not in glyph order."""
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            for name in ("Coverage", "MarkCoverage", "BaseCoverage"):
                ids = [font.getGlyphID(g) for g in getattr(getattr(sub, name, None), "glyphs", ())]
                if ids != sorted(ids):
                    return False
    return True


def faults(upright, oblique):
    """Each text whose accent does not stand in the oblique as in the upright. Both are open fonts."""
    faces, found = [], []
    for font in (upright, oblique):
        font.flavor, raw = None, io.BytesIO()
        font.save(raw)
        faces.append((hb.Font(hb.Face(raw.getvalue())), TTFont(io.BytesIO(raw.getvalue()))))
    lean, cell = math.tan(math.radians(-oblique["post"].italicAngle)), upright["hmtx"]["n"][0]
    for script, letters in CASES.items():
        for language in (None, {"latn": "ro", "cyrl": "sr"}.get(script)):
            for letter, mark in product(letters, "\u0301\u0308\u0302\u030c\u0304\u0312\u0323\u0327\u0328\u0338\u0361"):
                one, two = (place(face, letter + mark, script, language, angle) for face, angle in zip(faces, (0, lean)))
                if len(one) != len(two):
                    found.append((letter + mark, "another number of glyphs"))
                elif len(one) == 2:  # Otherwise the font has the finished letter.
                    if two[1][0]:
                        found.append((letter + mark, "a cell of its own"))
                    if two[1][2] != one[1][2]:
                        found.append((letter + mark, "another height"))
                    far = abs(gap(*two, cell) - gap(*one, cell))
                    if far > 45:
                        found.append((letter + mark, "another place"))
    return found


def pairs():
    for upright, oblique in PAIRS.items():
        for folder in ("ttf", "woff2"):
            yield [FONTS / folder / f"LutetiumMono-{style or 'Regular'}.{folder}" for style in (upright, oblique)]


class Accents(unittest.TestCase):
    def test_obliques(self):
        for upright, oblique in pairs():
            with self.subTest(font=oblique.name), TTFont(upright) as a, TTFont(oblique) as b:
                self.assertTrue(ordered(a) and ordered(b))
                # Every letter that carries an accent in the upright carries it in the oblique, if both have it.
                own = set(b.getGlyphOrder())
                for before, after in zip(carriers(a), carriers(b), strict=True):
                    self.assertEqual(before[0] & own, after[0] & set(a.getGlyphOrder()))
                    self.assertEqual({x for x in before[1] if not isinstance(x, str) or x in own}, after[1])
                self.assertEqual(faults(a, b), [])

    def test_every_base(self):
        """An accent after any character that fills a cell stands in that cell, in every script and writing direction."""
        for path in sorted(FONTS.glob("*/*.*")):
            with TTFont(path) as font:
                font.flavor, raw = None, io.BytesIO()
                font.save(raw)
                shaper, cmap, glyf = hb.Font(hb.Face(raw.getvalue())), font.getBestCmap(), font["glyf"]
                cell, lean = font["hmtx"]["n"][0], math.tan(math.radians(-font["post"].italicAngle))
                chars = [chr(cp) for cp in cmap if unicodedata.category(chr(cp))[0] not in "MC"]
                self.assertEqual(len(chars) + sum(unicodedata.category(chr(cp))[0] in "MC" for cp in cmap), len(cmap))
                lost = []
                for char, mark in product(chars, "\u0301\u033d\u0323\u0332"):
                    buffer = hb.Buffer()
                    buffer.add_str(char + mark)
                    buffer.guess_segment_properties()
                    hb.shape(shaper, buffer)
                    if len(buffer.glyph_infos) == 1:
                        continue
                    back = buffer.direction == "rtl"  # Then the accent comes first, from the left edge of its letter.
                    at, info = (glyphs[0 if back else -1] for glyphs in (buffer.glyph_positions, buffer.glyph_infos))
                    accent = glyf[font.getGlyphName(info.codepoint)]
                    pen = 0 if back else sum(one.x_advance for one in buffer.glyph_positions)
                    across = pen + at.x_offset + (accent.xMin + accent.xMax) / 2
                    across -= lean * (at.y_offset + (accent.yMin + accent.yMax) / 2) if mark != "\u0332" else 0
                    if at.x_advance or not 0 < across < cell or (
                            unicodedata.category(char) == "So" and not -1000 < accent.yMin + at.y_offset < accent.yMax + at.y_offset < 2230):
                        lost.append(f"{ord(char):04X} {ord(mark):04X}")
                with self.subTest(font=path.name):
                    self.assertEqual((len(lost), lost[:12]), (0, []))

    def test_every_glyph(self):
        """Each script of the font finds a place on every glyph that fills a cell, joined letters and ligatures too."""
        for path in sorted(FONTS.glob("*/*.*")):
            with self.subTest(font=path.name), TTFont(path) as font:
                table, cmap, cell = font["GPOS"].table, font.getBestCmap(), font["hmtx"]["n"][0]
                marks = {cmap[cp] for cp in cmap if unicodedata.category(chr(cp))[0] in "MC"}
                marks |= {g for g, kind in font["GDEF"].table.GlyphClassDef.classDefs.items() if kind == 3} | {".notdef"}
                bases = {g for g in font.getGlyphOrder() if font["hmtx"][g][0] == cell} - marks
                for script in table.ScriptList.ScriptRecord:
                    for system in [script.Script.DefaultLangSys] + [one.LangSys for one in script.Script.LangSysRecord]:
                        if system is None:
                            continue
                        found, = [r.Feature for i in system.FeatureIndex if (r := table.FeatureList.FeatureRecord[i]).FeatureTag == "mark"]
                        covered = [set(sub.BaseCoverage.glyphs) for n in found.LookupListIndex for sub in table.LookupList.Lookup[n].SubTable
                                   if hasattr(sub, "BaseCoverage") and cmap[0x332] in sub.MarkCoverage.glyphs]
                        self.assertEqual(sorted(bases - set().union(*covered))[:12], [], script.ScriptTag)

    def test_every_accent(self):
        """In every file an accent stays in the cell of its letter, over the top or under the foot of it."""
        marks = {"over": "\u0301\u0308\u0304\u0307\u030a\u033d", "under": "\u0323\u0325\u0327\u0331", "through": "\u0335\u0338\u0332\u0333"}
        letters = {"latn": "abdghijklnoqtxAHK\u01dd\u025b\u02737&+", "grek": "\u03b1\u03b2\u03c8\u03a9\u03a8",
                   "cyrl": "\u0436\u0416\u044f\u042f\u0444\u0456\u0458"}
        for path in sorted(FONTS.glob("*/*.*")):
            with self.subTest(font=path.name), TTFont(path) as font:
                font.flavor, raw = None, io.BytesIO()
                font.save(raw)
                shaper = hb.Font(hb.Face(raw.getvalue()))
                glyf, cell, top = font["glyf"], font["hmtx"]["n"][0], font["glyf"]["x"].yMax
                lean = math.tan(math.radians(-font["post"].italicAngle))
                for script, text in letters.items():
                    for kind, letter, mark in ((k, x, m) for k in marks for x in text for m in marks[k]):
                        buffer = hb.Buffer()
                        buffer.add_str(letter + mark)
                        buffer.script, buffer.direction = script, "ltr"
                        hb.shape(shaper, buffer)
                        info, at = buffer.glyph_infos, buffer.glyph_positions
                        if len(info) == 1:
                            continue
                        base, accent = (glyf[font.getGlyphName(one.codepoint)] for one in info)
                        across = cell + at[1].x_offset + (accent.xMin + accent.xMax) / 2
                        across -= lean * (at[1].y_offset + (accent.yMin + accent.yMax) / 2) if mark not in "\u0332\u0333" else 0
                        with self.subTest(text=letter + mark):
                            self.assertEqual([one.x_advance for one in at], [cell, 0])
                            self.assertLess(abs(across - cell / 2), cell / 2, "beside the letter")
                            if kind == "over":
                                self.assertGreaterEqual(accent.yMin + at[1].y_offset, max(base.yMax, top) - 60, "in the letter")
                            elif kind == "under" and mark != "\u0327":
                                self.assertLessEqual(accent.yMax + at[1].y_offset, min(base.yMin, 0) + 70, "in the letter")
                            elif mark in "\u0332\u0333":
                                self.assertLessEqual(max(abs(at[1].x_offset + cell), abs(at[1].y_offset)), 1, "a broken underline")
                for word in "\u1ebf\u1ed7\u1ea8":  # Vietnamese keeps the letter with its first accent.
                    buffer = hb.Buffer()
                    buffer.add_str(word)
                    buffer.guess_segment_properties()
                    hb.shape(shaper, buffer)
                    if len(buffer.glyph_infos) == 2:
                        base, accent = (glyf[font.getGlyphName(one.codepoint)] for one in buffer.glyph_infos)
                        self.assertGreaterEqual(accent.yMin + buffer.glyph_positions[1].y_offset, base.yMax - 60, word)
                for two in ("t\u0361s", "d\u0361z"):
                    buffer = hb.Buffer()
                    buffer.add_str(two)
                    buffer.guess_segment_properties()
                    hb.shape(shaper, buffer)
                    self.assertEqual([p.x_advance for p in buffer.glyph_positions], [cell, 0, cell])
                    self.assertLess(buffer.glyph_positions[1].x_offset, -cell / 5)

    def test_planted_faults(self):
        def lookups(font, kind):
            return [sub for one in font["GPOS"].table.LookupList.Lookup if one.LookupType == kind for sub in one.SubTable]

        def moved(font):
            for sub in lookups(font, 4):
                for record in sub.MarkArray.MarkRecord:
                    record.MarkAnchor.XCoordinate += 100

        def wide(font):
            for sub in lookups(font, 1):
                for value in [sub.Value] if sub.Format == 1 else sub.Value:
                    value.XAdvance = 0
            classes = font["GDEF"].table.GlyphClassDef.classDefs  # A shaper closes the cell of a known accent too.
            for glyph in [g for g, kind in classes.items() if kind == 3]:
                del classes[glyph]

        for upright, oblique in pairs():
            for plant, fault in ((moved, "another place"), (wide, "a cell of its own")):
                with self.subTest(font=oblique.name, fault=fault), TTFont(upright) as a, TTFont(oblique) as b:
                    plant(b)
                    self.assertIn(fault, {kind for _, kind in faults(a, b)})
            with self.subTest(font=oblique.name, fault="order"), TTFont(oblique) as b:
                lookups(b, 4)[0].BaseCoverage.glyphs.reverse()
                self.assertFalse(ordered(b))

    def test_released_characters(self):
        """Characters, advances and spacing stay. An outline moves by one unit at most, where the font got accents."""
        for style in ("Regular", "Bold", "Oblique", "BoldOblique"):
            key = f"families/lutetium-mono/fonts/ttf/LutetiumMono-{style}.ttf"
            old = subprocess.check_output(["git", "cat-file", "blob", f"{RELEASE}:{key}"], cwd=ROOT)
            new = (ROOT / key).read_bytes()
            with self.subTest(style=style), TTFont(io.BytesIO(old)) as a, TTFont(io.BytesIO(new)) as b:
                self.assertEqual([font["name"].getDebugName(5) for font in (a, b)], ["Version 1.002", "Version 1.003"])
                self.assertEqual(*({key: tags - {"mark", "ccmp"} for key, tags in reached(font).items()} for font in (a, b)))
                cmap = a.getBestCmap()
                self.assertEqual(cmap, b.getBestCmap())
                self.assertEqual([a["hmtx"][g][0] for g in a.getGlyphOrder()], [b["hmtx"][g][0] for g in a.getGlyphOrder()])
                for name in a.getGlyphOrder():
                    pens = [DecomposingRecordingPen(font.getGlyphSet()) for font in (a, b)]
                    for font, pen in zip((a, b), pens):
                        font.getGlyphSet()[name].draw(pen)
                    one, two = (pen.value for pen in pens)
                    self.assertEqual([op for op, _ in one], [op for op, _ in two], name)
                    points = [[p for _, args in value for p in args if p] for value in (one, two)]
                    far = max((max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in zip(*points, strict=True)), default=0)
                    self.assertLessEqual(far, 1, name)
                plain = [chr(c) for c in cmap if 0x20 < c < 0x530 and unicodedata.category(chr(c))[0] != "M"][:350]
                text = " ".join(x + y for x, y in product(plain, repeat=2))
                runs = []
                for data in (old, new):
                    buffer = hb.Buffer()
                    buffer.add_str(text)
                    buffer.guess_segment_properties()
                    hb.shape(hb.Font(hb.Face(data)), buffer)
                    runs.append([(i.codepoint, p.x_advance, p.x_offset) for i, p in
                                 zip(buffer.glyph_infos, buffer.glyph_positions)])
                self.assertEqual(*runs)


if __name__ == "__main__":
    unittest.main()
