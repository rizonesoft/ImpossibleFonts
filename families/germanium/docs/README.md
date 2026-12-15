# Germanium 1.100

Germanium is the Impossible OS serif for reading on screen: articles, web pages, long emails and
e-books. It stands in for **Georgia** on systems where Georgia is not installed: every character
Germanium shares with Georgia takes exactly Georgia's width, and lines are spaced like Georgia's, so text
laid out in Georgia keeps its line breaks and its page length.

- Version: 1.100 (15 December 2026). See Version history at the end.
- Base: **Gelasio** 1.008 (variable, weight 400 to 700) by Eben Sorkin / Sorkin Type, from the official
  Google Fonts repository (github.com/google/fonts, `ofl/gelasio`). Gelasio is designed to be metric compatible with Georgia; checked against Georgia itself, it was off in
  a few places, which 1.100 fixes (see Metric compatibility).
- Licence: SIL Open Font License 1.1 (see `OFL.txt`). Gelasio has no Reserved Font Name. The Gelasio
  copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added. The line
  "Gelasio is a trademark of Sorkin Type Co." was removed from the name table, because this family is
  not called Gelasio.

## Styles

Two variable fonts (weight 400 to 700) and eight static fonts:

| Weight | Upright | Italic |
|--------|---------|--------|
| 400 Regular | Germanium-Regular | Germanium-Italic |
| 500 Medium | Germanium-Medium | Germanium-MediumItalic |
| 600 SemiBold | Germanium-SemiBold | Germanium-SemiBoldItalic |
| 700 Bold | Germanium-Bold | Germanium-BoldItalic |

Regular, Italic, Bold and Bold Italic form the four-style family "Germanium", so the B and I buttons in
apps work. Medium and SemiBold appear as "Germanium Medium" and "Germanium SemiBold" in older Windows
apps, and under "Germanium" in apps that read typographic family names.

Files: `fonts/ttf` (static, hinted with ttfautohint for Windows), `fonts/variable` (unhinted, as Gelasio
ships), `fonts/woff2` (web, all ten).

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/2sEjUzLG7yPK1L3LsWD5xV
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Small caps** (`smcp` and `c2sc`), 312 glyphs per style, Latin including Vietnamese. Gelasio had none.
   They are built from the capitals with the stroke weight matched to the lowercase, in both ends of the
   weight range, so the variable font's small caps get heavier smoothly from 400 to 700 like the rest
   of the font. Italic small caps are slanted to match. ß becomes SS, and Æ, Œ, Ø, Þ and accented
   capitals all have small cap forms. They have their own kerning and accent positions.
   ![](images/1-small-caps.png)
2. **Small caps beat ligatures.** With small caps on, "office" now becomes small cap O F F I C E instead
   of keeping the lowercase fi and ffi ligatures (fontbakery checks for this).
   ![](images/3-small-caps-vs-ligatures.png)
3. **Nine characters Gelasio lacked**, which Georgia has and which used to fall back to another font:
   soft hyphen (U+00AD, so hyphenation hints in web pages work), ŉ, double vertical line ‖, double low
   line ‗, overline ‾, identical to ≡, rupee sign ₨, hyphenation point ‧ and word joiner (U+2060).
   ![](images/2-added-characters.png)
4. **Font tables cleaned up**: style names and style linking for the eight static fonts, STAT tables,
   vendor ID RZNT, Windows hinting for the static fonts.

Gelasio already had working old-style, tabular and proportional figures, fractions, superiors and
ordinals, so those were kept as they are.

## Metric compatibility with Georgia

Version 1.100 was checked against Georgia itself (Regular, Bold, Italic and Bold Italic), not only
against Gelasio. Results are in `docs/checks/metric-check-1.100.txt`.

- **Advance widths.** All 445 characters Germanium shares with Georgia now have Georgia's exact width in
  each of the four styles. Gelasio differed in 14 characters in Regular, 18 in Bold, 23 in Italic and 27
  in Bold Italic: for example Ŋ, Ŀ, Σ, µ, ŉ, Ĳ, ĳ, ¸ (spacing cedilla), ˛ (spacing ogonek), ∕ (division
  slash), ℅ and ∆, plus in the italics Ó, Ö, Ø, Ǿ, ₧ and the fractions ½ ¼ ¾ ⅛ ⅜ ⅝ ⅞. These now take
  Georgia's widths. Ordinary text in Latin letters, figures and punctuation was already the same width.
