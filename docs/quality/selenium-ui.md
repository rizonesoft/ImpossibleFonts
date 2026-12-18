# Selenium UI 1.104

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Selenium UI | Family | 9 | 2 | 0 | 0 | 1 |
| SeleniumUI-Bold.ttf#0 | PASS | 69 | 36 | 3 | 6 | 1 |
| SeleniumUI-BoldItalic.ttf#0 | PASS | 71 | 35 | 3 | 5 | 1 |
| SeleniumUI-Italic.ttf#0 | PASS | 71 | 35 | 3 | 5 | 1 |
| SeleniumUI-Light.ttf#0 | PASS | 70 | 36 | 3 | 5 | 1 |
| SeleniumUI-LightItalic.ttf#0 | PASS | 71 | 35 | 3 | 5 | 1 |
| SeleniumUI-Regular.ttf#0 | PASS | 69 | 36 | 3 | 6 | 1 |
| SeleniumUI-Semibold.ttf#0 | PASS | 66 | 39 | 3 | 6 | 1 |
| SeleniumUI-SemiboldItalic.ttf#0 | PASS | 67 | 39 | 3 | 5 | 1 |
| SeleniumUI-Semilight.ttf#0 | PASS | 66 | 39 | 3 | 6 | 1 |
| SeleniumUI-SemilightItalic.ttf#0 | PASS | 67 | 39 | 3 | 5 | 1 |

## Findings

- `family/vertical_metrics` (1). Selenium UI retains separate line settings for its styles. The checker expects a single set across the family.
- `os2_metrics_match_hhea` (10). The separate typographic and horizontal header line settings preserve the spacing selected for Selenium UI. Making them equal would change layout in applications that read one of the two tables.
