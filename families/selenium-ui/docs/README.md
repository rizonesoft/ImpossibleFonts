<!-- guide: sources="pack/families.json#families.selenium-ui pack/bases.json#selenium-ui families/selenium-ui/source/build.py families/selenium-ui/source/prep.py families/selenium-ui/source/recipe.py families/selenium-ui/source/respace.py" digest=be759cab4d24ae0ab2322b5f352668f7241910597c37ca81 reviewed=2026-12-23 -->
# Selenium UI 1.104

[Current pack checks](../../../docs/quality/selenium-ui.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 564 to 568 shared characters match in width per style across 10 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

Version 1.101 corrected the embedded names and version at source. Semibold Italic now uses its own measured horizontal header line gap in desktop and web formats. See [the reproducible build](../source/README.md).

Selenium UI is the Impossible OS system interface font: menus, title bars, buttons, dialogs,
tabs, status bars and settings labels. It stands in for **Segoe UI** on systems where Segoe UI
is not installed.

- Version: 1.104 (18 December 2026).
  Previous builds include 1.103, 1.102, 1.101, 1.100, 1.000 and 0.100.
- Sources include Microsoft's [Selawik](https://github.com/microsoft/Selawik) by Aaron Bell, Noto Sans by The Noto Project Authors and Source Sans 3 by Adobe. The recipe converts the Selawik Glyphs source to UFO.
- All three sources use the SIL Open Font License 1.1. The licence preserves the original copyright notices. The family uses neither reserved name.

## Where should the OS place the baseline?

Regular, Semibold and Bold share the same hhea line metrics. Ascent is 2210/2048 em, descent is -514/2048 em and line gap is 0 em. Multiply by the pixel size. The table rounds the signed metrics to three decimals. Baselines are integer pixels from the top of the role box.

| Role | Size | Line | Ascent | Descent | Gap | Baseline |
| ---- | ---- | ---- | ------ | ------- | --- | -------- |
| Caption | 12 | 16 | 12.949 | -3.012 | 0 | 13 |
| Body | 14 | 20 | 15.107 | -3.514 | 0 | 16 |
| Body Strong | 14 | 20 | 15.107 | -3.514 | 0 | 16 |
| Body Large | 18 | 24 | 19.424 | -4.518 | 0 | 19 |
| Subtitle | 20 | 28 | 21.582 | -5.020 | 0 | 22 |
| Title | 28 | 36 | 30.215 | -7.027 | 0 | 29 |
| Title Large | 40 | 52 | 43.164 | -10.039 | 0 | 43 |
| Display | 68 | 92 | 73.379 | -17.066 | 0 | 74 |

Center the ascent and descent together and round once to the nearest pixel. At Title size use 29 instead of 30. Four of the eleven Start menu labels need seven pixels below the baseline. Use the same baseline for the whole role. These placements fit the [tested labels](../../../docs/reviews/02-fonts/selenium-ui/roles.csv) in the eight OS roles with FreeType grayscale rendering. Check other scripts, accents and fallback fonts before using a fixed clip rectangle. Read each face's own metrics for other styles.

## Role in the Impossible OS collection

| Font        | Use it for |
|-------------|------------|
| Selenium UI | Menus, title bars, buttons and dialogs in Latin, monotonic Greek and Cyrillic. |
| Indium | App content, forms, data, file names, large headings, Cyrillic and Vietnamese. |

Rule of thumb: if the system draws it, use Selenium UI; if the user wrote or reads it as content, use Indium.

## Styles

Ten static fonts and two variable fonts (weight axis 300 to 700):

| Weight | Upright | Italic |
|--------|---------|--------|
| 300 Light | SeleniumUI-Light | SeleniumUI-LightItalic |
| 350 Semilight | SeleniumUI-Semilight | SeleniumUI-SemilightItalic |
| 400 Regular | SeleniumUI-Regular | SeleniumUI-Italic |
| 600 Semibold | SeleniumUI-Semibold | SeleniumUI-SemiboldItalic |
| 700 Bold | SeleniumUI-Bold | SeleniumUI-BoldItalic |

Style linking: Regular, Italic, Bold and Bold Italic form the four-style family "Selenium UI", so the
B and I buttons in apps work. Light, Semilight and Semibold appear as their own families in older
Windows apps (with typographic family names for newer ones), as Segoe UI does.

Files: `fonts/ttf` (hinted with ttfautohint for Windows), `fonts/variable` (unhinted, smart dropout on),
`fonts/woff2` (web).

## What changed in 1.100

1. **Segoe UI comparison.** The ten static styles have direct comparisons. The variable files have no direct comparison in this audit.

   ![](images/6-widths.png)
2. **How the spacing changed.** Where a width grows or shrinks, the sidebearings take it first. Where
   they had too little room, the letter is narrowed a touch (mostly in the italics, mostly under 5%;
   most at ł in Light Italic and Semilight Italic, & and 1 in Semibold and Semibold Italic, and ↑ ↓). Vertical stems keep their width, so
   narrowed letters keep their weight; outlines are otherwise unchanged. ľ Ľ ď ť move their apostrophe
   closer to the stem where Segoe UI is narrower. Kerning was regenerated on the new spacing, with the
   same collision guard.
3. **Semilight and Semibold are masters of their own**, made from the drawn weights, so their widths can
   be set exactly. Their shapes are what they were in 1.000.
4. **Line spacing.** All nine indicators agree with Segoe UI for the ten static styles.
5. **∕ (division slash)** now uses the fraction slash's shape, to fit Segoe UI's narrow width for it.

Not matched, on purpose: combining accents keep zero width (Segoe UI's static fonts give U+0300, U+0301
and, in the italics, U+0327 and U+0328 a width, which would push accented text apart), and the few
characters Segoe UI lacks (↕ ▶ ◀ ✓ ✔ ✗ ✘, word joiner, and some zero-width characters) keep their own
widths. Kerning is Selenium UI's own, so kerned text can still differ from Segoe UI by a few units per pair.

## What changed from 0.100 (and from Selawik)

Selawik itself ships Light, Semilight, Regular, Semibold and Bold upright only. 0.100 added obliques,
a variable font, figures and UI symbols. 1.000 is a review of 0.100 with every glyph and style looked at,
and these fixes:

1. **Ą ą Ų ų no longer break text.** Selawik's sources give Aogonek and uogonek a stray mark anchor, so
   the font compiler classed them as combining marks. They got zero width and the next letter printed on
   top of them. Fixed in every style. ![](images/1-ogonek.png)
2. **Semilight and the variable font no longer merge “ and ”.** Selawik Light draws the two marks of “ and ”
   in the opposite order to Regular and Bold, so every in-between weight slid them onto each other.
   Contours are now matched across masters (checked with fontTools interpolatable and fontbakery).
   ![](images/4-semilight.png)
3. **Kerning has a collision guard.** Kerning is still generated from the outlines, but no pair may now
   bring two glyphs closer than 64 units (110 next to quotes), measured in 2-D on every master, and the
   same value is used for all weights so interpolated weights can't collide. Accented letters are
   checked one by one. 0.100 had Qj, [j, {j touching, f\ overlapping and TT pushed apart by a positive
   value; all fixed. Positive kerning now only comes from the guard. ![](images/2-kern.png)
4. **Italics have a cursive a.** The obliques now use a single-storey a (and á à â ä ã å ā ă ą, ª), and a
   rebuilt æ to match. Arrows, check marks, triangles and circles stay upright in the italics, as icons
   should. ![](images/3-italic.png)
5. **12 more characters**: non-breaking hyphen (U+2011, used in "Wi‑Fi"), hyphen U+2010, figure dash,
   horizontal bar, numero sign №, division slash, bullet operator, white bullet ◦, heavy check ✔ and
   heavy ballot ✘, and the zero-width joiners. In 0.100, "Wi‑Fi" showed an empty box. ![](images/5-ordinals.png)
6. **ª and º** keep a clear gap above their underline in every weight (in 0.100 Bold they touched).
7. **The missing-glyph box is drawn** (it was empty, so missing characters were invisible).
8. **No clipping on Windows.** Selawik's Windows descent (431) cut off the bottom of Ģ Ķ Ļ Ņ Ŗ Ș Ț, J and Ŋ.
   1.000 used one set of vertical metrics for all platforms: ascent 2026, descent 674 (line height 1.32 em;
   Selawik's was 1.20). 1.100 replaces these with Segoe UI's own values (see above).
9. **Font tables cleaned up**: STAT tables (weight and italic) so apps group the family, italic bits and
   PostScript names correct in the variable fonts, overlay marks U+0335/U+0336 classed as marks, nested and
   scaled components flattened, zero-length segments removed, old Mac name records dropped.

## Coverage

578 mapped characters, 678 glyphs per upright static style and 675 per italic. The existing Latin repertoire includes Polish, Czech, Slovak, Hungarian, Romanian with comma below, Baltic, Turkish, Croatian, Slovenian, Icelandic and Welsh.

Version 1.104 draws e, f, k, v, w, x, y and z from Source Sans 3 Italic and uses its continuous joins for æ, œ and ę. The italic a keeps its single storey. Both ordinal lines sit under the centre of the letter. All 578 advances retain their 1.103 values at the named weights. See the [italic comparisons](../../../docs/reviews/02-fonts/italic/).

Version 1.103 added 96 Cyrillic letters for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian, plus the modifier letter apostrophe in пʼять. The Cyrillic drawings come from [Source Sans 3](https://github.com/google/fonts/tree/99c71a05dd6b9e1224bd42d3ecef52ad91f72f65/ofl/sourcesans3) under the SIL Open Font License 1.1. Adobe reserves the name Source. The original notice is in the family licence. All 96 letters match the measured advances in every static style. The original 481 advances are unchanged at every named weight.

[Language samples](../../../docs/reviews/02-fonts/cyrillic/languages.png) show the upright and drawn italic forms in all ten styles. [Role samples](../../../docs/reviews/02-fonts/cyrillic/roles.png) share the English baselines. Set the text language to Bulgarian, Serbian or Macedonian to select regional forms through locl.

Version 1.102 added monotonic Greek. All 69 letters including final sigma, tonos and dialytika forms match the measured advances in every static style. The four other additions are the Greek question mark, tonos, dialytika tonos and ano teleia. The Greek drawings come from Noto Sans 2.015, Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic), under the SIL Open Font License 1.1. Its notice lists no reserved name. The family keeps the Selenium UI name and the original Selawik and Noto notices.

[Greek menu proofs](../../../docs/reviews/02-fonts/greek/menu.png) use the same eight baselines as the English labels. [All ten styles](../../../docs/reviews/02-fonts/greek/alphabet.png) show Ά, ΐ, ΰ and the distinction between σ and ς. Use Argon for polytonic Greek and Indium for Vietnamese or capital ẞ.

## OpenType features

Regular and Bold use equal digit widths by default. Light, Semilight and Semibold use proportional defaults. This holds for both slopes. Use `tnum` for equal columns in every weight, or `pnum` for proportional digits. With `tnum`, slashed zero keeps its column width and fractions, superscripts and subscripts keep their specialized forms.

Other features include `kern`, `mark`, `mkmk`, `ccmp`, `locl`, `case`, `sups`, `subs`, `sinf`, `numr`, `dnom`, `frac`, `ordn` and `zero`.

## Metric compatibility

Some shared advances differ from Segoe UI. The ten static styles match all nine line indicators. The build spaces and kerns the Selawik, Noto Sans and Source Sans 3 drawings together.

## What was checked for 1.100 (15 December 2026)

- Widths, by script, as above (static fonts read directly, variable fonts shaped at each named weight).
- Each narrowed letter in Semibold Italic (the style with most changes) on a glyph sheet; all ten styles
  side by side with 1.000 at 64 to 72 px; sample UI text at 9, 11, 12, 14 and 16 px with hinting in Regular,
  Semibold, Italic and Semibold Italic.
- 2-D collision scan of every kerned pair: none under 30 units in Regular, Semibold, Light Italic and
  Semibold Italic; no letter or punctuation pair closer than 20 units in Semibold and Semibold Italic.
- Every encoded character shaped alone with HarfBuzz: no zero-width letters. (The carriage return
  U+000D has zero width in Light, Semilight and their italics, as in Segoe UI.)
- fontbakery (universal profile): new compared with 1.000 are one FAIL, "OS/2 typo metrics should match
  hhea", plus warnings for the line gap, typo ascender and maths sign widths. All four come from using
  Segoe UI's own line metrics and widths, so they stay. OTS: all 12 fonts and the 12 web fonts pass.
  fontTools interpolatable on both master sets: no problems.
- No glyph reaches past the ascent (2210) or descent (514).

## What was checked for 1.000 (15 December 2026)

- Every glyph of the Regular, Italic, Light, Bold and Bold Italic statics rendered to sheets and looked at
  (0.100 first, then 1.000 after each change); figures, punctuation, marks and symbols checked at both weight
  extremes.
- Sample UI text at 9, 11, 12, 13 and 16 px with hinting, in Regular, Italic, Semibold, Bold and Light.
- All ten styles side by side at 44 px with quotes, ligature-prone pairs, accented capitals, ½, symbols.
- Kerning proofs at 40 and 80 px, plus a 2-D collision scan of every kerned pair in every style
  (no pair under 30 units except designer-spaced, unkerned pairs such as íT in Light).
- Every encoded character shaped alone with HarfBuzz in all 12 fonts: no zero-width letters.
- fontbakery (universal profile): no FAIL in the statics or the variable fonts. Remaining warnings: soft
  hyphen present, unused alternate glyphs, contour counts differing from Google's expectations,
  no `avar` table. OTS (the browser font sanitiser): all 12 fonts pass.
- fontTools interpolatable on both master sets: no problems.

## Known rough edges

- Greek and the remaining Latin letters use a 10° slant. Cyrillic uses drawn italics.
- Kerning is generated and collision-checked, and spot-checked in proofs, but it was not tuned pair by pair.
- Symbols (arrows, check marks, triangles, circles) are geometric constructions, not drawn shapes.
- The variable fonts have no hinting; on Windows at small sizes the hinted statics look sharper.
- Greek coverage is monotonic.

## Specimen

Private specimen page: https://claude.ai/artifact/6AqXEe683fUnBnPsTnu1Am

`specimen/index.html` shows the family in a browser: a sample settings window, a type tester, each 1.100 change next to 1.000, weights, sizes, features and every character. Open it from the unzipped folder.

## Install

- **Windows**: select the files in `fonts/ttf`, right-click, choose "Install for all users".
- **macOS**: open the files in `fonts/ttf` and click Install in Font Book.
- **Linux**: copy `fonts/ttf/*.ttf` to `~/.local/share/fonts/` (or `/usr/local/share/fonts/`), then run `fc-cache -f`.
- **Web**: use `fonts/woff2` with `@font-face` (one rule per weight and style, or the two variable files with
  `font-weight: 300 700`).

## Substitution rule (Segoe UI → Selenium UI)

fontconfig (`substitution/46-impossible-os-selenium-ui.conf`, copied to `/etc/fonts/conf.d/`). Segoe UI is still used where installed,
because `accept` adds Selenium UI after it:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Segoe UI</family>
    <accept><family>Selenium UI</family></accept>
  </alias>
</fontconfig>
```

Windows-style FontSubstitutes entry (apply only on systems without Segoe UI, since Windows applies it
even when the original is present):

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Segoe UI"="Selenium UI"
```

## Rebuilding

Follow [the source instructions](../source/README.md) from the repository root.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `NONE` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The specimen section now links the private specimen page.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.
- (These were in 1.000. 1.100 keeps the vendor ID and the one-folder zip.)

The collection index is the [README](../../../README.md) at the repository root.
