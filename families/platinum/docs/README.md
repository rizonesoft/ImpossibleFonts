# Platinum 1.000

Platinum is the Impossible OS book serif: a calligraphic old-style face for documents, reports, letters
and books. It stands in for **Palatino Linotype** on systems where Palatino Linotype is not installed:
every character Platinum shares with Palatino Linotype takes exactly Palatino Linotype's width, and lines
are spaced like Palatino Linotype's, so a document laid out in Palatino Linotype keeps its line and page
breaks.

- Version: 1.000 (15 December 2026).
- Base: **TeX Gyre Pagella** 2.501 by the GUST e-foundry (B. Jackowski, J.M. Nowacki and others), itself
  based on URW Palladio. Taken unmodified from the `fonts-texgyre` 20180621 package, which carries the GUST
  release; the four OpenType files are in `source/base/`.
- Licence: **GUST Font License** (see `GUST-FONT-LICENSE.txt`), which is the LaTeX Project Public License
  1.3c (`lppl.txt`) plus a request to rename modified versions. Checked:
  - Modifying and redistributing is allowed under LPPL 1.3c.
  - The GUST request to rename is met: no font or file name listed in `MANIFEST-TeX-Gyre-Pagella.txt` is used
    (`source/base/` keeps the unmodified originals under their own names, as LPPL asks).
  - LPPL clause 6 is met: the name table and `CHANGES-Platinum.txt` say that this is a modified version, list
    the changes, say the GUST e-foundry does not support it, and point to the unmodified original (included
    in `source/base/`, also at gust.org.pl and ctan.org/pkg/tex-gyre).
  - The TeX Gyre copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - "Palatino" is a trademark of Linotype; Platinum does not use the word in any font name.
- Name check: other fonts called **Platinum** exist (by Device and by LHS IG on MyFonts; also "New Platinum"
  by Attractype and "Platinum Signature" by Hansco). None is a system font, but a font manager could show two
  "Platinum" families if one of them is installed. The name was kept, as the collection's naming rules ask
  (clashes are reported, not renamed).

## Styles

| Style | File |
|-------|------|
| Regular (400) | Platinum-Regular |
| Italic (400) | Platinum-Italic |
| Bold (700) | Platinum-Bold |
| Bold Italic (700) | Platinum-BoldItalic |

The four styles form one family, "Platinum", so the B and I buttons in apps work. Palatino Linotype has the
same four styles.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web). No variable font:
Pagella has no variable masters.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/Dug9yXw6VuUaWJeScL2Yxd
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Palatino Linotype's widths and line spacing** (see Metric compatibility). Pagella's letters and figures
   already had nearly the same widths, but its punctuation, brackets, math signs, Greek and Vietnamese horn
   letters did not: 172 of the 571 characters the two fonts shared differed in Regular (157 to 192 in the
   other styles), 121 of them by more than 2% of an em. Text with quotes, brackets or numbers therefore ran
   to different lengths. Now all 663 shared characters match.
   ![](images/platinum-1-widths.png)
2. **88 new glyphs per style**, for characters Palatino Linotype has and Pagella lacked, which used to fall
   back to another font:
   - modern Greek with accents: ά έ ή ί ό ύ ώ, ϊ ϋ ΐ ΰ, Ά Έ Ή Ί Ό Ύ Ώ, Ϊ Ϋ, the tonos ΄ and dialytika tonos ΅
     (Pagella had the Greek letters but no precomposed accented ones and no mark positioning for Greek);
   - superscripts ⁰ ⁴ to ⁹ and ⁺ ⁻ ⁼ ⁽ ⁾ ⁿ, subscripts ₀ to ₉ and ₊ ₋ ₌ ₍ ₎, modifier letters ᵃ ᵇ ᵈ ᵉ ᵍ ᵏ ᵐ ᵒ ᵖ ᵗ ᵘ ᵛ;
   - fractions ⅓ ⅔ ⅕ ⅖ ⅗ ⅘ ⅙ ⅚ ⅛ ⅜ ⅝ ⅞ ⅟ and care of ℅;
   - ĸ ŉ Ŧ ŧ, double exclamation ‼, two-dot leader ‥, overline ‾, reversed quote ‛, rupee ₨, franc ₣.
   They are built from Pagella's own parts (letters, accents, figures, superior figures, bars), placed by the
   same rules Pagella uses for its Latin accents.
   ![](images/platinum-2-added-characters.png)
3. **Own glyphs for shared code points.** Where Pagella mapped two characters to one glyph but Palatino
   Linotype gives them different widths (the prime ′ and modifier prime ʹ, the middle dot · and Greek ano
   teleia ·, the semicolon and Greek question mark ;, ″ and ʺ, ¯ and ˉ), each now has its own
   copy, so both widths can be right.
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em (as Palatino Linotype), hinting for
   Windows, style linking, STAT table, vendor ID RZNT, embedding set to installable, zero-width combining
   marks (enclosing circle, combining arrows and lines) filed as marks so layout engines treat them as
   marks, old Macintosh name records removed.

