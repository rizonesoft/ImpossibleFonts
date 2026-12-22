"""In a browser, both specimen pages of a family must draw their new letters with the released font."""
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
from molybdenum import read
from test_calcium import CHARS, CYRILLIC, GREEK

# Each family: its new letters and its released older font.
FAMILIES = {slug: (CYRILLIC + "\u02bc", f"tests/fixtures/serif/{slug.title()}-Regular.ttf")
            for slug in ("platinum", "boron", "cerium")}
DISPLAY = {"barium": "Barium-Regular", "copper": "Copper-Regular", "iridium": "Iridium-Regular", "francium": "Francium-Book"}
PROBE = """async ([family, letters]) => {
  await document.fonts.ready;
  const own = [...document.fonts].filter(f => f.family.replaceAll('"', '') === family);
  await Promise.all(own.map(f => f.load().catch(() => null)));
  const grid = [...document.querySelectorAll('#grid *')].filter(e => !e.children.length).map(e => e.textContent);
  const span = document.body.appendChild(document.createElement('span'));
  span.style.cssText = `position:absolute;white-space:pre;font:400 1024px "${family}",monospace;font-kerning:none;`
    + 'letter-spacing:0;font-size-adjust:none';
  const widths = [...letters].map(c => { span.textContent = c.repeat(4); return span.getBoundingClientRect().width / 4096; });
  span.remove();
  const button = [...document.querySelectorAll('#grid button')].find(b => b.textContent === letters[0]);
  let preview = null, chosen = null;
  if (button) {
    button.focus();
    button.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowRight', bubbles: true}));
    chosen = document.activeElement.textContent;
    preview = document.querySelector('#zoom').firstChild.textContent;
  }
  return {faces: own.map(f => f.status), grid, widths, preview, chosen};
}"""

# The display pages list their characters in another way: as one text, or as a list that opens in parts.
SHOWN = """async letters => {
  document.querySelector('[data-f=all]')?.click();
  const more = document.querySelector('#more');
  for (let i = 0; more && !more.hidden && i < 99; i++) more.click();
  const grid = document.querySelector('.glyphs') ?? document.querySelector('#grid');
  const family = getComputedStyle(grid.querySelector('button') ?? grid).fontFamily.split(',')[0].replaceAll(/["']/g, '');
  const rules = [...document.styleSheets].flatMap(sheet => [...sheet.cssRules]).filter(rule => rule instanceof CSSFontFaceRule)
    .filter(rule => rule.style.getPropertyValue('font-family').replaceAll(/["']/g, '') === family);
  const span = document.body.appendChild(document.createElement('span'));
  const faces = [...document.fonts].filter(f => f.family.replaceAll(/["']/g, '') === family);
  await Promise.all(faces.map(f => f.load().catch(() => null)));
  span.style.cssText = `position:absolute;white-space:pre;font:400 1024px "${family}",monospace;font-kerning:none;`
    + 'letter-spacing:0;font-size-adjust:none';
  const widths = [...letters].map(c => { span.textContent = c.repeat(4); return span.getBoundingClientRect().width / 4096; });
  span.remove();
  return {faces: faces.map(f => f.status), grid: grid.textContent, widths,
          files: rules.filter(rule => !rule.style.fontWeight || rule.style.fontWeight === '400')
            .filter(rule => rule.style.fontStyle !== 'italic').map(rule => rule.style.getPropertyValue('src'))};
}"""


