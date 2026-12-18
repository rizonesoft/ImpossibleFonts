# Terbium 1.002

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Terbium | Family | 9 | 2 | 0 | 0 | 1 |
| Terbium-Black.ttf#0 | PASS | 66 | 36 | 3 | 8 | 2 |
| Terbium-BlackItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| Terbium-Bold.ttf#0 | PASS | 67 | 36 | 3 | 7 | 2 |
| Terbium-BoldItalic.ttf#0 | PASS | 68 | 35 | 3 | 7 | 2 |
| Terbium-ExtraBold.ttf#0 | PASS | 66 | 36 | 3 | 8 | 2 |
| Terbium-ExtraBoldItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| Terbium-ExtraLight.ttf#0 | PASS | 65 | 36 | 3 | 8 | 3 |
| Terbium-ExtraLightItalic.ttf#0 | PASS | 67 | 35 | 3 | 7 | 3 |
| Terbium-Italic.ttf#0 | PASS | 69 | 35 | 3 | 6 | 2 |
| Terbium-Light.ttf#0 | PASS | 65 | 36 | 3 | 8 | 3 |
| Terbium-LightItalic.ttf#0 | PASS | 67 | 35 | 3 | 7 | 3 |
| Terbium-Medium.ttf#0 | PASS | 66 | 36 | 3 | 8 | 2 |
| Terbium-MediumItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| Terbium-Regular.ttf#0 | PASS | 66 | 36 | 3 | 8 | 2 |
| Terbium-SemiBold.ttf#0 | PASS | 66 | 36 | 3 | 8 | 2 |
| Terbium-SemiBoldItalic.ttf#0 | PASS | 67 | 35 | 3 | 8 | 2 |
| Terbium-Thin.ttf#0 | PASS | 66 | 36 | 3 | 7 | 3 |
| Terbium-ThinItalic.ttf#0 | PASS | 67 | 35 | 3 | 7 | 3 |

## Findings

- `family/win_ascent_and_descent` (18). The Terbium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `opentype/STAT/ital_axis` (1). The static Terbium faces use style names and selection bits for italic linking. They lack the STAT italic axis expected by this check.
- `os2_metrics_match_hhea` (18). The separate typographic and horizontal header line settings preserve the spacing selected for Terbium. Making them equal would change layout in applications that read one of the two tables.
- `whitespace_widths` (6). Space and no-break space have separate advances in the compatibility spacing. Equalizing them would change line lengths.
