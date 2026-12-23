<!-- guide: sources="pack/families.json#families.manganese-math pack/bases.json#manganese-math families/manganese-math/source/build_manganese.py" digest=7726cd409826824c3089d1b0 reviewed=2026-12-23 -->
# Manganese Math 1.001

[Current pack checks](../../../docs/quality/manganese-math.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 90 of 3569 shared characters match in width across 1 directly compared style. Some line fields differ. Shaping and fallback can change line breaks.

Manganese Math is the Impossible OS math font. It stands in for **Cambria Math**, the font Word, PowerPoint
and OneNote use for equations, so documents with equations open with working stretchy brackets, fractions,
roots and limits on a system that doesn't have Cambria Math.

- Version: 1.001 (16 December 2026).
- Base: **STIX Two Math 2.12** (build b168a) by The STIX Fonts Project Authors, from the
  `@expo-google-fonts/stix-two-math` 0.4.0 npm package.
- Licence: SIL Open Font License 1.1 (see `../OFL.txt`). STIX Two Math reserves the font name **"TM Math"**,
  and "STIX Fonts" is a trademark of the IEEE. Manganese Math uses neither in any of its names; the
  trademark notice (name ID 7) is dropped from the font because it no longer applies to the name. The STIX
  copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0),
  font revision 1.001.

## Styles

| Style | File |
|-------|------|
| Regular | `fonts/ttf/ManganeseMath-Regular.ttf` (and `fonts/woff2/ManganeseMath-Regular.woff2`) |

Math fonts come in one style, as Cambria Math does. Bold and italic math letters are separate characters
(𝐀 𝐴 𝑨 and so on) inside the font.

## Metric compatibility with Cambria Math: partial, by design

Manganese Math cannot match Cambria Math glyph for glyph, because its letters and symbols are STIX Two
Math's own drawings with their own widths. What it does match is the layout: Cambria Math's values were
read from Derick's licensed copy (metrics only, nothing else), and STIX's own values were tuned to them.

- Forty of 56 layout values match. These cover script sizes and shifts, limits, stacks, fractions, bars and roots. See `checks/cambria-math-match.txt`.
- The normalized line fields differ from Cambria Math. The math axis, accent heights and rule thickness follow the STIX drawings. The Windows clipping heights accommodate large delimiters.
- Letters and symbols retain STIX's advances. An inline equation can move the next word to a different line, as it did at 115 points in the Word test.

## What changed from STIX Two Math

### 1. Cambria Math's layout values

The layout adjustments change the sizes of scripts and the placement of limits, fractions and root degrees.

### 2. Reaction and paired arrows that stretch

STIX Two Math only had one size of the stacked arrows ⇄ ⇆ ⇉ ⇇ ⇌ ⇋, so "A ⇌ B" with "catalyst" written over
the arrow left a short arrow under a long word. Manganese Math gives all six a stretchy construction built
from STIX's own arrowheads and new bar pieces drawn at STIX's arrow height and weight, so they stretch the
way → and ← already did. Checked in WebKit at several widths (`checks/stacked-arrows.png`).

### 3. Wide accents for typed ^ ~ ˇ

