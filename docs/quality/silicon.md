# Silicon 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Silicon Banner | Family | 10 | 2 | 0 | 0 | 0 |
| SiliconBanner-Bold.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconBanner-BoldItalic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconBanner-Italic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconBanner-Regular.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconBanner-Semibold.ttf#0 | PASS | 64 | 38 | 3 | 8 | 2 |
| SiliconBanner-SemiboldItalic.ttf#0 | PASS | 62 | 39 | 3 | 9 | 2 |
| Silicon Display | Family | 10 | 2 | 0 | 0 | 0 |
| SiliconDisplay-Bold.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconDisplay-BoldItalic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconDisplay-Italic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconDisplay-Regular.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconDisplay-Semibold.ttf#0 | PASS | 64 | 38 | 3 | 8 | 2 |
| SiliconDisplay-SemiboldItalic.ttf#0 | PASS | 62 | 39 | 3 | 9 | 2 |
| Silicon Heading | Family | 10 | 2 | 0 | 0 | 0 |
| SiliconHeading-Bold.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconHeading-BoldItalic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconHeading-Italic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconHeading-Regular.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconHeading-Semibold.ttf#0 | PASS | 64 | 38 | 3 | 8 | 2 |
| SiliconHeading-SemiboldItalic.ttf#0 | PASS | 62 | 39 | 3 | 9 | 2 |
| Silicon Small | Family | 10 | 2 | 0 | 0 | 0 |
| SiliconSmall-Bold.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconSmall-BoldItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconSmall-Italic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconSmall-Regular.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconSmall-Semibold.ttf#0 | PASS | 64 | 38 | 3 | 8 | 2 |
| SiliconSmall-SemiboldItalic.ttf#0 | PASS | 63 | 39 | 3 | 8 | 2 |
| Silicon Subheading | Family | 10 | 2 | 0 | 0 | 0 |
| SiliconSubheading-Bold.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconSubheading-BoldItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconSubheading-Italic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconSubheading-Regular.ttf#0 | PASS | 68 | 35 | 3 | 7 | 2 |
| SiliconSubheading-Semibold.ttf#0 | PASS | 64 | 38 | 3 | 8 | 2 |
| SiliconSubheading-SemiboldItalic.ttf#0 | PASS | 63 | 39 | 3 | 8 | 2 |
| Silicon Text | Family | 10 | 2 | 0 | 0 | 0 |
| SiliconText-Bold.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconText-BoldItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconText-Italic.ttf#0 | PASS | 66 | 35 | 3 | 9 | 2 |
| SiliconText-Regular.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| SiliconText-Semibold.ttf#0 | PASS | 65 | 38 | 3 | 7 | 2 |
| SiliconText-SemiboldItalic.ttf#0 | PASS | 62 | 39 | 3 | 9 | 2 |

## Findings

- `case_mapping` (36). The repertoire from Source Serif 4 lacks some Unicode case partners, including the counterpart of U+03D7.
- `family/win_ascent_and_descent` (36). The Silicon Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
