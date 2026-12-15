# Building Tungsten Dings and Rhodium Web

One build script makes all four symbol fonts (Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3 and Rhodium Web);
the same source ships in both folders. Needs Python 3 with fontTools, skia-pathops, brotli and Pillow.

```
python3 -I source/get_bases.py bases/                 # downloads the Noto bases from google/fonts, fixes weight 400
python3 -I source/build_dings.py --bases bases/inst --data source/data --out build/
python3 -I source/make_woff2.py build/woff2 build/*.ttf
python3 -I source/make_docs.py build source/data .    # mapping tables, coverage, gaps, review sheets
python3 -I source/make_samples.py build .             # sample images and text
python3 -I source/gen_specimen.py build .             # specimen/index.html
```

Rebuilding from these files gives the same outlines and character maps as the released fonts.

## Inputs (source/data)

- `wingdings.txt`, `wingdings2.txt`, `wingdings3.txt`, `webdings.txt`: slot to Unicode character, written as
  `slot unicode|...` in hex. From Unicode's published Wingdings/Webdings mappings (Unicode 7.0; tables at
  alanwood.net), with the hand corrections listed in docs/README.md.
- `slot_metrics.json`: numbers measured from the Microsoft fonts: units per em, line heights, PANOSE, and per slot
  the advance width and ink box. No outlines or other data from those fonts are kept.
- `overrides.json`: per-slot choices made after review (prefer Noto Emoji for a slot, embolden a slot, or draw it
  new).

## How the build places a symbol

For each slot it takes the Unicode character's drawing from the first base font that has it (Noto Sans Symbols 2,
then Noto Sans Symbols, Noto Sans Math, Noto Sans, Noto Emoji), scales it to fill the original's ink box (by area
when the shapes differ a lot, kept inside the advance width and line), and gives it the original's advance width.
The character map is Windows Symbol (3,0) only, U+F020 to U+F0FF plus the 0x20 to 0xFF mirror.
