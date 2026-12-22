"""Coverage, cell, layout and preservation checks for Nickel Mono against its release 1.001."""
import hashlib
import io
import json
from pathlib import Path
import sys
import unicodedata
import unittest

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from test_calcium import CYRILLIC, shape, shaper

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "families/nickel-mono"
HOME = FAMILY / "fonts"
OLD = ROOT / "tests/fixtures/nickel-mono"
sys.path.insert(0, str(ROOT / "tools"))
from molybdenum import read

CELL = 1126
WEIGHTS = range(200, 901, 100)
LANGUAGES = "ru", "uk", "be", "bg", "sr", "mk"
# Where each letter's drawing must come from, stated apart from the recipe: a Latin letter of the base with an optional
# accent borrowed from another Latin letter, or the donor's own letter for every one not listed.
LATIN = {**dict(zip("АВЕКМНОРСТХЅІЈЁЇаеорсухѕіјёї", "ABEKMHOPCTXSIJËÏaeopcyxsijëï", strict=True)), "Ќ": "K", "ў": "y"}
ACCENT = {"Ќ": ("Ń", "N"), "ў": ("ŭ", "u")}
MASTERS = {200: 200, 400: 400, 900: 800}
DONOR = FAMILY / "source/base/SourceCodePro[wght].ttf"
RELEASED = {
    "NickelMono-Italic.ttf": "c15d2ea2b70e0cc90203e7ed021b79b623c17a78bb280cba16bc0abcabbbeced",
    "NickelMono-Regular.ttf": "fb1afd13cb6f02c94fe697e055aa6e11c9d20ff74880633a8a654595704c5ff1",
    "NickelMono[wght].ttf": "15c6a50de70b28f139dba5f61eb36081f0ee27186307a529835b64ecb14340c8",
}
REVIEW = "No native reader has reviewed the Cyrillic letters."


def font_at(path):
    return TTFont(io.BytesIO(read(ROOT, path.relative_to(ROOT).as_posix(), limit=8 * 1024**2)))


def outline(glyphs, name):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return pen.value


