# Nickel Mono 1.000

Nickel Mono is the Impossible OS monospaced font for text set in **Consolas**: code editors,
terminals, consoles and documents that ask for Consolas. Every character is 1126 units wide and
lines are 1.171 em apart, exactly as in Consolas, so columns, line breaks and page counts stay put.
It is built on **Inconsolata** and adds the terminal and text-interface characters Inconsolata lacks.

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
| Base licence | SIL OFL 1.1, "Copyright 2006 The Inconsolata Project Authors". Inconsolata has no Reserved Font Name. |
| This font | A Modified Version under the same OFL 1.1. Copyright line kept, "Modifications (c) 2026 Rizonetech / Impossible OS" added in the font and in `OFL.txt`. |
| Name table | Family "Nickel Mono", vendor `RZNT`, version 1.000. "Inconsolata" appears only in the copyright, designer and description credits, never as a family or file name. |
| Name check | No font family called "Nickel Mono" was found. Unrelated commercial families "Nickel", "Nickel Gothic" and "Nickel Stencils" (by DJR) exist; the name was kept, as agreed for the collection, and is noted here. |

## Matching Consolas: what was possible and what was chosen

Consolas is a strict monospace: every glyph is 1126 units wide on a 2048-unit em. Inconsolata has a
designed width axis (50 to 200), so the cell could be set to exactly 1126 units by choosing a width
of 112.45 on that axis, instead of stretching outlines or padding the sides. That keeps Inconsolata's
own proportions for the slightly wider cell, so **matching the Consolas width did not harm the design**
and it was chosen. The fonts were then set to Consolas's vertical metrics.

Checked by script (`source/tools/verify_nickel.py`) against Consolas 7.01's own numbers:

| | Result |
|---|---|
| Advance width | 1126 for every character, as Consolas, except 25 combining accents (U+0300 to U+0338), which are zero-width in Nickel Mono so they stack on the letter before them. Consolas gives them a full cell. |
| Characters shared with Consolas | 822 in the light-to-regular styles, 734 compared with Consolas Bold (Consolas Bold has fewer extras) |
| Line spacing | Same: hhea 1521 / -527 / 350, typo 1521 / -527 / 350, Windows 1884 / 514, USE_TYPO_METRICS off. Line height 2398 units (1.171 em) everywhere. |
| xAvgCharWidth | Same (1126) |
| Underline and strikeout | Same as Consolas (Regular values for light weights, Bold values for heavy ones, in between for the middle weights) |
| Italic angle | Same (-11 degrees) |

Consolas's own font files were used only to read these numbers. No outline, glyph or other data from
them is in this package, and they are not part of any release.

## What improved compared with Inconsolata

| Area | Inconsolata | Nickel Mono |
|---|---|---|
| Cell and line spacing | 1024-unit cell (at 2048 upm), its own line height | Consolas cell (1126) and Consolas line height, so terminals and editors keep their grid |
| Box drawing (U+2500 to U+257F) | Drawn 1.4 em tall and 16% wider than the cell, so pieces run into the next row and column (dark spots at joins, clipped tops in GDI apps) | All 128 redrawn to fill the full line height and cell width, joining across rows and columns |
| Blocks and shades (U+2580 to U+259F) | Present, but 1.4 em tall, so stacked rows overlap | All 32 redrawn on the full cell; shades tile with no seam |
| Braille (U+2800 to U+28FF) | Missing | All 256, for terminal graphs (btop, gdu, sparklines) |
| Legacy computing (U+1FB00 to U+1FBFF) | Missing | 118: sextants, fills, diagonal lines and eighth blocks |
| Powerline (U+E0A0 to U+E0D4) | Missing | All 20 pieces at every weight, overlapping 10 units so segments never show a hairline |
| Prompt and status symbols | A few | Arrows, check marks, play and gear symbols shell themes use (⇐ ⇒ ⇔ ⎇ ⏴ ⏵ ▶ ◀ and more) |
| Italic | None | 11 degree oblique (the Consolas angle) for all 8 weights; box, block, Braille, legacy and Powerline glyphs stay upright so frames still join |
| Missing-character box | Empty .notdef (missing characters disappear) | Visible hollow box |
| Stylistic sets | Unnamed | Named in the font: ss01 "Raised asterisk, tilde and caret", ss02 "Zero without slash", ss03 "Slanted quotes" |
| Hinting | Hinted for its own 1024-unit cell (the hints no longer fit once the cell changed, so they were removed) | ttfautohint on every static file (Windows compatibility mode); box, block, Braille and Powerline glyphs left unhinted on purpose so hinting cannot squash them |

