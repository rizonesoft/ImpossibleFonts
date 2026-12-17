"""Downloads are for the latest release. Specimens can change before that release."""
from pathlib import Path
import json
import unittest

import html5lib
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/"
FAMILIES = json.loads((ROOT / "pack/families.json").read_bytes())["families"]


def readme_links(text, page):
    page.set_content(MarkdownIt("commonmark").render(text))
    lines = page.locator("a[href]").evaluate_all("""(anchors, base) => anchors
        .filter(a => a.href.startsWith(base) && a.checkVisibility({opacityProperty:true, visibilityProperty:true}))
        .map(a => [a.innerText, a.href])""", BASE)
    lines = [tuple(link) for link in lines]
    expected = {("Download " + f["name"] + " (ZIP)", BASE + f["slug"] + ".zip") for f in FAMILIES}
    expected.update({("Download the system collection (ZIP)", BASE + "system.zip"),
                     ("SHA256SUMS", BASE + "SHA256SUMS")})
    if set(lines) != expected or len(lines) != len(expected) or text.count(BASE) != len(expected):
        raise ValueError("expected each named release asset exactly once")


class Links(unittest.TestCase):
    def test_readme(self):
        text = (ROOT / "README.md").read_text()
        api = self.enterContext(sync_playwright())
        browser = api.chromium.launch()
        self.addCleanup(browser.close)
        page = browser.new_page(java_script_enabled=False, offline=True, service_workers="block")
        page.route("**/*", lambda route: route.abort())
        readme_links(text, page)
        for bad in (text.replace("## Downloads", "<!--\n## Downloads").replace("## How do I install", "-->\n## How do I install"),
                    text.replace("## Downloads", "```\n## Downloads").replace("## How do I install", "```\n## How do I install"),
                    text.replace(BASE + "argon.zip", BASE + "gold.zip"),
                    text.replace(BASE + "gold.zip", "").replace(BASE + "argon.zip", BASE + "gold.zip"),
                    text.replace("Download Argon (ZIP)", "Download Gold (ZIP)"),
                    text.replace("argon.zip", "temp.zip").replace("gold.zip", "argon.zip").replace("temp.zip", "gold.zip"),
                    text + "\n- [Duplicate](" + BASE + "gold.zip)\n"):
            with self.assertRaises(ValueError):
                readme_links(bad, page)

    def test_install_paths_and_publisher_invocation(self):
        readme = (ROOT / "README.md").read_text().split("## How do I install them?")[1].split("## ")[0]
        for name in ("system/impossible-os-font-substitutes.reg", "substitution/45-impossible-os-fonts.conf"):
            self.assertTrue((ROOT / name).is_file())
            self.assertIn(name, readme)
        self.assertIn("repository only", readme)
        for f in FAMILIES:
            home = ROOT / "families" / f["slug"]
            for folder in ("woff2", "otc" if f["slug"] == "neodymium" else "ttf"):
                self.assertTrue((home / "fonts" / folder).is_dir())
                self.assertIn("<slug>/fonts/" + folder + "/", readme)
        self.assertIn('python tools/os_sync.py release "$version" "$changes"', (ROOT / "docs/site.md").read_text())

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
