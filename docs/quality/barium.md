# Barium 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Barium | Family | 9 | 3 | 0 | 0 | 0 |
| Barium-Bold.ttf#0 | PASS | 67 | 34 | 3 | 8 | 3 |
| Barium-BoldCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-BoldSemiCondensed.ttf#0 | PASS | 63 | 37 | 3 | 9 | 3 |
| Barium-Condensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-Light.ttf#0 | PASS | 67 | 34 | 3 | 8 | 3 |
| Barium-LightCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-LightSemiCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-Regular.ttf#0 | PASS | 67 | 34 | 3 | 8 | 3 |
| Barium-SemiBold.ttf#0 | PASS | 67 | 34 | 3 | 8 | 3 |
| Barium-SemiBoldCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-SemiBoldSemiCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-SemiCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |
| Barium-SemiLight.ttf#0 | PASS | 63 | 37 | 3 | 9 | 3 |
| Barium-SemiLightCondensed.ttf#0 | PASS | 63 | 37 | 3 | 9 | 3 |
| Barium-SemiLightSemiCondensed.ttf#0 | PASS | 64 | 37 | 3 | 8 | 3 |

## Findings

- `case_mapping` (15). The repertoire from Barlow lacks some Unicode case partners, including the counterpart of U+012D.
- `family/win_ascent_and_descent` (15). The Barium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `nested_components` (15). The Barlow outlines reuse composites inside other composites. These nested references are supported by the installed TrueType format.
