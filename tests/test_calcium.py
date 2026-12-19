"""Calcium script coverage against v2.017 and the public alphabet inventory."""
from pathlib import Path
import hashlib
import io
import unicodedata
import unittest

from fontTools.ttLib import TTFont
import uharfbuzz as hb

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
                    glyf = tt["glyf"]
                    a, b = (glyf[tt.getGlyphName(r[0][0])] for r in (active, normal))
                    self.assertGreater(a.numberOfContours, 0, c)
                    self.assertNotEqual(a.getCoordinates(glyf), b.getCoordinates(glyf))
            pair = "ΑΥ" if lang == "el" else "ТА"
            self.assertNotEqual(shape(font, pair, lang), shape(font, pair, lang, kern=False), lang)

    def test_private_audit_contract(self):
        import sys
        sys.path.insert(0, str(ROOT / "tools"))
        import widths
        with TTFont(HOME / "fonts/ttf/Calcium-Regular.ttf") as tt:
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
        import sys
        import tempfile
        sys.path.insert(0, str(ROOT / "tools"))
        import rebuild
        bases = rebuild.catalogue(ROOT)[1]
        donors = [i for i in bases["calcium"] if i["name"].startswith("SourceSerif4")]
        self.assertEqual(len(donors), 2)
        self.assertEqual(donors, bases["silicon"])
        with tempfile.TemporaryDirectory() as folder:
            for item in donors:
                scratch = Path(folder)
                path = scratch / item["address"]
                path.parent.mkdir(parents=True, exist_ok=True)
                with self.assertRaises(FileNotFoundError):
                    rebuild.base(scratch, item, scratch)
                path.write_bytes(b"damaged")
                with self.assertRaisesRegex(ValueError, "wrong sha256"):
                    rebuild.base(scratch, item, scratch)
                path.write_bytes((ROOT / item["address"]).read_bytes())
                self.assertEqual(rebuild.base(scratch, item, scratch), path)

    def test_publication(self):
        import sys
        import tempfile
        from unittest import mock
        sys.path.insert(0, str(ROOT / "tools"))
        import molybdenum as transaction

        paths = ["families/calcium/fonts/ttf/Calcium-Regular.ttf", "families/calcium/specimen/index.html",
                 "site/calcium/index.html", "pack/families.json", "docs/widths.md", "docs/quality/ledger.json",
                 "system/Calcium-Regular.ttf", "system/manifest.json"]
        journal = "build/calcium-recovery.json"
        before = dict.fromkeys(paths, b"original")
        after = dict.fromkeys(paths, b"candidate")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "build").mkdir()
            for name in paths:
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(before[name])

            def publish():
                transaction.publish(root, before, after, journal, set(paths))

            replace = transaction.replace
            for name in paths:
                def fail(path, data):
                    if path == root / name and data == after[name]:
                        raise OSError(28, "disk full")
                    replace(path, data)

                with mock.patch.object(transaction, "replace", fail), self.assertRaises(OSError):
                    publish()
                self.assertEqual({p: transaction.read(root, p) for p in paths}, before)

            def interrupt(path, data):
                if path == root / paths[-1] or data == b"original":
                    raise KeyboardInterrupt
                replace(path, data)

            with mock.patch.object(transaction, "replace", interrupt), self.assertRaises(KeyboardInterrupt):
                publish()
            edited = root / paths[0]
            edited.write_bytes(b"concurrent edit")
            with self.assertRaisesRegex(ValueError, "intervening change"):
                transaction.recover(root, journal, set(paths))
            self.assertEqual(edited.read_bytes(), b"concurrent edit")
            edited.write_bytes(after[paths[0]])
            transaction.recover(root, journal, set(paths))
            self.assertEqual({p: transaction.read(root, p) for p in paths}, before)
            publish()
            self.assertEqual({p: transaction.read(root, p) for p in paths}, after)
            self.assertFalse((root / journal).exists())

    def test_publication_text(self):
        for p in (HOME / "docs/README.md", HOME / "specimen/index.html", ROOT / "site/calcium/index.html"):
            text = p.read_text()
            for term in ("Native readers have yet to review", "1.101", "Source Serif 4", "794", "781", "771"):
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