def bounds(glyphs, name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds


def points(record):
    return [p for _, args in record for p in args if p]


def drawing(record):
    return [(op, [p and (round(p[0], 2), round(p[1], 2)) for p in args]) for op, args in record]


def released(font):
    """One digest per weight over the outline and advance of every character of release 1.001."""
    cmap, result = font.getBestCmap(), {}
    for w in WEIGHTS if "fvar" in font else (font["OS/2"].usWeightClass,):
        glyphs = font.getGlyphSet(location={"wght": w} if "fvar" in font else None)
        digest = hashlib.sha256()
        for cp in sorted(cmap):
            if chr(cp) not in CYRILLIC:
                digest.update(repr((cp, round(glyphs[cmap[cp]].width, 2), drawing(outline(glyphs, cmap[cp])))).encode())
        result[str(w)] = digest.hexdigest()
    return result


def area(record):
    """Ink of a drawing with its overlaps joined, plus its box."""
    import pathops
    path = pathops.Path()
    pen = path.getPen()
    for op, args in record:
        getattr(pen, op)(*args)
    path.simplify()
    return [abs(path.area) ** 0.5, *path.bounds]


class Nickel(unittest.TestCase):
    def coverage(self, font):
        """Every letter has ink on exactly one cell, inside the line box. Upright donor letters stay inside the cell."""
        cmap = font.getBestCmap()
        self.assertEqual([c for c in CYRILLIC if ord(c) not in cmap], [], "missing Cyrillic")
        os2, italic = font["OS/2"], font["post"].italicAngle != 0
        places = [{"wght": w} for w in WEIGHTS] if "fvar" in font else [{}]
        for place in places:
            glyphs = font.getGlyphSet(location=place)
            for c in CYRILLIC:
                name = cmap[ord(c)]
                self.assertEqual(glyphs[name].width, CELL, (c, place))
                box = bounds(glyphs, name)
                self.assertIsNotNone(box, (c, place))
                left, bottom, right, top = box
                self.assertGreaterEqual(bottom, -os2.usWinDescent, (c, place))
                self.assertLessEqual(top, os2.usWinAscent, (c, place))
                if not italic and c not in LATIN:
                    self.assertGreaterEqual(left, 20, (c, place))
                    self.assertLessEqual(right, CELL - 20, (c, place))

    def layout(self, tt):
        """Accents, the one regional form and no kerning, through HarfBuzz."""
        font = shaper(tt)
        self.assertNotIn("kern", tt)
        if "GPOS" in tt:
            self.assertNotIn("kern", {r.FeatureTag for r in tt["GPOS"].table.FeatureList.FeatureRecord})
        plain = {c: shape(font, c, "ru", locl=False) for c in CYRILLIC}
        for lang in LANGUAGES:
            changed = ""
            for c in CYRILLIC:
                run = shape(font, c, lang)
                self.assertEqual([a for _, a, *_ in run], [CELL], (c, lang))
                self.assertEqual(run, shape(font, unicodedata.normalize("NFD", c), lang), (c, lang, "NFD"))
                changed += c if run != plain[c] else ""
            self.assertEqual(changed, "б" if lang in ("sr", "mk") else "", (lang, "regional form"))
            text = "АУТГАКТодуЖфюЩ" + CYRILLIC
            self.assertEqual({a for _, a, *_ in shape(font, text, lang)}, {CELL}, (lang, "spacing"))

    def sources(self, tt, donor):
        """Each letter carries the drawing of its own source at the three masters."""
        cmap, letters = tt.getBestCmap(), donor.getBestCmap()
        for target, source in MASTERS.items():
            own, given = (f.getGlyphSet(location={"wght": w}) for f, w in ((tt, target), (donor, source)))
            for c in CYRILLIC:
                found = drawing(outline(own, cmap[ord(c)]))
                if c in LATIN:
                    expected = drawing(outline(own, cmap[ord(LATIN[c])]))
                    self.assertEqual(found[:len(expected)], expected, (c, target, "source"))
                    self.assertEqual(len(found) > len(expected), c in ACCENT, (c, "accent"))
                    if c in ACCENT:
                        whole, bare = (drawing(outline(own, cmap[ord(x)])) for x in ACCENT[c])
                        self.assertEqual(found[len(expected):], whole[len(bare):], (c, "accent"))
                else:
                    self.fitted(points(found), points(outline(given, letters[ord(c)])), c)

    def fitted(self, own, base, label):
        """The same drawing, scaled on each axis and moved."""
        self.assertEqual(len(own), len(base), (label, "source"))
        for axis in (0, 1):
            a, b = [p[axis] for p in own], [p[axis] for p in base]
            scale = (max(a) - min(a)) / (max(b) - min(b))
            for x, y in zip(a, b):
                self.assertAlmostEqual(x - min(a), (y - min(b)) * scale, delta=2.5, msg=(label, "source"))

    def masks(self, old, new):
        extra = [(set(getattr(new["OS/2"], f)()) ^ set(getattr(old["OS/2"], f)()))
                 for f in ("getUnicodeRanges", "getCodePageRanges")]
        self.assertEqual(extra, [{9}, {2}], "OS/2 coverage")

    def features(self, old, new):
        a, b = shaper(old), shaper(new)
        for text, features in (("0", {"ss02": True}), ("*~^", {"ss01": True}), ("'\"", {"ss03": True}), ("0", {"zero": True}),
                               ("=> != ===", {"dlig": True}), ("1/2 13/47", {"frac": True}), ("Ḱá", {})):
            names = [[f.getGlyphName(g) for g, *_ in shape(s, text, "en", **features)] for f, s in ((old, a), (new, b))]
            self.assertEqual(*names, (text, features))

    @staticmethod
    def metrics(tt):
        """Line box and coverage masks, without the two bits that Cyrillic adds."""
        h, o = tt["hhea"], tt["OS/2"]
        return [h.ascent, h.descent, h.lineGap, o.usWinAscent, o.usWinDescent, o.sTypoAscender, o.sTypoDescender,
                o.sTypoLineGap, o.xAvgCharWidth, o.sxHeight, o.sCapHeight,
                sorted(o.getUnicodeRanges() - {9}), sorted(set(o.getCodePageRanges()) - {2})]

    def names(self, tt):
        name = tt["name"]
        for key in (0, 8, 9, 10):
            self.assertIn("Adobe" if key in (0, 8) else "Source Code Pro", name.getDebugName(key))
        for key in (1, 4, 6, 16, 25):
            self.assertNotIn("Source", name.getDebugName(key) or "")
        self.assertEqual(name.getDebugName(5), "Version 1.002")

    def test_all(self):
        files = sorted(p for p in HOME.glob("*/*") if p.suffix in (".ttf", ".woff2"))
        baseline = json.loads(read(ROOT, "tests/fixtures/nickel-mono/released.json"))
        self.assertEqual({p.relative_to(HOME).as_posix() for p in files}, set(baseline))
        self.assertEqual(len(files), 36)
        for path in files:
            with self.subTest(path=path.name), font_at(path) as tt:
                self.coverage(tt)
                self.layout(tt)
                key = path.relative_to(HOME).as_posix()
                self.assertEqual(released(tt), baseline[key]["digests"], "released characters")
                self.assertEqual(self.metrics(tt), baseline[key]["metrics"])
                self.assertEqual(len(tt.getBestCmap()), 1391)
                self.names(tt)

    def test_released_control(self):
        self.assertEqual({p.name for p in OLD.iterdir()}, {*RELEASED, "OFL.txt", "released.json"})
        for name, digest in RELEASED.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((OLD / name).read_bytes()).hexdigest(), digest)
                with font_at(OLD / name) as old:
                    self.assertEqual(old["name"].getDebugName(5), "Version 1.001")
                    with self.assertRaisesRegex(AssertionError, "missing Cyrillic"):
                        self.coverage(old)

    def test_kept(self):
        for name in RELEASED:
            folder = "variable" if "[" in name else "ttf"
            with self.subTest(name=name), font_at(OLD / name) as old, font_at(HOME / folder / name) as new:
                self.features(old, new)
                self.masks(old, new)

    def test_sources(self):
        for name in ("NickelMono[wght].ttf", "NickelMono-Italic[wght].ttf"):
            with font_at(HOME / "variable" / name) as tt, font_at(DONOR) as donor:
                if "Italic" not in name:
                    self.sources(tt, donor)
                    self.regional(tt, donor)
                self.statics(tt, "Italic" if "Italic" in name else "")

    def regional(self, tt, donor):
        """The regional letter is the donor's Serbian form."""
        own, given = (f.getGlyphName(shape(shaper(f), "б", "sr")[0][0]) for f in (tt, donor))
        for target, source in MASTERS.items():
            self.fitted(points(outline(tt.getGlyphSet(location={"wght": target}), own)),
                        points(outline(donor.getGlyphSet(location={"wght": source}), given)), "regional б")

    def statics(self, tt, slope):
        """Every static letter has the ink and box of the variable font's letter at its weight."""
        labels = dict(zip(WEIGHTS, "ExtraLight Light Regular Medium SemiBold Bold ExtraBold Black".split()))
        for w, label in labels.items():
            style = slope if slope and w == 400 else label + slope
            with font_at(HOME / f"ttf/NickelMono-{style}.ttf") as fixed:
                self.same_ink(tt.getGlyphSet(location={"wght": w}), tt, fixed, style)

    def same_ink(self, whole, tt, fixed, style):
        flat = fixed.getGlyphSet()
        for c in CYRILLIC:
            a, b = (area(outline(g, f.getBestCmap()[ord(c)])) for g, f in ((whole, tt), (flat, fixed)))
            for x, y in zip(a, b):
                self.assertAlmostEqual(x, y, delta=3, msg=(style, c, "static"))

    def test_planted_faults(self):
        path = HOME / "ttf/NickelMono-Regular.ttf"
        with font_at(path) as tt:
            cmap = tt.getBestCmap()
            tt["hmtx"][cmap[ord("ж")]] = CELL + 1, 0
            with self.assertRaises(AssertionError):
                self.coverage(tt)
        with font_at(path) as tt:
            glyph = tt["glyf"][tt.getBestCmap()[ord("щ")]]
            glyph.coordinates.translate((60, 0))
            with self.assertRaises(AssertionError):
                self.coverage(tt)
        variable = HOME / "variable/NickelMono[wght].ttf"
        with font_at(variable) as tt, font_at(DONOR) as donor:
            names = {ord("ш"): "uni0449", ord("щ"): "uni0448"}
            for table in tt["cmap"].tables:
                table.cmap.update({cp: name for cp, name in names.items() if cp in table.cmap})
            with self.assertRaisesRegex(AssertionError, "source"):
                self.sources(tt, donor)
            with font_at(path) as fixed, self.assertRaisesRegex(AssertionError, "static"):
                self.same_ink(tt.getGlyphSet(location={"wght": 400}), tt, fixed, "Regular")
        with font_at(variable) as tt, font_at(DONOR) as donor:
            for lookup in tt["GSUB"].table.LookupList.Lookup:
                for sub in lookup.SubTable:
                    mapping = getattr(sub, "mapping", {})
                    if "uni0431" in mapping:
                        mapping["uni0431"] = "uni0432"
            with self.assertRaisesRegex(AssertionError, "regional"):
                self.regional(tt, donor)
        with font_at(OLD / path.name) as old, font_at(path) as tt:
            tt["OS/2"].ulCodePageRange1 |= 1 << 3
            with self.assertRaisesRegex(AssertionError, "coverage"):
                self.masks(old, tt)
        with font_at(path) as tt:
            from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
            addOpenTypeFeaturesFromString(tt, "languagesystem cyrl dflt; feature kern { pos uni0413 uni0410 -50; } kern;",
                                          tables=["GPOS"])
            with self.assertRaises(AssertionError):
                self.layout(tt)
        with font_at(path) as tt:
            before = released(tt)
            tt["glyf"]["A"].coordinates[0] = tuple(v + 1 for v in tt["glyf"]["A"].coordinates[0])
            self.assertNotEqual(released(tt), before)

    def test_words(self):
        for path in (FAMILY / "docs/README.md", FAMILY / "specimen/index.html", ROOT / "site/nickel-mono/index.html"):
            with self.subTest(path=path.parent.name):
                text = path.read_text(encoding="utf-8")
                self.assertIn(REVIEW, text)
                self.assertIn("1,391", text)
                self.assertIn("Source Code Pro", text)
        notice = (FAMILY / "OFL.txt").read_text(encoding="utf-8")
        self.assertIn("Reserved Font Name 'Source'", notice)
        for copy in ("site/nickel-mono/OFL.txt", "system/licences/nickel-mono/OFL.txt"):
            self.assertEqual((ROOT / copy).read_text(encoding="utf-8"), notice, copy)
        guide = (ROOT / "docs/collection/README.md").read_text(encoding="utf-8")
        self.assertIn("Inconsolata + Source Code Pro", guide)
        self.assertNotRegex(guide, r"no Cyrillic in [^;.]*Nickel Mono")


if __name__ == "__main__":
    unittest.main()
