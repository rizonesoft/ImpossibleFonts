<!-- guide: sources="pack/about.json system/manifest.json tools/pack.py" digest=56376faa111cb73d603d2468 reviewed=2026-12-24 -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="identity/impossible-fonts/banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="identity/impossible-fonts/banner-light.png">
  <img alt="Impossible Fonts: the system font families of Impossible OS, built from open fonts. Beside the name, a periodic table whose tiles are each set in the family they name, with Selenium UI highlighted." src="identity/impossible-fonts/banner-light.png" width="100%">
</picture>

# Impossible Fonts

[![Pack](https://github.com/rizonesoft/ImpossibleFonts/actions/workflows/pack.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleFonts/actions/workflows/pack.yml)
[![Site](https://github.com/rizonesoft/ImpossibleFonts/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleFonts/actions/workflows/pages.yml)
[![Licences](https://img.shields.io/badge/fonts-open%20licences-1B6FE0)](LICENSES.md)
[![For Impossible OS](https://img.shields.io/badge/for-Impossible%20OS-1B6FE0)](https://github.com/rizonesoft/impossible-os)

The <!-- facts:families -->35<!-- /facts --> system font families of [Impossible OS](https://github.com/rizonesoft/impossible-os). Each one is built from an open font, improved, and named after a chemical element. Each stands in for a font that Windows programs and documents ask for, so a page keeps its look without a single proprietary file.

[See every family live](https://fonts.impossibleos.co/) · [Downloads](#downloads) · <!-- facts:family-markdown -->[Impossible OS](https://impossibleos.co/) · [Impossible SDK](https://sdk.impossibleos.co/) · [Impossible Brand](https://brand.impossibleos.co/) · [Impossible Icons](https://icons.impossibleos.co/) · [Impossible Cursors](https://cursors.impossibleos.co/) · [Impossible Wallpapers](https://wallpapers.impossibleos.co/) · [Impossible Sounds](https://sounds.impossibleos.co/) · [Impossible Iodine](https://iodine.impossibleos.co/) · [Calculator](https://calculator.impossibleos.co/) · [Minesweeper](https://minesweeper.impossibleos.co/) · [Screensavers](https://screensavers.impossibleos.co/)<!-- /facts --> · [Roadmap](todo/implementation-plan.md)

> [!NOTE]
> **Status:** the fonts are ready to use today. Impossible OS does not install them yet: it still ships Selawik and Cascadia Code.

## Why another font collection?

- **How closely do the widths match?** [<!-- facts:matches -->11<!-- /facts --> families match every shared advance across directly compared styles](docs/widths.md). Kerning, shaping and fallback can still change line breaks.
- **One complete set.** Interface, documents, code, maths, symbols, icons, emoji, Chinese, Japanese and Korean.
- **Open all the way down.** Every family carries its licence and its build scripts.
- **One pack, one identity.** Impossible OS pins one folder by commit, so a changed byte is noticed.

## Which families are there?

### Interface and system

| Family | Stands in for | Built from | Licence |
| --- | --- | --- | --- |
| [Selenium UI](families/selenium-ui/docs/README.md) | Segoe UI | Selawik, Noto Sans and Source Sans 3 | OFL-1.1 |
| [Iodine](families/iodine/docs/README.md) | Segoe Fluent Icons, Segoe MDL2 Assets | Impossible SDK | MIT |
| [Neon](families/neon/docs/README.md) | Segoe UI Emoji | Noto Color Emoji | OFL-1.1 |
| [Neodymium](families/neodymium/docs/README.md) | Microsoft YaHei and others | Noto Sans CJK | OFL-1.1 |
| [Molybdenum](families/molybdenum/docs/README.md) | Marlett | None (all new drawings) | OFL-1.1 |
| [Bismuth](families/bismuth/docs/README.md) | Terminal (bitmap) | Terminus and X11 misc-fixed | OFL-1.1 |

### Text and documents

| Family | Stands in for | Built from | Licence |
| --- | --- | --- | --- |
| [Argon](families/argon/docs/README.md) | Arial, Helvetica | Arimo | OFL-1.1 |
| [Titanium](families/titanium/docs/README.md) | Times New Roman, Times | Tinos | OFL-1.1 |
| [Cobalt Mono](families/cobalt-mono/docs/README.md) | Courier New, Courier | Cousine | OFL-1.1 |
| [Tellurium Mono](families/tellurium-mono/docs/README.md) | Terminal fallback and others | Cascadia Code | OFL-1.1 |
| [Carbon](families/carbon/docs/README.md) | Calibri | Carlito | OFL-1.1 |
| [Calcium](families/calcium/docs/README.md) | Cambria | Caladea and Source Serif 4 | OFL-1.1 |
| [Germanium](families/germanium/docs/README.md) | Georgia | Gelasio and Source Serif 4 | OFL-1.1 |
| [Vanadium](families/vanadium/docs/README.md) | Verdana | DejaVu Sans | Bitstream-Vera |
| [Indium](families/indium/docs/README.md) | Inter (and the default sans-serif) | Inter | OFL-1.1 |
| [Nickel Mono](families/nickel-mono/docs/README.md) | Consolas | Inconsolata and Source Code Pro | OFL-1.1 |
| [Argon Narrow](families/argon-narrow/docs/README.md) | Arial Narrow | Liberation Sans Narrow | GPL-2.0-with-font-exception |
| [Platinum](families/platinum/docs/README.md) | Palatino Linotype and others | TeX Gyre Pagella and P052 | LPPL-1.3c |
| [Gold](families/gold/docs/README.md) | Garamond | EB Garamond | OFL-1.1 |
| [Cesium](families/cesium/docs/README.md) | Century Gothic | TeX Gyre Adventor | LPPL-1.3c |
| [Copper](families/copper/docs/README.md) | Comic Sans MS, Comic Sans | Comic Neue and Playpen Sans | OFL-1.1 |
| [Thallium](families/thallium/docs/README.md) | Tahoma | DejaVu Sans Condensed | Bitstream-Vera |
| [Terbium](families/terbium/docs/README.md) | Trebuchet MS | Fira Sans | OFL-1.1 |
| [Lutetium Mono](families/lutetium-mono/docs/README.md) | Lucida Console | DejaVu Sans Mono | Bitstream-Vera |
| [Iridium](families/iridium/docs/README.md) | Impact | Anton and Sofia Sans | OFL-1.1 |
| [Francium](families/francium/docs/README.md) | Franklin Gothic Book and more | Libre Franklin and Commissioner | OFL-1.1 |
| [Barium](families/barium/docs/README.md) | Bahnschrift | Barlow and Sofia Sans | OFL-1.1 |
| [Argon Rounded](families/argon-rounded/docs/README.md) | Arial Rounded MT Bold | Argon 1.101 | OFL-1.1 |
| [Boron](families/boron/docs/README.md) | Bookman Old Style | TeX Gyre Bonum and URW Bookman | LPPL-1.3c |
| [Cerium](families/cerium/docs/README.md) | Century Schoolbook | TeX Gyre Schola and C059 | LPPL-1.3c |
| [Silicon](families/silicon/docs/README.md) | Sitka (Small, Text, Subheading, Heading, Display and Banner) | Source Serif 4 | OFL-1.1 |

### Maths and symbols

| Family | Stands in for | Built from | Licence |
| --- | --- | --- | --- |
| [Manganese Math](families/manganese-math/docs/README.md) | Cambria Math | STIX Two Math | OFL-1.1 |
| [Tungsten Dings](families/tungsten-dings/docs/README.md) | Wingdings and others | Noto Sans Symbols 2 and other Noto fonts | OFL-1.1 |
| [Rhodium Web](families/rhodium-web/docs/README.md) | Webdings | Noto Sans Symbols 2 and other Noto fonts | OFL-1.1 |
| [Sulfur Symbol](families/sulfur-symbol/docs/README.md) | Symbol | STIX Two Math | OFL-1.1 |

## Downloads

These files come from the [latest release](https://github.com/rizonesoft/ImpossibleFonts/releases/latest). The preview may be newer. Check the version in the release notes or in the family's `docs/README.md` inside the ZIP.

- [Download the system collection (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/system.zip)
- [SHA256SUMS](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/SHA256SUMS)

### Individual families

Each family ZIP includes its fonts, licence files, documentation and substitution or configuration files.

- [Download Argon (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/argon.zip)
- [Download Argon Narrow (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/argon-narrow.zip)
- [Download Argon Rounded (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/argon-rounded.zip)
- [Download Barium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/barium.zip)
- [Download Bismuth (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/bismuth.zip)
- [Download Boron (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/boron.zip)
- [Download Calcium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/calcium.zip)
- [Download Carbon (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/carbon.zip)
- [Download Cerium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/cerium.zip)
- [Download Cesium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/cesium.zip)
- [Download Cobalt Mono (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/cobalt-mono.zip)
- [Download Copper (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/copper.zip)
- [Download Francium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/francium.zip)
- [Download Germanium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/germanium.zip)
- [Download Gold (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/gold.zip)
- [Download Indium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/indium.zip)
- [Download Iodine (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/iodine.zip)
- [Download Iridium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/iridium.zip)
- [Download Lutetium Mono (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/lutetium-mono.zip)
- [Download Manganese Math (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/manganese-math.zip)
- [Download Molybdenum (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/molybdenum.zip)
- [Download Neodymium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/neodymium.zip)
- [Download Neon (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/neon.zip)
- [Download Nickel Mono (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/nickel-mono.zip)
- [Download Platinum (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/platinum.zip)
- [Download Rhodium Web (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/rhodium-web.zip)
- [Download Selenium UI (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/selenium-ui.zip)
- [Download Silicon (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/silicon.zip)
- [Download Sulfur Symbol (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/sulfur-symbol.zip)
- [Download Tellurium Mono (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/tellurium-mono.zip)
- [Download Terbium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/terbium.zip)
- [Download Thallium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/thallium.zip)
- [Download Titanium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/titanium.zip)
- [Download Tungsten Dings (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/tungsten-dings.zip)
- [Download Vanadium (ZIP)](https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/vanadium.zip)

## How do I install them?

Extract the ZIP first. The system collection puts the desktop fonts directly in `system/`. In a family ZIP, `<slug>` is the folder named after the archive. Look in `<slug>/fonts/ttf/` for desktop fonts or `<slug>/fonts/otc/` for Neodymium collections.

| System | What to do |
| --- | --- |
| Windows | Select the desktop font files, right-click and choose Install |
| Linux | Copy the desktop fonts to `~/.local/share/fonts/` and run `fc-cache -f` |
| Web | Use the family ZIP and take WOFF2 files from `<slug>/fonts/woff2/` |

Substitution is optional. A family ZIP provides its own rules in `<slug>/substitution/` or `<slug>/config/`. The system collection includes `system/impossible-os-font-substitutes.reg`. Windows applies substitutions even when the original fonts are installed, so import the registry file only on systems without the originals.

The collection-wide Linux configuration is in the repository only. Copy [substitution/45-impossible-os-fonts.conf](substitution/45-impossible-os-fonts.conf) to `/etc/fonts/conf.d/` if you need those substitutions.

## How does Impossible OS use this repository?

`system/` holds exactly what belongs in `C:\Impossible\Fonts`: <!-- facts:files -->264<!-- /facts --> font files, their licences, the substitution list and `manifest.json`, which names every face, its hash and the default for each job. Impossible OS imports that folder at a pinned commit. `python3 tools/os_sync.py status` compares the two repositories, and a daily check turns red when the copy in the OS is not what its pin says.

Managing fonts (the catalog, the Fonts folder, the viewer and the Settings page) is part of Impossible OS itself, as it is in Windows.

## What is here?

| Path | Holds |
| --- | --- |
| [`families/`](families/) | One folder per family: fonts, build scripts, docs, specimen and licence |
| [`system/`](system/) | The generated pack that Impossible OS installs; never edited by hand |
| [`pack/families.json`](pack/families.json) | The catalogue the pack is built from |
| [`substitution/`](substitution/) | Which family stands in for which font, for Windows and for Linux |
| [`site/`](site/) | The specimen website |
| [`docs/`](docs/) | Working rules, and [the collection's own notes](docs/collection/README.md) |
| [`identity/`](identity/impossible-fonts/) | This repository's icon, banners and social preview |
| [`tools/`](tools/) | `pack.py` builds and checks the pack; `os_sync.py` compares it with the OS |

## How do I change a font?

Change the family's build source, rebuild the font, then rebuild the pack. The checks need Python 3.12 or newer, [uv](https://docs.astral.sh/uv/) and three browsers, which the first command installs:

```sh
uv run --no-project --with-requirements tools/requirements.txt python -m playwright install --only-shell chromium firefox webkit
uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py build
uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests
```

To check Molybdenum against its released TTF and WOFF2 on Linux or WSL, run `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py molybdenum`. The runner uses uv to load the pinned Python 3.13 environment, stages a fresh copy under `build/rebuild/molybdenum/` and reports the differing tables or `equal`. The released fonts stay untouched.

See [rebuilding measured families](docs/rebuild.md) for the 25 measured recipes, Indium and Bismuth, their inputs and comparisons against v2.004 through v2.007. The Linux integration tests require bubblewrap and uv. Tests use open fixtures and need no Windows fonts.

The runner accepts several family slugs or `--all`. Every family has build commands. Argon Narrow and Bismuth also need the verified FontForge runtime described in the rebuild guide. Input hashes live in `pack/bases.json`. If a cached input fails verification, move the named file out of `build/bases/` and retry. A concurrent rebuild must finish before another can take the lock.

Verify the [width ledger](docs/widths.md) with `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` on the licensed host. Follow the [private measurement instructions](docs/private-metrics.md) to select a snapshot and retire it after the last dependent build.

In Claude Code, Codex or Antigravity the `font-family-builder` skill carries the whole method: licences, metrics, names, specimens and checks.

## Licence

Each family keeps its own open licence, listed in [LICENSES.md](LICENSES.md). The tools, documentation and website are GPL-3.0-only, see [LICENSE](LICENSE). Arial, Segoe UI and the other replaced names belong to their owners and are used only to say what each family stands in for.
