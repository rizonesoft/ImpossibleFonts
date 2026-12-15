# Building Sulfur Symbol

Needs Python 3 with fontTools, skia-pathops, Pillow and ttfautohint-py (`python3 -m pip install fonttools skia-pathops pillow ttfautohint-py`).

1. Get STIX Two Math 2.12: `npm pack @expo-google-fonts/stix-two-math@0.4.0`, unpack it, and use
   `package/400Regular/STIXTwoMath_400Regular.ttf` (SIL OFL 1.1).
2. Build, hint, and write the WOFF2:

```
python3 -I source/build_sulfur.py STIXTwoMath_400Regular.ttf source/symbol-slots.csv build/raw.ttf --line-from fonts/ttf/SulfurSymbol-Regular.ttf --log docs/checks/build-log.txt
python3 -m ttfautohint --symbol --no-info --windows-compatibility build/raw.ttf build/hinted.ttf
python3 -I source/finish.py build/hinted.ttf fonts/ttf/SulfurSymbol-Regular.ttf fonts/woff2/SulfurSymbol-Regular.woff2
python3 -I source/make_docs.py sulfur fonts/ttf/SulfurSymbol-Regular.ttf source/symbol-slots.csv .   # mapping tables and samples
python3 -I source/sheet.py fonts/ttf/SulfurSymbol-Regular.ttf build/review                         # review sheets
python3 -I source/gen_specimen.py sulfur . specimen/f                                                                 # specimen/index.html
```

`--line-from` takes the line spacing (Windows ascent and descent) from a font. Pointing it at the released
Sulfur Symbol reproduces the release byte for byte (checked). The release took it from a licensed copy of
Symbol; nothing else was read from that file and no Symbol numbers are written in these scripts. Without
`--line-from`, STIX's own line spacing is used.

## Inputs

- `symbol-slots.csv`: Symbol's 189 slots, the Adobe glyph name, the Unicode character each stands for and the
  width in 1/1000 em. Slots, names and widths are from Adobe's Core 14 `Symbol.afm` (as shipped in the pdfkit npm
  package), which Adobe allows to be copied; the Unicode column follows Adobe's glyph list.

## Files

- `build_sulfur.py`: places each STIX glyph in its slot at the Adobe width, fits glyphs into the line, builds the
  bracket, integral, radical and arrow pieces and the circled ® © ™, and writes the symbol character maps.
- `finish.py`: sets the hinted-font flag and writes the WOFF2.
- `sheet.py`: review sheets (all slots, stacked pieces, text sizes).
- `make_docs.py`: mapping tables in `docs/` and the samples in `samples/`.
- `gen_specimen.py`: the specimen page.
