# Rebuilding Selenium UI 1.100

Needs Python 3 with: fonttools, fontmake, ufoLib2, glyphsLib, ufo2ft, ttfautohint-py, shapely, numpy,
pyclipper, brotli, fontMath. Checking also uses uharfbuzz, freetype-py, Pillow, fontbakery, opentype-sanitizer.

1. Get Selawik's sources: `git clone https://github.com/microsoft/Selawik`
2. Convert the Glyphs source to UFO masters:
   `glyphs2ufo "Selawik/Source files/Glyphs/selawik.glyphs" -m selawik-ufo --no-preserve-glyphsapp-metadata`
3. Measure Segoe UI's widths from your own licensed copies of the ten static Segoe UI fonts
   (Windows' `C:\Windows\Fonts\segoeui*.ttf`, `seguisb*.ttf`, `seguili.ttf`, `seguisli.ttf`):
   `python3 measure_targets.py PATH_TO_SEGOE_UI_FILES targets`
   This reads only the character map and the advance widths. Segoe UI is Microsoft's and is not
   part of this project: keep its files and the `targets` folder out of every release.
4. Prepare the uprights and the italics (renaming, new glyphs, width matching, kerning, collision
   guard, contour order):
   `python3 prep.py selawik-ufo build/roman --targets targets`
   `python3 prep.py selawik-ufo build/italic --italic --targets targets`
   `--targets` is needed for 1.100: it also adds the Semilight and Semibold masters that `build.py` expects.
5. Compile, hint and finish (names, metrics, STAT, WOFF2): `python3 build.py . out`
   (run from the folder that holds `build/`).

`prep.py` holds every design change; each change is marked with a "1.000" or "1.100" comment.
`respace.py` does the width matching (see its header for how each glyph is fitted) and `check()`
reports any character whose width still differs from the target; it must print an empty list.

`scripts/` has the checking tools used for the hand check:
- `sheet.py FONT OUTPREFIX` renders every glyph to sheets.
- `proof.py OUT.png 'FONT|SIZE|features|text' ... [--hint]` sets text with HarfBuzz.
- `collide.py FONT --min N` lists kerned pairs whose outlines come closer than N units.
- `qa_shape.py FONT` shapes each character alone and flags zero-width letters.
- `inspect_gsub.py FONT tags...` prints substitutions per feature.
