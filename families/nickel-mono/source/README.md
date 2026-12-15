# Nickel Mono source

Follow [the private measurement procedure](../../../docs/private-metrics.md) before building. Set `IMPOSSIBLE_METRICS` to the verified snapshot digest.

Nickel Mono is built by scripts from Inconsolata's variable font. Nothing is drawn by hand in a font
editor: the terminal characters (box drawing, blocks, Braille, legacy computing, Powerline, prompt
symbols) are generated from their Unicode descriptions on the Consolas cell, and Inconsolata's own
letters are kept.

## Inputs

- `base/Inconsolata[wdth,wght].ttf`: Inconsolata 3.001, unmodified, from the Google Fonts repository
  (`ofl/inconsolata`), SIL OFL 1.1 (`base/Inconsolata-OFL.txt`).

## Steps

Python 3 with fontTools, ttfautohint-py, skia-pathops and brotli.

```sh
python3 tools/prep.py base/Inconsolata[wdth,wght].ttf stage1   # 2048 upm, width pinned to the private cell, 3 weight masters
python3 tools/build_nickel.py stage1 stage2                     # terminal set, Consolas metrics, oblique masters, variable fonts
python3 tools/finish_nickel.py stage2 out                       # names, STAT, .notdef, 16 hinted statics, WOFF2
```

`out/fonts/` then holds `ttf/`, `variable/` and `woff2/` as shipped.

## Checks

- `python3 tools/verify_nickel.py out/fonts/ttf/NickelMono-Regular.ttf Regular` checks the regular style and prints counts and match results.
- `tools/glyphsheet.py`, `tools/cellgrid.py`, `tools/tile.py` and `tools/small_sizes.py` draw the
  glyph sheets, the exact-cell grid and the small-size samples used for the hand check.
- `tools/doc_images.py` and `tools/specimen.py nickel OUTDIR` make the pictures in `docs/images/` and
  the specimen page.

`gen.py`, `kit.py` and `common.py` are the glyph generators shared with Cobalt Mono and Tellurium Mono.
