<!-- guide: sources="pack/families.json system/manifest.json" digest=f9e00f8f340bb402 reviewed=2026-12-23 -->
# Impossible OS system fonts 2.000

> As delivered on 15 December 2026 with version 2.000. In this repository a family folder such as `argon/` is `families/argon/`, the substitution files are in `substitution/`, and the family zips are not kept. The current overview is the [README](../../README.md), and the [width audit](../widths.md) has the measured widths.

Thirty-five system font families for Impossible OS by Rizonetech, named after chemical elements. Each is built from an open-source base (one, Molybdenum, is drawn from scratch) and stands in for a font that Windows apps and documents ask for. 20 keep the exact advance widths of the font they replace, so documents keep their line breaks; the table says how close the others come.

Index page with a tile for every family, live samples, a type tester and the substitution map: `site/index.html`. The `site/` folder is the whole website (index plus 35 specimen pages, no outside requests), ready for GitHub Pages; see `site/README.md`.

`ImpossibleOS-Fonts-2.000-repo.zip` holds the same collection laid out as a GitHub repository (fonts, docs, sources, the site in `docs/`, substitution files, changelog, licences and a release workflow). The 35 family zips for a GitHub release are in `ImpossibleOS-Fonts-2.000-release-assets.zip`, kept apart because one file may not exceed 500 MB here. `ImpossibleOS-Fonts-2.000.zip` is this folder without the family zips.

## Current checks

