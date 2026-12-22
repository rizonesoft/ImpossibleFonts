# Platinum 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Platinum | Family | 10 | 2 | 0 | 0 | 0 |
| Platinum-Bold.ttf#0 | PASS | 65 | 34 | 3 | 11 | 2 |
| Platinum-BoldItalic.ttf#0 | PASS | 65 | 33 | 3 | 12 | 2 |
| Platinum-Italic.ttf#0 | PASS | 65 | 33 | 3 | 12 | 2 |
| Platinum-Regular.ttf#0 | PASS | 65 | 34 | 3 | 11 | 2 |

## Findings

- `case_mapping` (4). The repertoire from TeX Gyre Pagella lacks some Unicode case partners, including the counterpart of U+0259.
- `family/win_ascent_and_descent` (4). The Platinum Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
