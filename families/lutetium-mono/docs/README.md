# Lutetium Mono 1.001

Lutetium Mono is the Impossible OS monospaced font for terminals, code and documents that ask for **Lucida Console**.
It is a modified version of **DejaVu Sans Mono 2.37**, set to Lucida Console's character width and line height, so
columns, line breaks and console windows keep their size.

- Styles: Regular, Bold, Oblique and Bold Oblique, linked as one family "Lutetium Mono" so the B and I buttons work.
  Lucida Console itself has only a Regular; Windows makes up bold and italic. Lutetium Mono has real files for both,
  all on the same cell.
- Files: `fonts/ttf/` (desktop install) and `fonts/woff2/` (web).
- Licence: the Bitstream Vera licence with DejaVu's public-domain changes, see `../LICENSE`.
- Specimen: https://claude.ai/artifact/ALzKa1gNVB9UA3atw8Y3PC (a copy is in `../specimen/`).

![DejaVu Sans Mono and Lutetium Mono, the same text, then the added characters and features](images/before-after.png)

## What it replaces

| Requested font | Served by |
|---|---|
| Lucida Console (and the bold and italic Windows makes from it) | Lutetium Mono Regular, Bold, Oblique, Bold Oblique |

## Base and licence

| | |
|---|---|
| Base | DejaVu Sans Mono 2.37, the four Mono styles from the official `dejavu-fonts-ttf-2.37` release |
| Base licence | Bitstream Vera Fonts licence (Bitstream outlines), DejaVu changes in the public domain. Full text in `../LICENSE` and in each font. |
| What the licence asks, and how Lutetium Mono meets it | A modified font must not carry the names "Bitstream" or "Vera" (Lutetium Mono's names don't, and "DejaVu" was removed too); the copyright and licence notice stays with the fonts (kept in every font and in `LICENSE`); the fonts may not be sold by themselves (they ship with Impossible OS and are given away). |
| This font | Copyright lines kept, "Modifications (c) 2026 Rizonetech / Impossible OS." added. Vendor `RZNT`, version 1.001, unique ID `1.001;RZNT;LutetiumMono-Regular` (and so on per style). Embedding: installable (fsType 0). |
| Name check | No typeface called "Lutetium" or "Lutetium Mono" was found in a web search. **Lutetia** (Jan van Krimpen, 1925, now also Lutetia Nova) is an existing serif with a similar name; the names differ and the designs are unrelated, so the name was kept as agreed for the collection, and is noted here. |

## Matching Lucida Console

Only Lucida Console's advance widths and line-spacing values were read, from Derick's own copy. No outline or other
data was taken, and no Lucida Console file or number read from it is part of this package or its source.

| | Result (checked by script, `checks/metric-check.txt`) |
|---|---|
| Cell width | Every glyph in all four styles has Lucida Console's cell width, a hair wider than DejaVu Sans Mono's own. All 644 Lucida Console characters are in Lutetium Mono, and 643 of them have exactly Lucida Console's width. |
| Kept different on purpose | The euro sign: Lucida Console's is very slightly wider than its other characters, which would break the strict monospace grid, so Lutetium Mono keeps it on the common cell. |
| Line spacing | Lucida Console's hhea and typo values, and Lucida Console's Windows line height (USE_TYPO_METRICS off), so lines are exactly as far apart as in Lucida Console. Lucida Console is a compact font and DejaVu Sans Mono's letters are taller and deeper, so to stop Windows (GDI) apps cutting off the bottoms of g, j, p, q and y, the Windows ascent and descent were moved down together, keeping their total; the underscore (and the line glyphs built from it: ‗ ‾ and the combining low line and overline) was raised slightly so it keeps its full thickness. |
| How | Only the space around each glyph changed: each outline moved sideways to stay centred in the wider cell; combining accents take the same cell with their outlines and anchors unmoved. DejaVu's hand hinting is kept. |

## What improved compared with DejaVu Sans Mono

