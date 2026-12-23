<!-- guide: sources=".claude/skills/font-family-builder/SKILL.md" digest=815ec4cb reviewed=2026-12-23 -->
# Impossible OS font collection: shared conventions (Dec 15, set by the main chat)

> The build brief of 15 December 2026, kept as a record. Folders, versions and bases have changed since. The current overview is the [README](../../README.md).

Derick asked (Dec 15) for the full Impossible OS system font set, built on open-source bases,
"real improvements", "hand check everything", "full docs and specimens for each".
Theme: chemical element names (Derick chose to keep this theme).

| Family          | Replaces / maps from      | Base                | Build thread group |
|-----------------|---------------------------|---------------------|--------------------|
| Argon           | Arial                     | Arimo               | sans               |
| Vanadium        | Verdana                   | DejaVu Sans         | sans               |
| Titanium        | Times New Roman           | Tinos               | serif              |
| Germanium       | Georgia                   | Gelasio             | serif              |
| Cobalt Mono     | Courier New               | Cousine             | mono               |
| Tellurium Mono  | Terminal / console        | Cascadia Code       | mono               |
| Carbon          | Calibri                   | Carlito             | document           |
| Calcium         | Cambria                   | Caladea             | document           |
| Selenium UI     | Segoe UI                  | Selawik (0.100 build in /mnt/project-files/selenium-font/) | ui |
| Indium          | (new interface font)      | Inter               | ui                 |

## Rules for every family
- Output folder: /mnt/project-files/impossible-fonts/<family-slug>/ (e.g. argon/, cobalt-mono/).
  Inside: fonts/ttf, fonts/variable (if built), fonts/woff2, docs/, specimen/, source/ (build scripts), LICENSE files, and a zip <Family>-<version>.zip.
