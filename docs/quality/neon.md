# Neon 1.000

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Neon | Family | 10 | 2 | 0 | 0 | 0 |
| Neon-Regular.ttf#0 | PASS | 61 | 44 | 3 | 6 | 1 |

## Findings

- `opentype/monospace` (1). Many symbols share an advance, triggering the text monospace heuristic. This symbol repertoire does not promise a fixed text cell.
