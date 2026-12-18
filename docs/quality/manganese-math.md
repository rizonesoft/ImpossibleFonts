# Manganese Math 1.001

FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.
See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).

| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |
| --- | --- | --- | --- | --- | --- | --- |
| Manganese Math | Family | 10 | 2 | 0 | 0 | 0 |
| ManganeseMath-Regular.ttf#0 | PASS | 63 | 37 | 4 | 8 | 3 |

## Findings

- `base_has_width` (1). The STIX Two Math design retains zero-advance characters classified as bases by this check, including U+20DD.
- `case_mapping` (1). The repertoire from STIX Two Math lacks some Unicode case partners, including the counterpart of U+0180.
- `os2_metrics_match_hhea` (1). The separate typographic and horizontal header line settings preserve the spacing selected for Manganese Math. Making them equal would change layout in applications that read one of the two tables.
