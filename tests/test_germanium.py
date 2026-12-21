"""Coverage, layout and preservation checks against Germanium 1.102."""
from functools import lru_cache
import hashlib
import io
import sys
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


sys.path.insert(0, str(ROOT / "tools"))
from molybdenum import read
from rebuild import unique


def checked(path):
    return read(ROOT, path.relative_to(ROOT).as_posix(), limit=8 * 1024**2)


def font_at(path):
    return TTFont(io.BytesIO(checked(path)))


@lru_cache(maxsize=2)
def donor_forms(italic):
    import uharfbuzz as hb
    suffix = "-Italic" if italic else ""
    name = f"SourceSerif4{suffix}[opsz,wght].ttf"
    inputs = json.loads(checked(ROOT / "pack/bases.json"), object_pairs_hook=unique)["germanium"]
    item, = [entry for entry in inputs if entry["name"] == name]
    data = read(ROOT, item["address"], limit=2**21)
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
        pins = json.loads(checked(OLD / "v2.020.json"))
        self.assertEqual(set(pins), {"OFL.txt", *(p.name for p in HOME.glob("*/*"))})
        self.assertEqual(len(pins), 21)
        for name, digest in pins.items():
            path = OLD / name
            self.assertEqual(hashlib.sha256(checked(path)).hexdigest(), digest)
            if name != "OFL.txt":
                with font_at(path) as font, self.assertRaisesRegex(AssertionError, "missing script characters"):
                    self.assertEqual(font["name"].getDebugName(5), "Version 1.102")
                    self.coverage(font)

    def layout(self, tt, prior, italic):
        self.coverage(tt)
        from fontTools.misc.fixedTools import floatToFixedToFloat
        suffix = "Italic" if italic else ""
        with (font_at(OLD / f"Germanium{('-' + suffix) if italic else ''}[wght].ttf") as released,
              font_at(HOME / "ttf" / f"Germanium-{suffix or 'Regular'}.ttf") as light,
              font_at(HOME / "ttf" / f"Germanium-Bold{suffix}.ttf") as heavy):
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
        expected = json.loads(checked(OLD / "localized.json"))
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
            with self.subTest(path=path.name), font_at(path) as tt, font_at(OLD / path.name) as prior:
                self.coverage(tt)
                italic = "Italic" in path.name
                if "[" in path.name:
                    for weight in (400, 500, 600, 700):
                        self.layout(*(instantiateVariableFont(f, {"wght": weight}) for f in (tt, prior)), italic)
                else:
                    self.layout(tt, prior, italic)

    def test_script_width_controls(self):
        import widths
        for style in ("Regular", "Italic", "Bold", "BoldItalic"):
            with font_at(HOME / "ttf" / f"Germanium-{style}.ttf") as face:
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
        with font_at(HOME / "ttf/Germanium-Regular.ttf") as face:
            points = sorted(face.getBestCmap())
            font = shaper(face)
            lower = [cp for cp in points if unicodedata.category(chr(cp)) == "Ll"
                     and shape(font, chr(cp), "und", smcp=True) != shape(font, chr(cp), "und", smcp=False)]
        for path in (HOME.parent / "specimen/index.html", ROOT / "site/germanium/index.html"):
            text = checked(path).decode()
            self.assertIn(f"All {len(points)} characters", text)
            self.assertIn(f"{len(lower)} small caps", text)
            self.assertIn("No native reader has reviewed", text)
            for label, expected in (("CPS", points), ("LOW", lower)):
                self.assertEqual(json.loads(re.search(label + r"=(\[[^\]]+\])", text).group(1)), expected)

    def test_preserved_drawings_and_windows_marks(self):
        clipped = json.loads(checked(ROOT / "docs/reviews/02-fonts/windows/clipped.json"))
        for path in sorted((HOME / "ttf").glob("*.ttf")):
            with font_at(path) as current, font_at(OLD / path.name) as old:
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
            with self.subTest(path=path.name), font_at(path) as tt:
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
        import tempfile
        import germanium
        proof = json.loads(checked(ROOT / germanium.PROOF))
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
            (live / germanium.PROOF).write_bytes(checked(ROOT / germanium.PROOF))
            germanium.run(live, prior, ROOT)
            for key in proof:
                self.assertEqual(read(live, key, limit=8 * 1024**2), checked(ROOT / key), key)

    def test_wrong_localized_target(self):
        with font_at(HOME / "ttf/Germanium-Regular.ttf") as face:
            swaps = {"uni0418.loclBGR", "uni0419.loclBGR"}
            for lookup in face["GSUB"].table.LookupList.Lookup:
                for table in lookup.SubTable:
                    mapping = getattr(table, "mapping", {})
                    if mapping.get("uni0418") in swaps:
                        mapping["uni0418"] = "uni0419.loclBGR"
            with self.assertRaisesRegex(AssertionError, "localized identity"):
                self.localized(face, shaper(face), "bg", "И", False)

    def test_donor_inputs(self):
        import os
        import tempfile
        from unittest.mock import patch
        real = ROOT
        raw = checked(real / "pack/bases.json")
        with tempfile.TemporaryDirectory() as folder, patch(__name__ + ".ROOT", Path(folder)):
            catalogue = ROOT / "pack/bases.json"
            catalogue.parent.mkdir()
            catalogue.symlink_to(real / "pack/bases.json")
            self.addCleanup(donor_forms.cache_clear)
            donor_forms.cache_clear()
            with self.assertRaisesRegex(ValueError, "unsafe"):
                donor_forms(False)
            catalogue.unlink()
            catalogue.write_bytes(raw)
            inputs = json.loads(raw, object_pairs_hook=unique)["germanium"]
            entry, = [item for item in inputs if item["name"] == "SourceSerif4[opsz,wght].ttf"]
            path = ROOT / entry["address"]
            path.parent.mkdir(parents=True)
            path.symlink_to(real / entry["address"])
            with self.assertRaisesRegex(ValueError, "unsafe"):
                donor_forms(False)
            path.unlink()
            os.mkfifo(path)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                donor_forms(False)
            path.unlink()
            with path.open("wb") as stream:
                stream.truncate(2**21 + 1)
            with self.assertRaisesRegex(ValueError, "oversized"):
                donor_forms(False)


