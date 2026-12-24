# Changelog

## 2.031 (24 December 2026)

- Germanium 1.106 has new drawings of the Greek letters Δ, π and μ, which did not fit the others. The micro sign µ and the increment sign ∆ are unchanged, and so are all advances, line metrics and other letters.

## 2.030 (24 December 2026)

- Calcium 1.103 and Germanium 1.105 keep their Greek and Cyrillic letters a little further apart where some pairs stood a few units closer than intended. The letters themselves, their advances, line metrics and all other text are unchanged.

## 2.029 (24 December 2026)

- Calcium 1.102 and Germanium 1.104 space their Greek and Cyrillic evenly. In the italics, letters with a tail such as р, у, б and Т stood too far from their neighbours and were too narrow. In upright Bulgarian text, т is no longer squeezed to half its width. Advances, line metrics and all other letters are unchanged.

## 2.028 (23 December 2026)

- Iodine 1.004 fills all 1,578 documented icons. The four that were empty, DoublePortrait, DoubleLandscape, SinglePortrait and SingleLandscape, have their own drawings. Home and three other house icons are wider, with a point at the top, so that they no longer look squashed. OverwriteWordsFill and PinyinIMELogo2 have small corrections.

## 2.027 (22 December 2026)

- Iodine 1.003 carries the complete set of Impossible Symbols. It fills 1,574 of the 1,578 documented icons, up from 1,021, all with an SDK drawing. 24 drawings were refused in review, drawn again and then approved. Four icons have no drawing yet.

## 2.026 (22 December 2026)

- Lutetium Mono 1.003 places every combining accent on its letter, digit or sign, in all four styles. Before, the obliques put it in the next cell, and so did the upright styles for letters such as Ж, Ω and ψ, for symbols and box drawing, and for underlines and ties. The letters i and j lose their dot under an accent. Characters, advances and spacing are unchanged, and no outline moves by more than one unit of 2048.
- Titanium is now the default for `serif` on Impossible OS.
- [Known limits](docs/limits.md) lists every limit of all 35 families on one page.
- The copyright line in the Nickel Mono fonts names Source Code Pro, and the pages of Barium and Francium state how many widths match.

## 2.025 (22 December 2026)

- Barium 1.002, Iridium 1.002 and Copper 1.002 add monotonic Greek and six Cyrillic alphabets, and Francium 1.003 adds monotonic Greek, in every style. Each new letter that the replaced font has is as wide as its letter there. The letters come from Sofia Sans, Playpen Sans and Commissioner. The earlier characters are unchanged. No native reader has reviewed the additions.

## 2.024 (22 December 2026)

- Cesium 2.002 applies its kerning, accent placement, capital spacing and figure features to Cyrillic text, and places the stress mark on Cyrillic vowels. Drawings and widths are unchanged. Kerned Cyrillic lines become shorter.

## 2.023 (22 December 2026)

- Platinum 1.002, Boron 1.002 and Cerium 1.002 add six Cyrillic alphabets, 96 letters at the widths of the fonts they replace, in all four styles. The letters come from P052, URW Bookman and C059, with their kerning. The earlier characters are unchanged. No native reader has reviewed the additions.

## 2.022 (22 December 2026)

- Nickel Mono 1.002 adds six Cyrillic alphabets, 96 letters on the one-cell grid, in all eight weights, their italics and both variable fonts. The 1,295 earlier characters are unchanged. No native reader has reviewed the additions.

## 2.021 (21 December 2026)

- Germanium 1.103 adds monotonic Greek and six Cyrillic alphabets across all eight styles and both variable fonts. No native reader has reviewed the additions.

## 2.020 (21 December 2026)

- Titanium 1.002 restores GDI style selection. Regular now shares its PANOSE family, serif and proportion values with the other three faces. The drawings and spacing are unchanged.

## 2.019 (20 December 2026)

- Francium 1.002 adds Book and Book Italic at weight 400. Franklin Gothic Book now maps to Francium Book. The existing ten faces retain their drawings and spacing. The catalogue previews Book.

## 2.018 (20 December 2026)

- Argon 1.102, Germanium 1.102, Gold 1.002, Tellurium Mono 1.001 and Neodymium 1.001 add Variable to each installed variable family name, after the region for Neodymium. Replace earlier variable files and update saved family and local() references. Static names, filenames and CSS aliases are unchanged.

