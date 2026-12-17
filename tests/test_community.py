"""Public contribution routes and private reporting instructions."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class Community(unittest.TestCase):
    def test_glyph_form(self):
        form = yaml.safe_load((ROOT / ".github/ISSUE_TEMPLATE/glyph.yml").read_text())
        warning, *controls = form["body"]
        self.assertEqual(warning["type"], "markdown")
        for word in ("public", "crash", "SECURITY.md", "private", "proprietary"):
            self.assertIn(word, warning["attributes"]["value"])
        self.assertIn("[SECURITY.md](https://github.com/rizonesoft/ImpossibleFonts/blob/main/SECURITY.md)",
                      warning["attributes"]["value"])
        fields = {item["id"]: item for item in controls}
        self.assertEqual(len(fields), len(controls))
        self.assertEqual(set(fields), {"family", "style", "character", "size", "environment", "problem", "picture"})
        for key, field in fields.items():
            self.assertTrue(field["attributes"]["label"].strip())
            self.assertIs(field["validations"]["required"], key != "picture")
        self.assertEqual(fields["picture"]["type"], "textarea")
        self.assertIn("optional", fields["picture"]["attributes"]["label"].lower())
        for key, terms in {"family": ("family", "version"), "style": ("style", "weight"),
                           "character": ("character", "unicode"), "size": ("size", "units")}.items():
            for term in terms:
                self.assertIn(term, fields[key]["attributes"]["label"].lower())
        self.assertIn("reproduce", fields["problem"]["attributes"]["description"].lower())
        for word in ("observed", "expected"):
            self.assertIn(word, fields["problem"]["attributes"]["label"].lower())
        for word in ("application", "operating system"):
            self.assertIn(word, fields["environment"]["attributes"]["label"].lower())

    def test_private_contact(self):
        for file in ("SECURITY.md", "CODE_OF_CONDUCT.md"):
            policy = (ROOT / file).read_text().lower()
            self.assertIn("mailto:derick@rizonetech.com", policy)
            self.assertNotIn("report a vulnerability", policy)
            self.assertNotIn("/security/advisories", policy)
        security = (ROOT / "SECURITY.md").read_text().lower()
        for word in ("crash", "private", "public", "font file"):
            self.assertIn(word, security)

    def test_contribution_steps(self):
        guide = (ROOT / "CONTRIBUTING.md").read_text()
        for term in ("glyph.yml", "3.12", "3.13", "3.14", "LICENSES.md", "GPL-3.0-only", "Reserved Font Name",
                     "OFL", "GUST", "Arev", "Argon Narrow", "MIT", "copyright", "permission",
                     "build_molybdenum.py", "finish.py", "gen_specimen.py", "tools/site.py build",
                     "tools/pack.py build", "tools/pack.py check", "tools/site.py check", "tools/rebuild.py molybdenum",
                     "tests/publication_numbers.json", "docs/rebuild.md#reviewing-publication-numbers",
                     "docs/checks/review/molybdenum-controls.png", "docs/checks/review/molybdenum-slots.png",
                     "pack/families.json", "fontRevision", "site/molybdenum/", "docs/README.md", "unittest discover"):
            self.assertIn(term, guide)
        template = (ROOT / ".github/PULL_REQUEST_TEMPLATE.md").read_text().lower()
        for term in ("source", "permission", "licence", "copyright", "test", "specimen", "private"):
            self.assertIn(term, template)
