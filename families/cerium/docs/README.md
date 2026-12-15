# Cerium 1.000

Cerium is the Impossible OS stand-in for **Century Schoolbook**: a clear, sturdy text serif with generous proportions, made for easy reading: schoolbooks, children's books, forms and signs. Every character Cerium shares with Century Schoolbook takes
Century Schoolbook's width (apart from a few Greek and rare letters listed below), and lines are spaced like Century Schoolbook's, so a
document laid out in Century Schoolbook keeps its line and page breaks.

- Version: 1.000 (15 December 2026).
- Base: **TeX Gyre Schola** 2.005 by the GUST e-foundry (B. Jackowski, J.M. Nowacki and others), itself based on
  URW Century Schoolbook (URW Century Schoolbook L). Taken unmodified from the `fonts-texgyre` 20180621 package, which carries the GUST release; the four
  OpenType files are in `source/base/`.
- Licence: **GUST Font License** (see `GUST-FONT-LICENSE.txt`), which is the LaTeX Project Public License 1.3c
  (`lppl.txt`) plus a request to rename modified versions. Checked:
  - Modifying and redistributing is allowed under LPPL 1.3c.
  - The GUST request to rename is met: no font or file name listed in `MANIFEST-TeX-Gyre-Schola.txt` is used
    (`source/base/` keeps the unmodified originals under their own names, as LPPL asks).
  - LPPL clause 6 is met: the name table and `CHANGES-Cerium.txt` say that this is a modified version, list the
    changes, say the GUST e-foundry does not support it, and point to the unmodified original (included in
    `source/base/`, also at gust.org.pl and ctan.org/pkg/tex-gyre).
  - The TeX Gyre copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - "Century" is a trademark used for Monotype's and ITC's Century designs; Cerium does not use the word in any font name.
- Name check: no other font called Cerium was found in font directories; the only use of the name is a student type specimen on issuu.com. The name was kept.

## Styles

| Style | File |
|-------|------|
| Regular (400) | Cerium-Regular |
| Italic (400) | Cerium-Italic |
| Bold (700) | Cerium-Bold |
| Bold Italic (700) | Cerium-BoldItalic |

The four styles form one family, "Cerium", so the B and I buttons in apps work. Century Schoolbook has the same four styles.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web). No variable font:
TeX Gyre Schola has no variable masters.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/7avqes2qFfSjWd7vkKa1VQ
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Century Schoolbook's widths and line spacing** (see Metric compatibility). TeX Gyre Schola's letters and figures already had
   Century Schoolbook's widths, so ordinary text ran to the same length. Its arrows, math signs, Greek, № and a few rare
   letters did not: 62 to 64 of the 429 characters the two fonts shared differed per style
   (48 to 57 of them by more than 2% of an em), and the 129 characters TeX Gyre Schola lacked fell back to other fonts.
   Now 542 to 554 of the 558 shared characters match in each style.
   ![](images/cerium-1-widths.png)
2. **108 new glyphs per style** built from TeX Gyre Schola's own parts, for characters Century Schoolbook has and TeX Gyre Schola lacked:
   - modern Greek with accents: ά έ ή ί ό ύ ώ, ϊ ϋ ΐ ΰ, Ά Έ Ή Ί Ό Ύ Ώ, Ϊ Ϋ, the tonos ΄ and dialytika tonos ΅,
     the Greek question mark ; and ano teleia · (TeX Gyre Schola had the Greek letters but no precomposed accented ones);
   - superscripts ⁰ ⁴ to ⁹ and ⁺ ⁻ ⁼ ⁽ ⁾ ⁿ, subscripts ₀ to ₉ and ₊ ₋ ₌ ₍ ₎, modifier letters ᵃ ᵇ ᵈ ᵉ ᵍ ᵏ ᵐ ᵒ ᵖ ᵗ ᵘ ᵛ;
   - fractions ⅓ ⅔ ⅕ ⅖ ⅗ ⅘ ⅙ ⅚ ⅛ ⅜ ⅝ ⅞ ⅟ and care of ℅;
   - ĸ ŉ Ŧ ŧ, ‼ ‥ ‾ ‛ ‗ ―, ₨ ₣ ₧, ∆ ∏ ∕ ∙ ≡ ⌐ ↔ ↕ ↨, and ′ ″ ʹ ʺ ˉ as their own glyphs.
   ![](images/cerium-2-added-characters.png)