- **Weights 500 and 600.** Georgia has only Regular and Bold. The variable font matches Georgia at 400 and
  700; in between, widths move smoothly between the two, and the Medium and SemiBold statics follow them.
- **Combining accents** (U+0300 and similar) stay zero-width. Georgia gives them a width, but every modern
  text engine zeroes the width of a mark, and a wide mark would break accent placement.
- **Line spacing.** The hhea, typo and win values are now Georgia's (hhea 1878 / -449 / 0, typo
  1549 / -444 / 198, win 1878 / 449, USE_TYPO_METRICS off), so lines are 2,327 units apart, as in Georgia.
  Version 1.000 kept Gelasio's values (1900 / -700, win 2600 / 800), so its lines were about 12% taller
  than Georgia's. The 1.000 notes wrongly said its line spacing matched Georgia.
- **How.** Only the space around each glyph changed. Each outline moved sideways, the width change shared
  between its side bearings in proportion to them, in both the Regular and Bold masters, with the
  variation data corrected so every weight in between is also a pure sideways move. Accented letters
  follow their base letter; mark anchors, ligature carets and component positions moved with them. ℅ was
  too wide for Georgia's width, so it was scaled down about its centre instead. Kerning for the one
  kerned letter that moved (Ŀ, 8 pairs) was adjusted so the pairs keep their spacing.
- Only advance widths and line-spacing values were read from Georgia. No outline, kerning or other data
  was copied, and no Microsoft file is part of Germanium or its source.
- Checked by script at weights 400, 500, 600 and 700, upright and italic: widths match Georgia at 400 and
  700, every outline apart from ℅ is identical or moved sideways only, mark placement by anchor is
  unchanged (about 2,250 base and mark pairs per style), and the kerned pairs keep their spacing. The
  eight static fonts were checked against Georgia's widths too.
- The 1.000 check against Gelasio (0 width changes, 0 outline changes, 0 shaping differences in 458 test
  lines) still describes 1.000; from 1.100 Germanium differs from Gelasio exactly where Gelasio differed
  from Georgia.

## Coverage

927 characters (Gelasio has 918): Western, Central and Eastern European Latin and Vietnamese, with
figures, currency and punctuation. No Greek or Cyrillic (Gelasio has none); for those, Titanium is the
closest serif in the collection, and a font fallback list of `Germanium, Titanium` covers them.

OpenType features: aalt, c2sc, case, ccmp, dnom, frac, liga, lnum, locl, numr, onum, ordn, pnum, sinf,
smcp, subs, sups, tnum, zero, plus kerning and mark positioning from Gelasio.

## How it was checked

- Every new glyph was drawn out on glyph sheets in Regular, Medium, Bold, Italic and Bold Italic and
  looked at (`docs/checks/ge-*.png`).
- Small caps were set in running text at all weights and both styles, and at 260 px for the hardest
  letters (S, Ø, G, Q, W, Æ, Ẫ, Ř, Œ, J, K).
- Text at 9 to 16 px next to Gelasio: same line lengths. For 1.100, text at 13 and 32 px next to Georgia:
  same line lengths.
- OTS (the font sanitiser browsers use): all ten fonts pass, and all ten web fonts (1.100).
- Fontbakery: reports in `docs/checks/fontbakery.txt`. Remaining failures are inherited from Gelasio:
  three modifier letters (U+02BB, U+02CA, U+02CB) with zero width, and a few letters without a case partner.
  Warnings that remain on purpose: the soft hyphen (Georgia has one, and web pages rely on it), and the
  variable font's average width value, kept equal to Gelasio's. In 1.100 the average width value is the
  1.000 value adjusted by the average width change (1 to 3 units lower), rather than recalculated by a
  different method.
- New in 1.100, on purpose: fontbakery reports that the win line limits do not cover every glyph and that
  the typo and hhea values differ. Both come from using Georgia's own values, which line spacing needs.