- Calcium 1.101 adds monotonic Greek and six Cyrillic alphabets to all four styles. The original 624 advances and line metrics stay unchanged.

## 2.017 (18 December 2026)

- Terbium 1.002 requests integer pixel sizes for hinting and sets the Regular flag for each separately named upright weight.
- Tungsten Dings, Rhodium Web and Sulfur Symbol 1.002 register as Windows symbol fonts. Lutetium Mono 1.002 fills the empty modifier capital OU in Oblique. All advances stay unchanged.
- Bismuth 1.002 draws Cyrillic Ѝ and ѝ in the three eight-pixel Unicode sizes and removes redundant Macintosh names from the outlines. The CP437 drawings stay unchanged.

## 2.016 (18 December 2026)

- Iodine 1.002 imports 199 approved Impossible SDK symbols, including CalculatorBackspace at U+E94F. It fills four gaps and adds 13 legacy aliases. All other Fluent assignments and advances stay unchanged.

## 2.015 (18 December 2026)

- Selenium UI 1.104 adds drawn Latin italics, joins æ in Light Italic and centres both ordinal lines. Named advances are unchanged.

## 2.014 (18 December 2026)

- Molybdenum 1.001 registers as a Windows symbol font. Its 36 drawings match Marlett advances and ink bounds within one pixel at 13 and 16 px in Windows GDI. The check box and radio layers share aligned edges.

## 2.013 (17 December 2026)

- Selenium UI 1.103 adds Cyrillic for six languages and explicit tabular digits in all styles. The previous default advances and proportional figure widths remain unchanged at the named weights.

## 2.012 (17 December 2026)

- Terminal now maps to Bismuth in the shared Windows rules. Both GDI and a classic console matched every bitmap cell at 96 DPI. The separate optional Bismuth override is retired.

## 2.011 (17 December 2026)

- Selenium UI 1.102 adds monotonic Greek to all desktop and web styles. The 408 existing character advances remain unchanged at the named weights.

## 2.009 (16 December 2026)

- The [width report](docs/widths.md) compares desktop and web layouts for 145 direct styles and identifies unpaired and borrowed styles. Eleven families match all shared advances across directly compared styles.
- Corrected the substitution guidance, family guides and specimens. Only the registry comments change in the installed pack. Font files and substitution mappings are unchanged.

## 2.008 (16 December 2026)

- Argon Narrow and Bismuth 1.001 use isolated FontForge builds. Every family now has a rebuild command.
- Both families identify their designs without replacement names. Bismuth uses reproducible OTB metadata. The open drawings, advances and bitmap cells are unchanged.

## 2.007 (16 December 2026)

- Seven more families rebuild from verified open inputs. Indium reproduces unchanged.
- Tungsten Dings and Rhodium Web 1.001 share a single source. Centered drawings fit all 867 non-space slots, correcting 11 cell overflows while retaining advances.
- Manganese Math 1.001 corrects its typographic ascent. Lutetium Mono 1.001 fits the vertical bar in the Windows line box. Six families correct embedded descriptions and release identifiers, including Sulfur Symbol, Nickel Mono and Lutetium Mono 1.001.

## 2.006 (16 December 2026)

- Nine additional families now rebuild from pinned open sources and a private measurement selection. Calcium 1.100 reproduces the previous release.
- Germanium 1.101, Cesium 2.001 and Platinum, Boron, Cerium, Copper, Gold and Silicon 1.001 correct the embedded names and release identifiers. Drawings, spacing, shaping and coverage are unchanged.
- Updated the specimens, removed reference measurements from public reports and documented how to reproduce the comparisons.

## 2.005 (16 December 2026)

- Argon, Vanadium and Selenium UI 1.101 and Argon Rounded, Barium, Francium, Iridium, Terbium and Thallium 1.001 correct embedded names. All nine preserve their glyphs and advances.
- Selenium UI Semibold Italic uses its own measured line gap in the desktop and web fonts.
- The [isolated recipes](docs/rebuild.md) consume verified measurements in memory and build Argon before its four dependents. Comparison-only mode diagnoses an existing staged font without replacing it.

