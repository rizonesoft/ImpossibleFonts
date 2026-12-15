# Building Molybdenum

Needs Python 3 with fontTools, skia-pathops, Pillow and ttfautohint-py. There is no base font: every glyph is drawn
in `build_molybdenum.py`.

```
python3 -I source/build_molybdenum.py build/raw.ttf docs/molybdenum-mapping.csv
python3 -m ttfautohint --symbol --no-info --windows-compatibility build/raw.ttf build/hinted.ttf
python3 -I source/finish.py build/hinted.ttf fonts/ttf/Molybdenum-Regular.ttf fonts/woff2/Molybdenum-Regular.woff2
python3 -I source/make_docs.py molybdenum fonts/ttf/Molybdenum-Regular.ttf docs/molybdenum-mapping.csv .   # mapping table and samples
python3 -I source/sheet_molyb.py fonts/ttf/Molybdenum-Regular.ttf samples/molybdenum-controls.png          # layered controls
python3 -I source/sheet.py fonts/ttf/Molybdenum-Regular.ttf build/review                                   # all slots
python3 -I source/gen_specimen.py molybdenum . specimen/f                                                                      # specimen/index.html
```

The rebuild gives the released font byte for byte (checked).

## Files

- `build_molybdenum.py`: the drawings, one line or a few per slot, on a 0 to 1 square (one em). Check box frames
  use a 13-unit grid and radio rings a 12-unit grid so their layers fit together.
- `finish.py`: sets the hinted-font flag and writes the WOFF2.
- `sheet_molyb.py`, `sheet.py`: review sheets.
- `make_docs.py`: mapping table and samples.
- `gen_specimen.py`: the specimen page.
