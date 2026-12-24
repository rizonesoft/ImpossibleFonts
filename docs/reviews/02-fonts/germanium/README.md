# Germanium 1.106

The first run of the coverage test on v2.020 failed on each of the 20 desktop and web files. The fixtures retain those files, licence and hashes. The final resources add 150 mappings. Of the 170 required positions, 19 Greek letters and the modifier letter apostrophe already had drawings. The other positions use the upright or italic Source Serif 4 text design. All existing mapped outlines and advances in the static fonts matched the release before.

Version 1.106 changed three of the 19 Greek letters that were there already. Δ, π and μ now come from Source Serif 4 as well. Their advances are the same. The micro sign and the increment sign keep their outlines, within a rounding of 1 of 2048 units in the Medium and SemiBold styles. Every other outline is that of 1.105.

## Render review

The following sheets show the complete letter inventory at 40 px, samples shaped with the language indicated and a waterfall at every integer size from 9 through 16 px.

- [Regular](Regular.png) and [Italic](Italic.png)
- [Medium](Medium.png) and [Medium Italic](MediumItalic.png)
- [SemiBold](SemiBold.png) and [SemiBold Italic](SemiBoldItalic.png)
- [Bold](Bold.png) and [Bold Italic](BoldItalic.png)

The Greek tonos, dialytika and Cyrillic breve stay over their intended bases. At the smallest sizes stacked Greek marks have very little separation. The Serbian and Macedonian italic forms show distinct horizontal strokes above the lowercase letters. The Bulgarian lowercase shapes differ from the Russian forms. I saw no missing letters or touching words in these samples. No native reader has reviewed the additions.

## Layout and rasterization

The [width ledger](../../../widths.md) records 593 of 601 equal shared advances in all four paired styles. Medium and SemiBold use the nonlinear Gelasio axis and OpenType fixed-point normalization. There is no corresponding Georgia measurement for those two weights. Each slope uses the larger of the two master adjustments for each pair. Each new letter keeps the bearings of its donor, and the kerning keeps at least 56 units between the ink of two letters on every row at both masters, two of them for rounding at the weights between. Existing combining marks keep their zero advances.

Both specimen grids showed 1,077 mapped characters and 317 lowercase inputs with actual small-cap substitutions. The number of dedicated small-cap glyphs is 312. Multiple inputs can share an output or form a sequence. The [Windows comparison](../windows/README.md) records the hint correction and the GDI limitations.

The [quality report](../../../quality/germanium.md) retains four existing findings per face. All eight installed files passed OTS. The [publication record](publication.json) ties the old and new hashes to the 65 paths of the first release with these letters, which `tools/germanium.py` promoted. Since 1.104 Calcium and Germanium are promoted together by `tools/source_serif.py`, with a [record of their own](../source-serif/publication.json). Restore an interrupted promotion with `python3 tools/source_serif.py recover`. The publisher leaves conflicting edits in place for review.
