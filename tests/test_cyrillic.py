"""Selenium UI coverage, localized drawings and explicit numeric features."""
import hashlib
import json
from pathlib import Path
import unicodedata
import unittest

import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

from test_greek import FONTS, WEIGHTS, face, widths

UPPER = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
LETTERS = UPPER + UPPER.lower()
DIGITS = "0123456789"


def shape(font, text, language="ru", **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction, buf.script, buf.language = "ltr", "Cyrl" if language else "Latn", language or "en"
    hb.shape(font, buf, features)
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


def drawing(font, gid):
    """Compare contours independently of horizontal positioning."""
    pen = RecordingPen()
    font.draw_glyph_with_pen(gid, pen)
    left = min(p[0] for _, args in pen.value for p in args if p)
    return [(op, [None if p is None else (round(p[0] - left, 2), round(p[1], 2)) for p in args])
            for op, args in pen.value]


def signature(f):
    # Include every language mapping, even if a substitution keeps the advance.
    digests = {}
    forms = []
    for lang in ("ru", "uk", "be", "bg", "sr", "mk"):
        for gid, _ in shape(f, LETTERS, lang, kern=False):
            if gid not in digests:
                digests[gid] = hashlib.sha256(json.dumps(drawing(f, gid)).encode()).digest()
            forms.append(digests[gid])
    return hashlib.sha256(b"".join(forms)).hexdigest()


class Cyrillic(unittest.TestCase):
    def test_all(self):
        baseline = json.loads(Path(__file__).with_name("selenium_1102.json").read_text())
        approved = json.loads(Path(__file__).with_name("selenium_cyrillic.json").read_text())
        self.assertEqual(set(approved), set(baseline))
        self.assertEqual(len(baseline), 20)
        self.assertEqual(len(set(LETTERS)), 96)
        for key, expected in baseline.items():
            style, weight = key.split("@")
            for ext in ("ttf", "woff2"):
                path, = FONTS.glob(f"*/{style}.{ext}")
                with self.subTest(path=path.name, weight=weight), TTFont(path) as tt:
                    f = face(tt)
                    if int(weight):
                        f.set_variations({"wght": int(weight)})
                    if int(weight):
                        label = next(n for n, w in WEIGHTS.items() if w == int(weight))
                        if "Italic" in style:
                            label = "Italic" if label == "Regular" else label + "Italic"
                        static, = FONTS.glob(f"*/SeleniumUI-{label}.{ext}")
                        with TTFont(static) as fixed:
                            self.check_advances(f, fixed)
                    cmap = tt.getBestCmap()
                    row = [(c, f.get_glyph_h_advance(f.get_nominal_glyph(c)))
                           for c in sorted(cmap) if chr(c) not in LETTERS + "ʼ"]
                    prop = shape(f, DIGITS, "", pnum=True)
                    self.assertEqual(len(row), 481)
                    self.assertEqual(hashlib.sha256(json.dumps([row, [a for _, a in prop]]).encode()).hexdigest(), expected)
                    self.assertIn("Copyright 2010-2020 Adobe", tt["name"].getDebugName(0))
                    self.assertEqual(approved[key], signature(f))
                    self.assertGreater(len({a for _, a in prop}), 1)
                    self.check_digits(f, prop)
                    with self.subTest(feature="tnum"):
                        tab = shape(f, DIGITS, "", tnum=True)
                        self.check_digits(f, tab)
                        self.assertEqual(len({a for _, a in tab}), 1)
                        self.assertEqual(len({g for g, _ in tab}), 10)
                        for text in ("1111111111", "0000000000", "9182736450"):
                            self.assertEqual(shape(f, text, "", tnum=True), [tab[int(c)] for c in text])
                    self.assertTrue(set(map(ord, LETTERS + "ʼ’'")) <= set(cmap))
                    self.assertNotEqual(shape(f, "АТУА"), shape(f, "АТУА", kern=False))
                    for lang in ("ru", "uk", "be", "bg", "sr", "mk"):
                        text = LETTERS + "ʼ’'"
                        run = shape(f, text, lang)
                        self.assertEqual(len(run), len(text))
                        self.assertTrue(all(g and a > 0 for g, a in run))
                        self.assertEqual(run, shape(f, unicodedata.normalize("NFD", text), lang))
                        self.check_forms(tt, f, lang, "Italic" in style)

    def check_advances(self, variable, fixed):
        cmap = fixed.getBestCmap()
        for char in LETTERS + "ʼ":
            gid = variable.get_nominal_glyph(ord(char))
            self.assertEqual(variable.get_glyph_h_advance(gid), fixed["hmtx"][cmap[ord(char)]][0], char)

    def test_variable_advance_drift(self):
        with TTFont(FONTS / "variable/SeleniumUI-Variable.ttf") as tt, TTFont(
                FONTS / "ttf/SeleniumUI-Regular.ttf") as fixed:
            key = tt.getBestCmap()[ord("А")]
            width, bearing = tt["hmtx"][key]
            tt["hmtx"][key] = width + 100, bearing
            with self.assertRaisesRegex(AssertionError, "А"):
                self.check_advances(face(tt), fixed)

    def test_numeric_combinations(self):
        for path in FONTS.glob("*/*"):
            with TTFont(path) as tt:
                f = face(tt)
                for weight in WEIGHTS.values() if "fvar" in tt else [None]:
                    if weight:
                        f.set_variations({"wght": weight})
                    for feature in ("frac", "sups", "subs", "sinf", "numr", "dnom"):
                        with self.subTest(path=path.name, weight=weight, feature=feature):
                            text = "1/2" if feature == "frac" else DIGITS
                            expected = shape(f, text, "", **{feature: True})
                            self.assertNotEqual(expected, shape(f, text, ""))
                            self.assertEqual(shape(f, text, "", tnum=True, **{feature: True}), expected)
                    with self.subTest(path=path.name, weight=weight, feature="zero"):
                        normal, = shape(f, "0", "", zero=True)
                        tab, = shape(f, "0", "", tnum=True)
                        slash, = shape(f, "0", "", zero=True, tnum=True)
                        self.assertEqual(tab[1], slash[1])
                        self.assertNotEqual(drawing(f, tab[0]), drawing(f, slash[0]))
                        self.assertEqual(drawing(f, normal[0]), drawing(f, slash[0]))

    def check_forms(self, tt, f, lang, italic):
        changes = {"bg": "ДЛФвджзклфю" if italic else "ДЛФвгджзийклптфцшщюѝ",
                   "sr": "бгдпт" if italic else "б",
                   "mk": "бгдптѓ" if italic else "б"}.get(lang, "")
        actual = shape(f, LETTERS, lang, kern=False)
        default = shape(f, LETTERS, lang, kern=False, locl=False)
        for char, (gid, advance), (base, width) in zip(LETTERS, actual, default, strict=True):
            self.assertEqual(base, f.get_nominal_glyph(ord(char)))
            self.assertEqual(advance, width)
            self.assertEqual(gid != base, char in changes, (lang, char))
            self.assertTrue(tt["glyf"][tt.getGlyphName(gid)].numberOfContours)

    def test_widths(self):
        values = {str(ord(c)): 1000 for c in LETTERS}
        layout = dict(upm=2048, widths=values)
        self.assertEqual(widths.cyrillic_count(layout, layout), 96)
        bad = dict(values)
        key = str(ord("ѝ"))
        bad[key] -= 1
        with self.assertRaises(widths.Discrepancy):
            widths.cyrillic_count(layout, dict(layout, widths=bad))
        del bad[key]
        for a, b in ((layout, dict(layout, widths=bad)), (dict(layout, widths=bad), layout)):
            with self.assertRaises(widths.Discrepancy):
                widths.cyrillic_count(a, b)

    def test_ramp(self):
        import ramp
        root = FONTS.parents[2]
        result = ramp.cyrillic(root / "system")
        self.assertEqual(set(result), {"cyrillic.csv", "languages.png", "roles.png"})
        self.assertEqual(len(result["cyrillic.csv"].splitlines()), 1 + 8 * 2 * 6)
        for name, data in result.items():
            self.assertEqual(data, (root / "docs/reviews/02-fonts/cyrillic" / name).read_bytes())

    def check_digits(self, f, run):
        for c, (gid, width) in zip(DIGITS, run, strict=True):
            expected = f.get_nominal_glyph(ord(c))
            self.assertEqual(drawing(f, gid), drawing(f, expected), c)
            ext = f.get_glyph_extents(gid)
            self.assertGreater(min(ext.width, -ext.height, width), 0)
            self.assertLess(abs(ext.x_bearing + ext.width / 2 - width / 2), width / 4)

    def test_controls(self):
        with TTFont(FONTS / "ttf/SeleniumUI-Semibold.ttf") as tt:
            f = face(tt)
            tab = shape(f, DIGITS, "", tnum=True)
            tab[3], tab[8] = tab[8], tab[3]
            with self.assertRaises(AssertionError):
                self.check_digits(f, tab)
            original = signature(f)
            bg, other = [tt.getGlyphName(gid) for gid, _ in shape(f, "ДЛ", "bg")]
            glyf = tt["glyf"]
            glyf[bg], glyf[other] = glyf[other], glyf[bg]
            self.assertNotEqual(original, signature(face(tt)))
            glyf[bg], glyf[other] = glyf[other], glyf[bg]
            for feature in tt["GSUB"].table.FeatureList.FeatureRecord:
                if feature.FeatureTag == "locl":
                    feature.Feature.LookupListIndex = []
            with self.assertRaises(AssertionError):
                self.check_forms(tt, face(tt), "bg", False)

    def test_specimen_inventory(self):
        for folder in (FONTS.parent / "specimen", FONTS.parents[2] / "site/selenium-ui"):
            page = (folder / "index.html").read_text()
            data, _ = json.JSONDecoder().raw_decode(page.split("const D=")[1])
            with TTFont(FONTS / "ttf/SeleniumUI-Regular.ttf") as tt, TTFont(folder / "fonts/base-400.woff2") as base:
                displayed = [c for _, group in data["glyphs"] for c, _, _ in group]
                self.assertEqual(len(displayed), len(set(displayed)))
                self.assertTrue(set(map(ord, LETTERS + "ʼ")) <= set(displayed) <= tt.getBestCmap().keys())
                self.assertEqual(data["baseCoverage"], sorted(set(displayed) & base.getBestCmap().keys()))
