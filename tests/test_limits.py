"""docs/limits.md answers every rough edge that a family guide lists, and the system knows its default faces."""

import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = re.compile(r"^(?:- |\d+\. )", re.M)
LISTED = "61cf14b860d38899ea4bab78914fc1453fda1610"  # The last commit with the open points of the collection guide.
DEFAULTS = {"sans-serif": "Indium", "serif": "Titanium", "monospace": "Tellurium Mono", "emoji": "Neon"}


def part(text, heading):
    found = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return found[1] if found else ""


def entries(text):
    """The list items of a part, each on one line."""
    starts = [m.start() for m in ENTRY.finditer(text)]
    parts = [text[a:b].split("\n\n")[0] for a, b in zip(starts, [*starts[1:], len(text)])]
    return [re.sub(r"^(?:- |\d+\. )", "", " ".join(one.split())) for one in parts]
HEADING = re.compile(r"(?:<!-- guide: .* -->\n)?# (.+?) \d")


def sources():
    """The rough edges of each family guide."""
    result = {}
    for guide in sorted((ROOT / "families").glob("*/docs/README.md")):
        text = guide.read_text()
        result[HEADING.match(text)[1]] = entries(part(text, "Known rough edges"))
    return result


def answers(text=None):
    text = text or (ROOT / "docs/limits.md").read_text()
    names = re.findall(r"^## (.+)$", text, re.M)
    if len(set(names)) != len(names):
        raise ValueError("repeated family")
    return {name: entries(part(text, name)) for name in names}


def second_list(guide):
    """What the collection guide says of limits beyond its one link. Its headings are all known."""
    known = {"Current checks", "The families", "Substitution files", "Install", "Limits", "Licences"}
    limits = part(guide, "Limits").strip()
    return [h for h in re.findall(r"^#{2,} (.+)$", guide, re.M) if h not in known] + limits.split("\n")[1:] + ENTRY.findall(limits)


def collection_points():
    """The open points that the collection guide held until docs/limits.md took them over."""
    guide = subprocess.check_output(["git", "cat-file", "blob", f"{LISTED}:docs/collection/README.md"], cwd=ROOT, text=True)
    return entries(part(guide, "Open points"))


def label(entry):
    """How the reviewed pairs name an entry: its first words, and a digest of all of it."""
    return [entry[:70], hashlib.sha256(entry.encode()).hexdigest()[:16]]


def reconcile(pairs, guides, rows, points):
    """Every source entry has the answer it was reviewed with, once, in the same place."""
    whole = "Whole collection"
    if pairs["families"].keys() != guides.keys() or rows.keys() != guides.keys() | {whole}:
        raise ValueError("changed families")
    for name in guides:
        if [[*label(a), *label(b)] for a, b in zip(guides[name], rows[name])] != pairs["families"][name] \
                or not len(guides[name]) == len(rows[name]) == len(pairs["families"][name]):
            raise ValueError(f"unreviewed limits of {name}")
    if [label(row) for row in rows[whole]] != pairs["whole"]:
        raise ValueError("unreviewed limits of the collection")
    if [label(point) for point in points] != [pair[:2] for pair in pairs["collection"]]:
        raise ValueError("lost open point")
    for name, own in rows.items():  # Two families can share a limit. One family cannot have it twice.
        if len(set(own)) != len(own):
            raise ValueError(f"repeated limit of {name}")
    for *_, answer in pairs["collection"]:
        if not answer or not isinstance(answer, str) and any(
                [head, digest] not in [label(row) for row in rows[name]] for name, head, digest in answer):
            raise ValueError("open point without its answer")


