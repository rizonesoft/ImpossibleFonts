# Tungsten Dings 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Tungsten Dings | Family | 10 | 2 | 0 | 0 | 0 |
| TungstenDings-Regular.ttf#0 | PASS | 61 | 45 | 3 | 3 | 3 |
| Tungsten Dings 2 | Family | 10 | 2 | 0 | 0 | 0 |
| TungstenDings2-Regular.ttf#0 | PASS | 59 | 45 | 3 | 4 | 4 |
| Tungsten Dings 3 | Family | 10 | 2 | 0 | 0 | 0 |
| TungstenDings3-Regular.ttf#0 | PASS | 61 | 44 | 3 | 3 | 4 |

## Findings

- `case_mapping` (2). The Windows symbol map mirrors byte positions into the low range. Treating those slots as Latin letters creates case pairs unrelated to the icons.
- `freetype_rasterizer` (3). The probe asks FreeType to load a Unicode check mark without selecting the Windows symbol map. FreeType returns invalid argument. Explicit symbol-map rendering is checked separately.
- `whitespace_ink` (3). Slots interpreted as Unicode whitespace are mapped symbols in the legacy Windows encoding and deliberately contain ink.
- `whitespace_widths` (3). The two byte slots read as spaces have independent symbol advances in the Windows map.
