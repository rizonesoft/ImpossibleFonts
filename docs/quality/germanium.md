# Germanium 1.106

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Germanium | Family | 10 | 2 | 0 | 0 | 0 |
| Germanium-Bold.ttf#0 | PASS | 68 | 34 | 4 | 5 | 4 |
| Germanium-BoldItalic.ttf#0 | PASS | 69 | 33 | 4 | 5 | 4 |
| Germanium-Italic.ttf#0 | PASS | 70 | 33 | 3 | 5 | 4 |
| Germanium-Medium.ttf#0 | PASS | 69 | 34 | 3 | 5 | 4 |
| Germanium-MediumItalic.ttf#0 | PASS | 70 | 33 | 3 | 5 | 4 |
| Germanium-Regular.ttf#0 | PASS | 69 | 34 | 3 | 5 | 4 |
| Germanium-SemiBold.ttf#0 | PASS | 68 | 34 | 4 | 5 | 4 |
| Germanium-SemiBoldItalic.ttf#0 | PASS | 69 | 33 | 4 | 5 | 4 |

## Findings

- `base_has_width` (8). The Gelasio design retains zero-advance characters classified as bases by this check, including U+02CB.
- `case_mapping` (8). The repertoire from Gelasio lacks some Unicode case partners, including the counterpart of U+0265.
- `family/win_ascent_and_descent` (8). The Germanium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `os2_metrics_match_hhea` (8). The separate typographic and horizontal header line settings preserve the spacing selected for Germanium. Making them equal would change layout in applications that read one of the two tables.
