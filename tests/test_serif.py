"""Coverage, drawing, spacing and preservation checks for the Cyrillic of Platinum, Boron and Cerium."""
import hashlib
import html
import io
from itertools import product
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
import unittest

from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
import numpy as np
from test_calcium import CYRILLIC, shape, shaper

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from molybdenum import read

OLD = "tests/fixtures/serif"
STYLES = "Regular", "Italic", "Bold", "BoldItalic"
DONORS = {
    "platinum": ("P052-Roman", "P052-Italic", "P052-Bold", "P052-BoldItalic"),
    "boron": ("URWBookman-Light", "URWBookman-LightItalic", "URWBookman-Demi", "URWBookman-DemiItalic"),
    "cerium": ("C059-Roman", "C059-Italic", "C059-Bold", "C059-BdIta"),
}
CREDIT = {"platinum": "P052", "boron": "URW Bookman", "cerium": "C059"}
# Code page bits: 1251 in all three, and the DOS pages 866 and 855 where the family has their box drawing too.
PAGES = {"platinum": {2}, "boron": {2, 49, 57}, "cerium": {2, 49, 57}}
LANGUAGES = "ru", "uk", "be", "bg", "sr", "mk"
FACES = [(slug, style, folder) for slug in DONORS for style in STYLES for folder in ("ttf", "woff2")]
UPM = 2048
REVIEW = "No native reader has reviewed the Cyrillic letters."


def font_at(key):
    return TTFont(io.BytesIO(read(ROOT, key, limit=2**21)))


def face_at(slug, style, folder="ttf"):
    return font_at(f"families/{slug}/fonts/{folder}/{slug.title()}-{style}.{folder}")


def donor_at(slug, style):
    return font_at(f"families/{slug}/source/base/{DONORS[slug][STYLES.index(style)]}.otf")


