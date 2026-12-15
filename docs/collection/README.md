# Impossible OS system fonts 2.000

> As delivered on 15 December 2026 with version 2.000. In this repository a family folder such as `argon/` is `families/argon/`, the substitution files are in `substitution/`, and the family zips are not kept. The current overview is the [README](../../README.md).

Thirty-five system font families for Impossible OS by Rizonetech, named after chemical elements. Each is built from an open-source base (one, Molybdenum, is drawn from scratch) and stands in for a font that Windows apps and documents ask for. 20 keep the exact advance widths of the font they replace, so documents keep their line breaks; the table says how close the others come.

Index page with a tile for every family, live samples, a type tester and the substitution map: `site/index.html`. The `site/` folder is the whole website (index plus 35 specimen pages, no outside requests), ready for GitHub Pages; see `site/README.md`.

`ImpossibleOS-Fonts-2.000-repo.zip` holds the same collection laid out as a GitHub repository (fonts, docs, sources, the site in `docs/`, substitution files, changelog, licences and a release workflow). The 35 family zips for a GitHub release are in `ImpossibleOS-Fonts-2.000-release-assets.zip`, kept apart because one file may not exceed 500 MB here. `ImpossibleOS-Fonts-2.000.zip` is this folder without the family zips.

## The families

| # | Family | Replaces | Built from | Widths | Version | Licence | Folder | Specimen |
|---|---|---|---|---|---|---|---|---|
| 1 | Argon | Arial, Helvetica | Arimo | Width match | 1.100 | OFL 1.1 | `argon/` | `site/argon/` |
| 2 | Titanium | Times New Roman, Times | Tinos | Width match | 1.000 | OFL 1.1 | `titanium/` | `site/titanium/` |
| 3 | Cobalt Mono | Courier New, Courier | Cousine | Width match | 1.000 | OFL 1.1 | `cobalt-mono/` | `site/cobalt-mono/` |
| 4 | Tellurium Mono | Terminal fallback, console, default monospace | Cascadia Code | No match possible (Terminal is a bitmap font); Cascadia Code widths | 1.000 | OFL 1.1 | `tellurium-mono/` | `site/tellurium-mono/` |
| 5 | Carbon | Calibri | Carlito | Width match | 1.000 | OFL 1.1 | `carbon/` | `site/carbon/` |
| 6 | Calcium | Cambria | Caladea | Width match | 1.100 | OFL 1.1 | `calcium/` | `site/calcium/` |
| 7 | Germanium | Georgia | Gelasio | Width match | 1.100 | OFL 1.1 | `germanium/` | `site/germanium/` |
| 8 | Vanadium | Verdana | DejaVu Sans | Verdana: width and line-spacing match (4 styles). Tahoma now goes to Thallium | 1.100 | Bitstream Vera and Arev | `vanadium/` | `site/vanadium/` |
| 9 | Selenium UI | Segoe UI | Selawik | Width match | 1.100 | OFL 1.1 | `selenium-ui/` | `site/selenium-ui/` |
| 10 | Indium | Inter (and the default sans-serif) | Inter | Stands in for no Microsoft font; keeps Inter widths except I, l and some digits | 1.000 | OFL 1.1 | `indium/` | `site/indium/` |
| 11 | Nickel Mono | Consolas | Inconsolata | Width match | 1.000 | OFL 1.1 | `nickel-mono/` | `site/nickel-mono/` |
| 12 | Argon Narrow | Arial Narrow | Liberation Sans Narrow | Width match | 1.000 | GPL-2.0 with font exception | `argon-narrow/` | `site/argon-narrow/` |
| 13 | Platinum | Palatino Linotype, Palatino, Book Antiqua | TeX Gyre Pagella | Width match | 1.000 | GUST Font License | `platinum/` | `site/platinum/` |
| 14 | Gold | Garamond | EB Garamond | Line spacing only; EB Garamond widths (text set in Garamond rewraps) | 1.000 | OFL 1.1 | `gold/` | `site/gold/` |
| 15 | Cesium | Century Gothic | TeX Gyre Adventor | Line spacing, and widths for 98.8 to 99.7% of shared characters, Cyrillic included | 2.000 | GUST Font License | `cesium/` | `site/cesium/` |
| 16 | Copper | Comic Sans MS, Comic Sans | Comic Neue | Line spacing, and widths for about 97 to 98% of shared characters | 1.000 | OFL 1.1 | `copper/` | `site/copper/` |
| 17 | Manganese Math | Cambria Math | STIX Two Math | Line spacing and 40 of 56 math constants; STIX widths | 1.000 | OFL 1.1 | `manganese-math/` | `site/manganese-math/` |
| 18 | Iodine | Segoe Fluent Icons, Segoe MDL2 Assets | Fluent UI System Icons | Same 2048 unit icon box and line metrics | 1.000 | MIT | `iodine/` | `site/iodine/` |
| 19 | Neon | Segoe UI Emoji | Noto Color Emoji | Not a width match (Noto emoji advances) | 1.000 | OFL 1.1 | `neon/` | `site/neon/` |
| 20 | Neodymium | Microsoft YaHei, DengXian, JhengHei, Meiryo, Yu Gothic, Malgun Gothic, MS Gothic and 8 more CJK fonts | Noto Sans CJK | Not a width match outside ideographs, kana and hangul | 1.000 | OFL 1.1 | `neodymium/` | `site/neodymium/` |
| 21 | Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3 | Wingdings, Wingdings 2, Wingdings 3 | Noto Sans Symbols 2 and other Noto fonts | Width match | 1.000 | OFL 1.1 | `tungsten-dings/` | `site/tungsten-dings/` |
| 22 | Rhodium Web | Webdings | Noto Sans Symbols 2 and other Noto fonts | Width match | 1.000 | OFL 1.1 | `rhodium-web/` | `site/rhodium-web/` |
| 23 | Sulfur Symbol | Symbol | STIX Two Math | Width match | 1.000 | OFL 1.1 | `sulfur-symbol/` | `site/sulfur-symbol/` |
| 24 | Molybdenum | Marlett | None (all new drawings) | One em glyphs like Marlett; not measured against it | 1.000 | OFL 1.1 | `molybdenum/` | `site/molybdenum/` |
| 25 | Thallium | Tahoma | DejaVu Sans Condensed | Width match | 1.000 | Bitstream Vera and Arev | `thallium/` | `site/thallium/` |
| 26 | Terbium | Trebuchet MS | Fira Sans | Width match | 1.000 | OFL 1.1 | `terbium/` | `site/terbium/` |
| 27 | Lutetium Mono | Lucida Console | DejaVu Sans Mono | Width match | 1.000 | Bitstream Vera | `lutetium-mono/` | `site/lutetium-mono/` |
| 28 | Iridium | Impact | Anton | Width match | 1.000 | OFL 1.1 | `iridium/` | `site/iridium/` |
| 29 | Francium | Franklin Gothic Medium, Franklin Gothic Demi, Franklin Gothic Heavy, Franklin Gothic Medium Cond, Franklin Gothic Demi Cond | Libre Franklin | Width match per static style; variable keeps Libre Franklin widths | 1.000 | OFL 1.1 | `francium/` | `site/francium/` |
| 30 | Barium | Bahnschrift | Barlow | Width match | 1.000 | OFL 1.1 | `barium/` | `site/barium/` |
| 31 | Argon Rounded | Arial Rounded MT Bold | Argon 1.100 | Bold: width match (240 of 241); other weights keep Argon widths | 1.000 | OFL 1.1 | `argon-rounded/` | `site/argon-rounded/` |
| 32 | Boron | Bookman Old Style | TeX Gyre Bonum | Width match | 1.000 | GUST Font License | `boron/` | `site/boron/` |
| 33 | Cerium | Century Schoolbook | TeX Gyre Schola | Width match | 1.000 | GUST Font License | `cerium/` | `site/cerium/` |
| 34 | Silicon | Sitka (Small, Text, Subheading, Heading, Display, Banner) | Source Serif 4 | Line spacing only; Source Serif 4 widths (text rewraps 1 to 15%) | 1.000 | OFL 1.1 | `silicon/` | `site/silicon/` |
| 35 | Bismuth | Terminal (bitmap) | Terminus and X11 misc-fixed | Bitmap in Terminal's ten pixel cells, all 256 code page 437 characters | 1.000 | OFL 1.1 | `bismuth/` | `site/bismuth/` |

