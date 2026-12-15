# Matching another font's metrics

Goal: a document set in the proprietary font keeps its line breaks and page count when the
new family stands in for it. That needs the same advance width for every character both fonts
have, and the same line spacing (vertical metrics). Glyph shapes stay the base's.

## When to do it
- The base is already metric-compatible (Arimo/Arial, Tinos/Times New Roman, Cousine/Courier
  New, Carlito/Calibri, Caladea/Cambria, Gelasio/Georgia, Liberation Sans Narrow/Arial Narrow).
  Then only verify, and keep widths of existing glyphs untouched.
- Otherwise, respace when the user asks for it, or when the font will be a fallback for
  documents, and only if the check after respacing shows the design survives (no collisions,
  no squashed glyphs). Say what you did and what you didn't.
- Symbol/icon/emoji fonts: code-point mapping matters more than widths (see special-families.md).

## Steps
1. Read the reference with `scripts/read_metrics.py REF.ttf ... --out PRIVATE_DIR`. It writes
   STEM.json with widths by code point and the vertical metrics. Keep PRIVATE_DIR outside the
   family folder.
2. Respace a static font:
   `scripts/respace.py Base-Regular.ttf PRIVATE_DIR/Ref-Regular.json Out-Regular.ttf`
   - Moves outlines sideways only. Each glyph's new advance is the reference's; the extra or
     missing space is split between the side bearings in proportion to the old ones.
   - Composites, GPOS mark anchors, ligature carets and MATH top accents follow the outline.
   - Kerning (`--kerning exact`, the default): every pair keeps the same gap between ink as
     before; classes are split where members moved by different amounts.
   - `--sb-cap N` caps how much a side bearing may grow (wide reference, narrow glyph);
     `--tight-split` gives narrow glyphs a fairer split.
   - Symbols (category So) that would overlap their neighbours are scaled down unless you pass
     `--no-scale-symbols`. Box drawing and block elements count as symbols: in a monospace or
     terminal font, or wherever lines must join cell to cell, pass `--no-scale-symbols` or list
     them in `--keep`, and check the result on a glyph sheet.
   - Glyphs whose code point the reference lacks keep their widths; `--keep` names more.
   - Vertical metrics: hhea ascender/descender/lineGap, OS/2 typo and win values copied from
     the reference, USE_TYPO_METRICS off (unless the reference sets it). `--no-vertical` skips it.
3. Variable fonts with one axis whose default is the minimum (wght 400-700 for example):
   `scripts/respace.py Base[wght].ttf Ref-Regular.json Out[wght].ttf --ref-max Ref-Bold.json`
   Default master gets Regular's widths; the deltas are set so the max master gets Bold's.
   HVAR is rebuilt. Instances between are interpolated, so they won't hit an intermediate
   reference weight exactly; say so in the README.
4. Check: `scripts/check_metrics.py report.txt Out-Regular.ttf=PRIVATE_DIR/Ref-Regular.json ...`
   (append `:v` to a reference to check line spacing only, for a weight that has no width match). The report lists counts and glyph names only.
5. Verify nothing else moved: `scripts/verify_respace.py Base.ttf Out.ttf PRIVATE_DIR/Ref.json` - every outline is
   the same shape (only shifted), marks stay where they were relative to their base, the hinting
   program is unchanged. Exit 1 on any problem.
6. Look: glyph_sheet.py and waterfall.py on before and after. Look at every sheet.
7. Delete PRIVATE_DIR when the family is done.

## Width conflicts
- When the reference gives one width and the user's other fonts expect another (a figure
  width shared by a family, for example), go with the majority width across the reference's
  styles and note it.
- Tabular figures must stay tabular. If the reference's figures are tabular, they will be.

## Known effects to document, not "fix"
- fontbakery may FAIL checks such as "vertical metrics should match the family" or "line gap
  should be 0" because the values are copied from the reference on purpose. Explain each one
  in the README's How it was checked section.
- GDI on Windows clips anything above usWinAscent or below usWinDescent. If the base has
  glyphs taller than the reference's win values, either raise win values (breaks exact line
  spacing in GDI apps) or accept clipping of those rare glyphs; say which.

## Tested limits
- verify_respace.py checks mark placement on left-to-right letters only. Check marks on
  right-to-left scripts (Hebrew, Arabic) by eye with render_text.py.
- respace.py works on TrueType (glyf) outlines. Convert CFF/OTF first, or use other tools.
- Variable fonts: one axis only, with the default at the axis minimum.