class Specimens(unittest.TestCase):
    def setUp(self):
        api = self.enterContext(sync_playwright())
        self.browser = api.chromium.launch()
        self.addCleanup(self.browser.close)
        self.tab = self.browser.new_page()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def drawn(self, page, slug, letters):
        """The page loads its own faces, offers every new letter and sets each one at the released advance."""
        self.tab.goto(page.as_uri())
        found = self.tab.evaluate(PROBE, [slug.title(), letters])
        self.assertTrue(found["faces"], "no face")
        self.assertEqual(set(found["faces"]), {"loaded"}, "face not loaded")
        self.assertEqual([c for c in letters if c not in found["grid"]], [], "absent from the grid")
        self.assertIn(found["chosen"], letters[1:], "keyboard choice")
        self.assertEqual(found["preview"], found["chosen"], "keyboard preview")
        data = read(ROOT, f"families/{slug}/fonts/ttf/{slug.title()}-Regular.ttf", limit=2**22)
        with TTFont(io.BytesIO(data)) as font:
            cmap, em = font.getBestCmap(), font["head"].unitsPerEm
            for c, width in zip(letters, found["widths"], strict=True):
                self.assertAlmostEqual(width, font["hmtx"][cmap[ord(c)]][0] / em, delta=0.0005, msg=(c, "other font"))

    def shown(self, page, slug):
        """The list of a display page has every new letter, set in the released font."""
        self.tab.goto(page.as_uri())
        letters = CHARS if slug != "francium" else GREEK + "\u037e\u0384\u0385\u0387"
        found = self.tab.evaluate(SHOWN, letters)
        self.assertTrue(found["faces"], "no face")
        self.assertEqual(set(found["faces"]), {"loaded"}, "face not loaded")
        self.assertEqual([c for c in letters if c not in found["grid"]], [], "absent from the grid")
        [source] = found["files"]
        self.assertIn(f"f/{DISPLAY[slug]}.woff2", source, "face")
        with TTFont(io.BytesIO(read(ROOT, f"families/{slug}/fonts/ttf/{DISPLAY[slug]}.ttf", limit=2**22))) as font:
            cmap, em = font.getBestCmap(), font["head"].unitsPerEm
            for c, width in zip(letters, found["widths"], strict=True):
                self.assertAlmostEqual(width, font["hmtx"][cmap[ord(c)]][0] / em, delta=0.0005, msg=(c, "other font"))

    def test_display_pages(self):
        for slug, style in DISPLAY.items():
            for folder in (ROOT / "families" / slug / "specimen", ROOT / "site" / slug):
                with self.subTest(page=folder):
                    self.shown(folder / "index.html", slug)
            stale = self.tmp / slug
            shutil.copytree(ROOT / "families" / slug / "specimen", stale)
            with self.subTest(slug=slug, control="older font"):
                shutil.copyfile(ROOT / f"tests/fixtures/display/{style}.ttf", stale / f"f/{style}.woff2")
                with self.assertRaisesRegex(AssertionError, "other font"):
                    self.shown(stale / "index.html", slug)
            with self.subTest(slug=slug, control="missing font"):
                (stale / f"f/{style}.woff2").unlink()
                with self.assertRaisesRegex(AssertionError, "not loaded"):
                    self.shown(stale / "index.html", slug)

    def test_pages(self):
        for slug, (letters, old) in FAMILIES.items():
            for folder in (ROOT / "families" / slug / "specimen", ROOT / "site" / slug):
                with self.subTest(page=folder):
                    self.drawn(folder / "index.html", slug, letters)
            with self.subTest(slug=slug, control="older font"):
                stale = self.tmp / slug
                shutil.copytree(ROOT / "families" / slug / "specimen", stale)
                shutil.copyfile(ROOT / old, stale / f"f/{slug.title()}-Regular.woff2")
                with self.assertRaisesRegex(AssertionError, "other font"):
                    self.drawn(stale / "index.html", slug, letters)
            with self.subTest(slug=slug, control="no preview"):
                page = stale / "index.html"
                text = page.read_text(encoding="utf-8")
                self.assertEqual(text.count("addEventListener('focusin',preview)"), 1)
                page.write_text(text.replace("addEventListener('focusin',preview)", "addEventListener('unused',preview)"), encoding="utf-8")
                shutil.copyfile(ROOT / "families" / slug / f"specimen/f/{slug.title()}-Regular.woff2",
                                stale / f"f/{slug.title()}-Regular.woff2")
                with self.assertRaisesRegex(AssertionError, "keyboard preview"):
                    self.drawn(page, slug, letters)
            with self.subTest(slug=slug, control="missing font"):
                (stale / f"f/{slug.title()}-Regular.woff2").unlink()
                with self.assertRaisesRegex(AssertionError, "not loaded"):
                    self.drawn(stale / "index.html", slug, letters)


if __name__ == "__main__":
    unittest.main()
