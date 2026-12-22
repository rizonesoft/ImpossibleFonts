# Copper 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Copper | Family | 10 | 2 | 0 | 0 | 0 |
| Copper-Bold.ttf#0 | PASS | 68 | 36 | 3 | 5 | 3 |
| Copper-BoldItalic.ttf#0 | PASS | 69 | 35 | 3 | 5 | 3 |
| Copper-Italic.ttf#0 | PASS | 69 | 35 | 3 | 6 | 2 |
| Copper-Light.ttf#0 | PASS | 68 | 36 | 3 | 6 | 2 |
| Copper-LightItalic.ttf#0 | PASS | 69 | 35 | 3 | 6 | 2 |
| Copper-Regular.ttf#0 | PASS | 68 | 36 | 3 | 6 | 2 |

## Findings

- `family/win_ascent_and_descent` (6). The Copper Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `os2_metrics_match_hhea` (6). The separate typographic and horizontal header line settings preserve the spacing selected for Copper. Making them equal would change layout in applications that read one of the two tables.
- `whitespace_widths` (2). Space and no-break space have separate advances in the compatibility spacing. Equalizing them would change line lengths.
