# Copper 1.000

Copper is the Impossible OS casual handwriting face for documents and web pages that ask for **Comic Sans MS**. It is a
modified version of **Comic Neue** by Craig Rozynski, an open-source face drawn as a tidier take on the same
comic-lettering style. It has six styles (Light, Light Italic, Regular, Italic, Bold, Bold Italic), covers Latin
(Western, Central and Eastern European, Turkish, Baltic, Welsh, Maltese and the South African languages), and takes
Comic Sans MS's advance widths and line spacing, so most documents set in Comic Sans MS keep their line breaks.

![Comic Neue and Copper compared](images/before-after.png)

![The six styles](images/styles.png)

## What it replaces

| Requested font | Served by |
|---|---|
| Comic Sans MS | Copper Regular |
| Comic Sans MS Italic | Copper Italic |
| Comic Sans MS Bold | Copper Bold |
| Comic Sans MS Bold Italic | Copper Bold Italic |

Copper Light and Light Italic have no Comic Sans MS counterpart (Comic Sans has no light weight). They keep Comic Neue's
Light design with Comic Sans MS Regular's and Italic's widths, so a document can switch between Light and Regular
without reflowing.

## Base and licence

- **Base:** Comic Neue 2.003, the six static TrueType fonts from the official
  [`comicneue`](https://github.com/crozynski/comicneue) repository (commit `ef5be72`). The exact base files are in
  `source/base/`.
- **Licence:** SIL Open Font License 1.1 (`../OFL.txt`). Comic Neue declares **no Reserved Font Name**, so the name
  could have been kept; it was changed to Copper anyway, and Comic Neue is credited in the designer and description
  records. The OFL allows Copper to be bundled with Impossible OS, embedded in documents and served as a web font.
- **Copyright line in every font:** `Copyright 2014 The Comic Neue Project Authors (https://github.com/crozynski/comicneue).
  Modifications (c) 2026 Rizonetech / Impossible OS.`

## Name clash

The name **Copper** is already used by two other fonts:

- *Copper* by the Classic Font Company, a copperplate-style script sold on MyFonts.
- A personal-use font called *copper* listed on free-font sites such as cufonfonts.

Neither is a well-known system font. Copper was not renamed (the collection's rule is to report, not rename), but a
designer with either installed would see two families of the same name.

## Metric compatibility with Comic Sans MS

`metric-check-1.000.txt` is the script's result. In short:

| Style | Compared with | Same width (of 433 shared characters) |
|---|---|---|
| Regular | Comic Sans MS | 423 (97.7 %) |
| Italic | Comic Sans MS Italic | 425 (98.2 %) |
| Bold | Comic Sans MS Bold | 427 (98.6 %) |
| Bold Italic | Comic Sans MS Bold Italic | 421 (97.2 %) |
| Light | Comic Sans MS | 423 (97.7 %) |
| Light Italic | Comic Sans MS Italic | 415 (95.8 %) |

- **Matched:** every basic and accented Latin letter except those listed below, all digits, punctuation, spaces, the
  currency signs Copper has, the maths signs, box drawing and the symbols added in this version.
- **Line spacing:** identical to Comic Sans MS in all six styles (hhea 2257 / −597 / 0, typo 1638 / −564 / 0, win
  2257 / 597, USE_TYPO_METRICS off, 2048 units per em).
- **Not matched, on purpose** (6 to 18 characters per style), because forcing Comic Sans MS's width would have made
  letters touch or collide:
  - **G** and Ĝ Ğ Ġ Ģ in every style (Comic Sans's G is about 15 % wider than Comic Neue's round G can be spread
    without looking broken, and narrowing the neighbours is worse);
  - in some styles **ß ÿ ą ł ţ** (Comic Neue's tails and descenders reach further than Comic Sans's);
  - in Bold Italic and Light Italic also **C** and its accented forms, **P**, and in Light Italic **F Æ œ Ǽ**.
- **Not covered at all:** about 270 Comic Sans MS characters, mostly Greek and Cyrillic (Comic Neue has neither), plus
  a few signs (₤ ₧ ₹ ₺ ₻ ₼ ₾ ℓ Ω ℮ ∂) and the Armenian ligatures. Text in those scripts falls back to another font.
- **How:** the outlines were scaled up uniformly by 12 % (Comic Neue is drawn smaller on the em than Comic Sans MS),
  then moved sideways inside Comic Sans MS's widths, with the width change shared between the two side bearings in
  proportion to them (evenly for small marks and superiors, so they stay centred). No letter was stretched or
  condensed. Accented letters follow their base, and composites and mark anchors move with them. Kerning was then
  corrected so every kerned pair keeps the ink-to-ink gap it had in Comic Neue.
- Only advance widths and line-spacing values were read from Comic Sans MS. No outline, kerning or other data was
  copied, and no Microsoft file is part of Copper, its source or its zip.
- **Kerning:** Copper keeps Comic Neue's kerning (corrected as above). Comic Sans MS has its own, different kerning, so
  in apps that kern, a line can come out a few units longer or shorter than in Comic Sans MS. This rarely moves a line
  break.

## What improved compared with Comic Neue

1. **158 new characters per upright style, 144 per italic** (the italics already had a few):
   - **Latin Extended-A completed:** ĸ Ħ ħ Ŧ ŧ ŋ Ŋ ſ ŉ Ŀ ŀ Ĳ ĳ and every missing accented letter (Ā Ē Ĕ Ė Ğ Ġ Ģ Ĩ Ī Ĭ Į İ
     Ķ Ļ Ņ Ō Ŏ Ŗ Ţ Ũ Ū Ų Ŵ Ŷ and their lower case, Ǻ Ǽ Ǿ, Ș ș), plus ƒ and Welsh Ẁ Ẃ Ẅ Ỳ;
   - the **Venda** letters Ḓ ḓ Ḽ ḽ Ṅ ṅ Ṋ ṋ Ṱ ṱ (an official South African language), with new combining dot below,
     circumflex below and turned comma above;
   - **57 symbols:** † ‡ ′ ″ ‰ ‼ ‛ ‐ ― ‗ ‾ ․ ∙ ˉ · ;(Greek question mark), № ℅ ℠, ₣ ₽ ₸, ⅛ ⅜ ⅝ ⅞,
     ∆ ∏ ∑ √ ∞ ∫ ≈ ≠ ≤ ≥, □ ▪ ▫ ● ◦ ◊ ♪, box drawing ─ │ ┌ ┐ └ ┘, ﬁ ﬂ;
   - superior figures ⁰ ⁴–⁹ ⁿ and subscript figures ₀–₉.
   All were drawn in Comic Neue's own strokes (built from its stroke width and round ends), not taken from another font.
2. **New OpenType features:** `tnum` (tabular figures: Comic Neue had tabular figures that no feature could reach),
   `numr`, `dnom`, `subs`, `sinf`, and a rebuilt `frac` with its own fraction slash and kerning, so 1/2, 15/16 and
   123/456 set as tight, even fractions. `frac` changes only figures next to a slash, so it can be turned on for a whole
   paragraph without turning dates or other figures into fractions.
3. **½ ¼ ¾ redrawn** at Comic Sans MS's widths, with the same figure placement as the new ⅛ ⅜ ⅝ ⅞.
4. **Bug fix:** Comic Neue's Italic, Light Italic and Bold Italic **¾ showed a 1 instead of a 3**. Fixed.
5. **Hinting:** the fonts are autohinted with ttfautohint, so text is crisper on Windows at small sizes.
6. **Clean outlines and naming:** nested composite glyphs flattened, sliver contours removed, a STAT table, Unicode
   ranges, vendor ID RZNT, and six-style naming in which Light and Light Italic form their own Regular/Italic pair
   (family "Copper Light") and also group under "Copper" in apps that read typographic names.

## Coverage

| | Comic Neue | Copper |
|---|---|---|
| Characters per style (upright / italic) | 303 / 319 | 461 / 463 |
| Glyphs per style (upright / italic) | 328 / 344 | 509 / 511 |

Languages: all Latin-script European languages (Western, Central and Eastern European, Baltic, Turkish, Maltese,
Welsh, Sámi letters ŋ Ŋ), Afrikaans, Zulu, Xhosa, Sotho, Tswana, Venda, Tsonga and the other South African languages
written in Latin, Esperanto. Not covered: Greek, Cyrillic, Vietnamese and other scripts.

## OpenType features

GSUB: `aalt ccmp case frac numr dnom sups subs sinf ordn tnum`. GPOS: `kern mark`.

## Styles and files

| File | Family (style) | Typographic family (style) | Weight | Based on |
|---|---|---|---|---|
| `Copper-Light.ttf` | Copper Light (Regular) | Copper (Light) | 300 | Comic Neue Light |
| `Copper-LightItalic.ttf` | Copper Light (Italic) | Copper (Light Italic) | 300 | Comic Neue Light Italic |
| `Copper-Regular.ttf` | Copper (Regular) | | 400 | Comic Neue Regular |
| `Copper-Italic.ttf` | Copper (Italic) | | 400 | Comic Neue Italic |
| `Copper-Bold.ttf` | Copper (Bold) | | 700 | Comic Neue Bold |
| `Copper-BoldItalic.ttf` | Copper (Bold Italic) | | 700 | Comic Neue Bold Italic |

`fonts/woff2/` has the same six fonts for the web.

## How it was checked

- `source/verify_copper.py` compares every width and the line-spacing values (result in `metric-check-1.000.txt`).
- Every new and changed glyph of all six styles was rendered on glyph sheets and looked at, and sample text (accented
  letters, Venda, fractions, superscripts and subscripts, tabular figures, symbols and box drawing) was rendered next
  to Comic Neue and checked by eye at text and display sizes.
- OTS (the browser font sanitiser) passes for all six TTF and all six WOFF2 files.
- Fontbakery `check-universal` (`fontbakery.txt`): 433 checks pass. The 14 FAILs all come from keeping Comic Sans MS's
  own line spacing and spaces, which is the point of the family:
  - win ascent and descent (2257 / 597) are smaller than the tallest and deepest glyphs (2672, stacked capitals such as
    Ǻ; 616), and typo and hhea values differ (Comic Sans MS's values);
  - space and no-break space differ in width in two styles (as in Comic Sans MS).
  The 6 ERRORs are fontbakery failing to reach its online name-check service, not a font problem. The WARNs are about
  soft hyphen, a few contour counts that differ from fontbakery's expectations because of the hand-drawn design
  (@ Ų ų), Comic Neue's unused NULL glyph, and the narrow ≤ ≥ widths that come from Comic Sans MS.

## Known rough edges

- **Clipping in older Windows apps.** Comic Sans MS's win ascent and descent (2257 / 597) are smaller than Copper's
  tallest and deepest glyphs: Ǻ, Ǽ, Ǿ and a few stacked accents can lose their top pixels, and the lowest descenders
  their bottom pixel, in GDI apps that clip to those values. DirectWrite, macOS and Linux do not clip.
- **G and a handful of other letters** keep Comic Neue's width (see above).
- **No Greek or Cyrillic.** Comic Neue has neither; drawing a full Greek and Cyrillic set would be a separate project.
- **Upright symbols in the italics.** Box drawing stays upright in the italics, as box drawing must.
- **Kerned text** can differ by a few units from Comic Sans MS (see Metric compatibility).
- **Name clash** with two lesser-known fonts called Copper (see above).

## Install

- **Windows:** select the six files in `fonts/ttf`, right-click, choose *Install for all users*.
- **macOS:** open each file and click *Install Font*.
- **Linux:** copy the files to `~/.local/share/fonts/` (or `/usr/share/fonts/truetype/copper/` for everyone) and run
  `fc-cache -f`.
- **Web:** use the woff2 files with `@font-face` (see `../specimen/index.html`).

## Substitution rule

- **Linux and other fontconfig systems:** copy `../substitution/46-impossible-os-copper.conf` to
  `/etc/fonts/conf.d/` (or `~/.config/fontconfig/conf.d/`) and run `fc-cache -f`. It maps both "Comic Sans MS" and
  "Comic Sans" to Copper with `binding="same"` and `<accept>`, so Comic Sans MS is still used where it is installed.
- **Windows:** the FontSubstitutes entry in `../substitution/FontSubstitutes.txt` (`"Comic Sans MS"="Copper"`). Apply
  it only on PCs where Comic Sans MS is **not** installed, because Windows substitutes even when the original font is
  present.

## Building

`source/build_copper.py <reference-widths-dir> <output-dir>` rebuilds the six fonts from `source/base/` (run it from
`source/`). The reference widths are read from a locally installed Comic Sans MS with `source/msmetrics.py` and are not
part of the source; run with `-` instead of a directory to build with Comic Neue's own widths. The OpenType code added
to each style is written to `source/features/`, and `source/build-log.json` records what each build changed. Python 3
with fontTools, skia-pathops and ttfautohint-py is needed. `source/specimen_copper.py` rebuilds the specimen page.
