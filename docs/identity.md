# The Impossible Fonts identity

A tile of the periodic table, because every family is named after an element. It carries the number of families and the letters Aa in Selenium UI, with a second tile behind it for the collection. The owner chose it on 2026-12-15 from three directions (element, letterpress type, letter outline).

| File | Use |
| --- | --- |
| `icon/icon.svg` | Above 64 pixels |
| `icon/icon-small.svg` | 64 pixels and below: one tile, bolder letters |
| `icon.ico`, `png/` | Windows, the shortcuts and the website |
| `banner-light.png`, `banner-dark.png` | The head of the README |
| `social-preview.png` | GitHub, Settings, Social preview (set by hand: GitHub has no API for it) |

All of them are in `identity/impossible-fonts/`. The rules are those of Impossible OS: a 48 grid, seen from the front, lit from above, no outlines, the logo's blues.

Render everything, the SVG sources included, with `uv run --no-project --with-requirements tools/requirements.txt --with pillow --with playwright python tools/identity.py`. It needs `rsvg-convert`, a Chromium, the Brand checkout beside this one for the Silk wallpaper, and the network for Plus Jakarta Sans.
