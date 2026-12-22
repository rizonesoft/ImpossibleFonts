# Iodine 1.003

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Iodine | Family | 10 | 2 | 0 | 0 | 0 |
| Iodine-Regular.ttf#0 | PASS | 62 | 45 | 3 | 4 | 1 |

## Findings

- `name/trailing_spaces` (1). Name ID 13 preserves the ending newline in the licence text. Family and style names have no trailing whitespace.
