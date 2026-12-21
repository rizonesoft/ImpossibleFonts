"""Coverage, layout and preservation checks against Germanium 1.102."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import unicodedata
import unittest

from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from test_calcium import CHARS, CYRILLIC, GREEK, shape, shaper

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "families/germanium/fonts"
OLD = ROOT / "tests/fixtures/germanium"


@lru_cache(maxsize=2)
def donor_forms(italic):
    import uharfbuzz as hb
    suffix = "-Italic" if italic else ""
    name = f"SourceSerif4{suffix}[opsz,wght].ttf"
    inputs = json.loads((ROOT / "pack/bases.json").read_text())["germanium"]
    item, = [entry for entry in inputs if entry["name"] == name]
    data = (ROOT / item["address"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ValueError("changed Source Serif donor")
    font = hb.Font(hb.Face(data))
    forms = {}
    for weight in (400, 500, 600, 700):
        font.set_variations({"opsz": 12, "wght": weight})
        for c in CYRILLIC:
            plain = shape(font, c, "ru", locl=False)[0][0]
            for lang in ("bg", "mk", "sr"):
                gid = shape(font, c, lang)[0][0]
                if gid == plain:
                    continue
                if lang == "sr" and gid != shape(font, c, "mk")[0][0]:
                    raise ValueError("Serbian and Macedonian need distinct forms")
                forms[weight, lang, c] = gid
    return forms


class Germanium(unittest.TestCase):
    def localized(self, tt, font, lang, c, italic):
        # Germanium uses dedicated Unicode names and shares MKD with
        # Serbian only where both languages select the same donor glyph.
        weight = tt["OS/2"].usWeightClass
        donor = donor_forms(italic)[weight, lang, c]
        expected = f"uni{ord(c):04X}.locl" + ("BGR" if lang == "bg" else "MKD")
        gid = shape(font, c, lang)[0][0]
        self.assertEqual(tt.getGlyphName(gid), expected, "localized identity")
        glyph = tt["glyf"][expected]
        self.assertGreater(glyph.numberOfContours, 0)
        points = [(otRound(x), otRound(y)) for x, y in glyph.coordinates]
        return [donor, gid, points, list(glyph.endPtsOfContours),
                [flag & 1 for flag in glyph.flags]]

    def coverage(self, font):
        cmap = font.getBestCmap()
        self.assertFalse(set(map(ord, CHARS)) - cmap.keys(), "missing script characters")
        self.assertEqual(len({cmap[ord(c)] for c in CHARS}), 170)
        for c in CHARS:
            glyph = font["glyf"][cmap[ord(c)]]
            self.assertNotEqual(glyph.numberOfContours, 0, c)
            self.assertGreater(glyph.xMax, glyph.xMin, c)
            self.assertLessEqual(glyph.yMax, font["OS/2"].usWinAscent, c)
            self.assertGreaterEqual(glyph.yMin, -font["OS/2"].usWinDescent, c)

    def test_previous_release(self):
        pins = json.loads((OLD / "v2.020.json").read_text())
        self.assertEqual(set(pins), {"OFL.txt", *(p.name for p in HOME.glob("*/*"))})
        self.assertEqual(len(pins), 21)
        for name, digest in pins.items():
            path = OLD / name
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
            if name != "OFL.txt":
                with TTFont(path) as font, self.assertRaisesRegex(AssertionError, "missing script characters"):
                    self.assertEqual(font["name"].getDebugName(5), "Version 1.102")
                    self.coverage(font)

    def layout(self, tt, prior, italic):
        self.coverage(tt)
        from fontTools.misc.fixedTools import floatToFixedToFloat
        suffix = "Italic" if italic else ""
        with (TTFont(OLD / f"Germanium{('-' + suffix) if italic else ''}[wght].ttf") as released,
              TTFont(HOME / "ttf" / f"Germanium-{suffix or 'Regular'}.ttf") as light,
              TTFont(HOME / "ttf" / f"Germanium-Bold{suffix}.ttf") as heavy):
            axis = released.normalizeLocation({"wght": tt["OS/2"].usWeightClass})
            fraction = floatToFixedToFloat(axis["wght"], 14)
            advances = {}
            for c in CHARS:
                a, b = [font["hmtx"][font.getBestCmap()[ord(c)]][0] for font in (light, heavy)]
                advances[c] = a + otRound((b - a) * fraction)
            self.check_advances(tt, advances)
            name = tt.getBestCmap()[ord("Я")]
            width, bearing = tt["hmtx"][name]
            tt["hmtx"][name] = width + 1, bearing
            with self.assertRaisesRegex(AssertionError, "advance"):
                self.check_advances(tt, advances)
            tt["hmtx"][name] = width, bearing
        old, new = prior["OS/2"], tt["OS/2"]
        self.assertEqual(new.getUnicodeRanges(), old.getUnicodeRanges() | {7, 9})
        self.assertEqual(new.getCodePageRanges(), old.getCodePageRanges() | {2, 3})
        for field in ("usWinAscent", "usWinDescent", "sTypoAscender", "sTypoDescender", "sTypoLineGap"):
            self.assertEqual(getattr(old, field), getattr(new, field))
        font, original = shaper(tt), shaper(prior)
        for text, tag in (("AV office 0123456789", "kern"), ("alphabet", "smcp"), ("ALPHABET", "c2sc")):
            self.assertEqual(shape(font, text, "en", **{tag: True}), shape(original, text, "en", **{tag: True}))
        localized = {}
        for lang, chars, local in (("el", GREEK, ""), ("ru", CYRILLIC, ""),
                                   ("bg", CYRILLIC, "ИЙЛФЍвджзклфю" if italic else "ИЙЛФЍвгджзийклнптфцчшщъьюѝ"),
                                   ("sr", CYRILLIC, "бгдпт" if italic else "б"),
                                   ("mk", CYRILLIC, "бгдпт" if italic else "б")):
            for c in chars:
                normal = shape(font, c, lang, locl=False)
                active = shape(font, c, lang)
                self.assertEqual(len(active), 1, (lang, c))
                self.assertNotEqual(active[0][0], 0)
                self.assertEqual(active, shape(font, unicodedata.normalize("NFD", c), lang), (lang, c))
                self.assertEqual(active[0][1:], normal[0][1:])
                self.assertEqual(normal != active, c in local, (lang, c))
                if c in local:
                    localized[lang + c] = self.localized(tt, font, lang, c, italic)
            pairs = ("ΑΤ", "ΤΑ", "ΑΥ") if lang == "el" else ("АТ", "ТА", "ГА")
            self.assertTrue(any(shape(font, s, lang) != shape(font, s, lang, kern=False) for s in pairs), lang)

        key = str(tt["OS/2"].usWeightClass) + ("Italic" if italic else "")
        expected = json.loads((OLD / "localized.json").read_text())
        signature = hashlib.sha256(json.dumps(localized, sort_keys=True).encode()).hexdigest()
        self.assertEqual(signature, expected[key], "localized drawing or donor identity")

    def check_advances(self, font, advances):
        for c, expected in advances.items():
            name = font.getBestCmap()[ord(c)]
            self.assertEqual(font["hmtx"][name][0], expected, "advance for " + c)

    def test_all_resources(self):
        paths = sorted(HOME.glob("*/*"))
        self.assertEqual(len(paths), 20)
        for path in paths:
            with self.subTest(path=path.name), TTFont(path) as tt, TTFont(OLD / path.name) as prior:
                self.coverage(tt)
                italic = "Italic" in path.name
                if "[" in path.name:
                    for weight in (400, 500, 600, 700):
                        self.layout(*(instantiateVariableFont(f, {"wght": weight}) for f in (tt, prior)), italic)
                else:
                    self.layout(tt, prior, italic)

    def test_script_width_controls(self):
        import sys
        sys.path.insert(0, str(ROOT / "tools"))
        import widths
        for style in ("Regular", "Italic", "Bold", "BoldItalic"):
            with TTFont(HOME / "ttf" / f"Germanium-{style}.ttf") as face:
                layout = widths.layout(face)
                expected = layout["widths"].copy()
                for c in "Ѝѝʼ":
                    del expected[str(ord(c))]
                reference = dict(layout, widths=expected)
                for letter, count, audit in (("ά", 69, widths.greek_count),
                                             ("Я", 94, self.cyrillic), ("Ѝ", 94, self.cyrillic)):
                    key = str(ord(letter))
                    self.assertEqual(audit(layout, reference), count)
                    changed = layout["widths"].copy()
                    changed[key] += 1
                    with self.assertRaises(ValueError):
                        audit(dict(layout, widths=changed), reference)
                    if key in expected:
                        missing = expected.copy()
                        del missing[key]
                        with self.assertRaises(ValueError):
                            audit(layout, dict(reference, widths=missing))

    @staticmethod
    def cyrillic(face, reference):
        import widths
        return widths.cyrillic_count(face, reference, grave_from_base=True)

    def test_specimen_tabs(self):
        import re
        with TTFont(HOME / "ttf/Germanium-Regular.ttf") as face:
            points = sorted(face.getBestCmap())
            font = shaper(face)
            lower = [cp for cp in points if unicodedata.category(chr(cp)) == "Ll"
                     and shape(font, chr(cp), "und", smcp=True) != shape(font, chr(cp), "und", smcp=False)]
        for path in (HOME.parent / "specimen/index.html", ROOT / "site/germanium/index.html"):
            text = path.read_text()
            self.assertIn(f"All {len(points)} characters", text)
            self.assertIn(f"{len(lower)} small caps", text)
            self.assertIn("No native reader has reviewed", text)
            for label, expected in (("CPS", points), ("LOW", lower)):
                self.assertEqual(json.loads(re.search(label + r"=(\[[^\]]+\])", text).group(1)), expected)

    def test_preserved_drawings_and_windows_marks(self):
        clipped = json.loads((ROOT / "docs/reviews/02-fonts/windows/clipped.json").read_text())
        for path in sorted((HOME / "ttf").glob("*.ttf")):
            with TTFont(path) as current, TTFont(OLD / path.name) as old:
                self.assertGreaterEqual(current.getBestCmap().items(), old.getBestCmap().items())
                for name in set(old.getBestCmap().values()):
                    self.assertEqual(current["hmtx"][name], old["hmtx"][name])
                    for index in (0, 1):
                        self.assertEqual(current["glyf"][name].getCoordinates(current["glyf"])[index],
                                         old["glyf"][name].getCoordinates(old["glyf"])[index], name)
                losses = set(clipped[path.name + "#0"])
                self.assertFalse(losses & {f"U+{ord(c):04X}" for c in CHARS})
        self.assertNotIn("U+1E72", clipped["Germanium-MediumItalic.ttf#0"])
        self.assertNotIn("U+1E2A", clipped["Germanium-SemiBoldItalic.ttf#0"])

    def test_pair_clearance(self):
        from itertools import product
        for path in sorted((HOME / "ttf").glob("*.ttf")):
            with self.subTest(path=path.name), TTFont(path) as tt:
                font = shaper(tt)
                glyphs = tt["glyf"]
                bounds = {i: (glyphs[n].xMin, glyphs[n].xMax) for i, n in enumerate(tt.getGlyphOrder())
                          if hasattr(glyphs[n], "xMin")}
                for lang in ("el", "ru", "bg", "sr", "mk"):
                    chars = GREEK if lang == "el" else CYRILLIC
                    for left, right in product(chars, repeat=2):
                        a, b = shape(font, left + right, lang)
                        gap = a[1] + b[2] + bounds[b[0]][0] - a[2] - bounds[a[0]][1]
                        self.assertGreaterEqual(gap, 56, (lang, left + right))

    def test_publication_from_release(self):
        import subprocess
        import sys
        import tempfile
        sys.path.insert(0, str(ROOT / "tools"))
        import germanium
        proof = json.loads((ROOT / germanium.PROOF).read_text())
        self.assertEqual(proof.keys(), germanium.OUTPUTS)
        self.assertTrue({"pack/bases.json", "families/germanium/OFL.txt",
                         "docs/reviews/02-fonts/windows/README.md",
                         "docs/reviews/02-fonts/windows/clipped.json"} <= proof.keys())
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            live, prior = base / "live", base / "prior"
            for key in proof:
                raw = subprocess.check_output(["git", "show", "9c4fab26e7322b5a4ba87f9baaf473c81e690e4e:" + key], cwd=ROOT)
                for root in (prior, live):
                    (root / key).parent.mkdir(parents=True, exist_ok=True)
                    (root / key).write_bytes(raw)
            (live / germanium.PROOF).parent.mkdir(parents=True)
            (live / germanium.PROOF).write_bytes((ROOT / germanium.PROOF).read_bytes())
            germanium.run(live, prior, ROOT)
            for key in proof:
                self.assertEqual((live / key).read_bytes(), (ROOT / key).read_bytes(), key)

    def test_wrong_localized_target(self):
        with TTFont(HOME / "ttf/Germanium-Regular.ttf") as face:
            swaps = {"uni0418.loclBGR", "uni0419.loclBGR"}
            for lookup in face["GSUB"].table.LookupList.Lookup:
                for table in lookup.SubTable:
                    mapping = getattr(table, "mapping", {})
                    if mapping.get("uni0418") in swaps:
                        mapping["uni0418"] = "uni0419.loclBGR"
            with self.assertRaisesRegex(AssertionError, "localized identity"):
                self.localized(face, shaper(face), "bg", "И", False)