class GermaniumWrapping(unittest.TestCase):
    def test_exact_exceptions(self):
        import widths
        marks = [768, 769, 770, 774, 776, 779, 780, 806]
        face = dict(upm=1000, widths={str(cp): 0 for cp in marks + [65]})
        other = dict(upm=2000, widths={str(cp): int(cp != 65) for cp in marks + [65]})
        widths.check_marks(face, other)
        for remove, add in ((768, None), (768, 65), (None, 65)):
            changed = other["widths"].copy()
            if remove:
                changed[str(remove)] = 0
            if add:
                changed[str(add)] = 1
            with self.assertRaises(ValueError):
                widths.check_marks(face, dict(other, widths=changed))

    def test_boundary_matrix(self):
        import widths
        import germanium_windows as native
        same = (10, 25, 45)
        wider = (10, 30, 50)
        self.assertEqual(native.compare(same, wider), ["122", "111", "222", "122"])
        self.assertEqual(native.compare(same, same), ["122"] * 4)
        words = ["work"] + ["aq" + chr(cp) + "ua" for cp in (768, 769, 770, 774, 776, 779, 780, 806)]
        rows = [["Germanium-" + style, word, native.compare(same, wider if i else same)]
                for style in ("Bold", "BoldItalic", "Italic", "Regular") for i, word in enumerate(words)]
        widths.verify_breaks(rows)
        for changed in (rows[:-1], rows + rows[:1], rows[::-1], rows[:1] + rows[:1] + rows[2:]):
            with self.assertRaises(widths.Discrepancy):
                widths.verify_breaks(changed)
        for row in rows:
            original = row[2]
            row[2] = native.compare(wider, same)
            with self.assertRaises(widths.Discrepancy):
                widths.verify_breaks(rows)
            row[2] = original

    def test_explicit_face(self):
        import germanium_windows as native
        from unittest.mock import patch
        for result in ([1], [0, 1]):
            with patch.object(native, "acquire"), patch.object(native, "call", side_effect=result), self.assertRaises(ValueError):
                native.explicit_face(None, None, native.P())
        with patch.object(native, "call"), self.assertRaisesRegex(ValueError, "missing glyphs"):
            native.shape(None, None, "work")

    def test_reference_location(self):
        import germanium_windows as native
        from pathlib import PureWindowsPath
        expected = PureWindowsPath("D:/Windows/Fonts/georgia.ttf")
        self.assertEqual(native.reference_path(str(expected), "D:/Windows"), expected)
        with self.assertRaises(ValueError):
            native.reference_path("D:/Other/Fonts/georgia.ttf", "D:/Windows")
