# Families that need more than respacing

## Symbol and dingbat fonts (Wingdings-, Webdings-, Symbol-style)
- What matters is that each symbol sits at the code point the old font used, so old documents
  show the right symbol. Widths matter less.
- Symbol encoding: a cmap (3,0) subtable (platform 3, encoding 0) with the glyphs at U+F020-U+F0FF,
  plus the same glyphs at 0x20-0xFF so apps that strip the F0 high byte still work. Set OS/2
  code page range bit 31 (symbol character set) and usFirst/LastCharIndex. `symbol_cmap.py`
  does this from a slots CSV (`slot,glyph`) and checks it.
- Take the slot list only from public documentation and Unicode's published mapping tables for
  the font (for example the Unicode 7.0 Wingdings/Webdings mappings), never from the font file.
- Ship the mapping as CSV (slot, symbol_code_point, unicode, unicode_name, glyph, source_font,
  source_glyph, status, scale) and a readable Markdown/HTML table, plus a gaps list of slots
  still empty. Bases: Noto Sans Symbols / Symbols 2 / Math (OFL), OpenSymbol, STIX Two; draw new
  glyphs where no open base has one and mark them "drawn".
- Also give each glyph its real Unicode code point (where one exists) in a (3,1)/(3,10) cmap
  only if the target apps won't confuse it; usually keep the font symbol-only.
- Hint with `ttfautohint --symbol` (or ship unhinted).

## Icon fonts (Segoe MDL2 / Fluent Icons style)
- Icons live in the Private Use Area at documented code points. Map from the public icon
  documentation to an open icon set (Fluent UI System Icons, MIT). Report coverage as
  "N of M documented slots" and list the gaps.
- Icons stay upright and on one advance width; no hinting or `--symbol` hinting.

## Colour emoji
- COLRv1 (vector colour) with a monochrome outline fallback for apps that can't do colour,
  and optionally a CBDT bitmap build for older Android/Linux. Keep U+FE0E text-style variants.
- Files get large; the WOFF2 for the web may need subsetting. Check file sizes against upload limits.

## CJK
- Use the base's region subsets (SC, TC, HK, JP, KR). OTC/TTC collections are normal.
- Files over 100 MB can't go into a GitHub repo; ship them as release assets.
- fontconfig lang rules need `binding="same"` and a `<test name="lang">` per region.
- Tighter "UI" line spacing variants may need USE_TYPO_METRICS set and typo values set; keep
  win values so nothing clips.

## Math
- The MATH table carries constants, italic corrections, top-accent attachments, extensible
  variants and assembly parts. When respacing, top accents must move with the outline
  (respace.py handles this). Matching another math font = matching its MATH constants where
  the design allows, plus line metrics; report "N of 56 constants match".
- Test with real formulas (LibreOffice Math, MathML in a browser, Word if available).

## Bitmap fonts (Terminal-style)
- Base on an open bitmap font (Terminus, OFL). Build every cell size the original offers.
- Outputs: Windows .fon (FNT 2.0/3.0 resources in an NE wrapper), BDF, PCF (X11), PSF2 (Linux
  console), OTB (bitmap-only OpenType for modern Linux), and a pixel-outline TTF for apps that
  need outlines (one square contour per pixel run, hinted to the pixel grid).
- Code page: the original's OEM layout (CP437/CP850) including box drawing; ship the mapping.
- Read only cell sizes and which character sits where from the original .fon. Never copy bitmaps.
- Box drawing must join cell to cell. Ship the pixel TTF unhinted for those glyphs if hinting
  squashes them (ttfautohint did, see lessons.md).
- .fon output can't be tested on Linux; say "not tested on Windows" unless the user tests it.
- Terminus's own build tools are GPL; write your own converter instead of reusing them.

## Derived families (Narrow, Rounded, Condensed)
- Narrow: start from an existing narrow base (Liberation Sans Narrow) rather than squashing.
- Rounded: an open rounded design (Nunito, M PLUS Rounded) respaced, or round the corners of
  the parent's outlines with an offset-and-back pass (skia-pathops) and check every glyph sheet,
  because small counters close up.
- Keep the derived family visually related to its parent where sensible, and say what differs.

## Variable fonts
- Keep STAT, fvar instances and names consistent with the statics. Remove Mac names. Set the
  Regular bit only on the default instance. Rebuild HVAR after changing widths.
- When cutting statics, decompose nested or scaled components first; some renderers draw them wrong.
