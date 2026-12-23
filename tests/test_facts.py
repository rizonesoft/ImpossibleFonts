"""The generated numbers and family links of README.md and the start page."""
import html
import json
import re
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import facts  # noqa: E402
import showcase  # noqa: E402

TABLE = "families/iodine/docs/sources.csv"
FAMILIES = json.loads((ROOT / "pack/families.json").read_text())["families"]


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.found = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.found += [dict(attrs)["href"]] if tag == "a" else [tag]


class Facts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in (facts.README, facts.INDEX, facts.FAMILY, "pack/families.json", "system/manifest.json", TABLE):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        # The fonts are read from the checkout.
        real = facts.glyphs
        patcher = patch.object(facts, "glyphs", lambda root, name: real(ROOT, name))
        patcher.start()
        self.addCleanup(patcher.stop)
        styles = showcase.elements  # It looks for the font file of each tile.
        patcher = patch.object(showcase, "elements", lambda root: styles(ROOT))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_the_filled_points_of_iodine(self):
        """The catalogue counts from the table of the build: all, one given back, one with a Fluent drawing."""
        page = self.root / facts.INDEX
        self.assertIn("Covers 1,578 of 1,578 documented Segoe slots, all with the drawings", facts.pages(self.root)[page].decode())
        rows = (self.root / TABLE).read_text()
        line = next(line for line in rows.splitlines() if line.startswith("F616,"))
        for other, words in ((line.replace("SDK", "empty", 1), "Covers 1,577 of 1,578 documented Segoe slots, all with"),
                             (line.replace("SDK", "Fluent", 1), "Covers 1,578 of 1,578 documented Segoe slots, 1 of them with Fluent")):
            (self.root / TABLE).write_text(rows.replace(line, other))
            self.assertIn(words, facts.pages(self.root)[page].decode())

    def test_a_card_that_was_typed_by_hand(self):
        page = self.root / facts.INDEX
        right = page.read_text()
        self.assertIn("<!-- facts:card carbon -->", right)
        self.edit("pack/families.json", '"Calibri"', '"Calibri, Aptos"')
        self.assertIn("replaces Calibri, Aptos</p>", facts.pages(self.root)[page].decode())
        page.write_text(re.sub(r"<!-- facts:card carbon -->(.*?)<!-- /facts -->", r"\1", right, flags=re.S))
        with self.assertRaisesRegex(ValueError, "card carbon"):
            facts.pages(self.root)

    def edit(self, name, old, new):
        path = self.root / name
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))

    def test_numbers_counted_again(self):
        readme, index = ((ROOT / name).read_text() for name in (facts.README, facts.INDEX))
        folders = [p.parent for p in (ROOT / "families").glob("*/source") if p.is_dir()]
        self.assertEqual(len(folders), len(FAMILIES))
        self.assertIn(f"facts:families -->{len(folders)}<", readme)
        files = [p for p in (ROOT / "system").rglob("*") if p.suffix.lower() in (".ttf", ".otf", ".ttc", ".fon")]
        self.assertIn(f"facts:files -->{len(files)}<", readme)
        exact = sum('"width_claim": "exact"' in line for line in
                    json.dumps(FAMILIES, indent=1).splitlines())
        for page in (readme, index):
            self.assertIn(f"facts:matches -->{exact}<", page)
        self.assertIn("facts:families-in-words -->Thirty-five<", index)
        self.assertEqual(len(folders), 35)
        found = re.findall(r"facts:glyphs (\S+) -->([\d,]+)<!-- /facts -->", index)
        self.assertEqual({name.split("/")[1] for name, _ in found}, {f["slug"] for f in FAMILIES})
        for name, number in found:
            with self.subTest(name=name), TTFont(ROOT / name, fontNumber=0, lazy=True) as font:
                self.assertEqual(int(number.replace(",", "")), len(font.getGlyphOrder()))

    def test_each_counted_font_keeps_its_part(self):
        """Every tile counts exactly its own fonts: none becomes plain text, and none is exchanged."""
        index = (self.root / facts.INDEX).read_text()
        parts = re.findall(r"<!-- facts:(glyphs \S+) -->([\d,]+)<!-- /facts -->", index)
        self.assertEqual(len(parts), 38)
        for label, number in parts:
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, re.escape(label)):
                facts.fill(self.root, facts.INDEX, index.replace(f"<!-- facts:{label} -->{number}<!-- /facts -->", number), facts.values(self.root))
        with self.assertRaisesRegex(ValueError, "does not count glyphs .*Argon-BoldItalic"):
            facts.fill(self.root, facts.INDEX, index + "<!-- facts:glyphs families/argon/fonts/ttf/Argon-BoldItalic.ttf -->0<!-- /facts -->",
                       facts.values(self.root))
        with self.assertRaisesRegex(ValueError, "Argon-"):
            facts.fill(self.root, facts.INDEX, index.replace("Argon-Regular.ttf", "Argon-BoldItalic.ttf"), facts.values(self.root))

    def test_a_family_that_stands_twice(self):
        path = self.root / "pack/families.json"
        data = json.loads(path.read_text())
        data["families"].append(data["families"][0])
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "a family stands twice"):
            facts.pages(self.root)

    def test_words(self):
        self.assertEqual([facts.words(n) for n in (0, 9, 13, 20, 21, 35, 40, 99)],
                         ["zero", "nine", "thirteen", "twenty", "twenty-one", "thirty-five", "forty", "ninety-nine"])
        for number in (-1, 100):
            with self.assertRaises(ValueError):
                facts.words(number)

    def test_every_stale_part_is_made_anew(self):
        right = facts.pages(self.root)
        self.assertEqual({p.relative_to(self.root).as_posix(): d for p, d in right.items()},
                         {name: (ROOT / name).read_bytes() for name in facts.PARTS})
        for name in facts.PARTS:
            path = self.root / name
            text = path.read_text()
            for mark in re.finditer(r"<!-- facts:([^>]+) -->(.*?)(?=<!-- /facts -->)", text):
                with self.subTest(page=name, part=mark[1]):
                    path.write_text(text[:mark.start(2)] + "stale" + text[mark.end(2):])
                    self.assertEqual(facts.pages(self.root), right)
            path.write_text(text)

    def test_the_rest_stays(self):
        self.edit(facts.README, "# ", "# Übung \u2028 <b> ")
        path = self.root / facts.README
        self.assertEqual(facts.pages(self.root)[path], path.read_bytes())

    def test_broken_markers(self):
        opening, end = "<!-- facts:matches -->", "<!-- /facts -->"
        for name in facts.PARTS:
            path = self.root / name
            text = path.read_text()
            self.assertEqual(text.count(opening), 1)
            whole = opening + text.split(opening)[1].split(end)[0] + end
            for label, broken in {
                "missing": text.replace(whole, "11"), "doubled": text + whole, "unknown": text + whole.replace("matches", "weather"),
                "nested": text.replace(opening, opening + opening.replace("matches", "files")),
                "never closed": text.replace(whole, whole.removesuffix(end)), "never opened": text + end,
                "named end": text.replace(whole, whole.replace("/facts", "/facts:matches")),
                "damaged": text + "<!-- facts matches -->", "damaged end": text + "<!--/facts-->",
            }.items():
                with self.subTest(page=name, fault=label):
                    path.write_text(broken)
                    with self.assertRaisesRegex(ValueError, re.escape(name)):
                        facts.pages(self.root)
                    self.assertEqual(path.read_text(), broken)
            path.write_text(text)

    def test_a_tile_without_its_number(self):
        path = self.root / facts.INDEX
        text = path.read_text()
        path.write_text(re.sub(r"<!-- facts:glyphs families/argon/\S+ -->([\d,]+)<!-- /facts -->", r"\1", text))
        with self.assertRaisesRegex(ValueError, "glyphs families/argon/"):
            facts.pages(self.root)
        for name in ("../secret.ttf", "families/argon/../../x.ttf", "/etc/x.ttf", "families/argon/fonts/ttf/x.woff2"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                facts.fill(self.root, facts.INDEX, f"<!-- facts:glyphs {name} -->1<!-- /facts -->", {})

    def test_catalogue_and_pack_agree(self):
        path = self.root / "pack/families.json"
        catalogue = json.loads(path.read_text())
        for families in (catalogue["families"][1:], [*catalogue["families"], dict(catalogue["families"][0], slug="newfont")]):
            path.write_text(json.dumps(dict(catalogue, families=families)))
            with self.assertRaisesRegex(ValueError, "disagree about (argon|newfont)$"):
                facts.pages(self.root)

    def test_iodine_in_card_and_guide(self):
        guide = self.root / facts.GUIDE
        guide.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / facts.GUIDE, guide)
        self.assertEqual(facts.strays(self.root), [])
        self.edit(facts.FAMILY, "https://iodine.impossibleos.co/", "https://symbols.impossibleos.co/")
        self.assertIn('<a href="https://symbols.impossibleos.co/">All symbols and their names</a>',
                      facts.pages(self.root)[self.root / facts.INDEX].decode())
        self.assertRegex(facts.strays(self.root)[0], facts.GUIDE)
        self.edit(facts.GUIDE, "(https://iodine.impossibleos.co/)", "(https://symbols.impossibleos.co/)")
        self.assertEqual(facts.strays(self.root), [])

    def test_family_links(self):
        members = facts.members(ROOT)
        linked = [one["address"] for one in members if one["linked"]]
        self.assertEqual({one["name"] for one in members if one["linked"]} >= {
            "Impossible OS", "Impossible SDK", "Impossible Brand", "Impossible Iodine"}, True)
        known = facts.values(ROOT)
        self.assertEqual(Links(known["family-html"]).found, [one["address"] for one in members if one["linked"] and one["header"]])
        self.assertLessEqual(len(Links(known["family-html"]).found), 4)  # The menu holds no more.
        self.assertEqual(Links(known["family-footer"]).found, linked)
        self.assertEqual(re.findall(r"\]\((\S+?)\)", known["family-markdown"]), linked)
        for one in members:
            if not one["linked"]:
                self.assertNotIn(one["address"], "".join(known.values()))

    def test_hostile_members(self):
        path = self.root / facts.FAMILY
        good = {"name": "Iodine", "short": "Iodine", "repository": "rizonesoft/Iodine",
                "address": "https://iodine.impossibleos.co/", "linked": True, "header": True}
        path.write_text(json.dumps([good]))
        self.assertEqual(facts.members(self.root), [good])
        for field, values in {
            "name": ["<b>x</b>", "a](https://example.org)", "x\ny", "", "x" * 61, 5, None, "a  b", "a "],
            "short": ["<script>", "&amp;", "a|b"],
            "repository": ["someone/Iodine", "rizonesoft/a/b", "rizonesoft/..", "rizonesoft/a b", "rizonesoft/x\n"],
            "address": ["http://iodine.impossibleos.co/", "https://example.org/", "https://impossibleos.co.example.org/",
                        "https://iodine.impossibleos.co:8443/", "https://user@iodine.impossibleos.co/",
                        "https://127.0.0.1/", "https://[::1]/", "https://a.b.impossibleos.co/",
                        "https://iodine.impossibleos.co/path", "https://iodine.impossibleos.co", "javascript:alert(1)",
                        "https://iodine.impossibleos.co/\n", "https://ximpossibleos.co/"],
            "linked": [1, "true", None],
            "header": [1, "true", None],
        }.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    path.write_text(json.dumps([dict(good, **{field: value})]))
                    with self.assertRaises(ValueError):
                        facts.values(self.root)
        for bad in ({}, [[]], [dict(good, extra=1)], [{k: v for k, v in good.items() if k != "short"}], [good, good]):
            with self.subTest(bad=bad):
                path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    facts.members(self.root)
        path.write_text('[{"name": "Iodine", "name": "Iodine"}]')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            facts.members(self.root)

    def test_nothing_else_counts_in_prose(self):
        # A number of families outside a part would grow old.
        for name in facts.PARTS:
            text = re.sub(r"<!-- facts:.*?<!-- /facts -->", "", (ROOT / name).read_text())
            self.assertNotRegex(html.unescape(text), r"(?i)\b(35|thirty-five) (system |font |specimen |famil)")


if __name__ == "__main__":
    unittest.main()
