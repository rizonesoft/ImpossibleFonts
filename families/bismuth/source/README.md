# Bismuth source

Everything needed to rebuild Bismuth 1.000 from scratch. Python 3 with Pillow, fontTools (with brotli),
freetype-py and opentype-sanitizer; `bdftopcf`, `pcf2bdf` and FontForge (for the OTB files).

| File | What it does |
|---|---|
| `inputs/ter-u12n.bdf`, `ter-u16n.bdf`, `ter-u18n.bdf` | Terminus Font 4.49.1, normal weight, Unicode (OFL 1.1, see `inputs/licences/Terminus-OFL.txt`) |
| `inputs/4x6.bdf`, `5x8.bdf` | X11 misc-fixed, public domain (see `inputs/licences/xfonts-base-copyright.txt`) |
| `cp437.py` | IBM code page 437 byte to Unicode table (graphic form, 0x01-0x1F symbols, 0x7F house) |
| `bdflib.py` | Small BDF reader |
| `cells.py` | The per-size recipe: places each base glyph in its cell, emboldens or squeezes where needed, draws box lines, blocks and shades, and holds the few hand-drawn glyphs |
| `writers.py` | Writes BDF, PSF2 (Linux console), Windows FNT 2.0 inside a 16-bit .FON, and pixel-outline TTF |
| `build_bismuth.py` | Runs it all: `python3 build_bismuth.py <out>` writes `<out>/fonts/{bdf,pcf,psf,fon,ttf,woff2}` and `build-report.json` |
| `make_otb.py` | FontForge script: `fontforge -lang=py -script make_otb.py <out>/fonts/bdf <out>/fonts/otb` |
| `verify_bismuth.py` | Reads every output back and compares it pixel by pixel with the recipe: `python3 verify_bismuth.py <out>` |
| `make_docs.py` | Glyph sheets, sample pictures, the before/after picture and the code page table: `python3 make_docs.py <out>` |
| `sheets.py` | Draws glyph sheets |
| `COPYRIGHT.txt` | The copyright line written into every format |

Build order: `build_bismuth.py`, then `make_otb.py`, then `verify_bismuth.py`, then `make_docs.py`.

No Microsoft font data is used or needed. Terminal's cell sizes are the ones Windows lists publicly
for its console raster font (4x6, 6x8, 8x8, 16x8, 5x12, 7x12, 8x12, 16x12, 12x16, 10x18), and the
character order is the standard IBM PC code page 437.
