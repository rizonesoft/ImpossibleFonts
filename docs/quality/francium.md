# Francium 1.003

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Francium | Family | 8 | 3 | 0 | 1 | 0 |
| Francium-Book.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| Francium-BookItalic.ttf#0 | PASS | 66 | 38 | 3 | 6 | 2 |
| Francium-Demi.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| Francium-DemiCond.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| Francium-DemiItalic.ttf#0 | PASS | 66 | 38 | 3 | 6 | 2 |
| Francium-Heavy.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| Francium-HeavyItalic.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| Francium-Medium.ttf#0 | PASS | 68 | 35 | 3 | 7 | 2 |
| Francium-MediumCond.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| Francium-MediumItalic.ttf#0 | PASS | 69 | 34 | 3 | 7 | 2 |

## Findings

- `family/win_ascent_and_descent` (10). The Francium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `os2_metrics_match_hhea` (10). The separate typographic and horizontal header line settings preserve the spacing selected for Francium. Making them equal would change layout in applications that read one of the two tables.
