# Titanium 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Titanium | Family | 8 | 2 | 0 | 0 | 2 |
| Titanium-Bold.ttf#0 | PASS | 62 | 36 | 4 | 9 | 4 |
| Titanium-BoldItalic.ttf#0 | PASS | 64 | 35 | 3 | 9 | 4 |
| Titanium-Italic.ttf#0 | PASS | 62 | 35 | 4 | 10 | 4 |
| Titanium-Regular.ttf#0 | PASS | 62 | 36 | 3 | 10 | 4 |

## Findings

- `base_has_width` (4). The Tinos design retains zero-advance characters classified as bases by this check, including U+0488.
- `case_mapping` (4). The repertoire from Tinos lacks some Unicode case partners, including the counterpart of U+1D8E.
- `family/vertical_metrics` (1). Titanium retains separate line settings for its styles. The checker expects a single set across the family.
- `family/win_ascent_and_descent` (4). The Titanium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/family/underline_thickness` (1). Underline thickness varies across the Tinos styles. A single family value would change stroke weight in underlined text.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Titanium. Making them equal would change layout in applications that read one of the two tables.
