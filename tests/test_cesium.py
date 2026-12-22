"""Kerning, accents and figure styles of Cesium must reach Cyrillic text, and nothing else may move."""
import hashlib
import io
from itertools import product
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
import numpy as np
import uharfbuzz as hb
from test_calcium import shape, shaper

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "families/cesium/source")]
import cyrillic_post
from molybdenum import read

OLD = "tests/fixtures/cesium"
STYLES = "Regular", "Italic", "Bold", "BoldItalic"
FACES = list(product(STYLES, ("ttf", "woff2")))
LETTERS = {**cyrillic_post.CAP, **cyrillic_post.LOW}
CYRILLIC = "".join(map(chr, sorted(LETTERS)))
PUNCT = ".,:;!?)]}»«\"'-\u2013\u2014’”“‘"
GREEK = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆέΰ"
VOWELS = "аеєиіїоуыэюя"
COMPOSED = {"ї": "idieresisacute", "Ї": "Idieresisacute"}
FIGURES = "onum", "pnum", "zero"
CLEAR = 60  # Least room between the inks of a kerned pair, in units of 2048 to the em.


def font_at(key):
    return TTFont(io.BytesIO(read(ROOT, key, limit=2**21)))


def face_at(style, folder="ttf"):
    return font_at(f"families/cesium/fonts/{folder}/Cesium-{style}.{folder}")


def cyrillic(face, text, **features):
    """Shape with the script set to Cyrillic, so that figures and marks alone do not fall back to another script."""
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script, buf.language = "ltr", "Cyrl", "ru"
    hb.shape(face, buf, features)
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def advances(face, text, **features):
    return [glyph[1] for glyph in cyrillic(face, text, **features)]


def kerned_pairs(font):
    """What kerning does to every pair of Cyrillic letters, and of a Cyrillic letter and a sign."""
    face, found = shaper(font), {}
    signs = CYRILLIC + PUNCT
    for a in signs:
        text = " ".join(a + b for b in signs)
        on, off = (advances(face, text, kern=k)[::3] for k in (True, False))
        found.update({a + b: x - y for b, x, y in zip(signs, on, off, strict=True)
                      if x != y and (a in CYRILLIC or b in CYRILLIC)})
    return found


def script_lookups(font, table, script):
    """The lookups of each feature that a script offers by default."""
    t = font[table].table
    [found] = [r.Script.DefaultLangSys for r in t.ScriptList.ScriptRecord if r.ScriptTag == script]
    records = [t.FeatureList.FeatureRecord[i] for i in found.FeatureIndex]
    return [(r.FeatureTag, tuple(r.Feature.LookupListIndex)) for r in records]


def sides(glyphs, name):
    """The leftmost and the rightmost ink in each band of ten units."""
    pen, edges = DecomposingRecordingPen(glyphs), []
    glyphs[name].draw(pen)
    for step, points in pen.value:
        if step == "moveTo":
            here = first = points[0]
        elif step == "lineTo":
            edges.append((here, points[0]))
            here = points[0]
        elif step == "qCurveTo":
            if points[-1] is None:  # A contour without a point on the curve starts between two of its points.
                here = first = tuple((a + b) / 2 for a, b in zip(points[0], points[-2]))
                points = *points[:-1], here
            for middle, end in decomposeQuadraticSegment(points):
                start, last = here, here
                for t in np.linspace(0, 1, 9)[1:]:
                    here = tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(start, middle, end))
                    edges.append((last, here))
                    last = here
        elif step == "closePath":
            edges.append((here, first))
    heights = np.arange(-600, 2400, 10) + 0.5
    left, right = np.full(len(heights), 1e5), np.full(len(heights), -1e5)
    for (x0, y0), (x1, y1) in edges:
        if y0 != y1:
            cut = (heights > min(y0, y1)) & (heights <= max(y0, y1))
            x = x0 + (heights[cut] - y0) * (x1 - x0) / (y1 - y0)
            left[cut], right[cut] = np.minimum(left[cut], x), np.maximum(right[cut], x)
    return left, right


