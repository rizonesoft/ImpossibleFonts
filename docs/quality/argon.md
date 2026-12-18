# Argon 1.101

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Argon | Family | 9 | 2 | 0 | 0 | 1 |
| Argon-Bold.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |
| Argon-BoldItalic.ttf#0 | PASS | 65 | 35 | 3 | 8 | 4 |
| Argon-Italic.ttf#0 | PASS | 65 | 35 | 3 | 8 | 4 |
| Argon-Medium.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |
| Argon-MediumItalic.ttf#0 | PASS | 65 | 35 | 3 | 8 | 4 |
| Argon-Regular.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |
| Argon-SemiBold.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |
| Argon-SemiBoldItalic.ttf#0 | PASS | 65 | 35 | 3 | 8 | 4 |

## Findings

- `base_has_width` (8). The Arimo design retains zero-advance characters classified as bases by this check, including U+A717.
- `family/vertical_metrics` (1). Argon retains separate line settings for its styles. The checker expects a single set across the family.
- `family/win_ascent_and_descent` (8). The Argon Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `os2_metrics_match_hhea` (8). The separate typographic and horizontal header line settings preserve the spacing selected for Argon. Making them equal would change layout in applications that read one of the two tables.
- `tabular_kerning` (8). Kerning pairs involving equal-width figures can change their spacing. Disable kerning for strictly aligned digit columns.
