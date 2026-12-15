# Bismuth 1.000

Bismuth is the Impossible OS bitmap stand-in for the Windows **Terminal** raster font: the
blocky console and DOS font with the IBM PC character set (box lines, shades, smiley faces,
card suits). It comes in the same ten pixel cells that Windows offers for Terminal, with all
256 characters of code page 437 in every size, and in every format a bitmap font needs today:
a Windows `.fon`, Linux console fonts, X11 fonts, OpenType bitmap (OTB) and pixel-outline TrueType.

Tellurium Mono stays the everyday outline terminal font. Bismuth is for when you want the real
pixel look of the old console at its exact sizes.

- Files: `fonts/fon/Bismuth.fon` (all 10 sizes in one Windows font file), `fonts/psf/` (Linux
  console, `.psfu.gz`), `fonts/bdf/` and `fonts/pcf/` (X11), `fonts/otb/` (OpenType bitmap, for
  modern Linux apps), `fonts/ttf/` and `fonts/woff2/` (pixel outlines, for apps and web pages
  that can't use bitmaps).
- Weight: one weight per size (Regular/Medium 400). Some sizes are drawn heavy, as Terminal's are (see the table).
- Licence: SIL Open Font License 1.1, see `../OFL.txt`.
- Specimen: https://claude.ai/artifact/N7ocoxhuSF6LXLNmokk9wS (a copy is in `../specimen/`).

![Every Bismuth size](images/bismuth-sizes.png)

## Sizes and where each one comes from

| Cell (W x H) | Point size at 96 dpi | Pixels come from | What was done |
|---|---|---|---|
| 4x6 | 4 | X11 misc-fixed 4x6 | 16 CP437 symbols redrawn by hand to fit (☺ ☻ ◘ ○ ◙ ♂ ♀ ☼ ► ◄ ‼ ▬ ↨ ▲ ▼ ⌂) |
| 6x8 | 6 | X11 misc-fixed 5x8 | Made heavy (smart bold that keeps counters open) |
| 8x8 | 6 | X11 misc-fixed 5x8 | Made heavy and centred in the wider cell |
| 16x8 | 6 | Bismuth 8x8 | Every column doubled (wide cell) |
| 5x12 | 9 | Terminus 6x12 | Squeezed one column narrower where needed; ☺ ☻ % redrawn by hand |
| 7x12 | 9 | Terminus 6x12 | Centred in the wider cell |
| 8x12 | 9 | Terminus 6x12 | Made heavy and centred (the default Terminal size) |
| 16x12 | 9 | Bismuth 8x12 | Every column doubled (wide cell) |
| 12x16 | 12 | Terminus 8x16 | Centred in the wider cell |
| 10x18 | 14 | Terminus 10x18 | As drawn |

Terminus has nothing smaller than 12 pixels tall, so the 6 and 8 pixel sizes use the public-domain
X11 misc-fixed fonts instead. In every size, the 40 box-drawing characters, the half blocks (▀ ▄ ▌ ▐),
the full block (█) and the three shades (░ ▒ ▓) are drawn by Bismuth's own build script for that
exact cell, so they always meet their neighbours.

## Base and licence

| | |
|---|---|
| Main base | Terminus Font 4.49.1 by Dimitar Toshkov Zhekov, SIL OFL 1.1, "Copyright (C) 2020 Dimitar Toshkov Zhekov, with Reserved Font Name "Terminus Font"." |
| Small sizes | X11 misc-fixed 4x6 and 5x8 (Markus Kuhn and others), from Debian's `xfonts-base`: "Public domain font. Share and enjoy." |
| What the licence requires | A Modified Version of Terminus may not use the name "Terminus Font". Bismuth doesn't: every family, face, file and PostScript name says Bismuth. "Terminus Font" appears only in the copyright notice (which the licence requires) and the designer credit. Terminus's own build tools are GPL and were not used; Bismuth's build scripts are new. |
| This font | OFL 1.1, the Terminus copyright and Reserved Font Name statement kept, "Modifications (c) 2026 Rizonetech / Impossible OS" added in every format and in `OFL.txt`. Vendor `RZNT`, version 1.000. |
| Microsoft's Terminal | Not used. Bismuth's pixels come from Terminus and misc-fixed only. The cell sizes are the ones Windows lists publicly for its console raster font, and the character order is standard code page 437. No Microsoft font file is in the source or the release. |

## What improved compared with the bases

1. **Box lines join at every size.** Terminus and misc-fixed draw box lines for their own cell
   widths. Put a 6-pixel-wide Terminus glyph in a 7-pixel Terminal cell and every horizontal line
   breaks between characters. Bismuth draws each line, corner, junction, double line, block and
   shade for its own cell, so frames, menus and progress bars are solid. Top: Terminus placed in
   the 7x12 cell as it is. Bottom: Bismuth 7x12.

   ![Box drawing, before and after](images/box-drawing-before-after-7x12.png)

2. **Terminal's sizes, not the bases' sizes.** Terminus comes in 6x12, 8x14, 8x16 and larger;
   Terminal uses 4x6, 5x12, 7x12, 8x12, 12x16 and others. Bismuth fits the bases into each
   Terminal cell, including the 6 and 8 pixel sizes that Terminus doesn't have and the two
   double-width cells.
3. **Terminal's heavier look where Terminal has it.** The 6x8, 8x8 and 8x12 sizes are drawn heavy.
   The bold step adds one pixel to each stroke but skips it where that would close a gap, so
   `m`, `w`, `e` and the smiley faces stay readable.
4. **The whole PC character set in every size.** All 256 code page 437 characters, including the
   control-range symbols at 0x01 to 0x1F (☺ ♥ ♪ ► ↑ and so on) and the house at 0x7F, are in every
   cell. The smallest sizes had a few missing or unreadable; those were redrawn.
5. **One font for Windows, Linux console, X11 and modern apps.** The bases come as BDF only. Bismuth
   adds a Windows `.fon`, Linux console fonts with a Unicode table (so `setfont` maps characters
   right), OpenType bitmap files, and pixel-outline TrueType and WOFF2 that draw exactly the same
   pixels at the matching size.
6. **More than code page 437 where the format allows it.** The BDF, PCF, OTB, TTF and WOFF2 files
   keep the rest of the base fonts' characters: 833 characters at 4x6, 1,314 at the 8-pixel sizes,
   1,254 at the other sizes (Latin, Greek, Cyrillic, arrows, maths and more). The `.fon` and console
   files hold the 256 code page 437 characters, as their formats expect.

## Coverage

- Code page 437: 256 of 256 in every size and every format. Table: `bismuth-cp437-mapping.md` and `.csv`.
- Full sheets of every character in each size: `checks/all-glyphs-<size>.png`; code page sheets: `checks/cp437-<size>.png`.
- Box Drawing and Block Elements beyond code page 437 (rounded corners, heavy lines, quadrants) are
  left out rather than drawn badly; apps fall back to another font for them.
- Characters that need two cells (East Asian wide characters) are left out.

## Checks run

`checks/verify.txt` is the full output of `source/verify_bismuth.py`. It reads every file back with
an independent reader and compares it with the build recipe, pixel by pixel. Result: 0 failures.

- `.fon`: all 10 fonts read back, face name Bismuth, OEM character set, 256 characters each, every bitmap matches. FontForge also opens it and sees 10 strikes.
- Linux console: PSF2 header, 256 glyphs and the Unicode table all match.
- X11: every PCF file converted back with `pcf2bdf` matches.
- TrueType: FreeType draws all characters at the cell height, with and without hinting, and every
  pixel and advance width matches the bitmap. The OpenType Sanitizer (the check browsers use) passes every file.
- OTB: FreeType reads each strike and every glyph matches.
- fontconfig: with the snippet installed, `fc-match Terminal` gives Bismuth 8x12.
- By eye: the code page sheets and sample text for all ten sizes (`checks/` and `../samples/`).

## Known rough edges

- **Not yet loaded on a real Windows PC.** The `.fon` file follows the same structure as Windows'
  own raster font files and reads back correctly in two independent readers, but nobody has
  installed it on Windows yet. Please try it before relying on it.
- The Windows console picks its raster font in its own way, and it may not list Bismuth or follow
  the `.reg` substitution. Apps that ask for Terminal through ordinary Windows drawing (Notepad,
  older programs) should get it. This is untested.
- The 4x6 and 6x8 sizes are tiny by nature: some accented capitals and symbols are hard to tell
  apart, as they are in Terminal.
- In the heavy sizes, a few letters with tight gaps (`m`, `w`) keep thin strokes in places, so the
  gaps stay open.
- In 5x12, glyphs that Terminus draws 6 pixels wide were squeezed by removing their least needed
  column. Most read well; a few wide symbols look slightly cramped.
- The TTF and WOFF2 files are crisp only at their own pixel size (for example 12 px for the 12-pixel
  cells) and whole multiples of it. Other sizes look blocky.
- In fontconfig, the PCF files show up as "RZNT Bismuth" (and "RZNT Bismuth Wide" for the 16-wide
  cells) because FreeType adds the foundry to PCF names. The OTB and TTF files show up as
  "Bismuth 8x12" and so on, one family per size.
- Name clash: a commercial display typeface called **Bismuth** (and Bismuth Stencil) by URTD
  (Setup Type) is sold on MyFonts and Fontspring. It is a different kind of font, but the names are
  the same. Not renamed; that's Derick's call.

## Install

**Windows:** right-click `fonts/fon/Bismuth.fon` and choose Install (or copy it to `C:\Windows\Fonts`).
Pick "Bismuth" in an app's font list and choose one of its sizes. To have apps that ask for Terminal
get Bismuth on a system without Terminal, import `../substitution/bismuth-substitutes.reg` and sign
out and back in. The pixel-outline TTF files install the same way, for apps that only list
TrueType fonts.

**Linux console:**
```
sudo setfont /path/to/Bismuth-8x12.psfu.gz   # try a size first
```
Use any file in `fonts/psf/` (for example `Bismuth-8x12.psfu.gz`). To keep it, set `FONT=` in
`/etc/vconsole.conf` (systemd) or `/etc/default/console-setup` to the file name after copying it
to `/usr/share/consolefonts/` (Debian/Ubuntu) or `/usr/share/kbd/consolefonts/` (most others).

**X11 and modern Linux apps:**
```
mkdir -p ~/.local/share/fonts/bismuth
cp fonts/otb/*.otb fonts/pcf/*.pcf.gz ~/.local/share/fonts/bismuth/
fc-cache -f
```
Then pick "Bismuth 8x12" (or another size) in a terminal's font settings. For old X apps that use
X core fonts: `cd ~/.local/share/fonts/bismuth && mkfontdir && xset +fp $PWD && xset fp rehash`,
then `xterm -fn '-rznt-bismuth-medium-r-normal--12-*-*-*-c-80-iso10646-1'`.

**Web:** use the WOFF2 files at their own pixel size, for example
`font: 12px "Bismuth 8x12"; -webkit-font-smoothing: none;`, as the specimen page does.

## Substitution rule

fontconfig (`../substitution/46-impossible-os-bismuth.conf`): Terminal → Bismuth 8x12, then
Tellurium Mono for every other size. The real Terminal still wins where it is installed.

Windows (`../substitution/bismuth-substitutes.reg`): "Terminal"="Bismuth". The collection's
shared `.reg` already maps Terminal to Tellurium Mono, and Windows keeps one value per name, so
the two are alternatives: Tellurium Mono for smooth text at any size, Bismuth for the real pixel look.