## Known rough edges

- Small caps are derived from the capitals by scaling and weight matching, not drawn by hand. At text
  sizes they look even with the lowercase; at poster sizes a type designer would likely want to refine
  a few by hand.
- In the variable font, small caps' kerning and accent positions are the Regular values at every weight,
  not adjusted per weight. The difference is a few units and isn't visible at reading sizes.
- The nine added characters were drawn from Gelasio's own parts (bars, underscore, minus, R and s).
  From 1.100 they take Georgia's widths. ≡ is slightly small next to the letters.
- **Georgia's widths on Gelasio's shapes.** The division slash ∕ is now as narrow as Georgia's (166 units
  in Regular) and overhangs its neighbours, as Georgia's does. The spacing cedilla ¸ and ogonek ˛ sit in
  Georgia's much wider spaces. ℅ is scaled down slightly.
- **Clipping in older Windows apps.** Georgia's win limits (1878 / 449) are lower than Gelasio's. Some tall
  accented capitals (É, Å, Â, up to about 180 units above) and low descenders (ç, Ģ) reach past them, so
  GDI apps that clip to those limits can cut a pixel off at the edge. Browsers, DirectWrite, macOS and
  Linux do not clip.
- No Greek or Cyrillic small caps, because there is no Greek or Cyrillic. Gelasio's micro sign µ has
  no small cap form on purpose (it is Greek mu).

## Install

- **Windows**: open `fonts/ttf`, select the eight files, right-click and choose Install. (Or install the
  two files in `fonts/variable` instead; don't install both sets.)
- **macOS**: double-click the files in `fonts/ttf` (or `fonts/variable`) and click Install Font.
- **Linux**: copy the files to `~/.local/share/fonts/` (or `/usr/share/fonts/`) and run `fc-cache -f`.
- **Web**:

```css
@font-face { font-family: "Germanium"; src: url("Germanium[wght].woff2") format("woff2"); font-weight: 400 700; font-style: normal; }
@font-face { font-family: "Germanium"; src: url("Germanium-Italic[wght].woff2") format("woff2"); font-weight: 400 700; font-style: italic; }
body { font-family: Georgia, Germanium, Titanium, serif; }
.small-caps { font-variant-caps: small-caps; }
```

## Substitution rule

Use Germanium for Georgia only when Georgia itself is not installed.

Linux (fontconfig), for example in `/etc/fonts/conf.d/30-impossible-germanium.conf`:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Georgia</family>
    <accept><family>Germanium</family></accept>
  </alias>
</fontconfig>
```

Windows (only on a system without Georgia), registry key
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`:

```
"Georgia"="Germanium"
```

## Building from source

With Python 3, fontTools 4.69, ttfautohint-py and brotli installed, and Gelasio's two variable TTFs in a folder:

```
python3 source/build_germanium.py GELASIO_DIR OUT_DIR
python3 source/verify_metrics.py "GELASIO_DIR/Gelasio[wght].ttf" "OUT_DIR/variable/Germanium[wght].ttf" wght=700
```

Version 1.100 is built from the 1.000 fonts. `source/msmetrics.py GEORGIA.TTF OUT.json` (run once per
Georgia style, on your own licensed copy) reads only the advance widths and line-spacing values into
JSON. Then:

```
python3 source/build_germanium_1100.py GERMANIUM_1000_FONTS_DIR GEORGIA_JSON_DIR OUT_DIR
python3 source/verify_respace.py OLD_INSTANCE.ttf NEW_INSTANCE.ttf GEORGIA.json
```

`build_germanium_1100.py` uses `source/respace.py`; `verify_respace.py` also needs uharfbuzz. The JSON
files and Georgia itself are not included.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `IMOS` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The "Rough edges" heading was renamed "Known rough edges", as in the other families.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is `README.md` in the parent `impossible-fonts` folder.

## Version history

- **1.100 (15 December 2026):** spaced to Georgia's advance widths and line spacing, checked against
  Georgia itself (see Metric compatibility). The description record now says so.
- **1.000 (15 December 2026):** first release.