| Area | DejaVu Sans Mono | Lutetium Mono |
|---|---|---|
| Cell and line spacing | Its own | Lucida Console's, so consoles, editors and documents made for Lucida Console keep their grid |
| Lucida Console characters | Ǻ ǻ (A and a with ring and acute) and the fraction slash ⁄ missing | Added, so every Lucida Console character is present |
| Fractions (`frac`) | None | Type 1/2 or 3/8 and get a fraction that still fits the cell |
| Superscript and subscript (`sups`, `subs`, `sinf`, `numr`, `dnom`, `ordn`) | None | x², H₂O, 1st, nº, each on the cell |
| Currency | No bitcoin or manat sign | ₿ and ₼ added |
| Obliques | About 260 symbols and dingbats and the maths letters missing | Symbols and dingbats copied upright, as DejaVu's own obliques do (263 in Oblique, 264 in Bold Oblique); maths letters and digits whose style Unicode fixes copied from the upright (62 in Oblique); 2 or 3 Latin letters slanted from the upright |

DejaVu Sans Mono already marks 0, I and l clearly, so no stylistic sets were needed.

![All four styles](images/styles.png)

## Coverage

3,327 characters in Regular, 3,266 in Bold, 3,016 in Oblique and 2,954 in Bold Oblique: Latin (Western, Central and
Eastern European, Vietnamese, phonetic), Greek with polytonic accents, Cyrillic, Armenian, some Georgian and basic
Arabic, box drawing and block elements, arrows, maths operators, technical and dingbat symbols. Every Lucida Console
character is covered in all four styles.

## OpenType features

Kept from DejaVu: `ccmp`, `mark`, `mkmk`, `liga`, `dlig`, `locl`, `case`, `rtbd`, Arabic `init`, `medi`, `fina`,
`rlig`. Added: `frac`, `numr`, `dnom`, `sups`, `subs`, `sinf`, `ordn`.

## Known rough edges

- In the obliques, a combining accent typed after a letter (for example n followed by U+0308) sits after the letter
  instead of over it. DejaVu Sans Mono's obliques do the same; precomposed letters such as ñ and ö are fine.
- In Windows GDI apps, glyphs taller than Lucida Console's compact line can lose a sliver at the top: accented
  capitals, the backtick, and the dots of i and j in Bold. Everything else in ASCII fits. Apps that use DirectWrite,
  browsers, macOS and Linux don't clip.
- The obliques are slanted romans, not a true italic (Lucida Console has none either).

## Checks done

- Widths, outlines, mark placement against Lucida Console by script (`checks/metric-check.txt`). The only outlines
  that changed are the vertical bar, the underscore and their composites, raised as described above (and ď, whose parts were
  rearranged without moving any point).
- Every added glyph drawn to sheets in all four styles and looked over (`checks/added-glyphs-*.png`).
- Sample text and code at 9, 11, 13 and 16 px, hinted (`checks/small-sizes.png`, `checks/code-sample-sizes.png`), and at 40 px.
- OTS (the browser font sanitiser): all 4 TTF and 4 WOFF2 files pass (`checks/ots.txt`). fontbakery was not run.
- What each build step did per style is in `checks/build-log.txt`.

## Install

- **Impossible OS and Linux**: copy `fonts/ttf/*.ttf` to `~/.local/share/fonts/` or `/usr/share/fonts/lutetium-mono/` and run `fc-cache -f`.
- **Windows**: select the files in `fonts/ttf/`, right-click, Install (or Install for all users). To use it in the
  classic console, pick "Lutetium Mono" in the console window's Properties, Font tab.
- **macOS**: open the files and click Install Font, or drop them into Font Book.
- **Web**: use `fonts/woff2/`, for example
  `@font-face { font-family: "Lutetium Mono"; src: url(LutetiumMono-Regular.woff2) format("woff2"); font-weight: 400; }`
  (one rule per style).

## Substitution rule

fontconfig (`config/45-lutetium-mono.conf`):

```xml
<!-- Lutetium Mono: same cell width and line spacing as Lucida Console -->
<alias binding="same"><family>Lucida Console</family><accept><family>Lutetium Mono</family></accept></alias>
```

Windows FontSubstitutes (`config/lutetium-mono.reg`), only on a system where Lucida Console is **not** installed,
because Windows applies a substitute even when the original font is present:

```
"Lucida Console"="Lutetium Mono"
```

## Samples

`../samples/sample-text.txt` and `../samples/waterfall.png` (9 to 72 px).

## Build

See `../source/README.md`.

## Release 1.001

The embedded description identifies the open design without naming the replaced font. The vertical bar and its two composite derivatives now sit inside the Windows descent. Cell advances and line spacing are unchanged.