Typed circumflex, tilde and caron (U+005E, U+007E, U+02C6, U+02DC, U+02C7) now carry the same sizes as the
combining accents, starting from their own drawing. Engines that look the accent up by the typed character
(Word's equation editor and some LaTeX-to-MathML tools do) can now widen it over "abcd". WebKit already
widened them by its own rules, so in a browser nothing changes.

### 4. Thirteen subscript letters

Unicode's subscript letters ₐ ₑ ₒ ₓ ₔ ₕ ₖ ₗ ₘ ₙ ₚ ₛ ₜ (U+2090 to U+209C) were missing, so text such as
Hₐ or vₘₐₓ fell back to another font. Five reuse STIX's own designed superior letters moved down to the
subscript position; the other eight are STIX's letters at 80% with the stroke raised to the same weight as
the designed ones, so the set looks even (`checks/subscript-letters.png`).

### 5. Three missing math symbols

⟊ (U+27CA, vertical bar with horizontal stroke) and ⟎ ⟏ (U+27CE, U+27CF, squared logical and and or), drawn
from STIX's own bar, square, ∧ and ∨ at the font's rule thickness.

### 6. Cleaner outlines for 14 glyphs

Ṥ ṥ Ṧ ṧ and the cube and fourth roots ∛ ∜ (with their larger sizes) were built from flipped or scaled
pieces, which some renderers draw with holes or wrong hinting. They are now plain outlines; the shapes are
unchanged.

## Coverage

| | STIX Two Math 2.12 | Manganese Math 1.001 |
|---|---|---|
| Characters | 4,605 | 4,621 |
| Glyphs | 6,611 | 6,643 (16 new characters plus 16 stretchy-arrow pieces) |

Against Cambria Math: Manganese Math has 2,994 characters in the math ranges (letterlike symbols, arrows,
operators, technical, supplemental math, math alphanumerics, sub and superscripts) against Cambria Math's
2,447. Only 17 math-range characters in Cambria Math are missing: Ↄ ↄ, the keyboard arrows ⇫ ⇬ ⇭ ⇮ ⇯ ⇰ ⇱
⇲ ⇳, ▁ and the black arrows ⬄ ⬆ ⬇ ⬌ ⬍. These rarely appear in equations and fall back to another font.

Cambria Math's face also carries Cambria's text letters (Latin Extended-B, polytonic Greek, extended
Cyrillic); about 1,060 of those are not in Manganese Math. In documents, text around an equation is set
in Calcium, which covers the Latin letters.

The Arabic mathematical alphabets (U+1EE00 to U+1EEFF) are in neither font.

## OpenType features

Kept from STIX Two Math: the full MATH table (italic corrections, top accent attachments, kerning, size
variants and constructions), `ssty` (script-size alternates), `dtls` and `flac` (dotless and flattened
forms under accents), stylistic sets `ss01` to `ss16` and `ss20`, `cv01` to `cv04`, `aalt`, `case`, `ccmp`
and `locl`, and STIX's GPOS positioning. New MATH data: constructions for the six stacked arrows and size
lists for the five typed accents.

## How it was checked

- MathML test page (`../source/mathtest.html`) rendered in WebKit with STIX Two Math and Manganese Math
  side by side: wide accents, overbars, arrows over text, fractions, sums with limits, integrals, roots with
  degree, nested scripts, subscript letters and the new symbols (`checks/mathml-before-after.png`).
- The stretchy arrows at several widths (`checks/stacked-arrows.png`) and the subscript letters at large
  size (`checks/subscript-letters.png`).
- OTS sanitiser: pass for the TTF and WOFF2 (`checks/ots.txt`).
- fontbakery universal profile against STIX Two Math 2.12: **2 FAIL, 8 WARN** against STIX's **3 FAIL, 8 WARN**
  (`checks/fontbakery-summary.txt`). Fixed: transformed components (item 6). Left as in STIX, with reasons:
  - *case mapping*: STIX has some lowercase letters (ƀ ɓ ə ʃ ...) whose capitals it doesn't draw. These are
    mostly phonetic letters used in math as symbols.
  - *base has width*: four enclosing combining marks (U+20DD, U+20DE, U+20DF, U+20E4) have zero width,
    which is correct for marks that enclose the letter before them.
  - The warnings (file size, mark class, contour counts, a few overlapping segments in script letters,
    soft hyphen, ss01 has no name, the line gap and the ascender being below the tallest accented capital)
    are either how math fonts are built or come from matching Cambria Math's line spacing.
- Build log with every changed value and glyph: `checks/build-log.txt`.

## Name clashes

Searched for existing fonts with the same name. No font called "Manganese Math" was found. **Manganese**
is the name of a commercial comic-lettering font by Comicraft. The name was kept as asked; the "Math"
part keeps the two apart in font menus, but a system that has Comicraft's Manganese installed will list
both under similar names.

## Known rough edges

- Glyph widths are STIX's, so an equation's width differs slightly from Cambria Math (see above).
- The stretchy ⇌ and ⇋ use STIX's harpoon heads, which are a little lighter than Cambria Math's.
- [Desktop Word](../../../docs/reviews/02-fonts/word/README.md) widened the five typed accent forms and all six paired arrows. Word needed the math font available at startup. Embedding it in the document alone produced blank equations on this host. Inline equations can wrap differently from Cambria Math.
- The 17 missing math-range characters listed under Coverage.

## Specimen

`../specimen/index.html` (open from a local web server so the fonts load). The same page is published as
a private Claude page, linked from `../specimen/README.md`.

## Install

- **Impossible OS and other Linux systems:** copy `ManganeseMath-Regular.ttf` to `~/.local/share/fonts/`
  (or `/usr/share/fonts/`), then run `fc-cache -f`. Add the substitution rule below.
- **Windows:** right-click `ManganeseMath-Regular.ttf` and choose Install for all users.
- **Web:** `@font-face{font-family:"Manganese Math";src:url(ManganeseMath-Regular.woff2) format("woff2")}`
  and `math{font-family:"Manganese Math"}`.

## Substitution rule

`../substitution/46-impossible-os-manganese-math.conf` (fontconfig) makes Manganese Math answer for
"Cambria Math" only when Cambria Math isn't installed (`binding="same"`, `accept`). Copy it to
`/etc/fonts/conf.d/` or `~/.config/fontconfig/conf.d/`.

On Windows the FontSubstitutes key would be `"Cambria Math"="Manganese Math"`. Windows applies a substitute
even when the original font is installed, so add it only where Cambria Math isn't.

## Rebuilding

Follow the [source instructions](../source/README.md) to select a [private measurement snapshot](../../../docs/private-metrics.md). From the repository root run `command -p python3 -I tools/rebuild.py manganese-math`. This stages the verified STIX input and compares both formats.

## Cambria and Calcium (collection review)

An earlier comparison found width differences between Calcium and Cambria. The full comparison belongs to the pack width checks. See `checks/calcium-vs-cambria-widths.txt` for the historical counts.

## Release 1.001

The embedded description identifies the open design without naming the replaced font. The typographic ascent now uses the selected reference scaled to the STIX em. The drawings, advances, MATH constants and Windows line box remain unchanged.
