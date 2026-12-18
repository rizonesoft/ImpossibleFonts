# Argon Rounded 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Argon Rounded | Family | 9 | 3 | 0 | 0 | 0 |
| ArgonRounded-Bold.ttf#0 | PASS | 62 | 36 | 3 | 8 | 6 |
| ArgonRounded-Medium.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |
| ArgonRounded-Regular.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |
| ArgonRounded-SemiBold.ttf#0 | PASS | 64 | 36 | 3 | 8 | 4 |

## Findings

- `base_has_width` (4). The Argon 1.101 design retains zero-advance characters classified as bases by this check, including U+A717.
- `family/win_ascent_and_descent` (4). The Argon Rounded Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/fsselection` (1). The Bold file is the Regular style of the separately named Argon Rounded Bold family for Windows substitution. The checker infers a linked bold style from the filename.
- `opentype/mac_style` (1). The Bold file is the Regular style of the separately named Argon Rounded Bold family for Windows substitution. The checker infers a linked bold style from the filename.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Argon Rounded. Making them equal would change layout in applications that read one of the two tables.
- `tabular_kerning` (4). Kerning pairs involving equal-width figures can change their spacing. Disable kerning for strictly aligned digit columns.
