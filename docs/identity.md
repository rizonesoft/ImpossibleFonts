<!-- guide: sources="tools/identity.py" digest=8f59a02d reviewed=2026-12-23 -->
# The Impossible Fonts identity

A tile of the periodic table, because every family is named after an element. It carries the number of families and the letters Aa in Selenium UI, with a second tile behind it for the collection. The owner chose it on 2026-12-15 from three directions (element, letterpress type, letter outline).

| File | Use |
| --- | --- |
| `icon/icon.svg` | Above 64 pixels |
| `icon/icon-small.svg` | 64 pixels and below: one tile, bolder letters |
| `icon.ico`, `png/` | Windows, the shortcuts and the website |
| `banner-light.png`, `banner-dark.png` | The head of the README |
| `inputs.json` | The digest of everything that the banners show |
| `social-preview.png` | GitHub, Settings, Social preview (set by hand: GitHub has no API for it) |

All of them are in `identity/impossible-fonts/`. The rules are those of Impossible OS: a 48 grid, seen from the front, lit from above, no outlines, the logo's blues.

Render everything, the SVG sources included, with `uv run --no-project --with-requirements tools/requirements.txt --with pillow --with playwright python tools/identity.py`. It needs `rsvg-convert`, a Chromium and the network.

`python tools/identity.py banner` draws the two banners alone, without `rsvg-convert`. `python tools/identity.py check` needs no network and names each font, picture or sentence that changed since they were drawn. The daily job of `docs/site.md` runs both.

`inputs.json` lists what the banners are made of. The Silk wallpapers come from Impossible Wallpapers and Plus Jakarta Sans from google/fonts, each read from GitHub at the commit that the file names and refused when its digest differs. To take a newer one, change the commit and the digest there and run `banner`. Do not type the other digests: `banner` writes them.