def recorded(glyphs, name):
    """The contours of a letter, each a list of pen steps."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    result = []
    for step in pen.value:
        if step[0] == "moveTo":
            result.append([])
        result[-1].append(step)
    return result


def traced(contours, step):
    """Points along the outline, at most about one step apart."""
    result = []
    for contour in contours:
        first = here = contour[0][1][0]
        for op, args in contour[1:]:
            segments = decomposeQuadraticSegment(args) if op == "qCurveTo" else [args or (first,)]
            for points in segments:
                corners = np.array((here, *points), dtype=float)
                degree = len(corners) - 1
                length = degree * np.hypot(*np.diff(corners, axis=0).T).max()  # No faster than this along the curve.
                t = np.arange(0, 1, 1 / max(2, math.ceil(length / step)))[:, None]
                result.append(sum(math.comb(degree, i) * (1 - t) ** (degree - i) * t**i * corner
                                  for i, corner in enumerate(corners)))
                here = points[-1]
    return np.concatenate(result)


def box(points):
    return *points.min(axis=0), *points.max(axis=0)


def strokes(contours, heights):
    """Widths of the ink along each horizontal line, from left to right."""
    rings = [traced([contour], 4) for contour in contours]
    a, b = np.concatenate(rings), np.concatenate([np.roll(ring, -1, axis=0) for ring in rings])
    result = []
    for height in heights:
        cut = (a[:, 1] > height) != (b[:, 1] > height)
        (x0, y0), (x1, y1) = a[cut].T, b[cut].T
        x, turn = x0 + (height - y0) * (x1 - x0) / (y1 - y0), np.sign(y1 - y0)
        order = np.argsort(x, kind="stable")
        winding = np.cumsum(turn[order])
        ends = np.flatnonzero(winding == 0)
        result.append(x[order][ends] - x[order][np.concatenate([[0], ends[:-1] + 1])])
    return result


def apart(a, b, limit):
    """Whether a point of either outline lies further than the limit from every point of the other."""
    gaps = (a[:, None, 0] - b[None, :, 0]) ** 2 + (a[:, None, 1] - b[None, :, 1]) ** 2
    return max(gaps.min(axis=0).max(), gaps.min(axis=1).max()) > limit**2


def rings(donor, c):
    """The contours of the donor's drawing. U+045D is the donor's U+0438 under the grave of its U+045D."""
    glyphs, cmap = donor.getGlyphSet(), donor.getBestCmap()
    parts = [traced([part], 4) for part in recorded(glyphs, cmap[ord(c)])]
    if c != "ѝ":
        return parts
    base = [traced([part], 4) for part in recorded(glyphs, cmap[ord("и")])]
    left, _, right, top = box(np.concatenate(base))
    [mark] = [part for part in parts if box(part)[1] > top]
    body = box(np.concatenate([part for part in parts if part is not mark]))
    return [*base, mark + ((left + right - body[0] - body[2]) / 2, 0)]


def given(donor, c):
    return np.concatenate(rings(donor, c))


def boxed(donor, c, points, top, bottom):
    """The donor's letter as it must stand in our line box, in units of the donor.

    What lies below the baseline shortens to the box. An accent that passes the box moves down into it, by three
    quarters of its distance from the letter at most, and then flattens. Both follow the slope of an italic."""
    points, slope = points.copy(), math.tan(math.radians(-donor["post"].italicAngle))
    before, low, high = points[:, 1].copy(), points[:, 1].min(), points[:, 1].max()
    if low < bottom:
        points[before < 0, 1] *= bottom / low
    plain = unicodedata.normalize("NFD", c)[0]
    if high > top and plain != c:
        head = box(given(donor, plain))[3]
        accent = before > head + 1
        foot = before[accent].min()
        drop = min(high - top, (foot - head) * 0.75)
        points[accent, 1] = foot - drop + (before[accent] - foot) * min(1, (top - foot + drop) / (high - foot))
    points[:, 0] += (points[:, 1] - before) * slope
    return points


def given_width(donor, c):
    return donor.getGlyphSet()[donor.getBestCmap()[ord("и" if c == "ѝ" else c)]].width


def released(font):
    """One digest over the outline and advance of every character that release 1.001 mapped."""
    glyphs, cmap, digest = font.getGlyphSet(), font.getBestCmap(), hashlib.sha256()
    for cp in sorted(cmap):
        if chr(cp) not in CYRILLIC and cp != 0x2BC:
            pen = DecomposingRecordingPen(glyphs)
            glyphs[cmap[cp]].draw(pen)
            digest.update(repr((cp, glyphs[cmap[cp]].width, pen.value)).encode())
    return digest.hexdigest()


def layout_digest(font):
    """One digest over shaped Latin and Greek text with the features of the family on and off."""
    face, digest = shaper(font), hashlib.sha256()
    order = font.getGlyphOrder()
    latin = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,'-"
    text = "".join(a + b for a, b in product(latin, repeat=2))
    greek = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ αβγδεζηθικλμνξοπρςστυφχψω Άέΰ"
    for sample in (text, greek, "1/2 0123456789 ffi fl Q\u0301 a\u0308 \u1ebf"):
        for features in ({}, {"smcp": True}, {"onum": True, "tnum": True}, {"frac": True, "zero": True}):
            run = [(order[gid], *rest) for gid, *rest in shape(face, sample, "en", **features)]
            digest.update(repr(run).encode())
    return digest.hexdigest()


def metrics(font):
    h, o = font["hhea"], font["OS/2"]
    return [h.ascent, h.descent, h.lineGap, o.usWinAscent, o.usWinDescent, o.sTypoAscender, o.sTypoDescender,
            o.sTypoLineGap, o.sxHeight, o.sCapHeight, sorted(set(o.getUnicodeRanges()) - {9}),
            sorted(set(o.getCodePageRanges()) - {2, 49, 57})]


def script_features(font, tag):
    """The features of a script in each layout table, as (feature tag, lookups)."""
    result = {}
    for name in ("GSUB", "GPOS"):
        table = font[name].table
        features = table.FeatureList.FeatureRecord
        [script] = [r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == tag]
        for lang in (script.DefaultLangSys, *(r.LangSys for r in script.LangSysRecord)):
            result.setdefault(name, []).append(
                [(features[i].FeatureTag, features[i].Feature.LookupListIndex) for i in lang.FeatureIndex])
    return result


def reach(parts, rows):
    """The first and last ink on each row, or infinities where a row is empty."""
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    (x0, y0), (x1, y1) = np.concatenate(parts).T, np.concatenate([np.roll(part, -1, axis=0) for part in parts]).T
    first, last = np.searchsorted(rows, np.minimum(y0, y1)), np.searchsorted(rows, np.maximum(y0, y1))
    for n in range((last - first).max()):
        cut = first + n < last
        row = first[cut] + n
        x = x0[cut] + (rows[row] - y0[cut]) * (x1[cut] - x0[cut]) / (y1[cut] - y0[cut])
        np.minimum.at(left, row, x)
        np.maximum.at(right, row, x)
    return left, right


def rooms(letters, scale):
    """The least distance between the inks of every pair of letters on one row, without kerning, at 2048 to the em.

    LETTERS holds the contours and the advance of each one."""
    rows = np.arange(-1200, 2600, 2) / scale + 0.25
    inks = [(*reach(parts, rows), advance) for parts, advance in letters]
    before = np.array([left for left, _, _ in inks])
    return np.array([(advance - right + before).min(axis=1) for _, right, advance in inks]) * scale


def move_kerning(font, amount, most=math.inf):
    """Move every Cyrillic kern by the same amount, and none beyond MOST."""
    moved = 0
    for table in font["GPOS"].table.LookupList.Lookup[-1].SubTable:
        table = getattr(table, "ExtSubTable", table)
        for pairs in table.PairSet if table.Format == 1 else [r.Class2Record for r in table.Class1Record]:
            for record in getattr(pairs, "PairValueRecord", pairs):
                if record.Value1 and getattr(record.Value1, "XAdvance", 0):
                    record.Value1.XAdvance = min(record.Value1.XAdvance + amount, most)
                    moved += 1
    if not moved:
        raise ValueError("no kerning to move")


class Serif(unittest.TestCase):
    def features(self, font):
        """Cyrillic text gets every feature of the default script, and no feature stands twice."""
        default = script_features(font, "DFLT")
        for name, languages in script_features(font, "cyrl").items():
            for found in languages:
                self.assertEqual(sorted(found), sorted(default[name][0]), (name, "script features"))
                self.assertEqual(len(found), len({tag for tag, _ in found}), (name, "script features"))

    def coverage(self, font):
        cmap = font.getBestCmap()
        self.assertEqual([c for c in CYRILLIC if ord(c) not in cmap], [], "missing Cyrillic")
        self.assertEqual(len({cmap[ord(c)] for c in CYRILLIC}), 96)
        widths = font["hmtx"]
        self.assertEqual(widths[cmap[0x2BC]][0], widths[cmap[0x2019]][0], "Ukrainian apostrophe")
        self.assertIn(9, font["OS/2"].getUnicodeRanges())

    def drawings(self, font, donor):
        """Each letter is the donor's letter at the scale of the family, fitted across to its cell, and nothing else."""
        glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), UPM / 1000
        for c in CYRILLIC:
            own, natural = traced(recorded(glyphs, cmap[ord(c)]), 8), given(donor, c)
            base = boxed(donor, c, natural, font["OS/2"].usWinAscent / scale, -font["OS/2"].usWinDescent / scale)
            self.assertLessEqual(box(own)[3], font["OS/2"].usWinAscent + 0.5, (c, "line box"))
            self.assertGreaterEqual(box(own)[1], -font["OS/2"].usWinDescent - 0.5, (c, "line box"))
            (l, b, r, t), (x0, y0, x1, y1) = box(own), box(base)
            self.assertAlmostEqual(b, y0 * scale, delta=3, msg=(c, "drawing"))
            self.assertAlmostEqual(t, y1 * scale, delta=3, msg=(c, "drawing"))
            sx = (r - l) / (x1 - x0)
            self.assertLessEqual(sx, scale * 1.16, (c, "drawing"))
            self.assertGreaterEqual(sx, scale * 0.73, (c, "drawing"))
            fitted = (base - (x0, 0)) * (sx, scale) + (l, 0)
            # The letter leans out of its cell no further than the donor's, and needs 12/1000 of an em where that has more.
            for mine, theirs in ((l, x0), (glyphs[cmap[ord(c)]].width - r, given_width(donor, c) - x1)):
                self.assertGreater(mine, min(theirs * scale * max(sx / scale, 1), 24) - 5, (c, "overhang"))
            # The stems keep the donor's weight, so each side moves by half of what the scale took or added.
            stem = donor["CFF "].cff.topDictIndex[0].Private.StdVW
            thicker = stem * scale * abs(1 - ((r - l) / scale - stem) / (x1 - x0 - stem))
            self.assertFalse(apart(own, fitted, 10 + thicker), (c, "drawing"))
            if abs(sx / scale - 1) > 0.03:
                source = recorded(donor.getGlyphSet(), donor.getBestCmap()[ord(c)])
                # Cut the letter below its accent, where the letter without one is cut.
                plain = box(given(donor, unicodedata.normalize("NFD", c)[0]))
                cut = plain[1] + (plain[3] - plain[1]) * np.arange(0.28, 0.44, 0.03)
                cuts = zip(strokes(recorded(glyphs, cmap[ord(c)]), np.where(cut < 0, cut * b / min(box(natural)[1], -1), cut * scale)), strokes(source, cut), strict=True)
                # A cut through the corner where two strokes meet may count them as one.
                cuts = [np.array(pair) for pair in cuts if len(pair[0]) == len(pair[1])]
                self.assertGreaterEqual(len(cuts), 2, (c, "drawing"))
                mine, theirs = np.concatenate(cuts, axis=1)
                stems = (theirs > 0.6 * stem) & (theirs < 1.6 * stem)
                # A stroke as wide as the stem keeps its weight. A wider or thinner one scales by its difference.
                wide = ((r - l) / scale - stem) / (x1 - x0 - stem)
                weight = mine[stems] / scale / (stem + (theirs[stems] - stem) * wide)
                # One cut in three may pass the join of a bowl and its stem, where the stroke has no width of its own.
                self.assertGreater(len(weight), 0, (c, "stroke weight"))
                self.assertLessEqual(np.mean(abs(weight - 1) > 0.07), 0.34, (c, "stroke weight"))

    def spacing(self, font, donor):
        """Composed and decomposed text agree, a kerned pair keeps the donor's gap, and no pair stands closer.

        Letters may meet as far as the donor's do. Those that the donor keeps apart keep a bearing of 12/1000 em, or
        the donor's own room where that is less. Kerning opens a pair that far and no further."""
        own, base = shaper(font), shaper(donor)
        for lang in LANGUAGES:
            for c in CYRILLIC:
                self.assertEqual(shape(own, c, lang), shape(own, unicodedata.normalize("NFD", c), lang), (c, lang))
        glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), UPM / 1000
        letters = [([traced([part], 8) for part in recorded(glyphs, cmap[ord(c)])], glyphs[cmap[ord(c)]].width)
                   for c in CYRILLIC]
        natural = [(rings(donor, c), given_width(donor, c)) for c in CYRILLIC]

        def sides(parts, advance):
            left, _, right, _ = box(np.concatenate(parts))
            return left, advance - right

        ours = [sides(*letter) for letter in letters]
        theirs = [sides(*letter) for letter in natural]
        kerned = 0
        mine, base_rooms = rooms(letters, 1), rooms(natural, scale)
        for i, x in enumerate(CYRILLIC):
            # One run holds every pair that starts with this letter, each apart from the next by a space.
            text = " ".join(x + y for y in CYRILLIC)
            gaps = []
            for face in (own, base):
                on, off = ([a for _, a, *_ in shape(face, text, "ru", kern=k)] for k in (True, False))
                gaps.append([u - v for u, v in zip(on[::3], off[::3], strict=True)])
            for j, (y, found, wanted) in enumerate(zip(CYRILLIC, *gaps, strict=True)):
                room, least = mine[i][j] + found, min(base_rooms[i][j] + wanted * scale, 0.012 * UPM)
                self.assertGreaterEqual(room, least - 3, (x + y, "closer"))
                opened = found > 0 and abs(room - least) <= 8
                if not wanted:
                    self.assertTrue(found == 0 or opened, (x + y, "kern"))
                    continue
                kerned += 1
                wanted = (theirs[i][1] + wanted + theirs[j][0]) * scale
                gap = ours[i][1] + found + ours[j][0]
                self.assertTrue(abs(gap - wanted) <= 10 or (gap > wanted or found > 0) and abs(room - least) <= 8, (x + y, "kern"))
        self.assertGreater(kerned, 300, "kern")

    def names(self, font, slug):
        name = font["name"]
        for key in (0, 9, 10):
            self.assertIn("URW" if key == 0 else CREDIT[slug], name.getDebugName(key), key)
        for key in (1, 4, 6, 16):
            self.assertNotRegex(name.getDebugName(key) or "", "URW|P052|C059|Bookman")
        self.assertEqual(name.getDebugName(5), "Version 1.002")

    def test_all(self):
        baseline = json.loads(read(ROOT, f"{OLD}/released.json"))
        self.assertEqual(len(FACES), 24)
        self.assertEqual({f"{s}/{f}/{t}" for s, t, f in FACES}, set(baseline))
        for slug, style, folder in FACES:
            with self.subTest(slug=slug, style=style, folder=folder), face_at(slug, style, folder) as font:
                self.coverage(font)
                self.names(font, slug)
                self.features(font)
                self.assertEqual(font["OS/2"].getCodePageRanges() & {2, 49, 57}, PAGES[slug], "code pages")
                before = baseline[f"{slug}/{folder}/{style}"]
                self.assertEqual([released(font), layout_digest(font), metrics(font)], before, "released characters")

    def test_drawings(self):
        for slug, style in product(DONORS, STYLES):
            with self.subTest(slug=slug, style=style), face_at(slug, style) as font, donor_at(slug, style) as donor:
                self.drawings(font, donor)

    def test_spacing(self):
        for slug, style in product(DONORS, STYLES):
            with self.subTest(slug=slug, style=style), face_at(slug, style) as font, donor_at(slug, style) as donor:
                self.spacing(font, donor)

    def test_planted_overlap(self):
        """The fonts of the first review, without the kerning that opens a pair, are refused."""
        with face_at("boron", "Italic") as font, donor_at("boron", "Italic") as donor:
            move_kerning(font, 0, most=0)
            with self.assertRaisesRegex(AssertionError, "closer"):
                self.spacing(font, donor)

    def same_file(self, desktop, web):
        """A web font has the tables of its desktop file and draws every letter exactly like it."""
        for tag in ("cmap", "hmtx", "GPOS", "GSUB", "OS/2", "name"):
            self.assertEqual(desktop.getTableData(tag), web.getTableData(tag), (tag, "web"))
        ours, theirs, cmap = desktop.getGlyphSet(), web.getGlyphSet(), desktop.getBestCmap()
        for c in CYRILLIC:
            self.assertEqual(recorded(ours, cmap[ord(c)]), recorded(theirs, cmap[ord(c)]), (c, "web"))

    def test_substitutes(self):
        """The characters without a counterpart leave a line as wide as the character whose advance they take."""
        lines = [("Об’єднання п’яти сімей із Кам’янця", "’", "\u02bc", "uk"),
                 ("Всеки я носИ, а И тя знаеше", "И", "Ѝ", "bg"), ("Всеки и вижда, а и тя знаеше", "и", "ѝ", "mk")]
        seen = 0
        for slug, style, folder in FACES:
            with self.subTest(slug=slug, style=style, folder=folder), face_at(slug, style, folder) as font:
                face = shaper(font)
                for text, plain, substitute, language in lines:
                    a, b = ([g[1] for g in shape(face, x, language, kern=False)]
                            for x in (text, text.replace(plain, substitute)))
                    self.assertNotEqual(text, text.replace(plain, substitute))
                    self.assertEqual(a, b, (substitute, "line"))
                    seen += 1
                name = font.getBestCmap()[0x45D]
                width, left = font["hmtx"][name]
                font["hmtx"][name] = width + 1, left
                self.assertNotEqual([g[1] for g in shape(shaper(font), "ѝ", "mk")], [g[1] for g in shape(face, "и", "mk")])
        self.assertEqual(seen, 72)

    def test_web(self):
        for slug, style in product(DONORS, STYLES):
            with self.subTest(slug=slug, style=style), face_at(slug, style) as desktop, \
                    face_at(slug, style, "woff2") as web:
                self.same_file(desktop, web)
                web["glyf"]["uni0449"].coordinates[3] = 0, 0
                with self.assertRaisesRegex(AssertionError, "web"):
                    self.same_file(desktop, web)

    def test_released_control(self):
        digests = json.loads(read(ROOT, f"{OLD}/digests.json"))
        faces = {f"{slug.title()}-{style}.ttf" for slug, style in product(DONORS, STYLES)}
        self.assertEqual(digests.keys(), faces | {"GUST-FONT-LICENSE.txt", "lppl.txt"})
        for name, digest in digests.items():
            with self.subTest(name=name):
                data = read(ROOT, f"{OLD}/{name}", limit=2**21)
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
                if name not in faces:
                    continue
                with TTFont(io.BytesIO(data)) as old:
                    self.assertEqual(old["name"].getDebugName(5), "Version 1.001")
                    with self.assertRaisesRegex(AssertionError, "missing Cyrillic"):
                        self.coverage(old)

    def test_planted_drawings(self):
        """In every style, one bent letter and one letter from the next style are refused."""
        for slug, style in product(DONORS, STYLES):
            with self.subTest(slug=slug, style=style), donor_at(slug, style) as donor:
                with face_at(slug, style) as font:
                    points = font["glyf"]["uni0436"].coordinates
                    at = len(points) // 2
                    points[at] = points[at][0] + 150, points[at][1] + 150
                    with self.assertRaisesRegex(AssertionError, "drawing"):
                        self.drawings(font, donor)
                other = STYLES[(STYLES.index(style) + 1) % 4]
                with face_at(slug, style) as font, face_at(slug, other) as wrong:
                    font["glyf"].glyphs["uni0449"] = wrong["glyf"]["uni0449"]
                    with self.assertRaisesRegex(AssertionError, "drawing|weight|line box"):
                        self.drawings(font, donor)

    def test_planted_faults(self):
        for slug in DONORS:
            with self.subTest(slug=slug), donor_at(slug, "Regular") as donor:
                with face_at(slug, "Regular") as font:
                    swap = {0x448: "uni0449", 0x449: "uni0448"}
                    for table in font["cmap"].tables:
                        table.cmap.update({cp: n for cp, n in swap.items() if cp in table.cmap})
                    with self.assertRaisesRegex(AssertionError, "drawing"):
                        self.drawings(font, donor)
                with face_at(slug, "Regular") as font:
                    font["glyf"]["uni0436"].coordinates.translate((60, 0))
                    with self.assertRaisesRegex(AssertionError, "overhang"):
                        self.drawings(font, donor)
                with face_at(slug, "Regular") as font, donor_at(slug, "Bold") as wrong:
                    with self.assertRaisesRegex(AssertionError, "drawing|overhang"):
                        self.drawings(font, wrong)
                with face_at(slug, "Regular") as font:
                    name = font.getBestCmap()[0x2BC]
                    if name == font.getBestCmap()[0x2019]:
                        font["cmap"].tables[0].cmap = dict(font.getBestCmap())
                        for table in font["cmap"].tables:
                            if table.isUnicode():
                                table.cmap[0x2BC] = "period"
                    else:
                        width, left = font["hmtx"][name]
                        font["hmtx"][name] = width + 1, left
                    with self.assertRaisesRegex(AssertionError, "apostrophe"):
                        self.coverage(font)
                with face_at(slug, "Regular") as font:
                    lookup = font["GPOS"].table.LookupList.Lookup[-1]
                    lookup.SubTable, lookup.SubTableCount = lookup.SubTable[:0], 0
                    with self.assertRaisesRegex(AssertionError, "kern|closer"):
                        self.spacing(font, donor)
                with face_at(slug, "Regular") as font:
                    move_kerning(font, 30)
                    with self.assertRaisesRegex(AssertionError, "kern"):
                        self.spacing(font, donor)
                for spoil in (lambda lang: lang.FeatureIndex.append(lang.FeatureIndex[0]),
                              lambda lang: lang.FeatureIndex.pop()):
                    with face_at(slug, "Regular") as font:
                        [script] = [r.Script for r in font["GSUB"].table.ScriptList.ScriptRecord if r.ScriptTag == "cyrl"]
                        spoil(script.DefaultLangSys)
                        with self.assertRaisesRegex(AssertionError, "script features"):
                            self.features(font)
                with face_at(slug, "Regular") as font:
                    before = [released(font), metrics(font)]
                    points = font["glyf"]["A"].coordinates
                    points[0] = points[0][0] + 1, points[0][1]
                    font["OS/2"].ulCodePageRange1 |= 1 << 3
                    for x, y in zip(before, [released(font), metrics(font)], strict=True):
                        self.assertNotEqual(x, y)