class Limits(unittest.TestCase):
    def test_reviewed_pairs(self):
        """Each open point went over with its own answer. A lost, repeated, moved or reworded entry needs a new look."""
        state = [json.loads((ROOT / "tests/fixtures/limits.json").read_text()), sources(), answers(), collection_points()]
        reconcile(*state)

        def drop(pairs, guides, rows, points):
            del guides["Neon"][0], rows["Neon"][0]

        def repeat(pairs, guides, rows, points):
            guides["Neon"][0], rows["Neon"][0] = guides["Neon"][1], rows["Neon"][1]

        def swap(pairs, guides, rows, points):
            rows["Neon"][:2] = rows["Neon"][1::-1]

        def reword(pairs, guides, rows, points):
            rows["Whole collection"][3] += " Soon."

        def lose(pairs, guides, rows, points):
            del points[4]

        def unanswer(pairs, guides, rows, points):
            pairs["collection"][4][2] = [["Neon", *label("Another limit.")]]

        text = (ROOT / "docs/limits.md").read_text()
        with self.assertRaisesRegex(ValueError, "repeated family"):
            answers(text + "\n## Neon\n" + part(text, "Neon"))
        for plant in (drop, repeat, swap, reword, lose, unanswer):
            with self.subTest(fault=plant.__name__):
                changed = copy.deepcopy(state)
                plant(*changed)
                with self.assertRaisesRegex(ValueError, "unreviewed|lost|repeated|without its answer"):
                    reconcile(*changed)

    def test_every_edge_is_answered(self):
        limits = (ROOT / "docs/limits.md").read_text()
        guides = sorted((ROOT / "families").glob("*/docs/README.md"))
        self.assertEqual(len(guides), 35)
        names = set()
        for guide in guides:
            text = guide.read_text()
            name = HEADING.match(text)[1]
            names.add(name)
            with self.subTest(family=name):
                edges, answers = part(text, "Known rough edges"), part(limits, name)
                self.assertGreater(len(ENTRY.findall(edges)), 0)
                self.assertEqual(len(ENTRY.findall(answers)), len(ENTRY.findall(edges)))
        self.assertEqual(set(re.findall(r"^## (.+)$", limits, re.M)), names | {"Whole collection"})
        for line in filter(ENTRY.match, limits.split("## Whole collection")[1].splitlines()):
            # What you notice, the answer and its reason.
            self.assertRegex(line, r"^\d+\. .+[.] \*\*(?:Kept\.\*\* \S.+|Planned\*\* in `D\d\d T\d\d §\d+`.*)[.]$")
        # A planned answer names a section that is there and still open.
        for domain, file, number in re.findall(r"\*\*Planned\*\* in `D(\d\d) T(\d\d) §(\d+)`", limits):
            [path] = (ROOT / "todo").glob(f"{domain}-*/TODO-{file}-*.md")
            [row] = re.findall(rf"^\| \d+ \| §{number} \|.*\| \[(.)\] \|$", path.read_text(), re.M)
            self.assertEqual(row, " ", f"D{domain} T{file} §{number} is not open")

    def test_labels_name_the_current_version(self):
        release = re.search(r"^## (\d+\.\d+) ", (ROOT / "CHANGELOG.md").read_text(), re.M)[1]
        labelled = [*(ROOT / "substitution").glob("*.*"), *(ROOT / "system").glob("*.reg"), ROOT / "site/index.html"]
        self.assertGreaterEqual(len(labelled), 5)
        for name in labelled:
            with self.subTest(file=name.name):
                self.assertEqual(set(re.findall(r"Impossible OS fonts (\d+\.\d+)", (ROOT / name).read_text())), {release})
        versions = {f["name"]: f["version"] for f in json.loads((ROOT / "pack/families.json").read_text())["families"]}
        table = re.findall(r"^\| \d+ \| (.+?) \|.* \| (\d\.\d{3}) \|", (ROOT / "docs/collection/README.md").read_text(), re.M)
        self.assertEqual({name.split(",")[0]: version for name, version in table}, versions)

    def test_glyph_counts_of_the_site(self):
        """The glyph count on a family's tile is that of one of its fonts."""
        from fontTools.ttLib import TTFont
        page = (ROOT / "site/index.html").read_text()
        cards = dict(re.findall(r'<article class="card[^>]*id="([^"]+)">(.*?)</article>', page, re.S))
        self.assertEqual(cards.keys(), {f["slug"] for f in json.loads((ROOT / "pack/families.json").read_text())["families"]})
        for slug, card in cards.items():
            styles = re.sub(r"<!-- /?facts[^>]*-->", "", re.search(r"<dt>Styles</dt><dd>(.*?)</dd>", card)[1])
            said = re.search(r"(?:([\d,]+) (?:to|or|and) )?([\d,]+) glyphs", styles)
            fonts = dict(re.findall(r"facts:glyphs (\S+) -->([\d,]+)", card))
            named = re.search(r"glyphs in (?:the )?([A-Z0-9][A-Za-z0-9]*(?: Regular)?)", styles)
            for font, number in fonts.items():
                # The text names the font that is counted, and every other tile counts the Regular one.
                style = named[1].replace(" ", "") if named else "Bitmap" if "bitmap" in font else "Regular"
                with TTFont(ROOT / font, fontNumber=0, lazy=True) as opened, self.subTest(font=font, says=styles):
                    names = "".join(str(opened["name"].getDebugName(n)) for n in (1, 2, 16, 17)) + font
                    self.assertIn(style, re.sub(r"[ -]", "", names))
                    self.assertIn(style, font.replace("-", ""))
            files = [f for f in (ROOT / "families" / slug / "fonts").rglob("*") if f.suffix in {".ttf", ".otf", ".ttc"}]
            counts = {TTFont(f, fontNumber=0, lazy=True)["maxp"].numGlyphs for f in files}
            with self.subTest(family=slug, says=styles):
                self.assertTrue(said and {int(n.replace(",", "")) for n in said.groups() if n} <= counts, counts)

    def test_one_list(self):
        guide = (ROOT / "docs/collection/README.md").read_text()
        self.assertTrue("(../limits.md)" in guide, "the collection guide does not link the limits")
        self.assertEqual(second_list(guide), [])
        for heading, point in (("Remaining limits", "- One more."), ("Open points", "One more.")):
            self.assertEqual(second_list(f"{guide}\n## {heading}\n\n{point}\n"), [heading])
        self.assertTrue(second_list(guide.replace("\n## Licences", "\n- One more.\n\n## Licences")))
        rows = [line for line in guide.split("\n") if line.startswith("|") and len(line) > 120]
        self.assertEqual(rows, [], "a table row wraps")

    def test_default_faces(self):
        """fontconfig, with only our fonts installed, answers each generic name."""
        self.assertTrue(shutil.which("fc-match"), "fontconfig is required")
        prefer = '<alias binding="same"><family>{}</family><prefer><family>Gold</family></prefer></alias>'
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)

            def match(pattern, earlier="", later=""):
                config = work / "fonts.conf"
                config.write_text(f'''<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>
<dir>{ROOT / "system"}</dir><cachedir>{work / "cache"}</cachedir>{earlier}
<include>{ROOT / "substitution/45-impossible-os-fonts.conf"}</include>{later}</fontconfig>''')
                # A plain hyphen starts the size in fontconfig's own notation.
                result = subprocess.run(["fc-match", "-f", "%{family[0]}|%{file}", pattern.replace("-", r"\-")], check=True,
                                        env={**os.environ, "FONTCONFIG_FILE": str(config)},
                                        capture_output=True, text=True, timeout=120)
                family, file = result.stdout.split("|")
                self.assertEqual(Path(file).parent, ROOT / "system")
                return family

            for generic, family in DEFAULTS.items():
                with self.subTest(generic=generic):
                    self.assertEqual(match(generic), family)
                    self.assertEqual(match(generic, later=prefer.format(generic)), family, "a later file took over")
            for name, found, wanted in (
                    ("a named serif that is installed", match("Platinum,serif"), "Platinum"),
                    ("a named serif that is missing", match("Georgia,serif"), "Germanium"),
                    ("an unknown name", match("Nobody,serif"), "Titanium"),
                    ("a choice made in an earlier file", match("serif", earlier=prefer.format("serif")), "Gold"),
                    ("Chinese text", match("sans-serif:lang=zh\\-cn".replace("\\-", "-")), "Neodymium SC")):
                with self.subTest(case=name):
                    self.assertEqual(found, wanted)


if __name__ == "__main__":
    unittest.main()
