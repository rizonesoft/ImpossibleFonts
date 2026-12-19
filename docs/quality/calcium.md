# Calcium 1.101

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Calcium | Family | 10 | 2 | 0 | 0 | 0 |
| Calcium-Bold.ttf#0 | PASS | 68 | 36 | 3 | 6 | 2 |
| Calcium-BoldItalic.ttf#0 | PASS | 70 | 34 | 3 | 6 | 2 |
| Calcium-Italic.ttf#0 | PASS | 70 | 34 | 3 | 6 | 2 |
| Calcium-Regular.ttf#0 | PASS | 68 | 36 | 3 | 6 | 2 |

## Findings

- `nested_components` (4). The Caladea outlines reuse composites inside other composites. These nested references are supported by the installed TrueType format.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Calcium. Making them equal would change layout in applications that read one of the two tables.