class SerifPages(unittest.TestCase):
    def test_pages(self):
        """The docs and both specimens of each family say what was reviewed and count what the fonts hold."""
        widths = read(ROOT, "docs/widths.md").decode()
        for slug, donor in CREDIT.items():
            with face_at(slug, "Regular") as font:
                mapped = font.getBestCmap()
                name = font["name"].getDebugName(5)
            section = widths.partition(f"\n## {slug.title()} ")[2].partition("\n## ")[0]
            rows = {row[0]: (int(row[1]), int(row[2])) for row in
                    re.findall(r"\| (\S+) \| direct \| (\d+) \| (\d+) \|", section)}
            self.assertEqual(set(rows), {f"{slug.title()}-{style}" for style in STYLES})
            equal, total = [e for e, _ in rows.values()], sum(rows[f"{slug.title()}-Regular"])
            shared = f"{min(equal)} to {max(equal)} of {total}" if min(equal) < max(equal) else f"{total} of {total}"
            docs, *specimens = (html.unescape(read(ROOT, key, limit=2**23).decode()) for key in (
                f"families/{slug}/docs/README.md", f"families/{slug}/specimen/index.html", f"site/{slug}/index.html"))
            self.assertIn(f"{shared} shared characters match", docs)
            self.assertIn(f"{len(mapped):,} characters per style", docs)
            self.assertIn("learn.microsoft.com/en-us/typography/font-list/", docs)
            for text in specimens:
                # The grid leaves out the two spaces.
                self.assertIn(f"{len(mapped) - 2:,} characters</button>", text)
                regular = rows[f"{slug.title()}-Regular"][0]
                self.assertRegex(text, rf"<b>{regular}</b><span>(of {total} shared )?characters with ")
            for style, folder in product(STYLES, ("families/{}/specimen/f", "site/{}/f")):
                name_ = f"{slug.title()}-{style}.woff2"
                self.assertEqual(read(ROOT, f"{folder.format(slug)}/{name_}", limit=2**21),
                                 read(ROOT, f"families/{slug}/fonts/woff2/{name_}", limit=2**21), (folder, name_))
            for text in (docs, *specimens):
                with self.subTest(slug=slug):
                    self.assertIn(REVIEW, text)
                    self.assertIn(donor, text)
                    self.assertIn("Version 1.002", name)
                    self.assertNotRegex(text, r"(?i)no Cyrillic alphabet|(use|fallback)[^.]{0,60}(Titanium|Gold)[^.]{0,40}Cyrillic")