3. **77 box drawing, block and DOS-era symbols** that Century Schoolbook has (the Windows WGL4 set): ─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼ and
   the double-line set ═ ║ ╔ … ╬, blocks ▀ ▄ █ ▌ ▐ and shades ░ ▒ ▓, ■ □ ▪ ▫ ▬ ▲ ► ▼ ◄ ○ ● ◘ ◙, ☺ ☻ ☼ ♀ ♂ ♠ ♣ ♥ ♦ ♫,
   ∟ ⌂ ∩ ∫ ⌠ ⌡. TeX Gyre Schola had none of them. They are drawn new as simple geometric shapes at Century Schoolbook's widths, with
   box lines and blocks running to the win limits so they join from line to line in Windows apps.
   ![](images/cerium-3-box-drawing-and-symbols.png)
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em (as Century Schoolbook), hinting for Windows, style
   linking, a GDEF table (TeX Gyre has none) so combining marks are treated as marks, STAT table, vendor ID RZNT,
   embedding set to installable, a visible .notdef box (TeX Gyre's is blank), old Macintosh name records removed.

TeX Gyre Schola's OpenType features are kept: small caps (`smcp`, `c2sc`), old-style, lining, tabular and proportional
figures, fractions, slashed zero, ligatures and its stylistic sets.

## Metric compatibility with Century Schoolbook

Checked by script against Century Schoolbook 2.35 (Regular, Italic, Bold and Bold Italic). Results are in
`docs/checks/metric-check-1.000.txt`.

- **Advance widths.** Of the 558 characters Cerium and Century Schoolbook share:

  | Style | Same width as Century Schoolbook | Keep their own width |
  |-------|------|------|
  | Regular | 554 of 558 | α ά ξ τ |
  | Italic | 547 of 558 | Ξ α ά γ ζ μ ξ π ρ σ τ |
  | Bold | 551 of 558 | Σ α ά ξ τ ℓ µ |
  | Bold Italic | 542 of 558 | Δ Σ α ά β γ ζ μ ξ π ρ σ τ ℓ Ω µ |

  Century Schoolbook has about 113 more characters that Cerium does not: Cyrillic and a few control and private-use codes (see Coverage).
- **Line spacing.** hhea 2019 / -443 / 0, typo 1516 / -399 / 276 (Regular; the other styles differ by a few units, as in Century Schoolbook) and win 2019 / 442 (Regular; Italic, Bold and Bold Italic have slightly lower win ascents, as in Century Schoolbook), with USE_TYPO_METRICS off, as in Century Schoolbook. Lines are 2,462 units (1.202 em) apart in browsers, macOS, Linux and (Regular) Windows apps, as with Century Schoolbook. Schola's own values spaced lines 1.467 em apart.
- **Win limits kept.** Schola's basic letters fit inside Century Schoolbook's win limits, so they were not changed. The inverted marks ¡ and ¿ go about 110 units below the win descent and can be cut off at the bottom in older Windows apps (see Known rough edges).
- **How.** Only the space around each glyph changed: each outline moved sideways, with the width change shared
  between its side bearings in proportion to them. Accented letters follow their base letter. Component
  offsets moved with the outlines (checked: 0 mark placement differences). Kerning was redone so every kerned
  pair keeps its original ink-to-ink spacing (1,210, 1,169, 1,200 and 1,186 pairs in Regular, Italic, Bold and Bold Italic, all exact).
- **Where matching Century Schoolbook's widths would harm TeX Gyre Schola's design, and what was chosen:**
  - The letters in the table above **keep TeX Gyre Schola's width**: Century Schoolbook's width for them is so much narrower that
    the letter would run into its neighbours. They are mostly Greek letters, which TeX Gyre Schola draws wider than Century Schoolbook;
    µ, ℓ, Ĳ, ŀ and ſ in some styles. Text in these letters runs a little longer than in Century Schoolbook.
  - A few wide symbols were **scaled down uniformly** to fit Century Schoolbook's narrower widths: estimated ℮, numero №, peseta ₧, ″ and ʺ in most styles, and also care of ℅, increment ∆ and product ∏ in some styles.
  - The horizontal bar ― was shortened to fit Century Schoolbook's width (its thickness is unchanged).
  - The capital Greek letters with tonos (Ά Έ Ή …) are packed into Century Schoolbook's widths with the tonos close to the
    letter; the tonos still hangs a little to the left of the advance, as in many fonts.
  - The space and no-break space keep Century Schoolbook's widths, which differ from each other in some styles, as in Century Schoolbook.
- Only advance widths and line-spacing values were read from Century Schoolbook (into JSON, with `source/msmetrics.py`).
  No outline, kerning or other data was copied, and no Microsoft file or number is part of Cerium's source or zip.

## Coverage

1,235 characters per style (TeX Gyre Schola has 1,053): Western, Central and Eastern European Latin, Vietnamese, modern
Greek, figures, currency, punctuation, arrows, math symbols, and the WGL4 box drawing and symbol set.

Not covered, though Century Schoolbook has them:
- **Cyrillic** (94 characters). TeX Gyre Schola has none, and drawing a Cyrillic alphabet to match it is a design job, not
  a build step. Use **Titanium** or **Gold** as the fallback for Cyrillic (fallback list `Cerium, Titanium, serif`).
- A few control and private-use code points.

OpenType features: aalt, c2sc, dlig, frac, liga, lnum, locl, onum, pnum, salt, smcp, ss01 to ss04, tnum, zero,
plus kerning and mark positioning from TeX Gyre Schola.

## How it was checked

- Every glyph was drawn out on glyph sheets in all four styles and looked at, with the new glyphs and every
  glyph whose width changed checked closely, and the new Greek, fraction, superscript and symbol glyphs set in
  running text and at 120 px.
- Text at 9 to 16 px with the Windows hinting: `docs/checks/waterfall-*.png`.
- `source/verify_respace.py` against Century Schoolbook's widths: the widths in the table above, 0 mark placement differences,
  every kerned pair keeps its spacing, in all four styles. (The report lists only Cerium's own widths.)
- OTS (the font sanitiser browsers use): all four fonts pass.
- Fontbakery (`check-universal`, report in `docs/checks/fontbakery.txt`). What remains:
  - typo ascender differs from hhea ascender, and the vertical metrics differ slightly from style to style:
    on purpose, they are Century Schoolbook's values;
  - win ascent and descent lower than the tallest and deepest glyphs: on purpose, see Known rough edges;
  - space and no-break space differ in width in some styles: as in Century Schoolbook;
  - ə without a capital Ə: inherited from TeX Gyre Schola; underline thickness differs between styles: inherited from Schola;
  - the name check could not reach its online service.

## Known rough edges

- **Clipping in older Windows apps.** Century Schoolbook's win limits are lower or shallower than some of TeX Gyre Schola's glyphs:
  Ǻ Ǘ Ǚ Ǜ and the stacked Vietnamese capitals (up to about 300 units above), and ¡ ¿, comma-below and cedilla letters (Ģ Ķ Ļ Ņ Ŗ Ș Ț, and Ç ç in Bold), ą ę, Ŋ ŋ and several Greek letters below. GDI apps that clip to those limits can cut them; browsers, DirectWrite, macOS and Linux do not clip.
- The Greek accents and the new superscripts, subscripts and fractions were placed by rule from TeX Gyre Schola's own parts
  and have not been reviewed by a native Greek reader. No Cyrillic or polytonic Greek.
- The box drawing and symbol glyphs are plain geometric drawings, drawn to sit with TeX Gyre Schola's letters but not in its own hand.
- Hinting is ttfautohint's, not hand-tuned.

## Install

- **Windows:** right-click each file in `fonts/ttf` and choose Install for all users. To have documents that
  ask for Century Schoolbook use Cerium on a system without Century Schoolbook, import `substitution/cerium-font-substitutes.reg`
  (as administrator) and sign out and in again.
- **Linux (Impossible OS):** copy `fonts/ttf/*.ttf` to `/usr/share/fonts/truetype/cerium/` (or `~/.local/share/fonts/`),
  copy `substitution/46-impossible-os-cerium.conf` to `/etc/fonts/conf.d/`, then run `fc-cache -f`.
- **Web:** use the files in `fonts/woff2` with `@font-face`.

## Substitution rule

`substitution/46-impossible-os-cerium.conf` (fontconfig) adds Cerium after Century Schoolbook with `binding="same"`, so
documents asking for Century Schoolbook get Cerium wherever Century Schoolbook itself is not installed:

```xml
<alias binding="same">
  <family>Century Schoolbook</family>
  <accept><family>Cerium</family></accept>
</alias>
```

Windows registry (`substitution/cerium-font-substitutes.reg`, under
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`):

```
"Century Schoolbook"="Cerium"
```

## Building

`python3 source/build_tg.py cerium source/base REF_METRICS_DIR OUT_DIR` rebuilds the fonts from the unmodified
originals. REF_METRICS_DIR holds the Century Schoolbook widths and line metrics made with `source/msmetrics.py` from a licensed
copy of Century Schoolbook; they are not included. Needs fontTools, skia-pathops and ttfautohint-py. `source/verify_respace.py`
and `source/metric_report.py` make the metric check; `source/waterfall.py`, `source/sheet.py` and
`source/zoom.py` make the check pictures; `source/docimages_bc.py` makes the pictures in this README.
`python3 source/make_specimen.py cerium fonts/ttf/Cerium-Regular.ttf specimen source/specimen_config.py` writes `specimen/index.html`.