Each family folder holds `fonts/`, `docs/README.md` (what changed, how it was checked, known rough edges), `specimen/`, `source/`, `substitution/`, its licence file and its own zip `<Family>-<version>.zip`. Every family zip was rebuilt from its folder on 15 December 2026 with one top folder named `<Family>-<version>/`.

## Substitution files

| File | For | What it does |
|---|---|---|
| `45-impossible-os-fonts.conf` | Linux and BSD (fontconfig) | Maps every replaced name to its Impossible OS family (96 rules). The original font still wins where it is installed. Makes Indium the default sans-serif, Tellurium Mono the default monospace, Neon the default emoji font, and sends Chinese, Japanese and Korean text to the right Neodymium face. Terminal goes to Bismuth 8x12, then Tellurium Mono. |
| `impossible-os-font-substitutes.reg` | Windows (FontSubstitutes) | 79 entries for the same names, except Marlett and the Bismuth bitmap. Windows applies a substitute even when the original is installed, so import it only where the originals are absent (as on Impossible OS). Keeps "Terminal"="Tellurium Mono", and has commented-out lines that put Tellurium Mono in the classic console. |
| `optional-marlett-molybdenum.reg` | Windows, optional | "Marlett"="Molybdenum". Windows draws window buttons with Marlett, so import it only where Marlett is missing. |
| `optional-terminal-bismuth.reg` | Windows, optional | "Terminal"="Bismuth", in place of Tellurium Mono. Install `bismuth/fonts/fon/Bismuth.fon` first. Not yet tested on Windows. |