![All 8 weights and italics](images/nickel-styles.png)

![Default zero, asterisk, tilde and quotes, then with ss01, ss02 and ss03](images/nickel-features.png)

## Coverage

1,295 characters per style: Basic Latin, Latin-1, Latin Extended-A, most of Latin Extended-B and
Latin Extended Additional (Vietnamese included), box drawing, blocks, Braille, legacy computing,
Powerline, arrows and common symbols. **No Greek (other than µ) and no Cyrillic**: Inconsolata does
not have them. Consolas does (it has 2,489 characters), so Greek or Cyrillic text set in Consolas
falls back to another font. A later version could add them from Inconsolata LGC, an OFL fork with
Greek and Cyrillic.

## OpenType features

`zero` (slashed zero is already the default; `ss02` gives a plain zero), `ss01`, `ss02`, `ss03`,
`dlig` (Inconsolata's programming ligatures, off unless switched on), `frac`, `numr`, `dnom`,
`sups`, `subs`, `ordn`, `case`, `salt`, `locl`.

## Known rough edges

- Inconsolata's x-height (936) and cap height (1276) are a little smaller than Consolas's (1004 and 1307), so Nickel Mono looks slightly smaller at the same size. Outlines were not scaled up, because that would thicken the strokes against the cell.
- 42 accented capitals and comma-below letters reach above or below the Consolas Windows limits (1884 / 514), so GDI apps on Windows can clip their very tops or bottoms, as they also can with Consolas. The ExtraBold and Black weights clip a few more.
- The 7 `dlig` ligature glyphs are wider than one cell, as in Inconsolata. They only appear if `dlig` is switched on.
- The italics are an oblique (slanted roman), not a true cursive italic like Consolas Italic.
- Four symbols (⇐ ⇒ ⇔ ❯) keep one weight across the variable range.
- Box-drawing glyphs overlap their neighbours by 10 units so no gap shows at any size. Some renderers that blend each cell separately show a faint brighter dot where two pieces meet.
- In the variable fonts, Inconsolata's nested components and overlapping contours remain (the static files are flattened and overlap-free).
- fontbakery still reports the deliberate Consolas values (Windows metrics, non-zero line gap, Bold underline thickness); see `checks/build-report.json`.

## Checks done

- Every glyph of the Regular, Italic, Bold, Bold Italic, ExtraLight and Black styles drawn to sheets and looked over (`checks/nickel-*.png`).
- Sample text and terminal pieces at 9, 10, 11, 12, 13, 14 and 16 px in four styles, hinted (`checks/small-nickel.png`).
- Box drawing, diagonals and Powerline checked on an exact cell grid at several sizes, joining across rows.
- OTS (the browser font sanitiser): all 16 static files, both variable fonts and all 18 WOFF2 files pass.
- fontbakery universal profile: remaining items are listed in `checks/build-report.json`, all either deliberate Consolas values or inherited from Inconsolata.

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
<!-- Nickel Mono: same widths and line spacing as Consolas -->
<alias binding="same"><family>Consolas</family><accept><family>Nickel Mono</family></accept></alias>
```

Windows FontSubstitutes (`config/nickel-mono.reg`), only on a system where Consolas is **not** installed,
because Windows applies a substitute even when the original font is present:

```
"Consolas"="Nickel Mono"
```

## Build

See `../source/README.md`. The build runs from Inconsolata's variable font and needs Python 3 with
fontTools, ttfautohint-py, skia-pathops and brotli.
