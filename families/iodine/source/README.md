# Building Iodine

The base comes from Fluent UI System Icons Regular and Filled from @fluentui/react-icons 2.0.348 (MIT). The map selects the open drawings. The scale depends on their bounds and the available cell.

Run from the repository root. Allow about 2 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine
```

- `names.py`: reads the documented Segoe code points and names (`data/segoe-fluent-icons.csv`,
  `data/segoe-mdl2-assets.csv`, taken from the Microsoft Learn pages "Segoe Fluent Icons font" and
  "Segoe MDL2 Assets icons") and the Fluent icon list (`data/fluent_bases.json`).
- `match.py`, `extra.py`: match each Segoe name to a Fluent UI System Icons name (whole-name, exact,
  token and prefix rules, plus hand-picked matches in `extra.py`). Writes `auto_map.json`
  (a copy of the result used for 1.000 is `data/auto_map.json`).
- `overrides.py`: hand corrections after the review sheets: mirrored, flipped or turned icons, filled
  variants, and slots left empty on purpose.
- `build_iodine.py` reads the map and verified Fluent fonts from the staged base folder. It computes the scale from the drawings and writes the TTF and icon map. The catalogue converts the TTF to WOFF2 with fontTools.
- `sheet.py`: draws the review sheets in `../docs/checks/review/`.
- `make_woff2.py`: writes the WOFF2 web font.
- `gen_specimen.py`, `specimen_template.html`: write `../specimen/index.html`:
  `python3 -I gen_specimen.py ../docs/codepoints.csv specimen_template.html ../specimen/index.html`.

No script reads Segoe Fluent Icons or Segoe MDL2 Assets font files.
