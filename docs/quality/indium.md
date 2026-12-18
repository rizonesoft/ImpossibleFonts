# Indium 1.000

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Indium | Family | 9 | 2 | 0 | 0 | 1 |
| Indium-Black.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-BlackItalic.ttf#0 | PASS | 72 | 34 | 3 | 4 | 2 |
| Indium-Bold.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-BoldItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-ExtraBold.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-ExtraBoldItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-ExtraLight.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-ExtraLightItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-Italic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-Light.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-LightItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-Medium.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-MediumItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-Regular.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| Indium-SemiBold.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| Indium-SemiBoldItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium-Thin.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| Indium-ThinItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| Indium Display | Family | 9 | 2 | 0 | 0 | 1 |
| IndiumDisplay-Black.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-BlackItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| IndiumDisplay-Bold.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-BoldItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| IndiumDisplay-ExtraBold.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-ExtraBoldItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| IndiumDisplay-ExtraLight.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-ExtraLightItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| IndiumDisplay-Italic.ttf#0 | PASS | 72 | 34 | 3 | 4 | 2 |
| IndiumDisplay-Light.ttf#0 | PASS | 70 | 35 | 3 | 5 | 2 |
| IndiumDisplay-LightItalic.ttf#0 | PASS | 72 | 34 | 3 | 4 | 2 |
| IndiumDisplay-Medium.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-MediumItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| IndiumDisplay-Regular.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-SemiBold.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-SemiBoldItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |
| IndiumDisplay-Thin.ttf#0 | PASS | 71 | 35 | 3 | 4 | 2 |
| IndiumDisplay-ThinItalic.ttf#0 | PASS | 71 | 34 | 3 | 5 | 2 |

## Findings

- `base_has_width` (36). The Inter design retains zero-advance characters classified as bases by this check, including U+0488.
- `case_mapping` (36). The repertoire from Inter lacks some Unicode case partners, including the counterpart of U+01C6.
- `opentype/family/underline_thickness` (2). Underline thickness varies across the Inter styles. A single family value would change stroke weight in underlined text.
