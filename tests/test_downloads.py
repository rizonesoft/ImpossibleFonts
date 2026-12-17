"""Downloads are for the latest release. Specimens can change before that release."""
from pathlib import Path
import json
import re
import unittest

import html5lib

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/"
FAMILIES = json.loads((ROOT / "pack/families.json").read_bytes())["families"]


def readme_links(text):
    lines = re.findall(r"^- \[([^\]]+)\]\(([^)]+)\)$", text, re.M)
    expected = {("Download " + f["name"] + " (ZIP)", BASE + f["slug"] + ".zip") for f in FAMILIES}
    expected.update({("Download the system collection (ZIP)", BASE + "system.zip"),
                     ("SHA256SUMS", BASE + "SHA256SUMS")})
    if set(lines) != expected or len(lines) != len(expected) or text.count(BASE) != len(expected):
        raise ValueError("expected each named release asset exactly once")


class Links(unittest.TestCase):
    def test_readme(self):
        text = (ROOT / "README.md").read_text()
        readme_links(text)
        for bad in (text.replace(BASE + "argon.zip", BASE + "gold.zip"),
                    text.replace(BASE + "gold.zip", "").replace(BASE + "argon.zip", BASE + "gold.zip"),
                    text.replace("Download Argon (ZIP)", "Download Gold (ZIP)"),
                    text.replace("argon.zip", "temp.zip").replace("gold.zip", "argon.zip").replace("temp.zip", "gold.zip"),
                    text + "\n- [Duplicate](" + BASE + "gold.zip)\n"):
            with self.assertRaises(ValueError):
                readme_links(bad)

    def test_published_downloads(self):
        for f in FAMILIES:
            slug = f["slug"]
            with self.subTest(slug=slug):
                local = (ROOT / "families" / slug / "specimen/index.html").read_text()
                self.assertNotIn(".zip", local.lower())
                page = (ROOT / "site" / slug / "index.html").read_text()
                dom = html5lib.parse(page, namespaceHTMLElements=False)
                nav = dom.find(".//*[@aria-label='Collection']")
                self.assertEqual([a.get("href") for a in nav.iter("a")], ["../", BASE + slug + ".zip"])
                self.assertEqual(page.count(BASE), 1)
                self.assertEqual(page.lower().count(".zip"), 1)
                self.assertIn("Download " + f["name"] + " (ZIP)", "".join(nav.itertext()))
                self.assertIn("latest release", "".join(nav.itertext()))
