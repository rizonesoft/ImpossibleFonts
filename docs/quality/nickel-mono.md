# Nickel Mono 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Nickel Mono | Family | 9 | 2 | 0 | 0 | 1 |
| NickelMono-Black.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-BlackItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-Bold.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-BoldItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-ExtraBold.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-ExtraBoldItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-ExtraLight.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-ExtraLightItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-Italic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-Light.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-LightItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-Medium.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-MediumItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |
| NickelMono-Regular.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-SemiBold.ttf#0 | PASS | 67 | 35 | 4 | 7 | 2 |
| NickelMono-SemiBoldItalic.ttf#0 | PASS | 68 | 34 | 4 | 7 | 2 |

## Findings

- `case_mapping` (16). The repertoire from Inconsolata lacks some Unicode case partners, including the counterpart of U+0198.
- `family/win_ascent_and_descent` (16). The Nickel Mono Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/family/underline_thickness` (1). Underline thickness varies across the Inconsolata styles. A single family value would change stroke weight in underlined text.