All 35 families now have [installed pack reports](../rebuild.md#checking-the-installed-pack), including [Terbium](../quality/terbium.md), [Thallium](../quality/thallium.md) and [Lutetium Mono](../quality/lutetium-mono.md). The [width audit](../widths.md) supersedes the original width estimates below. Each current family guide links its report.

## The families

| # | Family | Replaces | Built from | Widths | Version | Licence |
|---|---|---|---|---|---|---|
| 1 | Argon | Arial, Helvetica | Arimo | Width match | 1.102 | OFL 1.1 |
| 2 | Titanium | Times New Roman, Times | Tinos | Width match | 1.002 | OFL 1.1 |
| 3 | Cobalt Mono | Courier New, Courier | Cousine | Width match | 1.001 | OFL 1.1 |
| 4 | Tellurium Mono | Console | Cascadia | Mono | 1.001 | OFL 1.1 |
| 5 | Carbon | Calibri | Carlito | Width match | 1.000 | OFL 1.1 |
| 6 | Calcium | Cambria | Caladea + Source Serif 4 | Width match | 1.101 | OFL 1.1 |
| 7 | Germanium | Georgia | Gelasio + Source Serif 4 | Partial | 1.103 | OFL 1.1 |
| 8 | Vanadium | Verdana | DejaVu Sans | Width match | 1.101 | Vera and Arev |
| 9 | Selenium UI | Segoe UI | Selawik + 2 | Partial | 1.104 | OFL 1.1 |
| 10 | Indium | Inter (and the default sans-serif) | Inter | Its own | 1.000 | OFL 1.1 |
| 11 | Nickel Mono | Consolas | Inconsolata + Source Code Pro | Partial | 1.002 | OFL 1.1 |
| 12 | Argon Narrow | Arial Narrow | Liberation Sans Narrow | Width match | 1.001 | GPL-2.0 (font exception) |
| 13 | Platinum | Palatino Linotype, Palatino, Book Antiqua | TeX Gyre Pagella + P052 | Width match | 1.002 | GUST |
| 14 | Gold | Garamond | EB Garamond | Line spacing only | 1.002 | OFL 1.1 |
| 15 | Cesium | Century Gothic | TeX Gyre Adventor | 98.8 to 99.7% | 2.002 | GUST |
| 16 | Copper | Comic Sans MS, Comic Sans | Comic Neue, Playpen Sans | 98 to 99% | 1.002 | OFL 1.1 |
| 17 | Manganese Math | Cambria Math | STIX Two Math | Line spacing only | 1.001 | OFL 1.1 |
| 18 | Iodine | Segoe Fluent Icons, MDL2 Assets | SDK, Fluent | 1 em | 1.003 | MIT |
| 19 | Neon | Segoe UI Emoji | Noto Color Emoji | Its own | 1.000 | OFL 1.1 |
| 20 | Neodymium | 15 CJK fonts | Noto Sans CJK | See below | 1.001 | OFL 1.1 |
| 21 | Tungsten Dings, 2 and 3 | Wingdings, 2 and 3 | Noto symbol fonts | Width match | 1.002 | OFL 1.1 |
| 22 | Rhodium Web | Webdings | Noto symbol fonts | Width match | 1.002 | OFL 1.1 |
| 23 | Sulfur Symbol | Symbol | STIX Two Math | Width match | 1.002 | OFL 1.1 |
| 24 | Molybdenum | Marlett | None (all new drawings) | 1 em | 1.001 | OFL 1.1 |
| 25 | Thallium | Tahoma | DejaVu Sans Condensed | Width match | 1.001 | Vera and Arev |
| 26 | Terbium | Trebuchet MS | Fira Sans | Width match | 1.002 | OFL 1.1 |
| 27 | Lutetium Mono | Lucida Console | DejaVu Sans Mono | Width match | 1.003 | Bitstream Vera |
| 28 | Iridium | Impact | Anton, Sofia Sans | Width match | 1.002 | OFL 1.1 |
| 29 | Francium | Franklin Gothic | Libre Franklin, Commissioner | Static match | 1.003 | OFL 1.1 |
| 30 | Barium | Bahnschrift | Barlow, Sofia Sans | Width match | 1.002 | OFL 1.1 |
| 31 | Argon Rounded | Arial Rounded MT Bold | Argon 1.101 | Bold matches | 1.001 | OFL 1.1 |
| 32 | Boron | Bookman Old Style | TeX Gyre Bonum + URW Bookman | Partial | 1.002 | GUST |
| 33 | Cerium | Century Schoolbook | TeX Gyre Schola + C059 | Partial | 1.002 | GUST |
| 34 | Silicon | Sitka | Source Serif 4 | Line spacing only | 1.001 | OFL 1.1 |
| 35 | Bismuth | Terminal | Terminus, misc-fixed | 10 cells, CP437 | 1.002 | OFL 1.1 |

- Vanadium matches the widths and line spacing of Verdana in four styles. Tahoma goes to Thallium.
- Indium stands in for no Microsoft font. It keeps the widths of Inter except for I, l and some digits.
- Cesium has the line spacing of Century Gothic, and the widths of 98.8 to 99.7% of the shared characters, Cyrillic included.
- Copper has the line spacing of Comic Sans MS, and the widths of 98 to 99% of the shared characters, Greek and Cyrillic included.
- Manganese Math has the line spacing and 40 of the 56 math constants of Cambria Math, with the widths of STIX.
- Neon keeps the emoji widths of Noto Color Emoji.
- Molybdenum fills one em with each picture, as Marlett does. It was not measured against Marlett.
- Argon Rounded Bold has 240 of 241 widths. The other weights keep the widths of Argon.
- Silicon stands in for Sitka Small, Text, Subheading, Heading, Display and Banner. It keeps the widths of Source Serif 4, so text rewraps by 1 to 15%.

A family folder has the name of the family in small letters with hyphens, such as `argon-narrow/`, and its specimen page is `site/argon-narrow/`. Tungsten Dings 2 and 3 share `tungsten-dings/`.

Each family folder holds `fonts/`, `docs/README.md` (what changed, how it was checked, known rough edges), `specimen/`, `source/`, `substitution/`, its licence file and its own zip `<Family>-<version>.zip`. Every family zip was rebuilt from its folder on 15 December 2026 with one top folder named `<Family>-<version>/`.

Gold keeps EB Garamond widths, so text set in Garamond rewraps. Neodymium covers Microsoft YaHei, DengXian, JhengHei, Meiryo, Yu Gothic, Malgun Gothic, MS Gothic and eight other CJK fonts. Widths outside ideographs, kana and hangul can differ.

## Substitution files

- `45-impossible-os-fonts.conf`, for Linux and BSD (fontconfig): Maps every replaced name to its Impossible OS family (98 rules). The original font still wins where it is installed. Makes Indium the default sans-serif, Titanium the default serif, Tellurium Mono the default monospace, Neon the default emoji font, and sends Chinese, Japanese and Korean text to the right Neodymium face. Terminal goes to Bismuth 8x12, then Tellurium Mono.
- `impossible-os-font-substitutes.reg`, for Windows: 80 entries including `"Terminal"="Bismuth"`. Marlett is separate.
- `optional-marlett-molybdenum.reg`, for Windows and optional: "Marlett"="Molybdenum". Windows draws window buttons with Marlett, so import it only where Marlett is missing.

Each family folder also has its own snippets in `substitution/` (Nickel Mono, Argon Narrow, Thallium, Terbium and Lutetium Mono keep theirs in `config/`). Use either the collection files or the family snippets, not both.

Every fontconfig rule was checked with `fc-match` on 15 December 2026: all 89 replaced names resolve to the right family, and the language rules pick Neodymium SC, TC, HK, JP and KR for Chinese, Taiwanese, Hong Kong, Japanese and Korean text.

## Install

- **Linux and BSD:** copy the `.ttf` or `.otf` files to `~/.local/share/fonts/` (or `/usr/share/fonts/`), copy `45-impossible-os-fonts.conf` to `/etc/fonts/conf.d/`, then run `fc-cache -f`.
- GDI and a classic Windows console matched all 2,560 Bismuth cells at 96 DPI in a temporary session. Choose the face directly in the console. Display scaling can change the selected strike.
- **Windows:** install the `.ttf` files (Bismuth's `.fon` from `bismuth/fonts/fon/`). Then, only where the originals are absent, import `impossible-os-font-substitutes.reg` and sign out and back in.
- **macOS:** install the fonts in Font Book and choose them by name; macOS has no system-wide substitution table.
- Impossible OS installs static fonts. Optional Argon Variable, Germanium Variable, Gold Variable, Tellurium Mono Variable and regional Neodymium Variable families can coexist with them. Replace previous variable files and update local references. Web URLs and CSS aliases are unchanged.

## Limits

[Limits](../limits.md) lists every known limit of the collection and each family, with the reason it stays.

## Licences

Twenty-six families are under the SIL Open Font License 1.1, with the base fonts' Reserved Font Names removed from every font name. The others: Vanadium and Thallium (Bitstream Vera and Arev licences), Lutetium Mono (Bitstream Vera), Platinum, Boron, Cerium and Cesium (GUST Font License), Argon Narrow (GPL-2.0 with the font exception) and Iodine (MIT). Each family folder carries its own licence file; `LICENSES.md` lists them all.

No Microsoft font file is part of any folder, zip or release. Width matching was measured from licensed copies, and only the resulting numbers were used.

Impossible OS fonts by Rizonetech.
