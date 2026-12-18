# Licences

Every font in this repository is under an open licence. No proprietary font file is included.

| What | Where | Licence | Licence text |
|---|---|---|---|
| Argon, Titanium, Cobalt Mono, Tellurium Mono, Carbon, Calcium, Germanium, Selenium UI, Indium, Nickel Mono, Gold, Copper, Manganese Math, Neon, Neodymium, Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3, Rhodium Web, Sulfur Symbol, Molybdenum, Terbium, Iridium, Francium, Barium, Argon Rounded, Silicon, Bismuth | `families/<family>/fonts/` | SIL Open Font License 1.1 | `OFL.txt` in the family folder |
| Vanadium, Thallium | `families/<family>/fonts/` | Bitstream Vera and Arev font licences, DejaVu changes public domain | `LICENSE` in the family folder |
| Argon Narrow | `families/<family>/fonts/` | GNU GPL 2.0 with the font embedding exception | `COPYING`, `License.txt` in the family folder |
| Platinum, Boron, Cerium, Cesium | `families/<family>/fonts/` | GUST Font License (LPPL 1.3c with the GUST naming request) | `GUST-FONT-LICENSE.txt`, `lppl.txt` in the family folder |
| Iodine | `families/<family>/fonts/` | MIT licence | `LICENSE.txt` in the family folder |
| Lutetium Mono | `families/<family>/fonts/` | Bitstream Vera font licence, DejaVu changes public domain | `LICENSE` in the family folder |
| The base fonts some specimens compare against, and interface fonts (Inter, Outfit, Hanken Grotesk and others) served to some specimens, unmodified | the specimen folders and `site/<family>/` | each under its own open licence, mostly SIL OFL 1.1 | next to the fonts, or the family's licence file, which keeps the base's copyright notice |
| The installed pack | `system/` | as for each family | `system/licences/<family>/` |
| The fonts on the collection index page | `site/assets/fonts/` | as for each family | `site/assets/fonts/licences/` |
| Scripts, documentation, specimen pages, substitution files and the website code | everywhere else | GNU GPL 3.0 only, as the rest of Impossible OS | `LICENSE` at the root |

## Notes on the licences that are not OFL

- **Argon Narrow (GPL-2.0 with the font exception):** documents that embed the font are not covered by the GPL. The build sources ship with the family because the GPL asks for them.
- **Platinum, Boron, Cerium, Cesium (GUST Font License):** a modified version should be renamed, which they are, and say what changed, which each family's `CHANGES-<Family>.txt` does. Embedding in documents and serving as web fonts are not limited.
- **Vanadium, Thallium, Lutetium Mono (Bitstream Vera and Arev):** modified fonts may not use the names Bitstream, Vera, Arev or DejaVu and may not be sold by themselves.
- Iodine uses Fluent UI System Icons (Copyright (c) 2020 Microsoft Corporation) and Impossible SDK (Copyright (c) 2026 Rizonesoft). Retain both MIT notices in [LICENSE.txt](families/iodine/LICENSE.txt).

## Reserved Font Names

The SIL Open Font License lets a font's authors reserve its name. A modified version may not use a Reserved Font Name. Every family in this collection has its own element name, and no base font's reserved name appears in any font or file name. The base fonts' copyright notices are kept, as each licence requires. Each family's `docs/README.md` explains how its licence was applied.

## Names of other fonts

Arial, Times New Roman, Calibri, Segoe UI, Wingdings, Comic Sans MS, Franklin Gothic, Sitka and the other names in the README are names of fonts owned by others, used here only to say what each family replaces. None of those fonts, or any file from them, is included. Width matching was measured against licensed copies on the build machine; only the resulting numbers informed the spacing.

Selenium UI combines Selawik (Copyright 2015 Microsoft Corporation, Reserved Font Name Selawik) and Greek drawings from Noto Sans (Copyright 2022 The Noto Project Authors, https://github.com/notofonts/latin-greek-cyrillic). Cyrillic drawings come from Source Sans 3. Copyright 2010-2020 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. All Rights Reserved. Source is a trademark of Adobe in the United States and/or other countries. All three sources use the [SIL Open Font License 1.1](families/selenium-ui/OFL.txt).
