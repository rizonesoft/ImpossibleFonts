# Rebuilding Indium

Indium is made from the official Inter 4.1 release, not from Inter's design sources. Nothing is drawn;
the scripts change the compiled fonts.

Needs Python 3 with fontTools 4.x, plus `brotli` for WOFF2. The QA scripts also use `uharfbuzz`,
`freetype-py` and `Pillow`.

1. Download `Inter-4.1.zip` from the Inter release page (github.com/rsms/inter, release v4.1) and unzip
   it to a folder, for example `inter/`.
2. Run `./build.sh inter/ out/` (first argument: the unzipped release folder; second: where to write). It runs:
   - `freeze.py IN.ttf OUT.ttf` on each of the 36 static fonts and the 2 variable fonts: makes the
     serif I, tailed l and open digits the defaults, swaps the feature tables so cv05, cv08, ss01, cv02,
     cv03, cv04 and cv09 return Inter's originals, rebuilds fraction parts, fills the kerning gaps, keeps
     coverage tables sorted and renames the font to Indium.
   - `finish.py OUT_DIR` once over the family: Windows clipping box, STAT for statics, the integer-ppem
     flag, smart dropout for the variable fonts, and removal of Mac-platform names.
   - WOFF2 compression of every file.
3. Check: `qa/regress.py` (shaping against Inter with the same options on), `qa/regress_summary.py`,
   `qa/ba.py` (before/after images), `qa/vfproof.py` (variable-font renders). `analyze.py` lists glyphs
   with no kerning class.

A full build takes a few minutes.
