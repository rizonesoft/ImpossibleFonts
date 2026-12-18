# Thallium 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Thallium | Family | 9 | 2 | 0 | 0 | 1 |
| Thallium-Bold.ttf#0 | PASS | 56 | 35 | 4 | 12 | 8 |
| Thallium-BoldOblique.ttf#0 | PASS | 53 | 39 | 4 | 11 | 8 |
| Thallium-Oblique.ttf#0 | PASS | 54 | 39 | 4 | 11 | 7 |
| Thallium-Regular.ttf#0 | PASS | 57 | 35 | 4 | 12 | 7 |

## Findings

- `base_has_width` (4). The DejaVu Sans Condensed design retains zero-advance characters classified as bases by this check, including U+0488.
- `case_mapping` (4). The repertoire from DejaVu Sans Condensed lacks some Unicode case partners, including the counterpart of U+026A.
- `contour_count` (4). The DejaVu object replacement glyph U+FFFC has an atypical contour count. It is a layout placeholder.
- `family/win_ascent_and_descent` (4). The Thallium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `nested_components` (4). The DejaVu Sans Condensed outlines reuse composites inside other composites. These nested references are supported by the installed TrueType format.
- `opentype/STAT/ital_axis` (1). The static Thallium faces use style names and selection bits for italic linking. They lack the STAT italic axis expected by this check.
- `opentype/glyf_non_transformed_duplicate_components` (2). The DejaVu composites reuse components at the same position. Duplicate references can add work for a rasterizer.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Thallium. Making them equal would change layout in applications that read one of the two tables.
- `smart_dropout` (4). The DejaVu Sans Condensed instructions lack the smart dropout settings requested for monochrome rasterization. Fine details may drop out at small sizes.