Pagella's existing OpenType features are kept: small caps (`smcp`, `c2sc`), old-style, lining, tabular and
proportional figures, fractions, slashed zero, ligatures and its stylistic sets.

## Metric compatibility with Palatino Linotype

Checked by script against Palatino Linotype 5.03 (Regular, Italic, Bold and Bold Italic). Results are in
`docs/checks/metric-check-1.000.txt`.

- **Advance widths.** All 663 characters that Platinum and Palatino Linotype share take Palatino Linotype's
  exact width in each of the four styles (663 of 663 in every style). Palatino Linotype has 400 more
  characters that Platinum does not (Cyrillic, polytonic Greek and a few others, see Coverage).
- **Line spacing.** hhea and typo 1499 / -582 / 682 and win 2150 / 613 at 2048 units per em, with
  USE_TYPO_METRICS off, exactly as in Palatino Linotype. Lines are 2,763 units (1.349 em) apart in every app,
  as in Palatino Linotype. Pagella's own values spaced lines 1.007 em apart in browsers and most apps and
  1.631 em apart in older Windows apps.
- **How.** Only the space around each glyph changed: each outline moved sideways, with the width change shared
  between its side bearings in proportion to them. Accented letters follow their base letter. Mark
  positions, ligature carets and component offsets moved with the outlines (checked: 0 mark placement
  differences). Kerning was redone so every kerned pair keeps its original ink-to-ink spacing (Regular
  1,141 pairs, Italic 1,093, Bold 1,081, Bold Italic 850, all exact).
- **Where matching Palatino Linotype's widths would harm Pagella's design, and what was chosen:**
  - Pagella draws math operators (+ − × ÷ = < > ± ≤ ≥ ≠ ≈ ≡ ¬ ∞ ∑ ∏ ∧ ∨ ∩ ∪ and ≅) 0.76 em wide;
    Palatino Linotype gives them half an em. Moving side bearings alone would have made them overlap their
    neighbours, so they were **scaled down uniformly** (to about 75% of Pagella's size, with 48-unit side
    bearings) to fit. They are smaller than Pagella's, close to the size of the figures. The bullet operator
    and white bullet were scaled the same way. Small superscript and subscript signs ⁺ ⁻ ⁼ ₊ ₋ ₌ were scaled
    twice by this rule and are a little small.
  - The fraction slash ⁄, integral ∫ and radical √ get much narrower widths in Palatino Linotype; they keep
    Pagella's size and overhang their neighbours, as they do in Palatino Linotype.
  - Bold slash and backslash and Italic V and R overhang a little more than in Pagella (up to 131 units for
    Italic V); their kerning was adjusted so pairs keep their spacing.
  - Some Greek letters (τ χ π σ Μ Τ, mostly in the italics), the Vietnamese horn letters ơ ư in Bold Italic,
    ŉ, the double acute ˝ and ⅟ in Bold sit tighter than in Pagella.
  - The capital Greek letters with tonos (Ά Έ Ή …) are packed into Palatino Linotype's widths with the tonos
    close to the letter.
- Only advance widths and line-spacing values were read from Palatino Linotype (into JSON, with
  `source/msmetrics.py`). No outline, kerning or other data was copied, and no Microsoft file is part of
  Platinum, its source or its zip.

## Coverage

1,291 characters per style (Pagella has 1,199): Western, Central and Eastern European Latin, Vietnamese,
modern Greek, figures, currency, punctuation, arrows and a wide set of math symbols.

Not covered, though Palatino Linotype has them:
- **Cyrillic** (about 150 characters). Pagella has none, and adding a Cyrillic alphabet to a Palladio design is
  a design job, not a build step. Use **Gold** or **Titanium** as the fallback for Cyrillic (fallback list
  `Platinum, Gold, serif`).
- Polytonic Greek (breathings and perispomeni), archaic Greek letters (ϐ Ϛ Ϝ Ϟ Ϡ, ͵ ͺ), Ə Ʒ ʒ, a few rare
  currency signs (₠ ₢ ₧), the ligatures ﬅ ﬆ, U+0312 and U+FFFC.

OpenType features: aalt, c2sc, ccmp, dlig, frac, liga, lnum, locl, onum, pnum, salt, smcp, ss01 to ss04,
ss10, tnum, zero, plus kerning and mark positioning from Pagella.

## How it was checked

- Every new glyph was drawn out on glyph sheets in all four styles and looked at, and every glyph whose width
  changed (257 to 302 per style) on before/after sheets with the advance marked.
- The new Greek, fraction, superscript and punctuation glyphs were set in running text and at 120 px.
- Text at 9 to 16 px with the Windows hinting: `docs/checks/waterfall-*.png`.
- `source/verify_respace.py` against Palatino Linotype's widths: 663 of 663 widths match, 0 mark placement
  differences, every kerned pair keeps its spacing, in all four styles.
