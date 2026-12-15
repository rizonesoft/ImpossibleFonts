# Thallium source

Thallium is built by scripts from DejaVu Sans Condensed 2.37. Nothing is drawn by hand in a font editor.

## Inputs

- `base/DejaVuSansCondensed*.ttf`: the four DejaVu Sans Condensed styles from the official `dejavu-fonts-ttf-2.37`
  release, unmodified (`base/DejaVu-LICENSE`).
- Tahoma's advance widths and line-spacing values, read from **your own licensed copy** of Tahoma by
  `tools/msmetrics.py` into JSON files. No Tahoma file, and none of those numbers, is included here.

## Steps

Python 3 with fontTools (4.69 used) and brotli.

```sh
python3 tools/msmetrics.py TAHOMA.TTF   ms/TAHOMA.json      # once per style, on your own copy
python3 tools/msmetrics.py TAHOMABD.TTF ms/TAHOMABD.json
python3 tools/build_thallium.py base ms out                 # writes out/stage1 (added glyphs and features)
                                                            # and out/ttf (spaced to Tahoma), plus out/build-log.txt
```

Stage 1 (`tools/dejavu_stage1.py`) renames the fonts, adds the new characters and OpenType features and fills the
obliques. Stage 2 (`tools/respace.py`) moves every outline sideways inside its new advance width, so only the space
around each glyph changes; kerning is adjusted so every kerned pair keeps its ink-to-ink spacing. DejaVu's own hinting
is kept.

## Checks

- `tools/verify_respace.py out/stage1/Thallium-Regular.ttf out/ttf/Thallium-Regular.ttf ms/TAHOMA.json` checks
  widths, that outlines only moved sideways, mark placement and kerned spacing (`../docs/checks/metric-check.txt`).
- `tools/sheet.py` draws glyph sheets and `tools/render_hinted.py` renders hinted sample lines for the hand check.
- `python3 -m ots FILE` (opentype-sanitizer) for the browser sanitiser check.

`fontlib.py`, `respace.py`, `symbols.py` and `msmetrics.py` are shared with Vanadium.
