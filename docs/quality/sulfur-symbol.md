# Sulfur Symbol 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Sulfur Symbol | Family | 10 | 2 | 0 | 0 | 0 |
| SulfurSymbol-Regular.ttf#0 | PASS | 61 | 45 | 3 | 2 | 4 |

## Findings

- `family/win_ascent_and_descent` (1). The Sulfur Symbol Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `freetype_rasterizer` (1). The probe asks FreeType to load a Unicode check mark without selecting the Windows symbol map. FreeType returns invalid argument. Explicit symbol-map rendering is checked separately.
- `opentype/monospace` (1). Many symbols share an advance, triggering the text monospace heuristic. This symbol repertoire does not promise a fixed text cell.
- `whitespace_glyphs` (1). The Windows symbol slots do not define both Unicode space characters. Use the text font for spaces.
