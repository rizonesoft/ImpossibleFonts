# Licence rules for derived fonts

Check the licence of every base before you start, from the base's own repository or release,
not from memory. Copy the full licence text into the family folder.

| Licence | What you must do |
|---|---|
| SIL OFL 1.1 | Keep the copyright notice and OFL.txt. If the base declares Reserved Font Names (look in the copyright line: `with Reserved Font Name "X"`), no name or file name may contain them. Fonts may not be sold by themselves. Distribute the new family under OFL. |
| Apache 2.0 (Arimo/Tinos/Cousine, older Google fonts) | Keep the licence and NOTICE. Say you changed the files. The Apache-licensed Croscore fonts can also be taken under OFL from their newer releases; check which licence the copy you use carries. |
| GPL 2.0 + font exception (Liberation 1.x, FreeFont) | Keep COPYING; ship the sources (the build scripts and base files) because the GPL asks for them. The font exception means documents that embed the font are not covered. The new family stays GPL + exception. |
| GUST Font License / LPPL 1.3c (TeX Gyre) | Rename the modified font (done anyway) and list what changed in `CHANGES-<Family>.txt`. Keep GUST-FONT-LICENSE.txt and lppl.txt. |
| Bitstream Vera / Arev (DejaVu) | Modified fonts may not use the names Bitstream, Vera, Arev or DejaVu anywhere in names or file names, and may not be sold by themselves. DejaVu's own changes are public domain. |
| MIT (icon sets such as Fluent UI System Icons) | Keep the copyright notice and licence text. |
| Ubuntu Font Licence | Similar to OFL but the name "Ubuntu" is reserved; check before you use one. |
| AGPL, GPL without font exception, "free for personal use", CC-BY-NC, no licence | Don't use as a base. AGPL/GPL without the exception reach documents that embed the font. Look for the same design under another licence (example: URW Gothic is AGPL; TeX Gyre Adventor is the same design under GUST). |

## Trademarks and other people's names
- The name of the font you replace (Arial, Calibri, Wingdings ...) may appear in the README,
  the specimen and the substitution files to say what the family replaces. It never appears in
  the font's name table or file names.
- Remove name ID 7 (trademark) from the base and any trademark sentence in ID 10.
- names_audit.py catches forbidden strings, ID 7, proprietary copyright lines and wrong vendor IDs.

## Proprietary fonts as references
- You may read advance widths, vertical metrics, cell sizes and which character sits at which
  code point from a licensed copy, to match spacing. That is reading numbers.
- Never copy outlines, bitmaps, hinting, kerning tables or any table from a proprietary font,
  never ship it, and never put its metric numbers in a release (reports say "matches", not the numbers).
- For symbol fonts, take the slot list (which symbol sits at which code point) from public
  documentation and Unicode's published mappings, not from the font file.

## Licence of your scripts and docs
The font licence covers the fonts. Choose a separate licence (often MIT) for build scripts,
docs and web pages, and say so in the collection README.