## 2.004 (16 December 2026)

- Iodine 1.001 fits the open Fluent drawings to the icon cell. All 1,019 mappings keep their advances, including the two spaces. This corrects 298 horizontal overruns.
- Iodine, Cobalt Mono and Titanium remove replacement font names from their name tables. Cobalt Mono and Titanium 1.001 retain their previous outlines and spacing.
- The rebuild tool now builds these three families plus Carbon, Tellurium Mono, Neon and Neodymium from pinned open inputs.

## 2.001 (15 December 2026)

- The collection moves into the Impossible Fonts repository: families in `families/`, the website in `site/`, and the installable pack in `system/`, built by `tools/pack.py`.
- Bismuth: the ten outline fonts were marked as restricted for embedding (fsType 4) although the Open Font License allows it. They now say installable (fsType 0), and so does the build script.
- Calcium: the vendor ID is RZNT, like every other family, instead of NONE.

## 2.000, 15 December 2026

**25 new families**, so the collection has 35:
- Nickel Mono 1.000 for Consolas (from Inconsolata)
- Argon Narrow 1.000 for Arial Narrow (from Liberation Sans Narrow)
- Platinum 1.000 for Palatino Linotype, Palatino, Book Antiqua (from TeX Gyre Pagella)
- Gold 1.000 for Garamond (from EB Garamond)
- Cesium 2.000 for Century Gothic (from TeX Gyre Adventor)
- Copper 1.000 for Comic Sans MS, Comic Sans (from Comic Neue)
- Manganese Math 1.000 for Cambria Math (from STIX Two Math)
- Iodine 1.000 for Segoe Fluent Icons, Segoe MDL2 Assets (from Fluent UI System Icons)
- Neon 1.000 for Segoe UI Emoji (from Noto Color Emoji)
- Neodymium 1.000 for Microsoft YaHei, DengXian, JhengHei, Meiryo, Yu Gothic, Malgun Gothic, MS Gothic and 8 more CJK fonts (from Noto Sans CJK)
- Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3 1.000 for Wingdings, Wingdings 2, Wingdings 3 (from Noto Sans Symbols 2 and other Noto fonts)
- Rhodium Web 1.000 for Webdings (from Noto Sans Symbols 2 and other Noto fonts)
- Sulfur Symbol 1.000 for Symbol (from STIX Two Math)
- Molybdenum 1.000 for Marlett (from None (all new drawings))
- Thallium 1.000 for Tahoma (from DejaVu Sans Condensed)
- Terbium 1.000 for Trebuchet MS (from Fira Sans)
- Lutetium Mono 1.000 for Lucida Console (from DejaVu Sans Mono)
- Iridium 1.000 for Impact (from Anton)
- Francium 1.000 for Franklin Gothic Medium, Franklin Gothic Demi, Franklin Gothic Heavy, Franklin Gothic Medium Cond, Franklin Gothic Demi Cond (from Libre Franklin)
- Barium 1.000 for Bahnschrift (from Barlow)
- Argon Rounded 1.000 for Arial Rounded MT Bold (from Argon 1.100)
- Boron 1.000 for Bookman Old Style (from TeX Gyre Bonum)
- Cerium 1.000 for Century Schoolbook (from TeX Gyre Schola)
- Silicon 1.000 for Sitka (Small, Text, Subheading, Heading, Display, Banner) (from Source Serif 4)
- Bismuth 1.000 for Terminal (bitmap) (from Terminus and X11 misc-fixed)

