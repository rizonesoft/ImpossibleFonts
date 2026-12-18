# Bismuth 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Bismuth 10x18 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth10x18-Regular.ttf#0 | PASS | 63 | 43 | 3 | 5 | 1 |
| Bismuth 12x16 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth12x16-Regular.ttf#0 | PASS | 64 | 43 | 3 | 4 | 1 |
| Bismuth 16x12 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth16x12-Regular.ttf#0 | PASS | 63 | 43 | 3 | 5 | 1 |
| Bismuth 16x8 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth16x8-Regular.ttf#0 | PASS | 64 | 43 | 3 | 4 | 1 |
| Bismuth 4x6 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth4x6-Regular.ttf#0 | PASS | 64 | 43 | 3 | 5 | 0 |
| Bismuth 5x12 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth5x12-Regular.ttf#0 | PASS | 63 | 43 | 3 | 5 | 1 |
| Bismuth 6x8 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth6x8-Regular.ttf#0 | PASS | 64 | 43 | 3 | 4 | 1 |
| Bismuth 7x12 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth7x12-Regular.ttf#0 | PASS | 63 | 43 | 3 | 5 | 1 |
| Bismuth 8x12 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth8x12-Regular.ttf#0 | PASS | 63 | 43 | 3 | 5 | 1 |
| Bismuth 8x8 | Family | 10 | 2 | 0 | 0 | 0 |
| Bismuth8x8-Regular.ttf#0 | PASS | 64 | 43 | 3 | 4 | 1 |

OTS and FontBakery do not support Windows FON. Each strike matches its BDF source.

| File | Strike | CP437 slots matched |
| --- | --- | --- |
| Bismuth.fon | 4x6 | 256 |
| Bismuth.fon | 6x8 | 256 |
| Bismuth.fon | 8x8 | 256 |
| Bismuth.fon | 16x8 | 256 |
| Bismuth.fon | 5x12 | 256 |
| Bismuth.fon | 7x12 | 256 |
| Bismuth.fon | 8x12 | 256 |
| Bismuth.fon | 16x12 | 256 |
| Bismuth.fon | 12x16 | 256 |
| Bismuth.fon | 10x18 | 256 |

## Findings

- `case_mapping` (9). The repertoire from Terminus and X11 misc-fixed lacks some Unicode case partners, including the counterpart of U+018E.
