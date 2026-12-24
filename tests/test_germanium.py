"""Coverage, layout and preservation checks against Germanium 1.102."""
from functools import lru_cache
import hashlib
import io
import sys
import json
from pathlib import Path
import unicodedata
import unittest
from unittest.mock import patch

from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import uharfbuzz as hb
from source_serif_fit import crowded, misplaced
from test_calcium import CHARS, CYRILLIC, GREEK, shape, shaper
from source_serif_fit import KEPT, REDRAWN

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
                                   ("bg", CYRILLIC, "ИЙЛФЍвджзклфю" if italic else "ИЙЛФЍвгджзийклнпфцчшщъьюѝ"),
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

    def test_whose_drawing_each_greek_letter_is(self):
        """The release before the alphabets has the Greek of Gelasio alone, and its bytes are pinned."""
        for path in sorted(OLD.glob("*.ttf")):
            folder = HOME / ("variable" if "[" in path.name else "ttf")
            with self.subTest(path=path.name), font_at(path) as gelasio, font_at(folder / path.name) as font:
                old, new = gelasio.getBestCmap(), font.getBestCmap()
                greek = [c for c in GREEK if ord(c) in old]
                self.assertEqual(sorted(greek), sorted(KEPT + REDRAWN))
                same = {c for c in greek if gelasio["glyf"][old[ord(c)]].getCoordinates(gelasio["glyf"])[0]
                        == font["glyf"][new[ord(c)]].getCoordinates(font["glyf"])[0]}
                self.assertEqual(same, {*KEPT})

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
                redrawn = {old.getBestCmap()[ord(c)] for c in REDRAWN}
                self.assertEqual(len(redrawn), 3)
                if path.stem.split("-")[1].startswith(("Medium", "SemiBold")):
                    # test_source_serif_fonts.py reads both signs there, which were made of a letter and a shift.
                    redrawn |= {old.getBestCmap()[ord(c)] for c in "µ∆"}
                for name in set(old.getBestCmap().values()) - redrawn:
                    self.assertEqual(current["hmtx"][name], old["hmtx"][name])
                    for index in (0, 1):
                        self.assertEqual(current["glyf"][name].getCoordinates(current["glyf"])[index],
                                         old["glyf"][name].getCoordinates(old["glyf"])[index], name)
                losses = set(clipped[path.name + "#0"])
                self.assertFalse(losses & {f"U+{ord(c):04X}" for c in CHARS})
        self.assertNotIn("U+1E72", clipped["Germanium-MediumItalic.ttf#0"])
        self.assertNotIn("U+1E2A", clipped["Germanium-SemiBoldItalic.ttf#0"])

    def test_letters_keep_the_bearings_of_the_donor(self):
        # The instances between the masters follow from these four, and test_pair_clearance reads all eight.
        for style in ("Regular", "Italic", "Bold", "BoldItalic"):
            italic, bold = "Italic" in style, "Bold" in style
            with (self.subTest(style=style), font_at(HOME / f"ttf/Germanium-{style}.ttf") as tt,
                  font_at(OLD / f"Germanium-{style}.ttf") as prior):
                cmap, font, kept = tt.getBestCmap(), shaper(tt), prior.getBestCmap()
                for lang, chars in (("el", GREEK), *((one, CYRILLIC) for one in ("ru", "bg", "sr", "mk"))):
                    names = {c: tt.getGlyphName(shape(font, c, lang)[0][0]) for c in chars}
                    chars = [c for c in chars if (ord(c) not in kept or c in REDRAWN)
                             and (lang in ("el", "ru") or names[c] != cmap[ord(c)])]
                    self.assertGreaterEqual(len(chars), 1)
                    self.assertEqual(misplaced(tt, names.get, chars, lang, italic, bold), [], lang)

    def test_pair_clearance(self):
        for path in sorted((HOME / "ttf").glob("*.ttf")):
            with self.subTest(path=path.name), font_at(path) as tt:
                font = shaper(tt)
                groups = (("el", GREEK), *((lang, CYRILLIC) for lang in ("ru", "bg", "sr", "mk")))
                self.assertEqual(crowded(tt, lambda text, lang: shape(font, text, lang), groups), [])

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

    def test_amendment(self):
        """A later README edit reaches a pack that holds the release, together with its proof."""
        import subprocess
        import tempfile
        import germanium
        import molybdenum as transaction
        page = "families/germanium/docs/README.md"

        def commit(folder, revision, keys):
            for key in keys:
                (folder / key).parent.mkdir(parents=True, exist_ok=True)
                (folder / key).write_bytes(subprocess.check_output(["git", "show", f"{revision}:{key}"], cwd=ROOT))
        with tempfile.TemporaryDirectory() as tmp:
            live, prior, stage = (Path(tmp) / name for name in ("live", "prior", "stage"))
            keys = [page, "tests/publication_numbers.json", germanium.PROOF]
            for folder, revision in ((live, "a46488e8a39935ac36ed210cca126719b0fb6802"),
                                     (prior, "a46488e8a39935ac36ed210cca126719b0fb6802"),
                                     (stage, "7a3598705afd8bf3a4d7d7fd899263a03a57b9a3")):
                commit(folder, revision, keys)
            # The amendment leaves the rest of the inventory alone, and still has to find it as it was reviewed.
            proof = json.loads((prior / germanium.PROOF).read_bytes())
            commit(live, "a46488e8a39935ac36ed210cca126719b0fb6802", proof.keys() - set(keys))

            def state(folder):
                return [(folder / key).read_bytes() for key in keys]
            old, new = state(prior), state(stage)
            with self.assertRaisesRegex(ValueError, "nothing to amend"):
                germanium.revise(live, prior, prior)
            (live / page).write_bytes(old[0] + b"edit")
            with self.assertRaisesRegex(ValueError, "changed since publication"):
                germanium.revise(live, prior, stage)
            self.assertEqual((live / page).read_bytes(), old[0] + b"edit")
            (live / page).write_bytes(old[0])
            font = live / "families/germanium/fonts/ttf/Germanium-Regular.ttf"
            data = font.read_bytes()
            font.write_bytes(data + b"edit")
            with self.assertRaisesRegex(ValueError, "changed since publication .*Germanium-Regular.ttf"):
                germanium.revise(live, prior, stage)
            self.assertEqual((state(live), font.read_bytes()), (old, data + b"edit"))
            self.assertFalse((live / germanium.AMENDMENT).exists())
            font.write_bytes(data)
            (stage / page).write_bytes(new[0] + b"edit")
            with self.assertRaisesRegex(ValueError, "unreviewed bytes"):
                germanium.revise(live, prior, stage)
            (stage / page).write_bytes(new[0])
            write = transaction.replace

            def fail(path, data):
                if path == live / keys[1] and data == new[1]:
                    raise OSError(28, "disk full")
                return write(path, data)
            with patch.object(transaction, "replace", side_effect=fail), self.assertRaises(OSError):
                germanium.revise(live, prior, stage)
            self.assertEqual(state(live), old)
            with patch.object(transaction, "replace", side_effect=fail), \
                    patch.object(transaction, "recover"), self.assertRaises(OSError):
                germanium.revise(live, prior, stage)
            self.assertEqual((live / page).read_bytes(), new[0])
            germanium.revise(live)
            self.assertEqual(state(live), old)
            germanium.revise(live, prior, stage)
            self.assertEqual(state(live), new)
            self.assertFalse((live / germanium.AMENDMENT).exists())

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

    @staticmethod
    def style(name):
        return checked(ROOT / f"families/germanium/fonts/ttf/{name}.ttf")

    @classmethod
    def wide_marks(cls, name):
        """Open stand-in for one Georgia style: our font whose eight marks take space, as spacing glyphs."""
        import io
        import widths
        font = TTFont(io.BytesIO(cls.style(name)))
        cmap, classes = font.getBestCmap(), font["GDEF"].table.GlyphClassDef.classDefs
        for cp in widths.GERMANIUM_MARKS:
            classes[cmap[cp]] = 1
            font["hmtx"][cmap[cp]] = 900, font["hmtx"][cmap[cp]][1]
        stream = io.BytesIO()
        font.save(stream)
        return stream.getvalue()

    def width_of(self, data, spoil=lambda text: text):
        font = hb.Font(hb.Face(data))

        def width(text):
            buf = hb.Buffer()
            buf.add_str(spoil(text))
            buf.guess_segment_properties()
            hb.shape(font, buf)
            self.assertTrue(all(info.codepoint for info in buf.glyph_infos))
            return sum(position.x_advance for position in buf.glyph_positions)
        return width

    def test_boundary_matrix(self):
        """17 samples in each of the four styles, all shaped from that style's own font."""
        import germanium_windows as native
        import widths
        words, styles = widths.GERMANIUM_WORDS, widths.GERMANIUM_STYLES
        self.assertEqual((len(words), len(set(words)), len(styles)), (17, 17, 4))
        self.assertEqual(len({self.style(name) for name in styles}), 4)
        fonts = {name: (self.style(name), self.wide_marks(name)) for name in styles}

        def matrix(changed=None, faces=None):
            rows = []
            for name in styles:
                pair = faces(*fonts[name]) if name == changed else map(self.width_of, fonts[name])
                rows += native.rows(name, words, list(pair))
            return rows

        def unmarked(text):
            return "".join(c for c in text if ord(c) not in widths.GERMANIUM_MARKS)

        full = matrix()
        widths.verify_breaks(full)
        for name in styles:
            for label, faces in (
                    ("dropped mark", lambda ours, wide: [self.width_of(ours), self.width_of(wide, unmarked)]),
                    ("same font twice", lambda ours, wide: [self.width_of(ours), self.width_of(ours)]),
                    ("swapped fonts", lambda ours, wide: [self.width_of(wide), self.width_of(ours)])):
                with self.subTest(label, style=name), self.assertRaises(widths.Discrepancy):
                    widths.verify_breaks(matrix(name, faces))
        ours, wide = fonts["Germanium-Italic"]
        with self.assertRaisesRegex(ValueError, "invalid wrap control"):
            native.rows("Germanium-Italic", words, [self.width_of(ours, lambda text: text.replace(" today", "")), self.width_of(wide)])
        for changed in (full[:-1], full + full[:1], full[::-1], full[:1] + full[:1] + full[2:]):
            with self.assertRaises(widths.Discrepancy):
                widths.verify_breaks(changed)

    def test_windows_helper_on_open_fonts(self):
        """The real helper in DirectWrite, with open fonts in place of the four Georgia styles."""
        import base64
        import json
        import widths
        import windows_fonts as win
        import windows_host
        python = windows_host.python()
        if not python or not windows_host.met("windows"):
            self.skipTest("needs a Windows host")
        helper = win.support(["wslpath", "-w", str(ROOT / "tools/germanium_windows.py")], text=True).strip()

        def compare(spoiled=None):
            pairs = [[name, *(base64.b64encode(data).decode() for data in (
                self.style(name) if name == spoiled else self.wide_marks(name), self.style(name)))]
                     for name in widths.GERMANIUM_STYLES]
            return win.invoke([python, "-I", "-B", helper, "--open"],
                              json.dumps(dict(pairs=pairs, words=widths.GERMANIUM_WORDS)).encode())
        widths.verify_breaks(compare())
        with self.assertRaises(widths.Discrepancy):
            widths.verify_breaks(compare("Germanium-BoldItalic"))

    def test_replaced_reference(self):
        import germanium_windows as native
        import hashlib
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, patch.dict(native.os.environ, WINDIR="C:/Windows"):
            file = Path(tmp) / "georgia.ttf"
            file.write_bytes(b"measured")
            digest = hashlib.sha256(b"measured").hexdigest()
            with patch.object(native, "reference_path", return_value=file):
                self.assertEqual(native.installed(["georgia.ttf", digest]), b"measured")
                file.write_bytes(b"replaced")
                with self.assertRaisesRegex(ValueError, "differs from measurement"):
                    native.installed(["georgia.ttf", digest])

    def test_bound_reference(self):
        import tempfile
        import widths
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "georgia.ttf"
            file.write_bytes(b"one")

            def swap(path, **_):
                file.write_bytes(b"two")
                return {"widths": {}}
            with patch.object(widths.measure, "INSTALLED_FONTS", Path(tmp)):
                with patch.object(widths.measure, "read", return_value={"widths": {}}):
                    self.assertEqual(len(widths.bound_reference("Germanium-Bold", "germanium", "georgia.ttf", {"widths": {}})), 64)
                    with self.assertRaises(widths.Discrepancy):
                        widths.bound_reference("Germanium-Bold", "germanium", "georgia.ttf", {"widths": {"65": 1}})
                with patch.object(widths.measure, "read", side_effect=swap), self.assertRaises(widths.Discrepancy):
                    widths.bound_reference("Germanium-Bold", "germanium", "georgia.ttf", {"widths": {}})

    def test_explicit_face(self):
        import germanium_windows as native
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
