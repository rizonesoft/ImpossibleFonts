# Lutetium Mono 1.003

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Lutetium Mono | Family | 9 | 2 | 0 | 0 | 1 |
| LutetiumMono-Bold.ttf#0 | PASS | 59 | 35 | 3 | 10 | 8 |
| LutetiumMono-BoldOblique.ttf#0 | PASS | 57 | 40 | 3 | 8 | 7 |
| LutetiumMono-Oblique.ttf#0 | PASS | 56 | 40 | 3 | 8 | 8 |
| LutetiumMono-Regular.ttf#0 | PASS | 59 | 35 | 3 | 10 | 8 |

## Findings

- `case_mapping` (4). The repertoire from DejaVu Sans Mono lacks some Unicode case partners, including the counterpart of U+01BF.
- `contour_count` (4). The DejaVu object replacement glyph U+FFFC has an atypical contour count. It is a layout placeholder.
- `family/win_ascent_and_descent` (4). The Lutetium Mono Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `name/trailing_spaces` (4). Name ID 13 preserves the ending newline in the licence text. Family and style names have no trailing whitespace.
- `nested_components` (4). The DejaVu Sans Mono outlines reuse composites inside other composites. These nested references are supported by the installed TrueType format.
- `opentype/STAT/ital_axis` (1). The static Lutetium Mono faces use style names and selection bits for italic linking. They lack the STAT italic axis expected by this check.
- `opentype/glyf_non_transformed_duplicate_components` (1). The DejaVu composites reuse components at the same position. Duplicate references can add work for a rasterizer.
- `os2_metrics_match_hhea` (4). The separate typographic and horizontal header line settings preserve the spacing selected for Lutetium Mono. Making them equal would change layout in applications that read one of the two tables.
- `smart_dropout` (4). The DejaVu Sans Mono instructions lack the smart dropout settings requested for monochrome rasterization. Fine details may drop out at small sizes.
- `transformed_components` (2). DejaVu Sans Mono uses transformed composite components. Legacy rasterizers can position these differently.
