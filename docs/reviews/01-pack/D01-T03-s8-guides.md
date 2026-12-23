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

## Each guide

The 106 guides one by one, from commit cec89d3, which holds every correction of this reading. 28 were corrected. The 18 copies in `site/` are the specimen guides byte for byte since commit 1e70ab3.

| Guide | Result |
| --- | --- |
| `CONTRIBUTING.md` | corrected, 1 line |
| `README.md` | corrected, 4 lines |
| `SECURITY.md` | no mismatch |
| `docs/collection/CONVENTIONS.md` | corrected, 2 lines |
| `docs/collection/README.md` | corrected, 1 line |
| `docs/identity.md` | no mismatch |
| `docs/limits.md` | corrected, 1 line |
| `docs/manifest.md` | no mismatch |
| `docs/private-metrics.md` | corrected, 1 line |
| `docs/rebuild.md` | corrected, 16 lines |
| `docs/site.md` | corrected, 37 lines |
| `families/argon-narrow/docs/README.md` | no mismatch |
| `families/argon-narrow/source/README.md` | no mismatch |
| `families/argon-narrow/specimen/README.md` | no mismatch |
| `families/argon-rounded/docs/README.md` | corrected, 1 line |
| `families/argon-rounded/source/README.md` | no mismatch |
| `families/argon/docs/README.md` | corrected, 2 lines |
| `families/argon/source/README.md` | no mismatch |
| `families/barium/docs/README.md` | corrected, 4 lines |
| `families/barium/source/README.md` | no mismatch |
| `families/bismuth/docs/README.md` | corrected, 2 lines |
| `families/bismuth/docs/bismuth-cp437-mapping.md` | no mismatch |
| `families/bismuth/source/README.md` | no mismatch |
| `families/bismuth/specimen/README.md` | no mismatch |
| `families/boron/docs/README.md` | corrected, 2 lines |
| `families/boron/source/README.md` | no mismatch |
| `families/calcium/docs/README.md` | corrected, 1 line |
| `families/calcium/source/README.md` | no mismatch |
| `families/calcium/specimen/README.md` | no mismatch |
| `families/carbon/docs/README.md` | corrected, 1 line |
| `families/carbon/source/README.md` | no mismatch |
| `families/carbon/specimen/README.md` | no mismatch |
| `families/cerium/docs/README.md` | corrected, 2 lines |
| `families/cerium/source/README.md` | no mismatch |
| `families/cesium/docs/README.md` | corrected, 1 line |
| `families/cesium/source/README.md` | no mismatch |
| `families/cobalt-mono/docs/README.md` | corrected, 1 line |
| `families/cobalt-mono/source/README.md` | no mismatch |
| `families/cobalt-mono/specimen/README.md` | no mismatch |
| `families/copper/docs/README.md` | no mismatch |
| `families/copper/source/README.md` | no mismatch |
| `families/francium/docs/README.md` | no mismatch |
| `families/francium/source/README.md` | no mismatch |
| `families/germanium/docs/README.md` | corrected, 1 line |
| `families/germanium/source/README.md` | no mismatch |
| `families/gold/docs/README.md` | no mismatch |
| `families/gold/source/README.md` | no mismatch |
| `families/indium/docs/README.md` | corrected, 7 lines |
| `families/indium/source/README.md` | no mismatch |
| `families/indium/specimen/README.md` | no mismatch |
| `families/iodine/docs/README.md` | no mismatch |
| `families/iodine/source/README.md` | corrected, 1 line |
| `families/iodine/specimen/README.md` | no mismatch |
| `families/iridium/docs/README.md` | no mismatch |
| `families/iridium/source/README.md` | no mismatch |
| `families/lutetium-mono/docs/README.md` | no mismatch |
| `families/lutetium-mono/source/README.md` | no mismatch |
| `families/lutetium-mono/specimen/README.md` | no mismatch |
| `families/manganese-math/docs/README.md` | corrected, 2 lines |
| `families/manganese-math/source/README.md` | no mismatch |
| `families/manganese-math/specimen/README.md` | no mismatch |
| `families/molybdenum/docs/README.md` | no mismatch |
| `families/molybdenum/docs/molybdenum-mapping.md` | no mismatch |
| `families/molybdenum/source/README.md` | no mismatch |
| `families/molybdenum/specimen/README.md` | no mismatch |
| `families/neodymium/docs/README.md` | corrected, 3 lines |
| `families/neodymium/source/README.md` | no mismatch |
| `families/neon/docs/README.md` | no mismatch |
| `families/neon/source/README.md` | no mismatch |
| `families/nickel-mono/docs/README.md` | no mismatch |
| `families/nickel-mono/source/README.md` | no mismatch |
| `families/nickel-mono/specimen/README.md` | no mismatch |
| `families/platinum/docs/README.md` | no mismatch |
| `families/platinum/source/README.md` | no mismatch |
| `families/rhodium-web/docs/README.md` | no mismatch |
| `families/rhodium-web/docs/rhodium-web-mapping.md` | no mismatch |
| `families/rhodium-web/source/README.md` | no mismatch |
| `families/rhodium-web/specimen/README.md` | corrected, 1 line |
| `families/selenium-ui/docs/README.md` | corrected, 2 lines |
| `families/selenium-ui/source/README.md` | no mismatch |
| `families/selenium-ui/specimen/README.md` | no mismatch |
| `families/silicon/docs/README.md` | no mismatch |
| `families/silicon/source/README.md` | no mismatch |
| `families/sulfur-symbol/docs/README.md` | no mismatch |
| `families/sulfur-symbol/docs/sulfur-symbol-mapping.md` | no mismatch |
| `families/sulfur-symbol/source/README.md` | no mismatch |
| `families/sulfur-symbol/specimen/README.md` | no mismatch |
| `families/tellurium-mono/docs/README.md` | corrected, 1 line |
| `families/tellurium-mono/source/README.md` | no mismatch |
| `families/tellurium-mono/specimen/README.md` | no mismatch |
| `families/terbium/docs/README.md` | no mismatch |
| `families/terbium/source/README.md` | no mismatch |
| `families/terbium/specimen/README.md` | no mismatch |
| `families/thallium/docs/README.md` | no mismatch |
| `families/thallium/source/README.md` | no mismatch |
| `families/thallium/specimen/README.md` | no mismatch |
| `families/titanium/docs/README.md` | corrected, 1 line |
| `families/titanium/source/README.md` | no mismatch |
| `families/tungsten-dings/docs/README.md` | no mismatch |
| `families/tungsten-dings/docs/tungsten-dings-2-mapping.md` | no mismatch |
| `families/tungsten-dings/docs/tungsten-dings-3-mapping.md` | no mismatch |
| `families/tungsten-dings/docs/tungsten-dings-mapping.md` | no mismatch |
| `families/tungsten-dings/source/README.md` | no mismatch |
| `families/tungsten-dings/specimen/README.md` | no mismatch |
| `families/vanadium/docs/README.md` | corrected, 2 lines |
| `families/vanadium/source/README.md` | no mismatch |
