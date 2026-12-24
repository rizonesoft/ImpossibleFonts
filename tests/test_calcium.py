"""Calcium script coverage against v2.017 and the public alphabet inventory."""
from pathlib import Path
import hashlib
import json
import io
import unicodedata
import unittest
import sys
from unittest import mock
import tempfile

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from source_serif_fit import crowded, misplaced

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "families/calcium"
OLD = ROOT / "tests/fixtures/calcium"
GREEK = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"
UPPER = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
CYRILLIC = UPPER + UPPER.lower()
CHARS = GREEK + CYRILLIC + "\u037e\u0384\u0385\u0387\u02bc"
STYLES = ("Regular", "Bold", "Italic", "BoldItalic")


def shape(font, text, language, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = language
    hb.shape(font, buf, features)
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def shaper(font):
    raw = io.BytesIO()
    font.flavor = None
    font.save(raw)
    return hb.Font(hb.Face(raw.getvalue()))


class Calcium(unittest.TestCase):
    def coverage(self, f):
        cmap = f.getBestCmap()
        self.assertFalse([c for c in CHARS if ord(c) not in cmap], "missing script characters")
        self.assertEqual(len({cmap[ord(c)] for c in CHARS}), 170)
        for c in CHARS:
            g = cmap[ord(c)]
            glyph = f["glyf"][g]
            self.assertGreater(glyph.numberOfContours, 0, c)
            self.assertLessEqual(glyph.yMax, f["OS/2"].usWinAscent, c)
            self.assertGreaterEqual(glyph.yMin, -f["OS/2"].usWinDescent, c)
        self.assertEqual(f["OS/2"].ulCodePageRange1 & 12, 12)
        self.assertTrue({7, 9} <= f["OS/2"].getUnicodeRanges())

    def accents(self, font, style):
        # The reviewed 40 px sheets fix the contour positions independently
        # of the recipe. Include the base contours to detect relative shifts.
        expected = json.loads((OLD / "accent-bounds.json").read_text())[style]
        letters = {c for c in GREEK + CYRILLIC if len(unicodedata.normalize("NFD", c)) > 1}
        self.assertEqual(set(expected), letters)
        for c in letters:
            glyph = font["glyf"][font.getBestCmap()[ord(c)]]
            boxes = []
            first = 0
            for end in glyph.endPtsOfContours:
                xs, ys = zip(*glyph.coordinates[first:end + 1])
                boxes.append([min(xs), min(ys), max(xs), max(ys)])
                first = end + 1
            self.assertEqual(sorted(boxes), expected[c], (style, c))

    def metadata(self, font, prior):
        current, old = font["OS/2"], prior["OS/2"]
        self.assertEqual(current.getUnicodeRanges(), old.getUnicodeRanges() | {7, 9})
        self.assertEqual(current.getCodePageRanges(), old.getCodePageRanges() | {2, 3})

    def test_shifted_accent_and_incorrect_flags(self):
        name = "Calcium-Regular.ttf"
        with TTFont(HOME / "fonts/ttf" / name) as font, TTFont(OLD / name) as prior:
            glyph = font["glyf"][font.getBestCmap()[ord("ά")]]
            first = 0
            for end in glyph.endPtsOfContours:
                segment = glyph.coordinates[first:end + 1]
                if min(y for x, y in segment) > 0:
                    for i in range(first, end + 1):
                        x, y = glyph.coordinates[i]
                        glyph.coordinates[i] = x + 32, y
                first = end + 1
            with self.assertRaises(AssertionError):
                self.accents(font, "Regular")
            flags = font["OS/2"]
            flags.setUnicodeRanges(flags.getUnicodeRanges() | {10})
            with self.assertRaises(AssertionError):
                self.metadata(font, prior)
            flags.setUnicodeRanges(prior["OS/2"].getUnicodeRanges() | {7, 9})
            flags.setCodePageRanges(flags.getCodePageRanges() - {0})
            with self.assertRaises(AssertionError):
                self.metadata(font, prior)

    def test_letters_keep_the_bearings_of_the_donor(self):
        # Until 1.101 each letter was pushed and narrowed until its tails fitted into its advance: gaps opened
        # before an italic er, and the Bulgarian te lost half its width.
        for style in STYLES:
            italic, bold = "Italic" in style, "Bold" in style
            with self.subTest(style=style), TTFont(HOME / f"fonts/ttf/Calcium-{style}.ttf") as tt:
                cmap, font = tt.getBestCmap(), shaper(tt)
                groups = (("el", GREEK), ("ru", CYRILLIC), ("bg", CYRILLIC), ("sr", CYRILLIC), ("mk", CYRILLIC))
                for lang, chars in groups:
                    names = {c: tt.getGlyphName(shape(font, c, lang)[0][0]) for c in chars}
                    chars = [c for c in chars if lang in ("el", "ru") or names[c] != cmap[ord(c)]]
                    self.assertGreaterEqual(len(chars), 1)
                    self.assertEqual(misplaced(tt, names.get, chars, lang, italic, bold), [], lang)
                self.assertEqual(crowded(tt, lambda text, lang: shape(font, text, lang), groups), [])
                glyph = tt["glyf"][cmap[ord("р")]]
                glyph.coordinates.translate((60, 0))
                glyph.recalcBounds(tt["glyf"])
                self.assertEqual(misplaced(tt, lambda c: cmap[ord(c)], "рн", "ru", italic, bold), ["р"])

    def test_previous(self):
        rows = (OLD / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(rows), 4)
        self.assertEqual({r.split()[1] for r in rows}, {f"Calcium-{s}.ttf" for s in STYLES})
        for row in rows:
            digest, name = row.split()
            self.assertEqual(hashlib.sha256((OLD / name).read_bytes()).hexdigest(), digest)
            with TTFont(OLD / name) as tt, self.assertRaisesRegex(AssertionError, "missing script"):
                self.coverage(tt)

    def test_coverage(self):
        for style in STYLES:
            name = f"Calcium-{style}"
            installed = ROOT / "system" / (name + ".ttf")
            self.assertEqual(installed.read_bytes(), (HOME / "fonts/ttf" / installed.name).read_bytes())
            with TTFont(OLD / installed.name) as prior:
                self.assertEqual(len(prior.getBestCmap()), 624)
                for path in (installed, HOME / "fonts/woff2" / (name + ".woff2")):
                    with self.subTest(path=path.name), TTFont(path) as font:
                        self.coverage(font)
                        self.accents(font, style)
                        self.metadata(font, prior)
                        self.assertEqual(len(font.getBestCmap()), 794)
                        self.assertTrue(prior.getBestCmap().items() <= font.getBestCmap().items())
                        for glyph in prior.getBestCmap().values():
                            self.assertEqual(font["hmtx"][glyph], prior["hmtx"][glyph], glyph)
                        for tag, fields in (("hhea", "ascent descent lineGap"),
                                            ("OS/2", "sTypoAscender sTypoDescender sTypoLineGap usWinAscent usWinDescent")):
                            for field in fields.split():
                                self.assertEqual(getattr(font[tag], field), getattr(prior[tag], field))
                        self.assertIn("Source Serif", font["name"].getDebugName(0))
                        self.assertNotIn("Cambria", " ".join(n.toUnicode() for n in font["name"].names))
                        self.shaping(font, prior, "Italic" in style)

    def shaping(self, tt, prior, italic):
        font, old = shaper(tt), shaper(prior)
        for feature in ({}, {"tnum": True}, {"pnum": True}):
            text = "AV office 0123456789 Tiếng Việt"
            self.assertEqual(shape(font, text, "en", **feature), shape(old, text, "en", **feature))
        for lang, prefix in (("el", "Α"), ("ru", "А"), ("bg", "Б"), ("mk", "б"), ("sr", "б")):
            for tag in ("pnum", "frac", "case", "sups", "tnum"):
                sample = "123/45()"
                for enabled in (True, False):
                    features = {tag: enabled}
                    self.assertEqual(shape(font, prefix + sample, lang, **features)[1:],
                                     shape(old, sample, "en", **features), (lang, tag))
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
                    glyf = tt["glyf"]
                    a, b = (glyf[tt.getGlyphName(r[0][0])] for r in (active, normal))
                    self.assertGreater(a.numberOfContours, 0, c)
                    self.assertNotEqual(a.getCoordinates(glyf), b.getCoordinates(glyf))
                    coordinates, ends, flags = a.getCoordinates(glyf)
                    localized[lang + c] = [list(coordinates), list(ends), [flag & 1 for flag in flags]]
            if local:
                text = "АИ" if lang == "bg" else "Аб"
                self.assertNotEqual(shape(font, text, lang), shape(font, text, lang, locl=False))
                self.assertNotEqual(shape(font, text, lang), shape(font, text, lang, kern=False))
            pair = "ΑΥ" if lang == "el" else "ТА"
            self.assertNotEqual(shape(font, pair, lang), shape(font, pair, lang, kern=False), lang)

        expected = json.loads((OLD / "localized.json").read_text())
        key = tt["name"].getDebugName(6)
        digest = hashlib.sha256(json.dumps(localized, sort_keys=True).encode()).hexdigest()
        self.assertEqual(expected[key], digest, key)

    def test_missing_measurements(self):
        import runpy
        extend = runpy.run_path(str(HOME / "source/alphabets.py"))["extend"]
        for c in CHARS:
            widths = {str(ord(x)): 1000 for x in CHARS if x != c}
            with self.assertRaisesRegex(ValueError, "incomplete script"):
                extend(None, {"widths": widths}, "Regular")

    def test_private_audit_contract(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import widths
        for style in STYLES:
            with TTFont(HOME / f"fonts/ttf/Calcium-{style}.ttf") as tt:
                layout = widths.layout(tt)
            control = dict(layout, widths=layout["widths"].copy())
            for fn, chars in ((widths.greek_count, GREEK), (widths.cyrillic_count, CYRILLIC)):
                self.assertEqual(fn(layout, control), len(chars))
                for c in chars:
                    key = str(ord(c))
                    control["widths"][key] += 1
                    with self.assertRaises(ValueError):
                        fn(layout, control)
                    control["widths"][key] -= 1
                absent = dict(layout, widths=layout["widths"].copy())
                del absent["widths"][str(ord(chars[0]))]
                with self.assertRaises(ValueError):
                    fn(absent, control)

    def test_verified_donors(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import rebuild
        bases = rebuild.catalogue(ROOT)[1]
        for slug in ("calcium", "germanium"):
            with self.subTest(slug=slug):
                self.verify_donors(rebuild, bases, slug)

    def verify_donors(self, rebuild, bases, slug):
        donors = [i for i in bases[slug] if i["name"].startswith("SourceSerif4")]
        self.assertEqual(len(donors), 2)
        self.assertEqual(donors, bases["silicon"])
        with tempfile.TemporaryDirectory() as folder:
            scratch = Path(folder)
            for sub in ("build", f"families/{slug}/source", f"families/{slug}/fonts"):
                (scratch / sub).mkdir(parents=True)
            if slug == "germanium":
                helper = scratch / "families/calcium/source/alphabets.py"
                helper.parent.mkdir(parents=True)
                helper.write_bytes((HOME / "source/alphabets.py").read_bytes())
                (scratch / "families/germanium/source/scripts_vf.py").write_bytes(
                    (ROOT / "families/germanium/source/scripts_vf.py").read_bytes())
            for item in donors:
                path = scratch / item["address"]
                path.parent.mkdir(parents=True, exist_ok=True)

                def transfer():
                    rebuild.rebuild(scratch, slug, [], [item])

                with mock.patch.object(rebuild, "compare_family") as compare:
                    with self.assertRaisesRegex(ValueError, "No such file"):
                        transfer()
                    path.write_bytes(b"damaged")
                    with self.assertRaisesRegex(ValueError, "wrong sha256"):
                        transfer()
                    source = ROOT / item["address"]
                    path.write_bytes(source.read_bytes())
                    stage = rebuild.stage

                    def swap(*args):
                        path.unlink()
                        path.symlink_to(source)
                        stage(*args)

                    with mock.patch.object(rebuild, "stage", swap), self.assertRaises(ValueError):
                        transfer()
                    self.assertFalse(compare.called)
                    path.unlink()
                    path.write_bytes(source.read_bytes())
                    transfer()
                    compare.assert_called_once()
                    staged = scratch / f"build/rebuild/{slug}/base" / item["name"]
                    self.assertEqual(staged.read_bytes(), source.read_bytes())

    def test_specimen_safety(self):
        import runpy
        generate = runpy.run_path(str(HOME / "source/gen.py"))["generate"]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for suffix in ("specimen/f/Calcium-Regular.woff2", "specimen/f/Caladea-Regular.woff2",
                           "source/template.html", "specimen/index.html"):
                path = root / "families/calcium" / suffix
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((HOME / suffix).read_bytes())
            for path in list((root / "families/calcium").rglob("*")):
                if path.is_dir():
                    continue
                data = path.read_bytes()
                outside = root / "other"
                path.rename(outside)
                path.symlink_to(outside)
                with self.assertRaises(ValueError):
                    generate(root)
                self.assertEqual(outside.read_bytes(), data)
                path.unlink()
                outside.rename(path)
            target = root / "families/calcium/specimen/index.html"
            target.write_bytes(b"previous")
            generate(root)
            self.assertEqual(target.read_bytes(), (HOME / "specimen/index.html").read_bytes())

    def test_publication(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import calcium
        import molybdenum as transaction

        paths = sorted(calcium.OUTPUTS)
        self.assertEqual(len(paths), 42)
        reviewed = json.loads((ROOT / calcium.PROOF).read_bytes())
        self.assertEqual(set(paths), set(reviewed))
        after = {key: (ROOT / key).read_bytes() for key in paths}
        before = {key: b"previous " + key.encode() for key in paths}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            prior = root / "prior"
            stage = root / "checked"
            proof = root / calcium.PROOF
            proof.parent.mkdir(parents=True)
            proof.write_bytes((ROOT / calcium.PROOF).read_bytes())
            for name in paths:
                self.assertEqual(transaction.digest(after[name]), reviewed[name], name)
                for directory, blob in ((root, before), (prior, before), (stage, after)):
                    target = directory / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(blob[name])

            def publish():
                calcium.run(root, prior, stage)

            with calcium.locked(root), self.assertRaises(BlockingIOError):
                publish()
            sample = "site/calcium/f/Calcium-BoldItalic.woff2"
            (stage / sample).write_bytes(b"unreviewed")
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                publish()
            (stage / sample).write_bytes(after[sample])
            for shared in ("pack/families.json", "system/manifest.json", "docs/widths.md"):
                (stage / shared).write_bytes(before[shared])
                with self.assertRaisesRegex(ValueError, "unreviewed"):
                    publish()
                (stage / shared).write_bytes(after[shared])
            replace = transaction.replace
            for name in ("families/calcium/fonts/ttf/Calcium-Regular.ttf", "families/calcium/specimen/index.html",
                         sample, "pack/families.json", "docs/widths.md", "docs/quality/ledger.json",
                         "system/Calcium-Regular.ttf", "system/manifest.json"):
                def fail(path, data):
                    if path == root / name and data == after[name]:
                        raise OSError(28, "disk full")
                    replace(path, data)

                with mock.patch.object(transaction, "replace", fail), self.assertRaises(OSError):
                    publish()
                self.assertEqual({p: transaction.read(root, p) for p in paths}, before)

            def interrupt(path, data):
                if path == root / paths[-1]:
                    raise KeyboardInterrupt
                replace(path, data)

            from test_molybdenum_publication import dying_rollback
            with mock.patch.object(transaction, "replace", interrupt), dying_rollback(), self.assertRaises(KeyboardInterrupt):
                publish()
            edited = root / paths[0]
            edited.write_bytes(b"concurrent edit")
            with self.assertRaisesRegex(ValueError, "intervening change"):
                calcium.run(root)
            self.assertEqual(edited.read_bytes(), b"concurrent edit")
            edited.write_bytes(after[paths[0]])
            calcium.run(root)
            self.assertEqual({p: transaction.read(root, p) for p in paths}, before)
            publish()
            self.assertEqual({p: transaction.read(root, p) for p in paths}, after)
            self.assertFalse((root / calcium.JOURNAL).exists())

    def test_publication_text(self):
        for p in (HOME / "docs/README.md", HOME / "specimen/index.html", ROOT / "site/calcium/index.html"):
            text = p.read_text()
            for term in ("Native readers have yet to review", "1.102", "Source Serif 4", "794", "781", "771"):
                self.assertIn(term, text, p.name)
            self.assertNotIn("no Greek or Cyrillic", text)
        for p in (HOME / "specimen/index.html", ROOT / "site/calcium/index.html"):
            for lang in ("el", "ru", "bg", "be", "uk", "mk", "sr"):
                self.assertIn(f'lang="{lang}"', p.read_text())
        for p in (HOME / "OFL.txt", ROOT / "system/licences/calcium/OFL.txt", ROOT / "site/assets/fonts/licences/Calcium-OFL.txt"):
            self.assertIn("The Source Serif 4 Project Authors", p.read_text())

    def test_specimen_features(self):
        import html5lib
        for p in (HOME / "specimen/index.html", ROOT / "site/calcium/index.html"):
            page = html5lib.parse(p.read_bytes(), namespaceHTMLElements=False)
            styles = [node.get("style", "") for node in page.iter("div")]
            for tag in ("frac", "tnum", "case"):
                self.assertEqual(styles.count(f'font-feature-settings:"{tag}"'), 2)
