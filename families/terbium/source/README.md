# Terbium source

Terbium is built by scripts from Fira Sans 4.203. Nothing is drawn by hand in a font editor; the added characters
are built from Fira's own strokes and letters by `tools/fira_stage1.py`.

## Inputs

- `base/FiraSans-*.ttf`: all 18 Fira Sans styles from the Google Fonts repository (`ofl/firasans`), unmodified,
  SIL OFL 1.1 (`base/FiraSans-OFL.txt`).
- Trebuchet MS's advance widths and line-spacing values, read from **your own licensed copy** of Trebuchet MS by
  `tools/msmetrics.py` into JSON files. No Trebuchet MS file, and none of those numbers, is included here.

## Steps

Python 3 with fontTools (4.69 used), ttfautohint-py and brotli.

```sh
python3 tools/msmetrics.py TREBUC.TTF   ms/TREBUC.json     # Regular, on your own copy
python3 tools/msmetrics.py TREBUCBD.TTF ms/TREBUCBD.json   # Bold
python3 tools/msmetrics.py TREBUCIT.TTF ms/TREBUCIT.json   # Italic
python3 tools/msmetrics.py TREBUCBI.TTF ms/TREBUCBI.json   # Bold Italic
python3 tools/build_terbium.py base ms out                 # out/stage1, out/unhinted, out/ttf, out/build-log.txt
```

1. Stage 1 (`tools/fira_stage1.py`): scales each style to a 2048-unit em (Trebuchet's), removes Fira's old hinting
   (it no longer fits the new grid), adds the missing characters, and renames the fonts (removing the Fira Sans
   trademark notice, as the name "Fira Sans" is a Mozilla trademark).
2. Stage 2 (`tools/respace.py`): Regular, Bold, Italic and Bold Italic get Trebuchet MS's own advance widths. The other
   14 weights get the same per-character change in proportion (the light weights follow Regular, the heavy ones Bold,
   Medium and SemiBold sit between). Outlines only move sideways; kerning is adjusted so every kerned pair keeps its
   ink-to-ink spacing.
3. Line spacing: Trebuchet MS's hhea and typo values; the Windows values keep Trebuchet's total height but sit lower,
   so Fira's deeper descenders are not clipped in GDI apps.
4. ttfautohint on every file (Windows compatibility mode) gives `out/ttf`.

## Checks

- `tools/verify_respace.py out/stage1/Terbium-Regular.ttf out/unhinted/Terbium-Regular.ttf ms/TREBUC.json`
  (and the same for Bold, Italic, Bold Italic) checks widths, sideways-only moves, mark placement and kerned spacing
  (`../docs/checks/metric-check.txt`).
- `tools/sheet.py` draws glyph sheets and `tools/render_hinted.py` renders hinted sample lines for the hand check.
- `python3 -m ots FILE` (opentype-sanitizer) for the browser sanitiser check.
