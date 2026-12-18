# Vanadium 1.101

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Vanadium | Family | 8 | 2 | 0 | 0 | 2 |
| Vanadium-Bold.ttf#0 | PASS | 56 | 35 | 4 | 12 | 8 |
| Vanadium-BoldOblique.ttf#0 | PASS | 53 | 39 | 4 | 11 | 8 |
| Vanadium-ExtraLight.ttf#0 | PASS | 56 | 37 | 4 | 10 | 8 |
| Vanadium-Oblique.ttf#0 | PASS | 54 | 39 | 4 | 11 | 7 |
| Vanadium-Regular.ttf#0 | PASS | 57 | 35 | 4 | 12 | 7 |
| VanadiumCondensed-Bold.ttf#0 | PASS | 57 | 35 | 4 | 11 | 8 |
| VanadiumCondensed-BoldOblique.ttf#0 | PASS | 54 | 39 | 4 | 10 | 8 |
| VanadiumCondensed-Oblique.ttf#0 | PASS | 55 | 39 | 4 | 10 | 7 |
| VanadiumCondensed-Regular.ttf#0 | PASS | 58 | 35 | 4 | 11 | 7 |

## Findings

- `base_has_width` (9). The DejaVu Sans design retains zero-advance characters classified as bases by this check, including U+FFFC.
- `case_mapping` (9). The repertoire from DejaVu Sans lacks some Unicode case partners, including the counterpart of U+026A.
- `contour_count` (9). The DejaVu object replacement glyph U+FFFC has an atypical contour count. It is a layout placeholder.
- `family/vertical_metrics` (1). Vanadium retains separate line settings for its styles. The checker expects a single set across the family.
- `family/win_ascent_and_descent` (9). The Vanadium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `name/trailing_spaces` (1). Name ID 13 preserves the ending newline in the licence text. Family and style names have no trailing whitespace.
- `nested_components` (9). The DejaVu Sans outlines reuse composites inside other composites. These nested references are supported by the installed TrueType format.
- `opentype/STAT/ital_axis` (1). The static Vanadium faces use style names and selection bits for italic linking. They lack the STAT italic axis expected by this check.
- `opentype/glyf_non_transformed_duplicate_components` (4). The DejaVu composites reuse components at the same position. Duplicate references can add work for a rasterizer.
- `os2_metrics_match_hhea` (9). The separate typographic and horizontal header line settings preserve the spacing selected for Vanadium. Making them equal would change layout in applications that read one of the two tables.
- `smart_dropout` (9). The DejaVu Sans instructions lack the smart dropout settings requested for monochrome rasterization. Fine details may drop out at small sizes.