class SerifLines(unittest.TestCase):
    """The checks behind the licensed comparison with the Windows originals."""

    def test_kerning_record(self):
        import widths
        from serif_text import TEXTS
        used = set("".join(TEXTS.values()))
        self.assertEqual(set(CYRILLIC) - used, set("Ѝѝ"))
        record = json.loads(read(ROOT, widths.SERIF_KERNING))
        self.assertEqual(sorted(record), sorted(f"{slug.title()}-{style}" for slug in DONORS for style in STYLES))
        for slug, style, folder in FACES:
            found = {}
            with face_at(slug, style, folder) as font:
                hb_font = shaper(font)
            for language, text in TEXTS.items():
                plain, kerned = (sum(glyph[1] for glyph in shape(hb_font, text, language, kern=on)) for on in (False, True))
                found[language] = kerned - plain
            with self.subTest(slug=slug, style=style, folder=folder):
                self.assertEqual(found, record[f"{slug.title()}-{style}"])
                self.assertTrue(any(found.values()))

    def test_windows_helper_on_open_fonts(self):
        """The real helper in DirectWrite, with our own fonts in place of the 12 Windows originals."""
        import base64
        import widths
        import windows_fonts as win
        import windows_host
        from serif_text import TEXTS
        python = windows_host.python()
        if not python or not windows_host.met("windows"):
            self.skipTest("needs a Windows host")
        helper = win.support(["wslpath", "-w", str(ROOT / "tools/serif_windows.py")], text=True).strip()
        kerning = json.loads(read(ROOT, widths.SERIF_KERNING))
        fonts = {f"{slug.title()}-{style}": read(ROOT, f"families/{slug}/fonts/ttf/{slug.title()}-{style}.ttf", limit=2**21)
                 for slug, style in product(DONORS, STYLES)}

        def spoiled(name, fault):
            with TTFont(io.BytesIO(fonts[name])) as font:
                if fault == "advance":
                    width, left = font["hmtx"]["uni0438"]
                    font["hmtx"]["uni0438"] = width + 1, left
                elif fault == "other kerning":
                    move_kerning(font, 1)
                else:
                    lookup = font["GPOS"].table.LookupList.Lookup[-1]
                    lookup.SubTable, lookup.SubTableCount = lookup.SubTable[:0], 0
                stream = io.BytesIO()
                font.save(stream)
            return stream.getvalue()

        def compare(changed=None, fault=None):
            pairs = [[name, *(base64.b64encode(data).decode() for data in (
                fonts[name], spoiled(name, fault) if name == changed else fonts[name]))] for name in sorted(fonts)]
            return win.invoke([python, "-I", "-B", helper, "--open"], json.dumps(dict(pairs=pairs, texts=TEXTS)).encode())
        # DirectWrite applies the kerning that HarfBuzz finds, in every style and language.
        widths.verify_serif(compare(), kerning)
        for changed, fault in (("Boron-Italic", "advance"), ("Platinum-Bold", "kerning"), ("Cerium-Regular", "other kerning")):
            with self.subTest(fault=fault), self.assertRaisesRegex(widths.Discrepancy, "serif Cyrillic lines changed"):
                widths.verify_serif(compare(changed, fault), kerning)

    def test_rows(self):
        import serif_windows as native
        text = "ab cd ef"
        plain = [[1, 2, 3, 4, 5, 3, 6, 7], [4096.0] * 8]
        kerned = [plain[0], [4096.0, 4000.0] + [4096.0] * 6]
        self.assertEqual(native.row(text, (plain, kerned), (plain, plain)), [True, True, -96])
        wide = [plain[0], [4097.0] + [4096.0] * 7]
        self.assertEqual(native.row(text, (wide, wide), (plain, plain))[0], False)
        self.assertEqual(native.wrapped(text, plain[1], 8 * 2048), [2, 5])
        self.assertEqual(native.wrapped(text, plain[1], 40 * 2048), [])
        broad = [plain[0], [9000.0] * 8]
        self.assertEqual(native.row(text, (broad, broad), (plain, plain)), [False, False, 0])
        with self.assertRaisesRegex(ValueError, "changed a glyph"):
            native.row(text, (plain, [[9] + plain[0][1:], plain[1]]), (plain, plain))

    def test_refusals(self):
        import widths
        from serif_text import TEXTS
        kerning = {f"{slug.title()}-{style}": dict.fromkeys(TEXTS, -7) for slug in DONORS for style in STYLES}
        rows = [[style, language, True, True, -7] for style in sorted(kerning) for language in TEXTS]
        self.assertEqual(len(rows), 72)
        widths.verify_serif(rows, kerning)
        first = rows[0]
        for changed in ([], rows[1:], rows + rows[:1], [first[:2] + [False, True, -7]] + rows[1:],
                        [first[:2] + [True, False, -7]] + rows[1:], [first[:2] + [True, True, -8]] + rows[1:]):
            with self.assertRaisesRegex(widths.Discrepancy, "serif Cyrillic lines changed"):
                widths.verify_serif(changed, kerning)


if __name__ == "__main__":
    unittest.main()