- Version: 1.000 for new families; Selenium UI continues from 0.100 to 1.000.
- Naming: exact family names above. Remove every Reserved Font Name / trademarked name of the base from all name-table entries and file names, as that base's licence requires. Keep the base's copyright and licence text; add "Modifications (c) 2026 Rizonetech / Impossible OS".
- Metric compatibility: where the base is metric-compatible with a Microsoft font (Arimo, Tinos, Cousine, Carlito, Caladea, Gelasio), advance widths of existing glyphs MUST stay identical, so documents keep their layout. Verify this with a script and state it in the docs. Improvements go where they don't break that.
- Weights/styles: at least what the base ships; keep standard style linking (Regular/Italic/Bold/Bold Italic) so apps' B/I buttons work.
- Hand check: render every glyph of every style to sheets and look at them; check sample text at 9-16 px and display sizes; run a validator (fontbakery and/or OTS) and fix errors. Record what was checked in docs.
- Docs (docs/README.md per family): what it replaces, the base and its licence, what improved vs the base (with before/after), glyph/language coverage, OpenType features, weights, metric-compatibility result, known rough edges, install steps, and the substitution rule.
- Substitution map: include a fontconfig alias snippet (binding="same", only when the original isn't installed) and the equivalent FontSubstitutes-style entry.
- Specimen: a private artifact page per family, showing the base and the new family side by side, glyph set, weights, sizes, and the improvements.
- Shared files may be edited by other threads; write only inside your own family folders.

## Wave 2 (Dec 15, 14:58 SAST): growing the collection to 33 families
Derick liked the 10 proposed families below and asked to grow the collection to 33 in total (23 new), "maybe include Wingdings, etc.".
Same rules as above. Version 1.000. Check the base's licence and RFNs, and search for existing fonts with the same name
(e.g. GitHub Monaspace has Argon/Neon/Xenon/Radon/Krypton); report any clash in docs and in your report instead of renaming on your own.

| Family          | Replaces / maps from        | Base (verify licence)            | Thread group   |
|-----------------|-----------------------------|----------------------------------|----------------|
| Nickel Mono     | Consolas                    | Inconsolata                      | w2-mono-narrow |
| Argon Narrow    | Arial Narrow                | Liberation Sans Narrow           | w2-mono-narrow |
| Platinum        | Palatino Linotype           | TeX Gyre Pagella                 | w2-serif       |
| Gold            | Garamond                    | EB Garamond                      | w2-serif       |
| Cesium          | Century Gothic              | TeX Gyre Adventor                | w2-display     |
| Copper          | Comic Sans MS               | Comic Neue                       | w2-display     |
| Manganese Math  | Cambria Math                | STIX Two Math                    | w2-math-icons  |
| Iodine          | Segoe Fluent Icons / MDL2   | Fluent UI System Icons (MIT)     | w2-math-icons  |
| Neon            | Segoe UI Emoji              | Noto Color Emoji                 | w2-emoji-cjk   |
| Neodymium       | CJK UI fonts (YaHei, Meiryo, Malgun) | Noto Sans CJK           | w2-emoji-cjk   |

Width matching applies only where the base is metric-compatible (Argon Narrow; Nickel Mono/Platinum only if a check shows it can be done without
harming the design; say what you did). Icon/emoji/symbol fonts: code-point mapping matters more than widths.
When a family is done, also add its specimen into site/ and its rules to the shared .conf/.reg only via your report (the main chat merges shared files).

## Wave 3 (Dec 15, 15:02 SAST): the last 13 families (Derick: "Build all 13")
Same rules as Wave 2. Symbol/dingbat fonts: the point is that each symbol sits at the same code point the Microsoft font uses
(symbol-encoded cmap, 0xF020-0xF0FF plus the 0x20-0xFF mirror), so old documents show the right symbol. Take the slot list only from
public documentation and Unicode's own Wingdings/Webdings mappings, never from Microsoft's font files. Draw new glyphs where no open base has one.

| Family          | Replaces / maps from            | Base (verify licence)                         | Thread group   |
|-----------------|---------------------------------|-----------------------------------------------|----------------|
| Tungsten Dings  | Wingdings, Wingdings 2, Wingdings 3 | Noto Sans Symbols / Symbols 2, OpenSymbol, new drawings | w3-dings |
| Rhodium Web     | Webdings                        | same sources as above                         | w3-dings       |
| Sulfur Symbol   | Symbol                          | STIX Two / OpenSymbol                         | w3-symbol-ui   |
| Molybdenum      | Marlett                         | new drawings / Fluent UI System Icons (MIT)   | w3-symbol-ui   |
| Thallium        | Tahoma                          | DejaVu Sans Condensed                         | w3-sans        |
| Terbium         | Trebuchet MS                    | Fira Sans                                     | w3-sans        |
| Lutetium Mono   | Lucida Console                  | DejaVu Sans Mono                              | w3-sans        |
| Iridium         | Impact                          | Anton                                         | w3-display     |
| Francium        | Franklin Gothic                 | Libre Franklin                                | w3-display     |
| Barium          | Bahnschrift                     | D-DIN                                         | w3-display     |
| Boron           | Bookman Old Style               | TeX Gyre Bonum                                | w3-serif       |
| Cerium          | Century Schoolbook              | TeX Gyre Schola                               | w3-serif       |
| Silicon         | Sitka                           | Source Serif 4                                | w3-serif       |

## Added Dec 15, 15:10 SAST: 34th family (Derick: "yes add rounded")
| Argon Rounded   | Arial Rounded MT Bold           | Nunito or M PLUS Rounded 1c (pick, verify licence) | w3-display |
Keep it visually related to Argon where sensible.

## Added Dec 15, 15:15 SAST: 35th family, Bismuth (bitmap stand-in for Terminal)
| Bismuth         | Terminal (raster .fon)          | Terminus (OFL)  | w3-bitmap |
Real bitmap strikes at Terminal's cell sizes, full CP437/OEM coverage incl. box drawing. Outputs: Windows .fon, .bdf/.pcf, Linux console .psf, and a pixel-outline TTF.
Derick's VGAOEM.FON / DOSAPP.FON: read cell sizes and which characters sit where only; never copy their bitmaps.

## Final packaging checklist (Derick, Dec 15 15:19 SAST: "remember all configurations, mappings, READMEs, pages, specimens, indexes, samples, sources, etc.")
Every new family must ship, inside its own folder and zip: fonts (ttf/otf, variable if built, woff2), source/ build scripts and inputs,
docs/README.md, LICENSE files, specimen/index.html with self-hosted fonts, sample text/images, its fontconfig snippet and .reg entry,
and for symbol/icon fonts the code-point mapping table (CSV + human-readable). The main chat then merges into the collection:
45-impossible-os-fonts.conf, impossible-os-font-substitutes.reg, README.md and CHANGELOG, site/ and docs/ index with all 35 specimens,
the collection zip, the repo zip (release-assets + workflow), and the collection index page.