def released(font):
    """Digests of every outline and advance, also of glyphs without a character, and of shaped Latin and Greek text."""
    glyphs, drawn, digests = font.getGlyphSet(), hashlib.sha256(), []
    drawn.update(repr(sorted(font.getBestCmap().items())).encode())
    for name in font.getGlyphOrder():
        pen = DecomposingRecordingPen(glyphs)
        glyphs[name].draw(pen)
        drawn.update(repr((name, glyphs[name].width, pen.value)).encode())
    face, order = shaper(font), font.getGlyphOrder()
    latin = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,'-"
    pairs, greek = ("".join(a + b for a, b in product(letters, repeat=2)) for letters in (latin, GREEK))
    for sample in (pairs + " 1/2 0123456789 ffi fl Q\u0301 a\u0308 i\u0301 \u0131\u0301", greek):
        text = hashlib.sha256()
        for features in ({}, {"smcp": True}, {"onum": True, "tnum": True}, {"frac": True, "zero": True}, {"cpsp": True}):
            run = [(order[gid], *rest) for gid, *rest in shape(face, sample, "en", **features)]
            text.update(repr(run).encode())
        digests.append(text.hexdigest())
    return [drawn.hexdigest(), *digests]


class Cesium(unittest.TestCase):
    def kerning(self, font, wanted):
        """Exactly the released pairs act, with their released values, less those of the wrong model."""
        found = kerned_pairs(font)
        self.assertGreater(len(found), 500, "no Cyrillic kerning")
        self.assertEqual(found, {pair: value for pair, value in wanted.items() if not (pair[0] == "л" or pair[1] in "лљ")},
                         "pairs changed")

    def script(self, font):
        """The Cyrillic script reaches every lookup of the default script, with one record for each tag."""
        for table in ("GSUB", "GPOS"):
            own, default = script_lookups(font, table, "cyrl"), dict(script_lookups(font, table, "DFLT"))
            self.assertEqual(len(own), len(dict(own)), "tag twice")
            self.assertEqual(set(default) - set(dict(own)), set(), "features")
            for tag, lookups in default.items():
                self.assertLessEqual(set(lookups), set(dict(own).get(tag, ())), (tag, "lookups"))

    def styles(self, font):
        face, order = shaper(font), font.getGlyphOrder()
        self.assertGreater(sum(advances(face, "ГАЗ", cpsp=True)), sum(advances(face, "ГАЗ", cpsp=False)), "cpsp")
        gsub = font["GSUB"].table
        for tag in FIGURES:
            swap = {}
            for name, lookups in script_lookups(font, "GSUB", "DFLT"):
                for table in (t for i in lookups if name == tag for t in gsub.LookupList.Lookup[i].SubTable):
                    swap.update(getattr(table, "ExtSubTable", table).mapping)
            plain, styled = ([order[g[0]] for g in cyrillic(face, "Год 0123456789", **{tag: k})] for k in (False, True))
            self.assertEqual(styled, [swap.get(name, name) for name in plain], tag)
            self.assertNotEqual(styled, plain, tag)

    def stress(self, font):
        """An acute stands over each vowel where it stands over Latin x and H, measured along the slope, off the ink."""
        face, order, glyphs = shaper(font), font.getGlyphOrder(), font.getGlyphSet()
        slope = math.tan(math.radians(-font["post"].italicAngle))

        def ink(name):
            pen = BoundsPen(glyphs)
            glyphs[name].draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
            return pen.bounds

        def place(run):
            (base, advance, *_), (mark, width, x, y) = run
            self.assertEqual(width, 0, "stress mark")
            below, above = ink(order[base]), ink(order[mark])
            return (above[0] + above[2] - below[0] - below[2]) / 2 + advance + x - slope * y, above[1] + y - below[3]

        wanted = {small: place(shape(face, c + "\u0301", "en"))[0] for small, c in ((True, "x"), (False, "H"))}
        for c in VOWELS + VOWELS.upper() + "ё":
            run = cyrillic(face, c + "\u0301")
            if c == "і":
                self.assertEqual(order[run[0][0]], "dotlessi", (c, "stress mark"))
                self.assertEqual(run[0][1], font["hmtx"][font.getBestCmap()[ord(c)]][0], (c, "stress mark"))
            if c in COMPOSED:
                parts = []
                pen = DecomposingRecordingPen(glyphs)
                glyphs[COMPOSED[c]].draw(pen)
                for step in pen.value:
                    if step[0] == "moveTo":
                        parts.append(BoundsPen(glyphs))
                    getattr(TransformPen(parts[-1], (1, 0, -slope, 1, 0, 0)), step[0])(*step[1])
                parts = sorted((part.bounds for part in parts), key=lambda box: box[1])
                self.assertEqual(len(parts), 4, (c, "stress mark"))
                middle = (parts[-1][0] + parts[-1][2] - parts[0][0] - parts[0][2]) / 2
                self.assertAlmostEqual(middle, wanted[c.islower()], delta=25, msg=(c, "stress mark"))
                self.assertEqual([order[g[0]] for g in run], [COMPOSED[c]], (c, "stress mark"))
                self.assertEqual(run[0][1], font["hmtx"][font.getBestCmap()[ord(c)]][0], (c, "stress mark"))
                continue
            self.assertEqual(len(run), 2, (c, "stress mark"))
            middle, gap = place(run)
            self.assertAlmostEqual(middle, wanted[c.islower()], delta=25, msg=(c, "stress mark"))
            self.assertGreaterEqual(gap, 40, (c, "stress mark"))

    def clearance(self, font, pairs):
        """Kerning never brings two inks closer than CLEAR."""
        face, glyphs, cmap, seen = shaper(font), font.getGlyphSet(), font.getBestCmap(), {}
        for pair in pairs:
            if advances(face, pair, kern=True)[0] >= advances(face, pair, kern=False)[0]:
                continue
            for c in pair:
                if c not in seen:
                    seen[c] = sides(glyphs, cmap[ord(c)])
            right = np.maximum.reduce([np.roll(seen[pair[0]][1], shift) for shift in range(-3, 4)])
            room = (advances(face, pair, kern=True)[0] + seen[pair[1]][0] - right).min()
            self.assertGreaterEqual(room, CLEAR, (pair, "touches"))

    def pairs(self, style):
        return json.loads(read(ROOT, f"{OLD}/pairs.json", limit=2**20))[style]

    def test_all(self):
        baseline = json.loads(read(ROOT, f"{OLD}/released.json"))
        self.assertEqual(len(baseline), 8)
        for style, folder in FACES:
            with self.subTest(style=style, folder=folder), face_at(style, folder) as font:
                self.assertEqual(released(font), baseline[f"{folder}/{style}"])
                self.script(font)
                self.styles(font)
                self.stress(font)
                self.kerning(font, self.pairs(style))
                if folder == "ttf":
                    # A small letter before a capital does not occur in words.
                    self.clearance(font, [p for p in self.pairs(style) if not (p[0].islower() and p[1].isupper())])

    def test_released_control(self):
        data = read(ROOT, f"{OLD}/Cesium-Regular.ttf", limit=2**21)
        digests = json.loads(read(ROOT, f"{OLD}/digests.json"))
        self.assertEqual(digests.keys(), {"Cesium-Regular.ttf", "GUST-FONT-LICENSE.txt", "lppl.txt"})
        for name, digest in digests.items():
            self.assertEqual(hashlib.sha256(read(ROOT, f"{OLD}/{name}", limit=2**21)).hexdigest(), digest, name)
        with TTFont(io.BytesIO(data)) as old, face_at("Regular") as new:
            self.assertEqual(old["name"].getDebugName(5), "Version 2.001")
            with self.assertRaisesRegex(AssertionError, "no Cyrillic kerning"):
                self.kerning(old, self.pairs("Regular"))
            for check, message in ((self.script, "features"), (self.styles, "cpsp"), (self.stress, "stress mark")):
                with self.assertRaisesRegex(AssertionError, message):
                    check(old)
            # The features that the script had keep their glyphs in Cyrillic text.
            faces = [(shaper(f), f.getGlyphOrder()) for f in (old, new)]
            tags = [tag for tag, _ in script_lookups(old, "GSUB", "cyrl")]
            self.assertGreater(len(tags), 5)
            for tag in tags:
                before, after = ([order[g[0]] for g in cyrillic(face, CYRILLIC, **{tag: True})] for face, order in faces)
                self.assertEqual(after, before, tag)
            # Its unused pairs are the frozen ones. They also pushed A and л into each other, and its accents missed.
            cyrillic_post.script_features(old)
            self.assertEqual(kerned_pairs(old), self.pairs("Regular"))
            with self.assertRaisesRegex(AssertionError, "touches"):
                self.clearance(old, ["Ал"])
            with self.assertRaisesRegex(AssertionError, "stress mark"):
                self.stress(old)

    def test_planted_faults(self):
        wanted = self.pairs("Regular")
        with face_at("Regular") as font:
            lookup = font["GPOS"].table.LookupList.Lookup[-1]
            lookup.SubTable, lookup.SubTableCount = lookup.SubTable[:0], 0
            with self.assertRaisesRegex(AssertionError, "no Cyrillic kerning"):
                self.kerning(font, wanted)
        with patch.dict(cyrillic_post.CAP, {ord("Г"): "  "}), face_at("Regular") as font:
            # The recipe itself without the model of one letter.
            lookups = font["GPOS"].table.LookupList
            old = len(lookups.Lookup) - 1
            lookups.Lookup[old].SubTable, lookups.Lookup[old].SubTableCount = lookups.Lookup[old].SubTable[:0], 0
            cyrillic_post.kerning(font)
            with self.assertRaisesRegex(AssertionError, "pairs changed"):
                self.kerning(font, wanted)
        for table, tag in (("GPOS", "kern"), ("GPOS", "mark"), ("GPOS", "cpsp"), ("GPOS", "size"), *(("GSUB", tag) for tag in FIGURES)):
            with self.subTest(tag=tag), face_at("Regular") as font:
                t = font[table].table
                [lang] = [r.Script.DefaultLangSys for r in t.ScriptList.ScriptRecord if r.ScriptTag == "cyrl"]
                lang.FeatureIndex = [i for i in lang.FeatureIndex if t.FeatureList.FeatureRecord[i].FeatureTag != tag]
                lang.FeatureCount = len(lang.FeatureIndex)
                with self.assertRaisesRegex(AssertionError, "features"):
                    self.script(font)
                if tag == "size":
                    continue  # It has no lookup, so no text changes.
                with self.assertRaisesRegex(AssertionError, "no Cyrillic kerning|stress mark|" + tag):
                    self.styles(font)
                    self.stress(font)
                    self.kerning(font, wanted)
        with face_at("Regular") as font:
            [lang] = [r.Script.DefaultLangSys for r in font["GSUB"].table.ScriptList.ScriptRecord if r.ScriptTag == "cyrl"]
            lang.FeatureIndex.append(lang.FeatureIndex[0])
            with self.assertRaisesRegex(AssertionError, "tag twice"):
                self.script(font)
        for change, changed in ((self.move_point, [0]), (self.move_alternate, [0]), (self.move_advance, [0, 1]),
                                (self.drop_latin, [1]), (self.move_greek, [2])):
            with self.subTest(change=change.__name__), face_at("Regular") as font:
                before = released(font)
                change(font)
                self.assertEqual([i for i, (x, y) in enumerate(zip(released(font), before)) if x != y], changed)

    def move_point(self, font):
        points = font["glyf"]["H"].coordinates
        points[0] = points[0][0] + 1, points[0][1]

    def drop_latin(self, font):
        lookup = font["GPOS"].table.LookupList.Lookup[0]
        lookup.SubTable, lookup.SubTableCount = lookup.SubTable[:0], 0

    def move_advance(self, font):
        width, left = font["hmtx"]["H"]
        font["hmtx"]["H"] = width + 1, left

    def move_alternate(self, font):
        points = font["glyf"]["threequartersemdash"].coordinates
        points[0] = points[0][0] + 1, points[0][1]

    def move_greek(self, font):
        """The release kerns no Greek pair, so let the last kerning lookup move one."""
        cmap, value = font.getBestCmap(), buildValue({"XAdvance": -1})
        lookup = font["GPOS"].table.LookupList.Lookup[-1]
        pairs = {(cmap[ord("Γ")], cmap[ord("Α")]): (value, None)}
        lookup.SubTable = [*buildPairPosGlyphs(pairs, font.getReverseGlyphMap()), *lookup.SubTable]
        lookup.SubTableCount = len(lookup.SubTable)


if __name__ == "__main__":
    unittest.main()
