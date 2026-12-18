# Argon Narrow 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Argon Narrow | Family | 8 | 2 | 0 | 0 | 2 |
| ArgonNarrow-Bold.ttf#0 | PASS | 63 | 36 | 4 | 8 | 4 |
| ArgonNarrow-BoldItalic.ttf#0 | PASS | 64 | 35 | 4 | 9 | 3 |
| ArgonNarrow-Italic.ttf#0 | PASS | 64 | 35 | 4 | 9 | 3 |
| ArgonNarrow-Regular.ttf#0 | PASS | 64 | 36 | 4 | 8 | 3 |

## Findings

- `family/vertical_metrics` (1). Argon Narrow retains separate line settings for its styles. The checker expects a single set across the family.
- `family/win_ascent_and_descent` (4). The Argon Narrow Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/family/underline_thickness` (1). Underline thickness varies across the Liberation Sans Narrow styles. A single family value would change stroke weight in underlined text.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Argon Narrow. Making them equal would change layout in applications that read one of the two tables.
- `tabular_kerning` (4). Kerning pairs involving equal-width figures can change their spacing. Disable kerning for strictly aligned digit columns.
- `whitespace_widths` (1). Space and no-break space have separate advances in the compatibility spacing. Equalizing them would change line lengths.
