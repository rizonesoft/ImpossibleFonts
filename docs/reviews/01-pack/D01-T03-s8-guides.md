# The guides read against their sources

Read on 2026-12-23 for D01 T03 §8. Four readers compared each claim about today with the named sources, the fonts and the catalogue. Every mismatch below was measured or looked up again before it was corrected.

| Guide | What was wrong | Now |
| --- | --- | --- |
| Ten family guides | The index is "in the parent `impossible-fonts` folder" | A link to the README at the root |
| Argon, Indium, Selenium UI | Names of rule files that do not exist | The files in `substitution/` |
| Argon Rounded | Four Argon fonts in `source/argon/` | The rebuild makes them, only the licence is there |
| Barium | 38 new characters, old check file, 34 to 59 narrowed glyphs | Greek and Cyrillic apart, the width audit, 34 to 100 |
| Bismuth | Counts of BDF given for TTF and WOFF2 | One fewer there: 832, 1,313 and 1,253 |
| Boron, Cerium | Capitals up to 290 and 300 units above the limit | 470 and 420, measured in all four styles |
| Boron, Cerium, Cesium | All new characters are in the Windows font | Some of them are |
| Indium | Selenium UI is Latin only, 108 and 83 characters outside the box | Greek and Cyrillic too, 134 and 109 |
| Iodine (source) | Drawings of Fluent UI | Impossible Symbols, with Fluent UI for scale and refusals |
| Manganese Math | The npm package `stix-fonts` | `@expo-google-fonts/stix-two-math` 0.4.0 |
| Neodymium | MingLiU_HKSCS goes to the HK face, JP features not named | It goes to Mono HK, and the four features |
| Rhodium Web (specimen) | A script in its own source folder | The one of Tungsten Dings |
| Vanadium | ExtraLight has no Arabic | It has U+066D and U+0674 |
| `README.md` | One base for two symbol families, no browsers for the tests | Other Noto fonts too, and the command |
| `CONTRIBUTING.md` | Installs one browser of three | All three |
| `docs/collection/CONVENTIONS.md` | Reads as the rules of today | Marked as the brief of 15 December |
| `docs/collection/README.md` | 20 families keep all widths | Points to the measured widths |
| `docs/limits.md` | Remove the last four rules | The four `prefer` rules, a fifth rule follows them |
| `docs/private-metrics.md` | All maps in one folder | The Adobe map is with Sulfur Symbol |
| `docs/rebuild.md` | A command without its action, the job limits, the notes in the fingerprint, a recipe that cannot publish | Corrected, and the recipe replaced |
| `docs/site.md` | Four kinds of files, two hosts, one issue, the marker of a tile, the sample of Francium | Corrected |

The other guides of the 106 had no mismatch. The numbers in the four symbol tables were compared by a script with the fonts and the tables that they come from.
