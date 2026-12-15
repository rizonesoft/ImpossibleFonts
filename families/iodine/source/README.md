# Iodine build scripts

- `names.py`: reads the documented Segoe code points and names (`data/segoe-fluent-icons.csv`,
  `data/segoe-mdl2-assets.csv`, taken from the Microsoft Learn pages "Segoe Fluent Icons font" and
  "Segoe MDL2 Assets icons") and the Fluent icon list (`data/fluent_bases.json`).
- `match.py`, `extra.py`: match each Segoe name to a Fluent UI System Icons name (whole-name, exact,
  token and prefix rules, plus hand-picked matches in `extra.py`). Writes `auto_map.json`
  (a copy of the result used for 1.000 is `data/auto_map.json`).
- `overrides.py`: hand corrections after the review sheets: mirrored, flipped or turned icons, filled
  variants, and slots left empty on purpose.
- `build_iodine.py`: builds the font. Usage:
  `FLUENT_FONTS=path/to/fonts/ python3 -I build_iodine.py data/auto_map.json Iodine-Regular.ttf 1.25`
  where `FLUENT_FONTS` holds `FluentSystemIcons-Regular.ttf` and `FluentSystemIcons-Filled.ttf` from the
  `@fluentui/react-icons` npm package 2.0.348 (`lib/utils/fonts/`). 1.25 is the icon scale, from the
  median ink size of Segoe's icons against Fluent's at the same em.
- `sheet.py`: draws the review sheets in `../docs/checks/review/`.
- `make_woff2.py`: writes the WOFF2 web font.
- `gen_specimen.py`, `specimen_template.html`: write `../specimen/index.html`:
  `python3 -I gen_specimen.py ../docs/codepoints.csv specimen_template.html ../specimen/index.html`.

No script reads Segoe Fluent Icons or Segoe MDL2 Assets font files.
