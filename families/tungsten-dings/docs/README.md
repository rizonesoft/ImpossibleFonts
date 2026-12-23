<!-- guide: sources="pack/families.json#families.tungsten-dings pack/bases.json#tungsten-dings families/tungsten-dings/source/build_dings.py" digest=2542e521ef0814e7c871a423 reviewed=2026-12-23 -->
# Tungsten Dings 1.002

[Current pack checks](../../../docs/quality/tungsten-dings.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

The Windows symbol character map now has matching symbol name records. Windows GDI accepts the font in memory. The drawings, slots and advances are unchanged.

[Measured widths](../../../docs/widths.md). 208 to 223 shared slots match in width per style across 3 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

[Desktop Word results](../../../docs/reviews/02-fonts/word/README.md) cover every mapped slot in explicit symbol and private-use runs, plus ordinary printable ASCII.

Tungsten Dings is the Impossible OS stand-in for Microsoft's **Wingdings**, **Wingdings 2** and **Wingdings 3**.
Those are symbol fonts: a document types an ordinary letter, such as J, and the font shows a picture in its place
(in Wingdings, J is a smiling face). Old letters, forms, bullet lists and check boxes depend on that. Tungsten Dings
puts a matching symbol in the same slot as each Wingdings font, so those documents show the right symbols again.

| Family | Stands in for | File |
|---|---|---|
| Tungsten Dings | Wingdings | `fonts/ttf/TungstenDings-Regular.ttf` |
| Tungsten Dings 2 | Wingdings 2 | `fonts/ttf/TungstenDings2-Regular.ttf` |
| Tungsten Dings 3 | Wingdings 3 | `fonts/ttf/TungstenDings3-Regular.ttf` |

WOFF2 copies are in `fonts/woff2/`.

- Version: 1.002 (18 December 2026).
- Bases: **Noto Sans Symbols 2** 2.008 (most symbols), **Noto Sans Symbols** 2.003, **Noto Sans Math** 3.000,
  **Noto Sans** 2.015 and **Noto Emoji** 3.002 (the monochrome emoji font), from the google/fonts repository.
  Variable bases were fixed at weight 400 with overlaps removed. One symbol is a new drawing (below).
- Licence: SIL Open Font License 1.1 (`../OFL.txt`). The Noto copyright lines are kept in the font and in OFL.txt,
  with "Modifications (c) 2026 Rizonetech / Impossible OS" added. None of the five bases declares a Reserved Font
  Name, so no name had to be removed.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0).
- **No outlines come from Wingdings.** Every drawing is a Noto drawing (or new). The slot list, meaning which symbol
  belongs at which key, comes from Unicode's published Wingdings mappings (added to Unicode 7.0 from the source
  tables in Unicode document WG2 N4384, as tabulated at alanwood.net). Only advances and line metrics come from the private reference workflow.

## Three families, not three styles

Wingdings, Wingdings 2 and Wingdings 3 are three separate fonts with different symbols in the same slots, so
Tungsten Dings ships them as three families. Documents ask for them by family name ("Wingdings 2"), and both
fontconfig and Windows' FontSubstitutes map one family name to another, so each needs a family of its own to be
substituted. Made into Regular, Bold and Italic of one family, the B and I buttons in a word processor would swap
check boxes for arrows.

## Width and line measurements

- **Every slot has the original's advance width** (223 of 223 in Tungsten Dings, 217 of 217 in Tungsten Dings 2,
  208 of 208 in Tungsten Dings 3), so lines of symbols, bullets and table columns keep their length.
- The hhea and Windows fields agree, but all three typographic fields differ. Open drawing bounds determine how each symbol sits in its cell.

## Coverage

| | Slots used in the original | Filled | Gaps |
|---|---|---|---|
| Tungsten Dings (Wingdings) | 223 | 223 | 0 |
| Tungsten Dings 2 (Wingdings 2) | 217 | 217 | 0 |
| Tungsten Dings 3 (Wingdings 3) | 208 | 208 | 0 |

The counts include the space. Slots the originals leave empty (0x7F in all three, 0xFA to 0xFF in Wingdings 2 and
0xF1 to 0xFF in Wingdings 3) are empty here too.

Full slot lists, with the key to type, the symbol code point, the Unicode character, its name and the base font it
was drawn from: `tungsten-dings-mapping.csv` / `.md` (and `-2-`, `-3-`). Counts: `*-coverage.txt`. Gaps: `*-gaps.csv`
(empty).

## How it works and what it adds

1. **Symbol encoding.** Each font has the Windows Symbol character map that Wingdings has: slots at U+F020 to U+F0FF,
   which Windows, LibreOffice, HarfBuzz and FreeType also reach by the plain key codes 0x20 to 0xFF. The OS/2 table
   declares the Symbol code page, as the originals do.
