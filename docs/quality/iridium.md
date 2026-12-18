# Iridium 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Iridium | Family | 9 | 3 | 0 | 0 | 0 |
| Iridium-Regular.ttf#0 | PASS | 66 | 35 | 3 | 7 | 4 |

## Findings

- `case_mapping` (1). The repertoire from Anton lacks some Unicode case partners, including the counterpart of U+03A3.
- `family/win_ascent_and_descent` (1). The Iridium Windows line box does not coincide with the extreme ink bounds across all styles. Applications that clip at this box can cut off outlying marks.
- `os2_metrics_match_hhea` (1). The separate typographic and horizontal header line settings preserve the spacing selected for Iridium. Making them equal would change layout in applications that read one of the two tables.
- `smallcaps_before_ligatures` (1). The base orders small caps and ligatures differently from the recommended sequence. Combined feature use can affect substitutions.
