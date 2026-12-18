# Cerium 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Cerium | Family | 8 | 2 | 0 | 0 | 2 |
| Cerium-Bold.ttf#0 | PASS | 66 | 34 | 3 | 9 | 3 |
| Cerium-BoldItalic.ttf#0 | PASS | 67 | 33 | 3 | 9 | 3 |
| Cerium-Italic.ttf#0 | PASS | 66 | 33 | 3 | 9 | 4 |
| Cerium-Regular.ttf#0 | PASS | 65 | 34 | 3 | 9 | 4 |

## Findings

- `case_mapping` (4). The repertoire from TeX Gyre Schola lacks some Unicode case partners, including the counterpart of U+0259.
- `family/vertical_metrics` (1). Cerium retains separate line settings for its styles. The checker expects a single set across the family.
- `family/win_ascent_and_descent` (4). The Cerium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/family/underline_thickness` (1). Underline thickness varies across the TeX Gyre Schola styles. A single family value would change stroke weight in underlined text.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Cerium. Making them equal would change layout in applications that read one of the two tables.
- `whitespace_widths` (2). Space and no-break space have separate advances in the compatibility spacing. Equalizing them would change line lengths.
