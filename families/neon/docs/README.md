<!-- guide: sources="pack/families.json#families.neon pack/bases.json#neon families/neon/source/build_neon.py" digest=3558d7d2bd4ce837aa21f6ae reviewed=2026-12-23 -->
# Neon 1.000

[Current pack checks](../../../docs/quality/neon.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Neon is the Impossible OS colour emoji font. It stands in for **Segoe UI Emoji** on systems where
Segoe UI Emoji is not installed, and it is what the generic `emoji` family resolves to on Impossible OS.

- Version: 1.000 (15 December 2026).
- Base: **Noto Color Emoji 2.057** by Google (COLRv1 build `Noto-COLRv1.ttf` and the CBDT build
  `NotoColorEmoji.ttf`, from github.com/googlefonts/noto-emoji), plus the monochrome designs of
  **Noto Emoji 3.002** (variable font, instanced at weight 400) for the outline fallback.
- Licence: SIL Open Font License 1.1 (see `OFL.txt`). Neither font declares a Reserved Font Name,
  but every name table says "Noto is a trademark of Google Inc.", so "Noto" appears nowhere in this
  family's names or file names. The copyright line is kept, with
  "Modifications (c) 2026 Rizonetech / Impossible OS" added. The trademark record (name ID 7) is removed.

## Files

| File | Format | Use it for |
|------|--------|------------|
| `fonts/ttf/Neon-Regular.ttf` | COLRv1 vector colour + monochrome outlines | **The default.** Chrome, Edge, Firefox, Windows 11 DirectWrite, current FreeType/Cairo/Skia. Sharp at every size, 7.1 MB. |
| `fonts/bitmap/Neon-Bitmap.ttf` | CBDT/CBLC colour PNGs (one 109 ppem strike) | Older Linux desktops and apps whose renderer has no COLRv1 but has CBDT (older GTK/Qt, Android before 13). 10.7 MB. |
| `fonts/woff2/Neon-Regular.woff2` | COLRv1, WOFF2 | Web pages. 2.4 MB. Safari has no COLRv1 yet, so it shows the outline fallback rather than nothing. |

Both TTFs use the family name "Neon", so **install one, not both.** They have different PostScript
names (`Neon-Regular`, `Neon-Bitmap`) so they don't overwrite each other's files if someone does.

Why COLRv1 first: it is vector, so it stays sharp at any size and is a third smaller than the PNG
build, and every current browser and Windows 11 reads it. The CBDT build is the plain one (not
Google's "WindowsCompatible" variant), because that variant adds an outline table that makes some
FreeType/Skia builds prefer the empty outlines over the bitmaps.

## What changed from the base (improvements)

1. **Outline fallback in the COLRv1 build.** In Noto's COLRv1 font the base glyphs are empty, so any
   renderer that can't draw COLRv1 (older Windows GDI apps, printers, PDF exporters, some terminals)
   shows nothing at all. Neon puts the matching Noto Emoji monochrome design into each base glyph,
   scaled from 2048 to 1024 units and centred on the same advance. 3,747 of 4,012 colour glyphs now
   have an outline; the rest are emoji too new to have a monochrome design (see rough edges).
   See `docs/images/1-outline-fallback.png` (top row: base, nothing; middle row: Neon).
2. **Text presentation works.** The base maps U+FE0E (text style) to the same colour glyph as
   U+FE0F. Neon adds a `.text` outline glyph for all 371 characters that take a variation selector
   and maps `U+xxxx U+FE0E` to it (cmap format 14), so ☺︎ ❤︎ ✈︎ ⚠︎ ♻︎ render as text symbols, as
   Segoe UI Emoji does. Bottom row of the same image.
3. **No clipping on Windows.** usWinAscent/usWinDescent raised from 950/250 to 1024/416 to cover every
   outline and every COLRv1 clip box, so GDI and DirectWrite no longer cut off tall or deep emoji
   (flags with poles, the tallest people). Line spacing (hhea and typo metrics) is unchanged.
4. **Rasteriser hints**: smart dropout control (`prep`) and a `gasp` table, so the outline fallback
   doesn't drop thin strokes at small sizes.
5. **No-break space** (U+00A0) mapped to the space glyph in both builds, as Segoe UI Emoji does, so a
   space between two emoji doesn't hop to another font.
6. **Format 4 cmap added to the bitmap build.** The base CBDT font only has a format 12 table;
   older Windows code reads only the (3,1) format 4 table.
7. Clean Windows-only name table (the bitmap base had Mac records), vendor ID RZNT, version 1.000.

## Coverage

- 1,509 code points and all 3,963 fully-qualified emoji sequences in the `emoji` 2.16 list
  (up to Emoji 18): keycaps, skin tones, ZWJ families and professions,
  hair styles, country flags, subdivision flags (England, Scotland, Wales).
- Same artwork and coverage as Noto Color Emoji 2.057. Segoe UI Emoji's own extras (the Ninja Cat
  sequences, Microsoft's private-use glyphs) are not included.

## Features

- Shaping uses `GSUB` ligatures for sequences and the format 14 cmap for variation selectors,
  exactly as the base. There are no other OpenType features.
- One style, Regular. Emoji fonts have no weights.

## Metric compatibility

For an emoji font, code-point mapping matters more than widths. Every emoji advance is 1,275 of 1,024 units
(1.245 em), Noto's design. Segoe UI Emoji's advances differ, so lines with many emoji
may be slightly longer or shorter than on Windows. Line spacing: hhea and typo ascent/descent
950/-250 (1.2 em), unchanged from the base.

## What was checked (15 December 2026)

- **Every emoji sequence rendered**: all 3,963 fully-qualified sequences shaped with HarfBuzz,
  each one a single glyph (none missing), and drawn twice with Skia: in colour, and with the
  colour tables removed to show the outline fallback. Ten sheets of 400; three are kept in
  `docs/checks/sheet-01.jpg` (symbols, keycaps, flags), `sheet-05.jpg` (food, travel) and
  `sheet-10.jpg` (people, hands with skin tones, the newest emoji). I looked at sheets 01 and 10 in full.
- **Shaping spot checks**: ☺︎ ❤︎ ☀︎ with U+FE0E give the outline glyphs; ☺️ ☺ ❤️ give colour; #️⃣ keycap,
  a four-person family ZWJ sequence, 🇿🇦 and the Scotland tag flag each shape to one colour glyph;
  U+00A0 gives the space glyph.
- **Sizes**: 9, 12, 16, 24 and 40 px in both builds (`docs/checks/colr-sizes.png`, `bitmap-sizes.png`).
- **OpenType Sanitizer**: all three files pass (`docs/checks/ots.txt`).
- **fontbakery check-universal** (`docs/checks/fb-*.txt`, Neon and the two bases side by side):
  Neon-Regular has 1 FAIL against the base's 6. The one left is the monospace check (every glyph has
  the same advance but `isFixedPitch` is off); that is deliberate, because flagging it fixed-pitch
  would list Neon in terminal and code-editor font pickers. The ERROR is fontbakery's online name
  lookup, which can't be reached from the build machine. The bitmap build has 3 FAILs against its
  base's 5 (the format 4 cmap and no-break space fixes); its 11 ERRORs are the same as the base's,
  because fontbakery can't rasterise a font with no outlines.
- **Names**: no "Noto" in any name record or file name.

## Known rough edges

- **265 emoji have no outline fallback**: the newest ones (mostly Emoji 16 and 17, such as the
  harp, the lighthouse, the orca, the treasure chest, and their skin-tone and ZWJ forms) have no monochrome design in Noto Emoji yet, so a renderer
  without colour support shows a blank for them, as the base does for every emoji.
- The outline fallback uses Noto Emoji's monochrome designs, which differ from the colour art in
  places: skin-tone variants share one shape, black large square is drawn hatched, the red heart is
  striped, and a few rare flags fall back to a near neighbour (Clipperton shows a placeholder,
  Heard Island shows Australia, Diego Garcia shows the British Indian Ocean Territory).
- The **bitmap build has no text-style variants**: ☺︎ with U+FE0E stays in colour there.
- Bitmaps are scaled from one 109 ppem strike, so the bitmap build is soft at very large sizes. Use the
  COLRv1 build where you can.
- Not designed to match Segoe UI Emoji's look; it is Google's artwork.

## Specimen

`specimen/index.html` in this folder (self-contained, works offline; web fonts in `specimen/f/`),
and a private preview page: https://claude.ai/artifact/5Rx2QiLY7qmy9vcekGqPUS

## Install

- **Windows 10/11**: right-click `fonts/ttf/Neon-Regular.ttf` → *Install for all users*.
- **Linux**: copy `Neon-Regular.ttf` (or `Neon-Bitmap.ttf` on an older desktop) to
  `/usr/share/fonts/neon/` or `~/.local/share/fonts/`, then run `fc-cache -f`.
- **Web**: `@font-face { font-family: "Neon"; src: url(Neon-Regular.woff2) format("woff2"); }` and add
  `"Neon"` to the end of your `font-family` list.

## Substitution rule (Segoe UI Emoji → Neon)

- fontconfig: `substitution/46-neon.conf` (copy to `/etc/fonts/conf.d/`). It aliases Segoe UI Emoji
  to Neon with `binding="same"` (only used when Segoe UI Emoji isn't installed) and makes Neon the
  preferred font for the generic `emoji` family. Tested with `fc-match`.
- Windows: `substitution/neon-font-substitutes.reg` adds `"Segoe UI Emoji"="Neon"`. Windows applies
  it even when Segoe UI Emoji is installed, so import it only on a system without it.

## Rebuilding

Follow [the build instructions](../source/README.md) to rebuild the desktop, bitmap and web fonts from the three pinned Noto inputs.

Name clash note: other fonts are called Neon (see the collection report): a commercial display
typeface "Neon" by Superfried, GitHub's "Monaspace Neon" and Google's "Tilt Neon".
