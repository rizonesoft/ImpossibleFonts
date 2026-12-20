# Tellurium Mono 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Tellurium Mono | Family | 10 | 2 | 0 | 0 | 0 |
| TelluriumMono-Bold.ttf#0 | PASS | 62 | 34 | 3 | 11 | 5 |
| TelluriumMono-BoldItalic.ttf#0 | PASS | 63 | 34 | 3 | 11 | 4 |
| TelluriumMono-ExtraLight.ttf#0 | PASS | 62 | 34 | 3 | 11 | 5 |
| TelluriumMono-ExtraLightItalic.ttf#0 | PASS | 63 | 34 | 3 | 11 | 4 |
| TelluriumMono-Italic.ttf#0 | PASS | 63 | 34 | 3 | 11 | 4 |
| TelluriumMono-Light.ttf#0 | PASS | 62 | 34 | 3 | 11 | 5 |
| TelluriumMono-LightItalic.ttf#0 | PASS | 63 | 34 | 3 | 11 | 4 |
| TelluriumMono-Regular.ttf#0 | PASS | 62 | 34 | 3 | 11 | 5 |
| TelluriumMono-SemiBold.ttf#0 | PASS | 62 | 34 | 3 | 11 | 5 |
| TelluriumMono-SemiBoldItalic.ttf#0 | PASS | 63 | 34 | 3 | 11 | 4 |

## Findings

- `arabic_high_hamza` (5). U+0674 is treated as a combining mark in the base, with a small outline. The checker expects a spacing high hamza.
- `case_mapping` (10). The repertoire from Cascadia Code lacks some Unicode case partners, including the counterpart of U+023A.
- `family/win_ascent_and_descent` (10). The Tellurium Mono Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `nested_components` (10). The Cascadia Code outlines reuse composites inside other composites. These nested references are supported by the installed TrueType format.
- `smart_dropout` (10). The Cascadia Code instructions lack the smart dropout settings requested for monochrome rasterization. Fine details may drop out at small sizes.
