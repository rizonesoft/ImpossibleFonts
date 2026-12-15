# Building Carbon and Calcium

Carbon (stands in for Calibri) and Calcium (stands in for Cambria) are built by the same set of scripts, so
this folder is the same in both families, apart from the Calcium 1.100 step at the end, whose scripts are only in
Calcium's copy, and Calcium's `gen.py` and `template.html`, which have extra fields for the 1.100 specimen text.

## What you need

- The official fonts this is built from, unchanged, from the Google Fonts repository:
  - Carlito 1.104: `Carlito-Regular.ttf`, `-Italic`, `-Bold`, `-BoldItalic` from github.com/google/fonts, `ofl/carlito`
  - Caladea 1.001: `Caladea-Regular.ttf`, `-Italic`, `-Bold`, `-BoldItalic` from github.com/google/fonts, `ofl/caladea`
- Python 3.10 or later with `fontTools` (4.60 or later), `skia-pathops`, `freetype-py`, `uharfbuzz` and `brotli`.
  `pillow` is only needed for the check images.

## Build

```sh
sh build.sh /path/to/carlito /path/to/caladea /path/to/out
```

This writes `out/carbon/fonts/{ttf,woff2}` and `out/calcium/fonts/{ttf,woff2}` and prints one `RESULT: PASS`
line per font from the metric check. Running it twice gives identical fonts except for the build date in `head`.

## What each script does

| Script | Role |
|---|---|
| `build.sh` | Runs everything below in order for all eight fonts. |
| `ttkit.py` | Shared helpers: adding glyphs after the base font's last glyph, composites, cmap, names, OS/2 ranges. |
| `symbols.py` | Draws the checkbox, tick, shape and star symbols from measurements of each font. |
| `build_carbon.py` | Carbon: Greek kerning copied from Latin look-alike pairs, symbols, hyphens, primes, leaders, currencies, names. |
| `build_calcium.py` | Calcium: figures (superiors, inferiors, fractions, tabular 9), spaces, symbols, currencies, case forms, names. |
| `calcium_viet.py` | Calcium's Vietnamese, Pinyin, Ţ ţ, comma-below letters and schwa, plus `ccmp` and `mark` for typed accents. |
| `finish_new.py` | Flattens nested components in new glyphs, lowers tall stacked capitals under a limit (`--fit 1040` for Calcium), and outlines new glyphs that use scaled components. |
| `add_stat.py` | Adds the STAT table (weight and italic) and removes old Mac name records. |
| `make_woff2.py` | Writes the web version of each finished TTF. |
| `verify.py` | Metric check against the base font: glyph ids, widths, outlines, hinting, vertical metrics, cmap, and shaping of every character pair. Prints `RESULT: PASS` or `FAIL`. |
| `render.py`, `beforeafter.py` | Glyph sheets and before/after images used in the docs. |
| `gen.py`, `template.html` | The specimen page in `../specimen/` (edit the font paths in `gen.py` to your own copies; `python3 -I gen.py OUT_DIR calcium`). |
| `fbsummary.py` | Compares a fontbakery JSON report for the new font with the base font's report. |

## Rules the build keeps

- No base glyph changes: same glyph id, advance width, side bearing, outline and hinting bytes.
- Vertical metrics, `fpgm`, `prep`, `cvt` and `gasp` are copied unchanged.
- Existing character mappings are never changed; new glyphs are only added after the last base glyph.
- The base fonts' own names (Carlito is a Reserved Font Name) never appear in the new fonts' names or file names.

Licence: the fonts and these scripts are under the SIL Open Font License 1.1, see `../OFL.txt`.

## Calcium 1.100: matching Cambria

1.100 is built from the 1.000 fonts above. Calcium's base, Caladea, turned out not to match Cambria 6.99's widths or
line spacing, so this step spaces Calcium to Cambria itself. It needs your own licensed Cambria: only its advance
widths and line-spacing values are read, into JSON files that stay on your computer and are not part of any release.

```sh
python3 -I msmetrics.py cambria.ttc  metrics/CAMBRIA.json  0   # Cambria Regular is font 0 in cambria.ttc
python3 -I msmetrics.py cambriab.ttf metrics/CAMBRIAB.json     # Bold
python3 -I msmetrics.py cambriai.ttf metrics/CAMBRIAI.json     # Italic
python3 -I msmetrics.py cambriaz.ttf metrics/CAMBRIAZ.json     # Bold Italic
python3 -I build_calcium_1100.py ../fonts-1.000/ttf metrics out
python3 -I check_1100.py out/ttf metrics
```

The released 1.100 fonts were built with all four files present (Cambria 6.99 Regular, Cambria 6.98 Bold, Italic
and Bold Italic). A style whose JSON is missing keeps its widths and takes its line spacing from `CAMBRIA.json`, so
the family keeps one line height. `build_calcium_1100.py` removes the old hinting, scales to 2048 units per em, makes the default
figures tabular (proportional ones move to `pnum`), respaces every glyph to Cambria's width with `respace.py` (outlines
move sideways only, kerned pairs keep their ink gap), narrows the few glyphs that can't fit otherwise (letters and ƒ by no more than 15%, symbols by no more than 28%;
anything that still doesn't fit overhangs its width evenly; spacing accents used inside accented letters, and the
italic fraction slash, are never narrowed, only moved; the two marks of Bold ‼ are narrowed one by one and set closer), sets Cambria's
line spacing, keeps tall stacked capitals under the Windows ascent, and hints with ttfautohint. Its log lists every
change. It needs `fontTools`, `uharfbuzz` and the `ttfautohint-py` package.

| Script | Role |
|---|---|
| `msmetrics.py` | Reads only advance widths and line-spacing values from a Cambria file you own, into JSON. |
| `build_calcium_1100.py` | The 1.100 build described above. Writes `ttf/`, `unhinted/`, `check/` and `build-log-1.100.txt`. |
| `respace.py` | The shared respacing code (the same as Argon, Germanium and Vanadium 1.100). |
| `check_1100.py` | Line spacing, outlines outside the Windows line box, widths against Cambria, and the figure widths. |
| `verify_respace.py` | Compares 1.100 with 1.000 (scaled): widths, sideways-only outline moves, mark placement, kerning. Needs `uharfbuzz`. |
| `kerngap.py` | Measures the ink gap of every kerned pair in two fonts and reports any that differ. |
| `make_docimg.py` | The before-and-after images in `../docs/images` (7, 8 and 10). |
| `sizes.py` | Hinted text at 11 to 20 px in all four styles (`../docs/checks/sizes-1.100.png`). |
