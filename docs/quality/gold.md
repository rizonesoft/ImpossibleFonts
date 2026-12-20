# Gold 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Gold | Family | 10 | 2 | 0 | 0 | 0 |
| Gold-Bold.ttf#0 | PASS | 71 | 33 | 3 | 6 | 2 |
| Gold-BoldItalic.ttf#0 | PASS | 72 | 32 | 3 | 6 | 2 |
| Gold-ExtraBold.ttf#0 | PASS | 71 | 33 | 3 | 6 | 2 |
| Gold-ExtraBoldItalic.ttf#0 | PASS | 72 | 32 | 3 | 6 | 2 |
| Gold-Italic.ttf#0 | PASS | 72 | 32 | 3 | 6 | 2 |
| Gold-Medium.ttf#0 | PASS | 71 | 33 | 3 | 6 | 2 |
| Gold-MediumItalic.ttf#0 | PASS | 72 | 32 | 3 | 6 | 2 |
| Gold-Regular.ttf#0 | PASS | 71 | 33 | 3 | 6 | 2 |
| Gold-SemiBold.ttf#0 | PASS | 71 | 33 | 3 | 6 | 2 |
| Gold-SemiBoldItalic.ttf#0 | PASS | 72 | 32 | 3 | 6 | 2 |

## Findings

- `case_mapping` (10). The repertoire from EB Garamond lacks some Unicode case partners, including the counterpart of U+026A.
- `family/win_ascent_and_descent` (10). The Gold Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
