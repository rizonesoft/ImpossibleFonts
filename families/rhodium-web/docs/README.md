<!-- guide: sources="pack/families.json#families.rhodium-web pack/bases.json#rhodium-web" digest=7fd739a6a181b4bc reviewed=2026-12-23 -->
# Rhodium Web 1.002

[Current pack checks](../../../docs/quality/rhodium-web.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

The Windows symbol character map now has matching symbol name records. Windows GDI accepts the font in memory. The drawings, slots and advances are unchanged.

[Measured widths](../../../docs/widths.md). 223 of 223 shared slots match in width across 1 directly compared style. All line fields match. Shaping and fallback can change line breaks.

[Desktop Word results](../../../docs/reviews/02-fonts/word/README.md) cover every mapped slot in explicit symbol and private-use runs, plus ordinary printable ASCII.

Rhodium Web is the Impossible OS stand-in for Microsoft's **Webdings**, the picture font made for web pages in
1997. A page or document types an ordinary letter and the font shows a picture in its place (in Webdings, ~ is a
lightning bolt and a is a check mark). Rhodium Web puts a matching picture in the same slot, so those pages and
documents show the right symbols again.

| Family | Stands in for | File |
|---|---|---|
| Rhodium Web | Webdings | `fonts/ttf/RhodiumWeb-Regular.ttf` (and `fonts/woff2/RhodiumWeb-Regular.woff2`) |

- Version: 1.002 (18 December 2026).
- Bases: **Noto Sans Symbols 2** 2.008 (216 of the 222 pictures), **Noto Sans Symbols** 2.003, **Noto Sans Math**
  3.000 and **Noto Emoji** 3.002 (the monochrome emoji font), from the google/fonts repository. Variable bases were
  fixed at weight 400 with overlaps removed.
- Licence: SIL Open Font License 1.1 (`../OFL.txt`). The Noto copyright lines are kept in the font and in OFL.txt,
  with "Modifications (c) 2026 Rizonetech / Impossible OS" added. None of the bases declares a Reserved Font Name.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0).
- **No outlines come from Webdings.** Every picture is a Noto drawing. The slot list comes from Unicode's published
  Webdings mapping (Unicode 7.0, from the source tables in Unicode document WG2 N4384, as tabulated at alanwood.net).
  The private reference workflow supplies only advances and line metrics.

## Metric compatibility: matches

- **Every slot has Webdings' advance width** (223 of 223), so rows of pictures keep their length.
- The line metrics follow Webdings. The rebuild uses open drawing bounds to center each picture inside its cell.

## Coverage

| | Slots used in Webdings | Filled | Gaps |
|---|---|---|---|
| Rhodium Web | 223 | 223 | 0 |

The count includes the space. Slot 0x7F is empty, as in Webdings.

Full slot list, with the key to type, the symbol code point, the Unicode character, its name and the base font:
`rhodium-web-mapping.csv` / `.md`. Counts: `rhodium-web-coverage.txt`. Gaps: `rhodium-web-gaps.csv` (empty).

## How it works and what it adds

1. **Symbol encoding.** The Windows Symbol character map that Webdings has: slots at U+F020 to U+F0FF, which
   Windows, LibreOffice, HarfBuzz and FreeType also reach by the plain key codes 0x20 to 0xFF. The OS/2 table declares
   the Symbol code page, as Webdings does.
2. **The right picture per slot**, matched to Unicode's Webdings mapping and checked by eye on review sheets.
3. **Webdings' sizes and placement** (above), so media buttons (0x33 to 0x3C) and arrows line up as they did.
4. Smart dropout control for clean small sizes, and a space at 0x20.

## OpenType features

None, as in Webdings. Pictures are reached only by slot.

## How it was checked

- Every glyph drawn on review sheets with its slot, Unicode character and name, and looked at (`checks/review/`).
  Sample lines of every key at 16, 24 and 40 px (`../samples/`).
- HarfBuzz: typing the plain keys gives the same glyphs as the U+F0xx code points.
- FreeType: every filled slot rendered with the symbol map selected.
- OTS sanitiser: pass for the TTF and WOFF2 (`checks/ots.txt`).
- fontbakery universal profile: 17 ERROR, 1 FAIL, 1 WARN, against Webdings' own 19 ERROR, 1 FATAL, 4 FAIL. The errors
  and the FAIL come from fontbakery checks that need a Unicode character map, which a symbol font doesn't have;
  Webdings hits the same ones (`checks/fontbakery-summary.txt`).

## Name clashes

Searched for fonts with the same name. No font called "Rhodium Web" was found. **Rhodium Libre** is an open-source
font (SIL OFL) by James Puckett (Dunwich Type), on Google Fonts and Adobe Fonts. Rhodium Web shares the word, not the
name, and Rhodium Libre doesn't reserve "Rhodium". Not renamed; Derick to decide.

## Known rough edges

- The pictures are Noto's drawings, not Microsoft's: same meaning, different style. The two pictures drawn from Noto
  Emoji (0xA4 and 0xA7) are a little heavier than the rest.
- Unicode's mapping is the meaning, not always the exact look, so a few pictures are approximations.
- As with Webdings itself, the text underneath is still letters, so screen readers and copy-paste see the letters,
  and typing a Unicode symbol won't use this font.
- On the web, write pictures by code point (`&#xF07E;`); whether a browser maps plain typed letters to a symbol
  font varies.

## Specimen

`../specimen/index.html` (open from a local web server so the font loads): type and see the pictures, and search
every slot. The same page is published as a private Claude page, linked from `../specimen/README.md`.

## Install

- **Impossible OS and other Linux systems:** copy `RhodiumWeb-Regular.ttf` to `~/.local/share/fonts/` (or
  `/usr/share/fonts/`), run `fc-cache -f`, and add the substitution rule below.
- **Windows:** right-click `RhodiumWeb-Regular.ttf` and choose Install for all users.
- **Web:** load the WOFF2 with `@font-face` and write pictures as `&#xF0xx;` (the mapping table gives each code).

## Substitution rule

`../substitution/46-impossible-os-rhodium-web.conf` (fontconfig) makes Rhodium Web answer for Webdings only when
Webdings isn't installed (`binding="same"`, `accept`). Copy it to `/etc/fonts/conf.d/` or
`~/.config/fontconfig/conf.d/`.

On Windows the FontSubstitutes entry is in `../substitution/rhodium-web-substitutes.reg`: `"Webdings"="Rhodium Web"`.
Windows applies a substitute even when the original is installed, so add it only where Webdings isn't.

## Rebuilding

See `../source/README.md`.

## Release 1.001

The embedded description identifies the open design without naming the replaced font. The shared generator centers every non-space drawing at 96 percent of the limiting cell dimension. All advances and slot assignments are unchanged. The public mapping CSVs give sources and status without scale values.
