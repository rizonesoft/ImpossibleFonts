# Cobalt Mono 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Cobalt Mono | Family | 8 | 2 | 0 | 0 | 2 |
| CobaltMono-Bold.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| CobaltMono-BoldItalic.ttf#0 | PASS | 65 | 36 | 3 | 8 | 3 |
| CobaltMono-Italic.ttf#0 | PASS | 65 | 36 | 3 | 8 | 3 |
| CobaltMono-Regular.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |

## Findings

- `base_has_width` (4). The Cousine design retains zero-advance characters classified as bases by this check, including U+0374.
- `case_mapping` (4). The repertoire from Cousine lacks some Unicode case partners, including the counterpart of U+0265.
- `family/win_ascent_and_descent` (4). The Cobalt Mono Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/STAT/ital_axis` (1). The static Cobalt Mono faces use style names and selection bits for italic linking. They lack the STAT italic axis expected by this check.
- `opentype/family/underline_thickness` (1). Underline thickness varies across the Cousine styles. A single family value would change stroke weight in underlined text.
