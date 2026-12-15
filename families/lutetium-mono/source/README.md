# Lutetium Mono source

Lutetium Mono is built by scripts from DejaVu Sans Mono 2.37. Nothing is drawn by hand in a font editor.

## Inputs

- `base/DejaVuSansMono*.ttf`: the four DejaVu Sans Mono styles from the official `dejavu-fonts-ttf-2.37`
  release, unmodified (`base/DejaVu-LICENSE`).
- Lucida Console's advance widths and line-spacing values, read from **your own licensed copy** of Lucida Console by
  `tools/msmetrics.py` into JSON files. No Lucida Console file, and none of those numbers, is included here.

## Steps

Python 3 with fontTools (4.69 used) and brotli.

```sh
python3 tools/msmetrics.py LUCON.TTF ms/LUCON.json         # on your own copy (one style)
python3 tools/build_lutetium.py base ms out                 # writes out/stage1 (added glyphs and features)
                                                            # and out/ttf (set to the Lucida Console cell), plus out/build-log.txt
```

Stage 1 (`tools/dejavu_stage1.py`) renames the fonts, adds the new characters and OpenType features and fills the
obliques. Stage 2 (`tools/respace.py`) gives every glyph the Lucida Console cell width, moving each outline sideways to stay centred, so only the space
around each glyph changes; combining accents take the same cell with outlines and anchors unmoved. DejaVu's own hinting
is kept.

## Checks

- `tools/verify_respace.py out/stage1/LutetiumMono-Regular.ttf out/ttf/LutetiumMono-Regular.ttf ms/LUCON.json` checks
  widths, that outlines only moved sideways, mark placement and kerned spacing (`../docs/checks/metric-check.txt`).
- `tools/sheet.py` draws glyph sheets and `tools/render_hinted.py` renders hinted sample lines for the hand check.
- `python3 -m ots FILE` (opentype-sanitizer) for the browser sanitiser check.

`fontlib.py`, `respace.py`, `symbols.py` and `msmetrics.py` are shared with Vanadium.
