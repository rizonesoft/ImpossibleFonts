# Building Tellurium Mono

Requirements: Python 3.10 or newer, `fontTools` (4.60+) and `skia-pathops`. Pillow with raqm is
only needed for the check pictures, `uharfbuzz` for shaping checks, and `ots` / `fontbakery` for
validation.

1. Get the base: `CascadiaCode[wght].ttf`, `CascadiaCode-Italic[wght].ttf` and `OFL.txt` from the
   Google Fonts repository, folder `ofl/cascadiacode` (version 2407.024), into for example `base/cascadia/`.
2. Build (about 15 seconds):
   `python3 tools/build_tellurium.py base/cascadia build/`
   This writes the two variable fonts, `static/` with the 10 static instances, and `build-report.json`.
   The build stops with an error if "Cascadia" appears in any name other than the copyright and
   credit fields (the licence's Reserved Font Name rule).
3. Check widths against the base:
   `python3 tools/verify_metrics.py "base/cascadia/CascadiaCode[wght].ttf" "build/TelluriumMono[wght].ttf"`
4. Pictures: `tools/sheet.py FONT OUT SIZE COLS WEIGHT < codepoints.hex`, `tools/tile.py`, `tools/compare.py`.

## What the build does

1. Moves every ligature lookup out of `calt` into a new `dlig` feature, keeping in `calt` only the
   `ď` contextual spacing and the Arabic forms.
2. Rescales the block elements and Symbols for Legacy Computing (U+2580 to U+259F, U+1FB00 to
   U+1FBFF, U+1CC00 to U+1CEBF) from the GDI cell (-480 to 2226) to the typographic line (-480 to 1900).
3. Draws Powerline, 31 legacy pieces and 16 prompt symbols at the three masters (200, 400, 700)
   and stores them as variable glyphs where the outlines are compatible, flat otherwise.
4. Renames everything to Tellurium Mono and makes the static instances.

`gen.py`, `kit.py` and `common.py` are shared with Cobalt Mono.
