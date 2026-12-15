# Silicon 1.000

Silicon is the Impossible OS stand-in for **Sitka**, Microsoft's optical-size serif family (Sitka Small, Text, Subheading,
Heading, Display and Banner): a sturdy, open reading serif for e-books, long documents, reports and screen reading.
Lines are spaced like Sitka's, so a page laid out in Sitka keeps its number of lines, and each Sitka size has a Silicon
family drawn for the same optical size. Silicon keeps Source Serif 4's own letter widths, so text set in Sitka rewraps
(see Metric compatibility).

- Version: 1.000 (15 December 2026).
- Base: **Source Serif 4** 4.004 by Frank Grießhammer for Adobe, the variable fonts with weight (200 to 900) and optical
  size (8 to 60 pt) axes, upright and italic. Taken unmodified from the Google Fonts release (`source/base/`, with its
  `METADATA.pb`).
- Licence: **SIL Open Font License 1.1** (`OFL.txt`, unchanged from the base). Checked:
  - Modifying and redistributing, also commercially and bundled with an OS, is allowed.
  - "Source" is a **Reserved Font Name** (in the base fonts' copyright notice). A modified version may not use it, so it
    appears in no Silicon font name, PostScript name, file name or description. It stays only in the copyright line
    (name ID 0), which the OFL says must be kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
    The unmodified base fonts in `source/base/` and on the specimen page keep their own name, as the OFL allows.
  - "Sitka" is Microsoft's font name; Silicon does not use it in any font name. It appears only in the substitution
    files and documentation, to say which font Silicon stands in for.
- Name check: no font called exactly "Silicon" was found. Typodermic (Ray Larabie) sells a display font called
  **Silicone**, which is close; the name was kept, as the collection's naming rules ask (clashes are reported, not renamed).

## Styles and files

| Family | Optical size used | Stands in for | Styles |
|--------|------|------|------|
| Silicon Small | 8 pt | Sitka Small (6 pt) | Regular, Italic, Semibold, Semibold Italic, Bold, Bold Italic |
| Silicon Text | 11 pt | Sitka Text (11 pt) | same six |
| Silicon Subheading | 16.739 pt | Sitka Subheading | same six |
| Silicon Heading | 21.043 pt | Sitka Heading | same six |
| Silicon Display | 24.63 pt | Sitka Display | same six |
| Silicon Banner | 27.5 pt | Sitka Banner | same six |
| Silicon (variable) | 8 to 60 pt | Sitka | weights 200 to 900, upright and italic |

- `fonts/ttf`: the 36 static fonts, hinted with ttfautohint for Windows. In each family Regular, Italic, Bold and Bold Italic
  are style-linked, so the B and I buttons work. Semibold is its own legacy family ("Silicon Text Semibold" and so on, as
  Sitka names it), with the typographic family "Silicon Text" and style "Semibold" so newer apps group it with the rest.
- `fonts/variable`: `Silicon[opsz,wght].ttf` and `Silicon-Italic[opsz,wght].ttf`, unhinted as the base ships them.
  Browsers pick the optical size from the font size by themselves.
- `fonts/woff2`: web versions of all of them.

Source Serif 4 starts at 8 pt, so Silicon Small uses 8 pt where Sitka Small is drawn for 6 pt. Silicon Small is still a
little sturdier and wider-spaced than Silicon Text, which is what Sitka Small is for.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/BhFs7Q8J8Dw4bGEK6E8TCt
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Sitka's line spacing.** Source Serif 4 sets its lines 1.371 em apart; Sitka sets them 1.25 em apart, so a page laid out
   in Sitka would run long. Silicon uses Sitka's spacing at every size and weight: ascender 757, descender -243 and line gap
   250 (per 1000 units, the same in hhea and typo, with USE_TYPO_METRICS on, as in Sitka), and win ascent and descent
   1147 / 298. Lines are 1.25 em apart in browsers, Word, macOS and Linux, and 1.445 em in older Windows apps that use the
   win values, as with Sitka.
   ![](images/silicon-1-line-spacing.png)
2. **Static families at Sitka's six optical sizes** (table above), cut from the variable fonts at each size and weight, so
   a document that asks for "Sitka Heading" gets type drawn for headings.
   ![](images/silicon-3-optical-sizes.png)
3. **19 characters Sitka has and Source Serif 4 lacked**, built from Source Serif 4's own parts in both variable fonts,
   so they follow the weight and optical size: Ĭ ĭ, Ǻ ǻ, Ǽ ǽ, Ǿ ǿ, Ĳ ĳ, Ŧ ŧ, the interrobang ‽, superscript ⁺ ⁻ ⁼ and
   subscript ₊ ₋ ₌. (The picture shows the ones a renderer cannot build from a letter and an accent; without the font's
   own glyph, Ǻ, Ĭ and the like come out right only in some apps.)
   ![](images/silicon-2-added-characters.png)
4. **Font tables cleaned up**: names, vendor ID RZNT, embedding set to installable, old Macintosh name records removed,
   the default instances' PostScript names made consistent, and in the static fonts a STAT table, no nested components
   and no scaled or mirrored components (drawn out as plain outlines so the hinting treats them like any other glyph).

Everything else is Source Serif 4's, unchanged: outlines, widths, kerning, mark positioning and its OpenType features:
small caps (`smcp`, `c2sc`), old-style, lining, tabular and proportional figures, fractions, superiors and inferiors,
ordinals, slashed zero, case-sensitive forms, ligatures and two stylistic sets.

## Metric compatibility with Sitka

Checked by script against Sitka 2.01 (the uploaded variable font, at Sitka's six sizes and weights 400, 600 and 700).
Only advance widths and line-spacing values were read from it (into JSON, with `source/msmetrics.py`); no outline,
kerning or other data was copied, and no Microsoft file or number is part of Silicon's source or zip.

- **Line spacing: matched exactly** (see above). Sitka uses the same values at all six sizes, and so does Silicon.
- **Advance widths: not matched, on purpose.** Source Serif 4 and Sitka are different designs with different
  proportions. Giving Source Serif 4's letters Sitka's widths would mean squeezing or stretching the space around nearly
  every letter by large and uneven amounts, which would spoil the spacing that makes it read well. In plain prose
  Silicon runs:

  | Size | Regular | Semibold | Bold |
  |------|------|------|------|
  | Small | 1% shorter than Sitka | 3% shorter | 3% shorter |
  | Text | 4% longer | 2% longer | 2% longer |
  | Subheading | 5% longer | 3% longer | 2% longer |
  | Heading | 7% longer | 5% longer | 4% longer |
  | Display | 11% longer | 9% longer | 8% longer |
  | Banner | 15% longer | 12% longer | 11% longer |

  So body text in Silicon Text rewraps a little; headings set in Sitka Display or Banner may break onto a new line.
  Sitka's italic was not among the uploaded files, so the italics were not compared.

## Coverage

937 characters in every style (Source Serif 4 has 918): Western, Central and Eastern European Latin, Vietnamese, Cyrillic,
modern Greek, figures, currency, punctuation, superscripts and subscripts. Silicon has 708 of Sitka's 758 characters
and 229 that Sitka lacks (mostly extra Latin letters, Cyrillic and modifier letters).

Not covered, though Sitka has them (fall back to another font):
- circled numbers ① to ⑳ and ⓪, negative circled numbers ⓫ to ⓴ and ⓿, and the dingbat numbers ❶ to ❿ (42 in all);
- the white circle ○, the archaic Greek koppa Ϟ ϟ, and the combining marks U+0312, U+0315 and U+0344;
- two control codes.

## How it was checked

- The added characters were drawn on glyph sheets (Small Bold Italic, Text Regular, Display Italic and Banner Bold) and set
  in running text in the pictures above.
- Text at 9 to 16 px with the Windows hinting: `docs/checks/waterfall-*.png` (Small, Text, Heading, Banner, upright and italic).
- OTS (the font sanitiser browsers use): all 38 fonts pass.
- Fontbakery (`check-universal`, reports in `docs/checks/`). What remains:
  - win ascent and descent lower than the tallest and deepest glyphs: on purpose, they are Sitka's values (see Known rough edges);
  - a few glyphs without a case-swapping partner: inherited from Source Serif 4;
  - the variable fonts keep Source Serif 4's nested components (flattening them would mean rebuilding the variation
    data of about 140 glyphs; the static fonts have none);
  - when two size families are checked together they have different family names, as they should;
  - the name check could not reach its online service.

## Known rough edges

- **Widths differ from Sitka's**, as above, so documents laid out in Sitka rewrap.
- **Clipping in older Windows apps** is rare: only the subscript parentheses ₍ ₎ go a little below Sitka's win descent, and
  Ǻ in Small and Text Bold Italic a few units above its win ascent. Browsers, DirectWrite, macOS and Linux do not clip.
- Silicon Small is drawn for 8 pt, not 6 pt (Source Serif 4's smallest optical size).
- The 42 circled and dingbat numbers Sitka has are not drawn.
- The new superscript and subscript signs ⁺ ⁻ ⁼ ₊ ₋ ₌ are Source Serif 4's own signs scaled down, so their strokes are
  a little lighter than the superior figures beside them, most visibly in Bold.
- The static fonts are hinted with ttfautohint, not by hand; the variable fonts are unhinted.

## Install

- **Windows:** install the static fonts from `fonts/ttf` (select all, right-click, Install for all users). For documents that
  ask for Sitka by name, import `substitution/silicon-font-substitutes.reg` **only where Sitka is not installed**: Windows
  applies a substitute even when the original is there.
- **Linux:** copy `fonts/ttf` (or `fonts/variable`) to `/usr/share/fonts/silicon/` or `~/.local/share/fonts/`, copy
  `substitution/46-impossible-os-silicon.conf` to `/etc/fonts/conf.d/`, and run `fc-cache -f`.
- **macOS:** open the fonts and click Install.
- **Web:** use `fonts/woff2`. The variable fonts cover every size and weight in two files.

Install either the static fonts or the variable font for everyday use; both together is fine (they have different family
names), but apps will list both.

## Substitution

- fontconfig (`substitution/46-impossible-os-silicon.conf`): Sitka → Silicon (variable), and each of Sitka Small, Text,
  Subheading, Heading, Display and Banner → Silicon Small, Text, Subheading, Heading, Display and Banner, plus the
  "Semibold" families, with `binding="same"`.
- Windows registry (`substitution/silicon-font-substitutes.reg`): the same twelve size and Semibold families under
  FontSubstitutes.

## Building

`python3 source/build_silicon.py source/base OUT_DIR` rebuilds all 38 fonts from the unmodified Source Serif 4 variable
fonts (about six minutes). It uses `source/silicon_add.py` and `source/shapes.py`, and the nested-component helper in
`source/tgbuild.py` (shared with Boron and Cerium; it needs `source/respace.py` and `source/additions.py` beside it). Needs fontTools, skia-pathops, uharfbuzz and ttfautohint-py. Sitka's line spacing is written in the script as
fractions of the em; the script reads no Sitka file. `source/waterfall.py` and `source/sheet.py` make the check pictures,
`source/docimages_bc.py` the pictures in this README, and
`python3 source/make_specimen.py silicon fonts/variable/Silicon[opsz,wght].ttf specimen source/specimen_config.py`
writes `specimen/index.html`.
