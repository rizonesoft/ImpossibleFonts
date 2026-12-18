# Cesium 2.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Cesium | Family | 8 | 2 | 0 | 0 | 2 |
| Cesium-Bold.ttf#0 | PASS | 64 | 36 | 3 | 9 | 3 |
| Cesium-BoldItalic.ttf#0 | PASS | 65 | 35 | 3 | 9 | 3 |
| Cesium-Italic.ttf#0 | PASS | 64 | 35 | 3 | 9 | 4 |
| Cesium-Regular.ttf#0 | PASS | 63 | 36 | 3 | 9 | 4 |

## Findings

- `case_mapping` (4). The repertoire from TeX Gyre Adventor lacks some Unicode case partners, including the counterpart of U+0259.
- `family/vertical_metrics` (1). Cesium retains separate line settings for its styles. The checker expects a single set across the family.
- `family/win_ascent_and_descent` (4). The Cesium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/family/underline_thickness` (1). Underline thickness varies across the TeX Gyre Adventor styles. A single family value would change stroke weight in underlined text.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Cesium. Making them equal would change layout in applications that read one of the two tables.
- `whitespace_widths` (2). Space and no-break space have separate advances in the compatibility spacing. Equalizing them would change line lengths.
