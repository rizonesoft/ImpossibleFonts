# Building Cobalt Mono

Requirements: Python 3.10 or newer, `fontTools` (4.60+) and `skia-pathops`. Pillow with raqm is
only needed for the check pictures, and `ots` / `fontbakery` for validation.

1. Get the base: the four Cousine TTFs and `OFL.txt` from the Google Fonts repository,
   folder `ofl/cousine` (version 1.241). Put them in a folder, for example `base/cousine/`.
2. Build:
   `python3 tools/build_cobalt.py base/cousine build/`
   This writes `CobaltMono-{Regular,Italic,Bold,BoldItalic}.ttf` and `build-report.json`.
3. Check widths against the base (must print `"PASS": true` for every style):
   `python3 tools/verify_metrics.py base/cousine/Cousine-Regular.ttf build/CobaltMono-Regular.ttf`
4. Pictures for the hand check:
   - `python3 tools/sheet.py build/CobaltMono-Regular.ttf sheet.png 40 24 < codepoints.hex` (hex codepoints on stdin)
   - `python3 tools/tile.py build/CobaltMono-Regular.ttf grid.png - 14,20,28 < sample.txt` (terminal grid)
   - `python3 tools/compare.py spec.json` (before and after pictures)

## Files

| File | Purpose |
|---|---|
| `tools/build_cobalt.py` | The build: adds and redraws glyphs, adds the zero features, renames, checks widths |
| `tools/gen.py` | Procedural drawing of box drawing, blocks, shades, Braille, legacy symbols, Powerline and prompt symbols from a few cell measurements |
| `tools/kit.py` | Outline helpers (rectangles, strokes, rings, boolean union and difference via skia-pathops) |
| `tools/common.py` | Font table helpers (cmap, glyph insertion, GSUB features, name table) |
| `tools/verify_metrics.py` | Width and vertical-metric comparison with the base |
| `tools/sheet.py`, `tools/tile.py`, `tools/compare.py` | Check pictures |

The same `gen.py`, `kit.py` and `common.py` are used for Tellurium Mono.
