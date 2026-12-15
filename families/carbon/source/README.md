# Building Carbon and Calcium

Carbon (stands in for Calibri) and Calcium (stands in for Cambria) are built by the same set of scripts, so
this folder is identical in both families.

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
| `gen.py`, `template.html` | The specimen page in `../specimen/` (edit the paths at the top of `gen.py` to your own copies). |
| `fbsummary.py` | Compares a fontbakery JSON report for the new font with the base font's report. |

## Rules the build keeps

- No base glyph changes: same glyph id, advance width, side bearing, outline and hinting bytes.
- Vertical metrics, `fpgm`, `prep`, `cvt` and `gasp` are copied unchanged.
- Existing character mappings are never changed; new glyphs are only added after the last base glyph.
- The base fonts' own names (Carlito is a Reserved Font Name) never appear in the new fonts' names or file names.

Licence: the fonts and these scripts are under the SIL Open Font License 1.1, see `../OFL.txt`.