**Cesium 2.000**
- Rebuilt on TeX Gyre Adventor (GUST Font License) instead of URW Gothic (AGPL-3.0 with URW's font exception), so web and Office embedding are no longer a grey area. Cesium 1.000 is retired.
- Same letters as before (both come from URW's Gothic). Widths now match Century Gothic for 98.8 to 99.7% of the 652 characters they share (1.000: about 93.5%), with Century Gothic's line spacing.
- 240 characters added per style (Cyrillic, modern Greek accents, Venda, superscripts, subscripts, fractions, WGL4 box drawing and symbols). Adventor's default ligatures moved to `dlig`.
- New Cyrillic (94 letters per style, U+0400 to U+045F plus Ґ ґ): Adventor has none, and URW Gothic's could not be carried over, so it was drawn from Adventor's own Latin, small capitals, Greek and figures, at Century Gothic's widths, with kerning, accent anchors and capital spacing. Not yet reviewed by a native reader; no Bulgarian or Serbian local forms.

**Calcium 1.100**
- Same advance widths as Cambria in all four styles (Regular: all 611 shared characters, checked against Cambria 6.99; Bold, Italic and Bold Italic: 601 each, against Cambria 6.98), and Cambria's line spacing, at 2048 units per em.
- Default figures are tabular, as in Cambria, with `pnum` for proportional figures.
- Hinting is now automatic (ttfautohint), and a few symbols and spacing accents are narrower than Caladea drew them.

**Argon 1.100**
- Same advance widths and line spacing as Arial in all four styles, checked against Arial 7.07 itself.
- Name IDs 7 and 10 no longer carry Google's trademark line.

**Collection**
- `45-impossible-os-fonts.conf` covers all 35 families (96 rules), checked with `fc-match`. Chinese, Japanese and Korean text that asks for sans-serif now gets the right Neodymium face first; Neon is the default emoji font; Terminal goes to Bismuth 8x12, then Tellurium Mono.
- Tahoma now maps to Thallium, with Vanadium Condensed as the second choice (it was Vanadium Condensed alone).
- `impossible-os-font-substitutes.reg` has 79 entries. Two optional files are new: `optional-marlett-molybdenum.reg` and `optional-terminal-bismuth.reg`.
- Every family has its own substitution snippets now: fontconfig rules were added for the first eight families, and `.reg` files for the families that only had a text note.
- Every family zip was rebuilt from its folder with one top folder named `<Family>-<version>/`. This removed stale check images from five zips and gave seven zips the top folder they lacked. Argon Rounded's zip is now `ArgonRounded-1.000.zip` (was `Argon-Rounded-1.000.zip`), like the other two-word names.
- The website has all 35 families, with new groups for display, symbol and world fonts. The Argon specimen is the 1.100 page.

## 1.100, 15 December 2026

**Selenium UI 1.100**
- Advance widths match Segoe UI in all ten styles, so text set in Segoe UI keeps its line breaks. The variable fonts follow the statics.
- Line spacing (ascent, descent and line gap) matches Segoe UI.
- Some italic letters are slightly narrower than in 1.000, to match Segoe UI Italic.

**Vanadium 1.100**
- Advance widths match Verdana in the four styles (Regular, Bold, Oblique, Bold Oblique).
- Line spacing matches Verdana, so lines are taller than in 1.000.
- Vanadium Condensed is unchanged and is not a Tahoma width match.

**Germanium 1.100**
- Checked against Georgia: advance widths match in the four styles.
- Adds Medium (500) and SemiBold (600).
- Line spacing matches Georgia, so lines are about 10% shorter than in 1.000. USE_TYPO_METRICS is off, as in Georgia.

**Collection**
- The Titanium, Germanium, Carbon and Calcium specimens now serve their interface fonts (Inter, Outfit, Hanken Grotesk) themselves instead of loading them from Google Fonts, so no page makes an outside request.
- New website in `docs/`: the collection index and ten specimen pages, ready for GitHub Pages.
- `substitution/45-impossible-os-fonts.conf` and `substitution/impossible-os-font-substitutes.reg` updated for 1.100 (Selenium UI now listed as a width match).
- Release workflow and `tools/make-release-zips.sh` added.

## 1.000, 15 December 2026

First release of ten families: Argon (Arimo), Titanium (Tinos), Cobalt Mono (Cousine), Tellurium Mono (Cascadia Code), Carbon (Carlito), Calcium (Caladea), Germanium (Gelasio), Vanadium (DejaVu Sans), Selenium UI (Selawik) and Indium (Inter). Each with static, variable (where built) and web fonts, documentation, check reports, build scripts and a specimen page.

Consistency review the same day:
- Vendor ID set to RZNT in every font, including the unique-ID name.
- Tellurium Mono ExtraLight, Light and SemiBold set the Regular flag like their sibling weights.
- Indium's licence URL fields point to openfontlicense.org.
- Family READMEs given the same structure.
- Family zips rebuilt with one top folder each.