2. **The right symbol per slot**, matched to Unicode's Wingdings mapping and checked by eye on review sheets. Four
   slots were corrected by hand after review, where the table's character pointed the wrong way: Wingdings 0xF5/0xF6
   (the north-west and north-east white arrows were swapped) and Wingdings 3 0x74/0x75 and 0x81 to 0x84 (small
   triangles now point the same way as the original's).
3. **Bold forms in Wingdings 2.** Slots 0x54 and 0x58 are heavier versions of 0x53 (ballot box with X) and 0x57
   (circled X); Noto has one weight, so those two are Noto's symbol thickened.
4. **New drawing at Wingdings 0xFF.** Microsoft's symbol there has no Unicode equivalent (it is a company logo), so
   Tungsten Dings draws a simple framed four-pane window.
5. Smart dropout control for clean small sizes, and a space at 0x20.

## OpenType features

None, as in the originals. Symbols are reached only by slot.

## How it was checked

- Every glyph of all three fonts drawn on review sheets with its slot, Unicode character and name, and looked at
  (`checks/review/`). Sample lines of every key at 16, 24 and 40 px (`../samples/`).
- HarfBuzz: typing the plain keys (0x21 to 0xFF) gives the same glyphs as the U+F0xx code points.
- FreeType: every filled slot rendered with the symbol map selected.
- OTS sanitiser: pass for all TTFs and WOFF2s (`checks/ots.txt`).
- fontbakery universal profile: per font 17 or 18 ERROR, 1 FAIL, 1 WARN, against the originals' 19 ERROR,
  1 FATAL, 5 FAIL. The errors and the FAIL come from fontbakery checks that need a Unicode character map, which a
  symbol font doesn't have; the originals hit the same ones (`checks/fontbakery-summary.txt`).

## Name clashes

Searched for fonts with the same names. No font called "Tungsten Dings" was found. **Tungsten** is a commercial
condensed sans by Hoefler&Co (with Tungsten Rounded), and MyFonts lists another font called Tungsten by Sparklefonts.
Tungsten Dings shares the word, not the name, but on systems that also have Hoefler&Co's Tungsten the two sit next
to each other in font menus. Not renamed; Derick to decide.

## Known rough edges

- The symbols are Noto's drawings, not Microsoft's: same meaning, different style. The five symbols drawn from
  Noto Emoji (Wingdings 0x30 to 0x32 and 0x53, Wingdings 2 0x32) are a little heavier than the rest.
- Unicode's mapping is the meaning, not always the exact look. A few symbols are approximations (for example
  decorative hands and rosettes).
- Two Wingdings slots (0xA0, 0xA7) are both U+25AA small square in Unicode's table and share the drawing at two
  sizes. In Wingdings 2, 0xA1/0xBE and 0xAD/0xBF also share drawings.
- As with Wingdings itself, the text underneath is still letters, so screen readers and copy-paste see "J", not a
  smiling face, and typing a Unicode symbol such as ☺ won't use this font.
- On the web, write symbols by code point (`&#xF04A;`); whether a browser maps plain typed letters to a symbol font
  varies.

## Specimen

`../specimen/index.html` (open from a local web server so the fonts load): type and see the symbols, and search
every slot of all three fonts. The same page is published as a private Claude page, linked from
`../specimen/README.md`.

## Install

- **Impossible OS and other Linux systems:** copy the three TTFs to `~/.local/share/fonts/` (or `/usr/share/fonts/`),
  run `fc-cache -f`, and add the substitution rule below.
- **Windows:** right-click each TTF and choose Install for all users.
- **Web:** load the WOFF2 with `@font-face` and write symbols as `&#xF0xx;` (the mapping table gives each code).

## Substitution rule

`../substitution/46-impossible-os-tungsten-dings.conf` (fontconfig) makes Tungsten Dings, 2 and 3 answer for
Wingdings, Wingdings 2 and Wingdings 3 only when those fonts aren't installed (`binding="same"`, `accept`). Copy it
to `/etc/fonts/conf.d/` or `~/.config/fontconfig/conf.d/`.

On Windows the FontSubstitutes entries are in `../substitution/tungsten-dings-substitutes.reg`:
`"Wingdings"="Tungsten Dings"`, `"Wingdings 2"="Tungsten Dings 2"`, `"Wingdings 3"="Tungsten Dings 3"`. Windows
applies a substitute even when the original is installed, so add them only where those fonts aren't.

## Rebuilding

See `../source/README.md`.

## Release 1.001

The embedded description identifies the open design without naming the replaced font. The shared generator centers every non-space drawing at 96 percent of the limiting cell dimension. All advances and slot assignments are unchanged. The public mapping CSVs give sources and status without scale values.