- OTS (the font sanitiser browsers use): all four fonts pass.
- Fontbakery (`check-universal`, report in `docs/checks/fontbakery.txt`). What remains:
  - win ascent and descent lower than the tallest glyphs: on purpose, they are Palatino Linotype's values
    (see Known rough edges);
  - a few letters without a case partner (ə without Ə, and so on) and Pagella's stylistic sets without
    names: inherited from Pagella;
  - the name check could not reach its online service.

## Known rough edges

- **Clipping in older Windows apps.** Palatino Linotype's win limits (2150 / 613) are lower than a few of
  Pagella's tallest and deepest glyphs: the stacked Vietnamese capitals (Ẩ Ể Ổ),
  Ǻ, Ḯ, Ǘ Ǚ Ǜ (up to about 100 units above), the integral pieces, and a few rare math signs below. GDI apps that clip to those limits can cut
  them; browsers, DirectWrite, macOS and Linux do not clip. Palatino Linotype has the same limits.
- The math operators are smaller than Pagella's (see Metric compatibility).
- Superscripts, subscripts and fractions added in 1.000 are scaled from Pagella's figures and are about 8%
  lighter than Pagella's own ¹ ² ³.
- The Greek accents were placed by rule (the Latin acute's height, centred on the letter's stem or bowl),
  not adjusted by hand, and have not been reviewed by a native reader. Pagella has no Greek mark
  positioning, so combining marks typed after Greek letters still sit where Pagella puts them.
- Hinting is ttfautohint's, not hand-tuned.

## Install

- **Windows**: open `fonts/ttf`, select the four files, right-click and choose Install.
- **macOS**: double-click the files in `fonts/ttf` and click Install Font.
- **Linux**: copy the files to `~/.local/share/fonts/` (or `/usr/share/fonts/`) and run `fc-cache -f`.
- **Web**:

```css
@font-face { font-family: "Platinum"; src: url("Platinum-Regular.woff2") format("woff2"); font-weight: 400; font-style: normal; }
@font-face { font-family: "Platinum"; src: url("Platinum-Italic.woff2") format("woff2"); font-weight: 400; font-style: italic; }
@font-face { font-family: "Platinum"; src: url("Platinum-Bold.woff2") format("woff2"); font-weight: 700; font-style: normal; }
@font-face { font-family: "Platinum"; src: url("Platinum-BoldItalic.woff2") format("woff2"); font-weight: 700; font-style: italic; }
body { font-family: "Palatino Linotype", Palatino, Platinum, Gold, serif; }
```

## Substitution rule

Use Platinum for Palatino Linotype (and the older names Palatino and Book Antiqua) only when those fonts are
not installed. Book Antiqua is a Palatino look-alike; its widths were not checked against Platinum.

Linux (fontconfig): `substitution/46-impossible-os-platinum.conf`, for example copied to
`/etc/fonts/conf.d/`:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Palatino Linotype</family>
    <accept><family>Platinum</family></accept>
  </alias>
  <alias binding="same">
    <family>Palatino</family>
    <accept><family>Platinum</family></accept>
  </alias>
  <alias binding="same">
    <family>Book Antiqua</family>
    <accept><family>Platinum</family></accept>
  </alias>
</fontconfig>
```

Windows (only on a system without those fonts): `substitution/platinum-font-substitutes.reg`, which sets
under `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`:

```
"Palatino Linotype"="Platinum"
"Palatino"="Platinum"
"Book Antiqua"="Platinum"
```

## Building from source

With Python 3, fontTools 4.69, skia-pathops, uharfbuzz, ttfautohint-py and brotli installed:

1. Read Palatino Linotype's advance widths and line spacing from your own licensed copy, once per style:
   `python3 source/msmetrics.py PALA.TTF PALA.json` (and PALAI, PALAB, PALABI). Only widths and the
   vertical metrics are written. Neither the JSON files nor Palatino Linotype are included.
2. `python3 source/build_platinum.py source/base PALATINO_JSON_DIR OUT_DIR` converts Pagella, adds the new
   glyphs (`source/additions.py`), respaces to the JSON widths (`source/respace.py`), sets the names and line
   spacing and hints. It writes `OUT_DIR/prespace` (before respacing), `OUT_DIR/unhinted`, `OUT_DIR/ttf` and
   `OUT_DIR/build-log.txt`.
3. `python3 source/verify_respace.py OUT_DIR/prespace/Platinum-Regular.ttf OUT_DIR/ttf/Platinum-Regular.ttf PALA.json`
   checks widths, mark placement and kerning.

`source/sheet.py`, `zoom.py`, `waterfall.py` and `docimages.py` draw the check sheets and the pictures in
these docs.
`python3 source/make_specimen.py pl OUT_DIR/ttf/Platinum-Regular.ttf specimen` writes the specimen page (its web fonts go in `specimen/f/`).

## Version history

- **1.000 (15 December 2026):** first release.
