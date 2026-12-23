<!-- guide: sources="pack/families.json#families.nickel-mono pack/bases.json#nickel-mono families/nickel-mono/source/tools/build_nickel.py families/nickel-mono/source/tools/cyrillic.py families/nickel-mono/source/tools/finish_nickel.py families/nickel-mono/source/tools/prep.py" digest=62fead60a63f7db68dc2fb7d334ad9432f4dd5ceba05af4e reviewed=2026-12-23 -->
# Nickel Mono 1.002

[Current pack checks](../../../docs/quality/nickel-mono.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 805 to 893 shared characters match in width per style across 4 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

Nickel Mono is the Impossible OS monospaced font for editors, terminals and documents that request Consolas.
It is built on **Inconsolata** and adds the terminal and text-interface characters Inconsolata lacks. Its Cyrillic comes from **Source Code Pro**.

No native reader has reviewed the Cyrillic letters.

- Styles: 8 weights (ExtraLight 200 to Black 900), each with an italic. Regular, Italic, Bold and
  Bold Italic link as one family "Nickel Mono"; the other weights show as "Nickel Mono Light",
  "Nickel Mono SemiBold" and so on, with the typographic family "Nickel Mono" for apps that read it.
- Variable fonts: `NickelMono[wght].ttf` and `NickelMono-Italic[wght].ttf`, family "Nickel Mono Variable"
  (a separate family name, so they can be installed next to the static files without clashing).
- Files: `fonts/ttf/` (16 static files for desktop install), `fonts/variable/`, `fonts/woff2/` (web, statics and variable).
- Licence: SIL Open Font License 1.1, see `../OFL.txt`.
- Specimen: https://claude.ai/artifact/9yywvjU1EYn4eoNNhv6kWL (a copy is in `../specimen/`).

![Inconsolata and Nickel Mono, same text, same line height](images/nickel-before-after.png)

## Base and licence

| | |
|---|---|
| Base | Inconsolata 3.001 (Raph Levien; Kirill Tkachev and Cyreal), the variable version with width and weight axes, from the Google Fonts repository `ofl/inconsolata` |
| Cyrillic | Source Code Pro 1.026 roman (Paul D. Hunt, Adobe), the variable version, from the Google Fonts repository `ofl/sourcecodepro` |
| Base licence | SIL OFL 1.1, "Copyright 2006 The Inconsolata Project Authors". Inconsolata has no Reserved Font Name. Source Code Pro is SIL OFL 1.1, "Copyright 2010, 2012 Adobe Systems Incorporated", with Reserved Font Name "Source", which no name of this font uses. |
| This font | A Modified Version under the same OFL 1.1. Both copyright lines kept, "Modifications (c) 2026 Rizonetech / Impossible OS" added in the font and in `OFL.txt`. |
| Name table | Family "Nickel Mono", vendor `RZNT`, version 1.002. "Inconsolata" and "Source Code Pro" appear only in the copyright, designer and description credits, never as a family or file name. |
| Name check | No font family called "Nickel Mono" was found. Unrelated commercial families "Nickel", "Nickel Gothic" and "Nickel Stencils" (by DJR) exist; the name was kept, as agreed for the collection, and is noted here. |

## Matching Consolas: what was possible and what was chosen

Inconsolata's width axis sets the cell without stretching individual outlines. The private reference supplies the cell and line metrics.

Checked by script (`source/tools/verify_nickel.py`) against Consolas 7.01's own numbers:

| | Result |
|---|---|
| Advance width | Spacing characters use a common cell. 25 combining marks differ. |
| Line spacing | Matches the private reference |
| xAvgCharWidth | Matches the private reference |
| Underline and strikeout | Regular and Bold determine the three masters, with a minimum thickness of 40. |
| Italic angle | Matches the private reference |

Consolas's own font files were used only to read these numbers. No outline, glyph or other data from
them is in this package, and they are not part of any release.

## What improved compared with Inconsolata

| Area | Inconsolata | Nickel Mono |
|---|---|---|
| Cell and line spacing | Original cell and line height | Terminal grid aligned to the private reference |
| Box drawing (U+2500 to U+257F) | Drawn 1.4 em tall and 16% wider than the cell, so pieces run into the next row and column (dark spots at joins, clipped tops in GDI apps) | All 128 redrawn to fill the full line height and cell width, joining across rows and columns |
| Blocks and shades (U+2580 to U+259F) | Present, but 1.4 em tall, so stacked rows overlap | All 32 redrawn on the full cell; shades tile with no seam |
| Braille (U+2800 to U+28FF) | Missing | All 256, for terminal graphs (btop, gdu, sparklines) |
| Legacy computing (U+1FB00 to U+1FBFF) | Missing | 118: sextants, fills, diagonal lines and eighth blocks |
| Powerline (U+E0A0 to U+E0D4) | Missing | All 20 pieces at every weight, overlapping 10 units so segments never show a hairline |
| Prompt and status symbols | A few | Arrows, check marks, play and gear symbols shell themes use (⇐ ⇒ ⇔ ⎇ ⏴ ⏵ ▶ ◀ and more) |
| Cyrillic | None | 96 letters for six languages, one cell each |
| Italic | None | Oblique letters with upright box drawing |
| Missing-character box | Empty .notdef (missing characters disappear) | Visible hollow box |
| Stylistic sets | Unnamed | Named in the font: ss01 "Raised asterisk, tilde and caret", ss02 "Zero without slash", ss03 "Slanted quotes" |
| Hinting | Hinted for its own 1024-unit cell (the hints no longer fit once the cell changed, so they were removed) | ttfautohint on every static file (Windows compatibility mode); box, block, Braille and Powerline glyphs left unhinted on purpose so hinting cannot squash them |

![All 8 weights and italics](images/nickel-styles.png)

![Default zero, asterisk, tilde and quotes, then with ss01, ss02 and ss03](images/nickel-features.png)

## Coverage

1,391 characters per style: Basic Latin, Latin-1, Latin Extended-A, most of Latin Extended-B and
Latin Extended Additional (Vietnamese included), box drawing, blocks, Braille, legacy computing,
Powerline, arrows, common symbols and Cyrillic.

### Which Cyrillic letters does it have?

It has 96: the alphabets of Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian, in both cases. Letters shaped like Latin ones reuse Inconsolata's drawing. The others are fitted from Source Code Pro. Every letter takes one cell, so lines of code keep their columns. Text marked as Serbian or Macedonian gets its own form of б. There are no Bulgarian forms.

### What does Consolas cover that this font does not?

[Microsoft's Consolas page](https://learn.microsoft.com/en-us/typography/font-list/consolas) lists the Armenian, Cyrillic, Greek and Latin scripts, and code pages that include 1250 (Eastern Europe), 1251 (Cyrillic), 1252 (Latin 1), 1253 (Greek), 1254 (Turkish), 1257 (Baltic) and 1258 (Vietnamese). Nickel Mono has no Greek, other than µ, and no Armenian, so that text falls back to another font. It also leaves out historic and minority-language Cyrillic letters.

## OpenType features

`zero` (slashed zero is already the default; `ss02` gives a plain zero), `ss01`, `ss02`, `ss03`,
`dlig` (Inconsolata's programming ligatures, off unless switched on), `frac`, `numr`, `dnom`,
`sups`, `subs`, `ordn`, `case`, `salt`, `locl`.

## Known rough edges

- Inconsolata's x-height and capitals are slightly smaller than their Consolas counterparts.
- 42 accented capitals and comma-below letters reach above or below the Consolas Windows limits, so GDI apps on Windows can clip their very tops or bottoms, as they also can with Consolas. The ExtraBold and Black weights clip a few more.
- The 7 `dlig` ligature glyphs are wider than one cell, as in Inconsolata. They only appear if `dlig` is switched on.
- The italics are an oblique (slanted roman), not a true cursive italic like Consolas Italic.
- Four symbols (⇐ ⇒ ⇔ ❯) keep one weight across the variable range.
- Box-drawing glyphs overlap their neighbours by 10 units so no gap shows at any size. Some renderers that blend each cell separately show a faint brighter dot where two pieces meet.
- In the variable fonts, Inconsolata's nested components and overlapping contours remain (the static files are flattened and overlap-free).
- fontbakery still reports the deliberate Consolas values (Windows metrics, non-zero line gap, Bold underline thickness). The [quality report](../../../docs/quality/nickel-mono.md) lists every remaining item for this release.

## Checks done

- Every glyph of the Regular, Italic, Bold, Bold Italic, ExtraLight and Black styles drawn to sheets and looked over (`checks/nickel-*.png`).
- Sample text and terminal pieces at 9, 10, 11, 12, 13, 14 and 16 px in four styles, hinted (`checks/small-nickel.png`).
- Box drawing, diagonals and Powerline checked on an exact cell grid at several sizes, joining across rows.
- OTS (the browser font sanitiser): all 16 static files, both variable fonts and all 18 WOFF2 files pass.
- fontbakery universal profile and other checkers: the [quality report](../../../docs/quality/nickel-mono.md) lists the results for this release. `checks/build-report.json` keeps the figures of the first build, 1.000, before the Cyrillic letters.

## Install

- **Impossible OS and Linux**: copy `fonts/ttf/*.ttf` (or the two variable fonts) to `~/.local/share/fonts/` or `/usr/share/fonts/nickel-mono/` and run `fc-cache -f`.
- **Windows**: select the files in `fonts/ttf/`, right-click, Install (or Install for all users).
- **macOS**: open the files and click Install Font, or drop them into Font Book.
- **Web**: use the files in `fonts/woff2/`, for example
  `@font-face { font-family: "Nickel Mono"; src: url(NickelMono-Variable.woff2) format("woff2"); font-weight: 200 900; }`.

Install either the static files or the variable fonts for desktop use; both together work (they have
different family names) but show twice in font menus.

## Substitution rule

fontconfig (`config/45-nickel-mono.conf`, also merged into the collection's `45-impossible-os-fonts.conf`):

```xml
<!-- Nickel Mono: matching spacing characters and line height -->
<alias binding="same"><family>Consolas</family><accept><family>Nickel Mono</family></accept></alias>
```

Windows FontSubstitutes (`config/nickel-mono.reg`), only on a system where Consolas is **not** installed,
because Windows applies a substitute even when the original font is present:

```
"Consolas"="Nickel Mono"
```

## Build

See `../source/README.md`. The build runs from the variable fonts of Inconsolata and Source Code Pro, and needs Python 3 with
fontTools, ttfautohint-py, skia-pathops and brotli.

## Release 1.002

Adds the 96 Cyrillic letters in all 16 styles, both variable fonts and the web fonts. The 1,295 earlier characters keep their drawings and spacing.

## Release 1.001

The embedded description identifies the open design without naming the replaced font. The drawings and spacing are unchanged.
