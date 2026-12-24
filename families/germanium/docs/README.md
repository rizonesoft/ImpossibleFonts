<!-- guide: sources="pack/families.json#families.germanium pack/bases.json#germanium families/germanium/source/build_germanium.py families/germanium/source/build_germanium_1100.py families/germanium/source/respace.py" digest=9ab8822e62052c4cb6afa779bc0a2a54bfddeee5 reviewed=2026-12-24 -->
# Germanium 1.106

[Current pack checks](../../../docs/quality/germanium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 593 of 601 shared characters match in width across 4 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

Germanium is a serif for articles, web pages, email and e-books that ask for **Georgia**. It builds on Gelasio and Source Serif 4.

- Version: 1.106 (24 December 2026). See Version history at the end.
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

The private comparison checks shared advances and vertical spacing. The reference fonts and their measurements remain on the licensed host.

- **Advances.** Each of the four directly compared styles has eight differences among 601 shared characters.
- **Intermediate weights.** Medium and SemiBold interpolate between the endpoints. Georgia has no direct counterpart for these styles.
- **Combining accents.** Germanium gives these marks no advance so the next letter can follow the base without an extra gap. Georgia assigns them space. Whether that space affects a line depends on shaping.
- **Line spacing.** The upright and italic variable fonts use their respective default measurements. Derived weights share the same line grid.
- **How.** Only the space around each glyph changed. Each outline moved sideways, the width change shared
  between its side bearings in proportion to them, in both the Regular and Bold masters, with the
  variation data corrected so every weight in between is also a pure sideways move. Accented letters
  follow their base letter; mark anchors, ligature carets and component positions moved with them. ℅ was
  too wide for Georgia's width, so it was scaled down about its centre instead. Kerning for the one
  kerned letter that moved (Ŀ, 8 pairs) was adjusted so the pairs keep their spacing.
- Only advance widths and line-spacing values were read from Georgia. No outline, kerning or other data
  was copied, and no Microsoft file is part of Germanium or its source.
- The original checks covered outlines, mark placement and kerning. The current width comparison includes combining accents.
- The original checks against Gelasio describe version 1.000. Later versions changed spacing and expanded coverage.

### Where do the line breaks change?

The eight marks are grave (U+0300), acute (U+0301), circumflex (U+0302), breve (U+0306), diaeresis (U+0308), double acute (U+030B), caron (U+030C) and comma below (U+0326). Each has the same spacing rationale above. Regular, Italic, Bold and Bold Italic gave the same result for every mark.

We tested `We work today` and two samples for each mark. In one, the mark follows a letter it joins, as in à, á, â, ă, ä, ő, č and ș, inside a word like `wàrk`. In the other, it follows the q in `aqua`, an unusual pairing that keeps the mark separate from its base. The test shapes each candidate prefix with Windows DirectWrite GetGlyphs and GetGlyphPlacements, left to right, en-US, default script zero, default features and an em size of 2048. It uses the actual files without fallback, and checks that the Georgia file is the one whose widths were measured. We fit whole words greedily at spaces, excluding trailing spaces.

The table shows how many words fit on the first line just below, at and just above the point where the first two words fit in the named font. Each step is one unit at the test size.

| Text | Boundary | Germanium | Georgia |
| --- | --- | --- | --- |
| Ordinary control | Either font | 1, 2, 2 | 1, 2, 2 |
| Each mark that joins its letter | Either font | 1, 2, 2 | 1, 2, 2 |
| Each separate mark | Germanium | 1, 2, 2 | 1, 1, 1 |
| Each separate mark | Georgia | 2, 2, 2 | 1, 2, 2 |

The control agreed at 6 of 6 measures in all four styles. Each of the 32 comparisons with a joined mark agreed at 6 of 6 measures. Each of the 32 comparisons with a separate mark agreed at 3 of 6 measures.

In these samples an accent on an ordinary letter moved no word, even when it was typed as a separate character. A mark that cannot join its letter can fit in Germanium while Georgia moves the word to the next line. This test does not predict wrapping in Word or with another shaping engine.

## Coverage

Germanium maps 1,077 characters. Alongside Latin and Vietnamese, it supports monotonic Greek and the Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian alphabets. No native reader has reviewed these additions.

[Microsoft's Georgia documentation](https://learn.microsoft.com/en-us/typography/font-list/georgia) lists Greek and Cyrillic script support and Windows code pages 1253 and 1251. The [Greek](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1253.TXT) and [Cyrillic](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1251.TXT) mappings identify individual characters. Germanium's scope is the following alphabet inventory, with lowercase forms of every Cyrillic capital.

- The Greek letters come from Source Serif 4, but for the capitals that Gelasio has: ΑΒΕΖΗΙΚΜΝΟΡΣΤΥΧΩ.
- Greek includes ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ, αβγδεζηθικλμνξοπρςστυφχψω and ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ.
- Cyrillic includes АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ and ЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ.
- Punctuation includes U+037E, U+0384, U+0385, U+0387 and U+02BC.

All four paired styles match all 69 monotonic Greek letters and 94 shared Cyrillic letters. Georgia lacks Ѝ, ѝ and the modifier letter apostrophe in those styles. Germanium spaces the accented letters like И and и and keeps its existing apostrophe. Bulgarian, Serbian and Macedonian forms depend on the language supplied to the shaping engine. The letters keep the bearings of Source Serif 4, so the tail of an italic letter may reach past its own width, and the kerning floor compares ink where both letters have some. In upright Bulgarian text, т keeps its plain form. The m-shaped form would need twice the width that Georgia gives this letter.

OpenType features: aalt, c2sc, case, ccmp, dnom, frac, liga, lnum, locl, numr, onum, ordn, pnum, sinf,
smcp, subs, sups, tnum, zero, localized Cyrillic forms, plus kerning and mark positioning from Gelasio.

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
- **Clipping in older Windows apps.** Accented capitals and low descenders can lose edge pixels in GDI applications.
- Upright Bulgarian т keeps its plain form, because the m-shaped form does not fit into the width.
- Small caps cover Latin. Greek, Cyrillic and the micro sign µ keep their ordinary forms.
- A combining mark that has no joined letter, like the one in q̀, stands on its letter and takes no space. Georgia gives it a space of its own, so a line with one can break elsewhere.

## Install

Choose Germanium Variable for adjustable weight. Static names stay the same. Replace the previous variable files and update saved family names and CSS local() references. Filenames, specimen aliases and URLs stay the same. Impossible OS installs the static files only.

- **Windows** Select the files in `fonts/ttf` and choose Install. You can also install the variable files.
- **macOS**: double-click the files in `fonts/ttf` (or `fonts/variable`) and click Install Font.
- **Linux**: copy the files to `~/.local/share/fonts/` (or `/usr/share/fonts/`) and run `fc-cache -f`.
- **Web**:

```css
@font-face { font-family: "Germanium"; src: url("Germanium[wght].woff2") format("woff2"); font-weight: 400 700; font-style: normal; }
@font-face { font-family: "Germanium"; src: url("Germanium-Italic[wght].woff2") format("woff2"); font-weight: 400 700; font-style: italic; }
body { font-family: Georgia, Germanium, serif; }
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

See [the source instructions](../source/README.md) for the pinned inputs, private selection and isolated rebuild command.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `IMOS` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The "Rough edges" heading was renamed "Known rough edges", as in the other families.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is the [README](../../../README.md) at the repository root.

## Version history

- 1.106 gives the Greek letters one design. Δ, π and μ came from Gelasio, which drew them as signs: the bar of π was too heavy in Regular and its stems too light in Bold, μ had a dropped tail, and the tip of Δ stood above the capitals. They are now drawn from Source Serif 4 like the other Greek letters. The micro sign µ and the increment sign ∆ keep their drawings, so µm and µs look as before. Advances, line metrics and all other letters are unchanged.

- 1.105 keeps Greek and Cyrillic letters apart. The space between two letters is now measured on every row of their ink. Until 1.104 it was measured on every 32nd row, so some pairs stood a few units closer than the 56 that the kerning promises. The letters themselves, their advances, the line metrics and all other text are unchanged.

- 1.104 spaces Greek and Cyrillic evenly. In the italics, letters with a tail such as р, у, б and Т had been pushed aside and narrowed until the tail fitted into their own width. In upright Bulgarian text, т no longer takes a form squeezed to half its width. Advances, line metrics and the other letters are unchanged.

- 1.103 adds monotonic Greek and Cyrillic from Source Serif 4.

- 1.102 gives variable fonts distinct installed names.

- 1.101 corrects the embedded description and release identifiers without changing glyph drawings or spacing.

- **1.100 (15 December 2026):** spaced to Georgia's advance widths and line spacing, checked against
  Georgia itself (see Metric compatibility). The description record now says so.
- **1.000 (15 December 2026):** first release.
