<!-- guide: sources="pack/families.json#families.carbon pack/bases.json#carbon families/carbon/source/build_calcium.py families/carbon/source/build_carbon.py families/carbon/source/finish_new.py" digest=c491a5cb9d80f753b8a2e017875b571f10b0bfa8 reviewed=2026-12-23 -->
# Building Carbon

The base comes from the four Carlito 1.104 styles (OFL). The Carbon recipe runs independently. The older joint build.sh and Calcium utilities below are outside this recipe.

Run from the repository root. Allow about 13 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py carbon
```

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
| `gen.py`, `template.html` | The specimen page in `../specimen/` (pass FAMILY TTF BASE_TTF OUTPUT to `gen.py`). |
| `fbsummary.py` | Compares a fontbakery JSON report for the new font with the base font's report. |

## Rules the build keeps

- No base glyph changes: same glyph id, advance width, side bearing, outline and hinting bytes.
- Vertical metrics, `fpgm`, `prep`, `cvt` and `gasp` are copied unchanged.
- Existing character mappings are never changed; new glyphs are only added after the last base glyph.
- The base fonts' own names (Carlito is a Reserved Font Name) never appear in the new fonts' names or file names.

Licence: the fonts and these scripts are under the SIL Open Font License 1.1, see `../OFL.txt`.
