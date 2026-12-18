# Carbon 1.000

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Carbon | Family | 10 | 2 | 0 | 0 | 0 |
| Carbon-Bold.ttf#0 | PASS | 58 | 37 | 3 | 13 | 4 |
| Carbon-BoldItalic.ttf#0 | PASS | 59 | 36 | 3 | 13 | 4 |
| Carbon-Italic.ttf#0 | PASS | 58 | 36 | 3 | 14 | 4 |
| Carbon-Regular.ttf#0 | PASS | 59 | 37 | 3 | 12 | 4 |

## Findings

- `base_has_width` (4). The Carlito design retains zero-advance characters classified as bases by this check, including U+2669.
- `case_mapping` (4). The repertoire from Carlito lacks some Unicode case partners, including the counterpart of U+0265.
- `family/win_ascent_and_descent` (4). The Carbon Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Carbon. Making them equal would change layout in applications that read one of the two tables.
