<!-- guide: sources="pack/families.json#families.sulfur-symbol pack/bases.json#sulfur-symbol families/sulfur-symbol/source/build_sulfur.py families/sulfur-symbol/source/finish.py" digest=360670fe9826824c68f1b20dbcc458b7 reviewed=2026-12-23 -->
# Sulfur Symbol 1.002

[Current pack checks](../../../docs/quality/sulfur-symbol.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

The Windows symbol character map now has matching symbol name records. Windows GDI accepts the font in memory. The drawings, slots and advances are unchanged.

[Measured widths](../../../docs/widths.md). 188 of 188 shared slots match in width across 1 directly compared style. Some line fields differ. The added Euro has no counterpart. Shaping and fallback can change line breaks.

Sulfur Symbol is the Impossible OS stand-in for Microsoft's **Symbol** font. Symbol is a symbol font: a document
types an ordinary letter, such as a, and the font shows a Greek letter or math sign in its place (in Symbol, a is α
and p is π). Older Word and Excel files, formulas in reports, PowerPoint slides and many web pages from the 1990s and
2000s use it for Greek letters, ±, ≤, ∞, ∑, arrows and brackets. Sulfur Symbol puts the same symbol in every slot,
with the same advance in all 188 shared slots. Vertical placement can differ.

| Style | File |
|-------|------|
| Regular | `fonts/ttf/SulfurSymbol-Regular.ttf` (and `fonts/woff2/SulfurSymbol-Regular.woff2`) |

Symbol has one style, and so does Sulfur Symbol.

- Version: 1.002 (18 December 2026).
- Base: **STIX Two Math 2.12** (build b168a) by The STIX Fonts Project Authors, from the npm package
  `@expo-google-fonts/stix-two-math` 0.4.0 (Google Fonts' build of the official release). It is a math font, so it
  draws every Greek letter, operator, arrow and bracket piece Symbol needs.
- Licence: SIL Open Font License 1.1 (`../OFL.txt`). STIX Two Math reserves the font name **"TM Math"**, and
  "STIX Fonts" is a trademark of the IEEE; Sulfur Symbol uses neither in its names, and the trademark notice is not
  in the font. The STIX copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0).
- **No outlines come from Symbol.** Every drawing comes from STIX or uses pieces of STIX. The slot assignments and advance widths follow Adobe's published Core 14 `Symbol.afm`, which Adobe permits anyone to copy.

## Widths and line spacing compared with Windows Symbol

- **Widths.** All 188 shared slots match Windows Symbol in advance width. Sulfur Symbol adds the Euro in a slot without a Windows counterpart. Each drawing is centred in its slot when STIX's own drawing is narrower or wider.
- **Line spacing.** The hhea and Windows fields agree with Symbol. The three typographic fields and the useTypoMetrics flag differ.
- **Character map:** built like Windows' symbol fonts: a Windows symbol map at U+F020 to U+F0FE and a Mac map at
  0x20 to 0xFE, with the symbol character set flag. Programs that ask for Symbol by letter, by Alt code or by its
  private-use code points (U+F0xx) all get the right symbol.

## Slots

All **189** slots of Adobe's Symbol table are filled: 0x20 to 0x7E and 0xA0 to 0xFE, except 0xF0, which is empty
in Symbol too. The full list, with the Unicode character each slot stands for, is in
`sulfur-symbol-mapping.md` and `sulfur-symbol-mapping.csv`.

- Windows' Symbol has 188 of them; it has no euro sign at 0xA0. Sulfur Symbol adds € there, as Adobe's Symbol has.
- Slots 0x7F to 0x9F are empty, as in Symbol.

## What was built rather than taken straight from STIX

- **Glyphs that would leave the line:** eight signs (#, ∋, ϖ, ∞, ↵, ∏, ◊ and ∑, listed in
  `checks/build-log.txt`) were scaled down by 2% to 21% so they stay inside Symbol's line height. The text integral
  ∫ (0xF2) was narrowed instead, so it keeps its height.
- **Bracket, brace and integral pieces** (0xE6 to 0xEF and 0xF4 to 0xFE): the top, middle and bottom pieces are
  STIX's, set to Symbol's line height, and the extenders are straight stems of the same width in the same place, so a
  tall bracket stacked one piece per line joins up (`checks/review/sulfur-symbol-pieces.png`).
- **Radical and its extender** (0xD6, 0x60): the √ is STIX's, right-aligned so the bar extender continues it.
- **Arrow extenders** (0xBD, 0xBE): a stem and a shaft cut to the width of STIX's arrows. The ← and → shafts were
  lengthened to the edge of their slot so an arrow followed by extenders reads as one long arrow.
- **Serif and sans ® © ™** (0xD2 to 0xD4 and 0xE2 to 0xE4): the serif © is STIX's; the circled R and both sans
  versions are a letter inside STIX's own ring; sans ™ is built from STIX's sans T and M.
- **φ and ϕ** follow Symbol's look: the straight-stroke φ at f (0x66) and the looped ϕ at j (0x6A).

## OpenType features

None. Symbol has none, and a symbol font is used letter by letter.

## How it was checked

- Every slot rendered and compared by eye with Symbol slot by slot during the build (private sheets, not shipped,
  because they show Microsoft's drawings). The shipped review sheets show Sulfur Symbol alone:
  `checks/review/sulfur-symbol-slots.png`, `sulfur-symbol-pieces.png` and `sulfur-symbol-sizes.png` (text from
  9 to 48 px, hinted).
- Widths compared with Windows' Symbol for all 188 shared slots: no differences.
- Hinted with ttfautohint 1.8.4 in symbol mode.
- OTS sanitiser: pass for TTF and WOFF2 (`checks/ots.txt`).
- fontbakery universal profile: results and the reasons for what is left in `checks/fontbakery-summary.txt`.
- The source build now reads line spacing from the selected private snapshot. See the [build instructions](../source/README.md).

## Name clashes

No font called "Sulfur Symbol" or "Sulfur" was found. **Sulphur Point** (Google Fonts) and a free display font
called **Sulphur** exist, spelled with "ph". TypeType uses "sulfur" only as a tag on its site.

## Known rough edges

- STIX's strokes are a little heavier than Symbol's, so text looks slightly darker.
- When ↑ or ↓ (0xAD, 0xAF) is stacked with the vertical extender (0xBD) one per line, a small gap shows where they
  meet. The arrows keep their normal length so they look right on their own, which is how they are almost always used.
- The fraction slash (0xA4) reaches under its neighbours on both sides, as it is designed to.
- [Desktop Word](../../../docs/reviews/02-fonts/word/README.md) rendered all shared slots, the additional Euro and the tested assemblies. The vertical arrow gap above remains. Excel is untested.

## Specimen

`../specimen/index.html` (open from a local web server so the fonts load). The same page is published as a private
Claude page, linked from `../specimen/README.md`. Sample text and a sample picture are in `../samples/`.

## Install

- **Impossible OS and other Linux systems:** copy `SulfurSymbol-Regular.ttf` to `~/.local/share/fonts/` (or
  `/usr/share/fonts/`), then run `fc-cache -f`. Add the substitution rule below.
- **Windows:** right-click `SulfurSymbol-Regular.ttf` and choose Install for all users.
- **Web:** `@font-face{font-family:"Sulfur Symbol";src:url(SulfurSymbol-Regular.woff2) format("woff2")}`. Browsers
  show the symbols for ordinary letters typed in this font, as they do for Symbol.

## Substitution rule

`../substitution/46-impossible-os-sulfur-symbol.conf` (fontconfig) makes Sulfur Symbol answer for "Symbol" only when
Symbol isn't installed (`binding="same"`, `accept`). Copy it to `/etc/fonts/conf.d/` or `~/.config/fontconfig/conf.d/`.

`../substitution/sulfur-symbol-substitutes.reg` adds `"Symbol"="Sulfur Symbol"` to Windows' FontSubstitutes key.
Windows applies a substitute even when the original font is installed, so use it only where Symbol isn't.

## Rebuilding

See `../source/README.md`.

## Release 1.001

The embedded description identifies the open design without naming the replaced font. The drawings and spacing are unchanged.
