# Molybdenum 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Molybdenum | Family | 10 | 2 | 0 | 0 | 0 |
| Molybdenum-Regular.ttf#0 | PASS | 63 | 45 | 3 | 2 | 2 |

## Findings

- `freetype_rasterizer` (1). The probe asks FreeType to load a Unicode check mark without selecting the Windows symbol map. FreeType returns invalid argument. Explicit symbol-map rendering is checked separately.
- `whitespace_glyphs` (1). The Windows symbol slots do not define both Unicode space characters. Use the text font for spaces.