Each family folder also has its own snippets in `substitution/` (Nickel Mono, Argon Narrow, Thallium, Terbium and Lutetium Mono keep theirs in `config/`). Use either the collection files or the family snippets, not both.

Every fontconfig rule was checked with `fc-match` on 15 December 2026: all 89 replaced names resolve to the right family, and the language rules pick Neodymium SC, TC, HK, JP and KR for Chinese, Taiwanese, Hong Kong, Japanese and Korean text.

## Install

- **Linux and BSD:** copy the `.ttf` or `.otf` files to `~/.local/share/fonts/` (or `/usr/share/fonts/`), copy `45-impossible-os-fonts.conf` to `/etc/fonts/conf.d/`, then run `fc-cache -f`.
- **Windows:** install the `.ttf` files (Bismuth's `.fon` from `bismuth/fonts/fon/`). Then, only where the originals are absent, import `impossible-os-font-substitutes.reg` and sign out and back in.
- **macOS:** install the fonts in Font Book and choose them by name; macOS has no system-wide substitution table.
- **Desktop versus web:** install the static fonts on desktops and use the variable fonts or `.woff2` files on the web.

## Open points

These are waiting on a decision or a test. Each family's `docs/README.md` has its full list.

**Waiting on Derick:**
1. **Selenium UI italics:** whether to offer a wider italic option.
2. **Licence for scripts and docs:** no licence is set for the scripts, documentation, specimen pages and substitution files yet. MIT is common for font tooling.
3. **Uploaded Microsoft font files:** whether to archive the Microsoft font files uploaded for width measuring. They are not in any folder, zip or release here.
4. **Bismuth or Tellurium Mono for Terminal on Windows:** the main `.reg` keeps "Terminal"="Tellurium Mono"; `optional-terminal-bismuth.reg` switches it to Bismuth.
5. **Molybdenum:** slots x and y (right to left size grips) need a decision; 0x60 and other unlisted slots are left empty; OFL 1.1 was chosen for him.
6. **Name clashes kept, reported not renamed:** Argon (Monaspace Argon and others), Nickel (DJR), Platinum, Gold, Cesium (Hoefler&Co), Copper, Manganese (Comicraft), Neon, Tungsten (Hoefler&Co), Rhodium (Rhodium Libre), Terbium, Lutetium (near Lutetia), Iridium (Iridium LT), Boron (Typodermic), Silicon (near Silicone), Bismuth (URTD). Worth checking before any public release.
7. **Iodine:** whether to draw the 561 icons it doesn't cover yet. **Neodymium:** whether to add Thin, DemiLight, Medium and Black (about 80 MB more).

**Not yet tested:**
- Bismuth's `.fon` has never been installed on a real Windows PC, and whether the console lists it is untested.
- Sulfur Symbol and Manganese Math have not been tried in Word or Excel on Windows.
- fontbakery was not run on Terbium or Lutetium Mono (only the OpenType Sanitizer).

**Known gaps:**
- Francium has no Book style, because Franklin Gothic Book was not among the uploaded files, so nothing maps Franklin Gothic Book.
- Barium is built on Barlow, not the planned D-DIN, because the only D-DIN copy available reserved its names and had 231 characters.
- Calcium 1.100 now has Cambria's exact widths and line spacing in all four styles (it had Caladea's in 1.000, which differed for 430 of 611 characters).
- Silicon and Gold keep their bases' widths on purpose, so documents set in Sitka or Garamond rewrap.
- No Greek or Cyrillic in Calcium, Germanium, Selenium UI (Latin only), Iridium, Barium, Copper; no Cyrillic in Platinum, Boron, Cerium, Nickel Mono; no Greek in Francium.
- Argon's README names Helvetica Neue as an optional stand-in, but no rule maps it.

**Left as is from 1.100:**
- Line-gap handling (USE_TYPO_METRICS) is off on Carbon, Titanium, Vanadium and Germanium, as in the fonts they match.
- The variable fonts of Argon, Germanium and Tellurium Mono share family and PostScript names with their statics; Gold's variable fonts do too. Install either the statics or the variable fonts, not both. Neon's Regular and Bitmap builds also share a family name: install one.
- RZNT is not confirmed as registered with Microsoft. Registering it is optional.
- Weight names follow each original by design (Selenium UI says Semilight and Semibold; Vanadium and Thallium say Oblique).
- The font-check reports in some 1.000 families' docs predate the vendor ID change. The glyphs are identical.
- The fontconfig file sets no default serif.

## Licences

Twenty-six families are under the SIL Open Font License 1.1, with the base fonts' Reserved Font Names removed from every font name. The others: Vanadium and Thallium (Bitstream Vera and Arev licences), Lutetium Mono (Bitstream Vera), Platinum, Boron, Cerium and Cesium (GUST Font License), Argon Narrow (GPL-2.0 with the font exception) and Iodine (MIT). Each family folder carries its own licence file; `LICENSES.md` lists them all.

No Microsoft font file is part of any folder, zip or release. Width matching was measured from licensed copies, and only the resulting numbers were used.

Impossible OS fonts by Rizonetech.
