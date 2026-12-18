# Rhodium Web 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Rhodium Web | Family | 10 | 2 | 0 | 0 | 0 |
| RhodiumWeb-Regular.ttf#0 | PASS | 62 | 44 | 3 | 2 | 4 |

## Findings

- `freetype_rasterizer` (1). The probe asks FreeType to load a Unicode check mark without selecting the Windows symbol map. FreeType returns invalid argument. Explicit symbol-map rendering is checked separately.
- `opentype/monospace` (1). Many symbols share an advance, triggering the text monospace heuristic. This symbol repertoire does not promise a fixed text cell.
- `whitespace_ink` (1). Slots interpreted as Unicode whitespace are mapped symbols in the legacy Windows encoding and deliberately contain ink.
- `whitespace_widths` (1). The two byte slots read as spaces have independent symbol advances in the Windows map.
