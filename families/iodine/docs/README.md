# Iodine 1.002

[Current pack checks](../../../docs/quality/iodine.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Iodine is the Impossible OS icon font. It stands in for **Segoe Fluent Icons** (Windows 11) and **Segoe MDL2
Assets** (Windows 10). Apps written for Windows draw their toolbar, menu and title-bar icons by asking one of
those fonts for a private-use code point, such as U+E713 for Settings or U+E8BB for Close. Iodine puts an
icon at the same code points, so those apps show a matching picture instead of an empty box.

- Version: 1.002 (18 December 2026).
- Base: **Fluent UI System Icons** by Microsoft, the open-source icon set, taken from the font files in the
  `@fluentui/react-icons` npm package 2.0.348 (`FluentSystemIcons-Regular.ttf` and `-Filled.ttf`).
- Licence: MIT (see `../LICENSE.txt`). Fluent UI System Icons is Copyright (c) 2020 Microsoft Corporation
  under the MIT License; that notice is kept in the font's copyright field and in LICENSE.txt, with
  "Modifications (c) 2026 Rizonetech / Impossible OS" added. MIT has no reserved names.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0),
  font revision 1.002.
- Microsoft Learn supplies the documented Segoe code points and names. Approved drawings come from Impossible SDK (MIT, Copyright (c) 2026 Rizonesoft). Remaining drawings come from Fluent UI System Icons. Iodine sets an em advance for each icon and fits the open drawing to that cell, including after rotation and reflection. The build uses no Segoe font files or measurements.

## Styles

| Style | File |
|-------|------|
| Regular | `fonts/ttf/Iodine-Regular.ttf` (and `fonts/woff2/Iodine-Regular.woff2`) |

Icons come mostly from Fluent's 20-pixel Regular (outline) set; where Segoe's icon is solid (names ending
in Solid or Fill, such as SendFill), the Filled set is used.

## Icon spacing

Every icon advances one em. The builder measures control bounds in the open Fluent drawings, relative to the center of each source em. It uses the median span to keep small symbols in proportion and reduces the scale for larger drawings. Each Fluent side has at least half a pixel of clearance at 16 px. The left bearing follows the transformed outline.

Version 1.002 maps the SDK 20 px grid to one em and includes exact 20 ppem grayscale coverage for renderers that use embedded strikes. Other settings use the scalable outlines. CalculatorBackspace replaces only U+E94F. U+E750, U+E925, U+E926 and U+EB96 retain their Fluent drawing.

Version 1.001 keeps the existing 1,019 mappings, including two spaces. It fixes 298 horizontal overruns in version 1.000 and removes replacement names from the description. The icon map, advances, line spacing and substitution rules stay unchanged. The Windows clipping metrics now fit one em.

## Coverage

Microsoft Learn documents 1,578 icon code points across the two fonts.

| | Documented | Filled in Iodine |
|---|---|---|
| Segoe Fluent Icons | 1,574 | 1,021 (65%) |
| Segoe MDL2 Assets | 1,386 | 908 (66%) |
| Both lists combined | 1,578 | **1,021 (65%)** |

The 1,021 filled slots use 731 drawings. Impossible SDK supplies 199 assignments, including four previously empty slots. The other 822 retain Fluent drawings. Thirteen additional legacy aliases share approved glyphs outside the documented lists.

See `sources.csv` for every source and alias, `codepoints.csv` for the two documented name lists, `gaps.csv` for the missing slots, `coverage.txt` for the counts and `iodine-map.json` for the mapping.

### Gaps (557)

| Group | Code points |
|---|---|
| Other Windows-only icons (Streetside, kiosk hardware, Insider, Defender panels and similar) | 145 |
| Touch-keyboard and input method keys (Japanese, Chinese, Korean IME, accent keys) | 73 |
| Signal, Wi-Fi and SIM animation frames, VPN, DirectAccess | 64 |
| Printing: stapling, hole punching, duplex, margins, booklet | 60 |
| Device pictures (HoloLens, Kinect, dock, pen and touch states) | 45 |
| Handwriting panel and text editing (insert, join, split words) | 41 |
| Status overlays and badges | 32 |
| Phone dialer and call controls | 28 |
| Snap layouts and Task View | 18 |
| Media and playback variants | 12 |
| Controller buttons (A, B, X, Y, sticks, triggers) | 11 |
| Battery and charging variants | 10 |
| Quarter and three-quarter rating stars | 8 |
| Sparkle and Copilot icons | 7 |
| Calculator keys | 3 |

Most have no counterpart in Fluent UI System Icons, and drawing them new is a separate job. Four were
left empty on purpose after review, because the closest Fluent icon would mislead: RotationLock (U+E755),
Wheel (U+EE94), TrafficLight (U+EF31) and ConstructionCone (U+E98F).

## What Iodine adds over Fluent UI System Icons

Fluent UI System Icons is a set of named icons, each at its own code point in Fluent's own scheme, so a
Windows app asking for U+E713 gets nothing from it. Iodine's work is the mapping:

1. The mapping preserves the Segoe code points and keeps shared Fluent glyphs independent of SDK replacements.
2. **Hand corrections.** About 120 matches were fixed or added by hand after review: chevrons and
   page arrows, gripper bars, devices, signal bars (one bar in Segoe is the weakest signal, so it maps to
   Fluent's lowest bar icon), half stars that face the right way, checkboxes and radio buttons in their
   checked and filled forms, solid carets, and the vertical battery levels turned upright.
3. **Cell fit** using the open drawings (see Icon spacing).
4. A **space** at U+0020 and U+00A0, as in the Segoe fonts.

## OpenType features

None. Icons are reached only by code point, as in Segoe Fluent Icons and Segoe MDL2 Assets. The glyph names
use SDK and Fluent icon names (for example `sdk.Settings`), so tools that show glyph names say what each is.

## How it was checked

Version 1.001 passed OTS for both formats. FreeType placed all mapped icons inside their horizontal cells at 9 through 16 px and at 20, 24, 32 and 64 px. The following review history describes version 1.000.

- Every filled code point drawn on review sheets with its Segoe name and looked at (`checks/review/`,
  `review-01` to `-08` for the whole map and `changed-01`, `-02` for the hand corrections).
- Mirrored and turned icons checked at large size (half stars, battery levels, quotes).
- The specimen page rendered in WebKit with `iodine.css` classes and raw code points.
- OTS sanitiser: pass for the TTF and WOFF2 (`checks/ots.txt`).
- fontbakery universal profile against Fluent's own font: **0 FAIL, 3 WARN** against Fluent's **6 FAIL, 8 WARN**
  (`checks/fontbakery-summary.txt`). Fixed: no-break space added, Mac name records removed, smart dropout
  control added for small sizes, Windows clipping heights cover every icon, and the font is marked
  monospaced (every icon has the same width) with matching PANOSE values. The three warnings are expected
  for an icon font: the space is narrower than the icons (as in Segoe), a few overlapping points in
  Fluent's own drawings, and Fluent glyph names longer than 31 characters.

## Name clashes

Searched for existing fonts with the same name. No font called "Iodine" was found. There is a
font named **Safe Iodine**, which shares the word but not the name; it won't be confused in font menus.

## Known rough edges

- 557 documented code points are gaps (above). Apps show an empty box there, or another installed icon
  font's icon.
- Fluent's style is a little rounder and lighter than Segoe MDL2's, so on Windows 10-style apps the icons
  look like Windows 11's.
- Icons that show levels in steps (signal and Wi-Fi bars, battery) use Fluent's own steps, which are
  fewer than Segoe's in places, so neighbouring levels can share a picture.

## Specimen

`../specimen/index.html` (open from a local web server so the font loads): search every Segoe code point by
name, see what's filled and what's a gap. The same page is published as a private Claude page, linked from
`../specimen/README.md`.

## Install

- **Impossible OS and other Linux systems:** copy `Iodine-Regular.ttf` to `~/.local/share/fonts/` (or
  `/usr/share/fonts/`), run `fc-cache -f`, and add the substitution rule below.
- **Windows:** right-click `Iodine-Regular.ttf` and choose Install for all users.
- **Web:** link `iodine.css` (adjust the font path inside it) and write
  `<span class="iodine iodine-Settings" aria-hidden="true"></span>`, or set `font-family: Iodine` and use
  the code point (`&#xE713;`). The CSS has a class for every Segoe Fluent Icons and Segoe MDL2 name that
  Iodine fills (1,029 names).

## Substitution rule

`../substitution/46-impossible-os-iodine.conf` (fontconfig) makes Iodine answer for "Segoe Fluent Icons" and
"Segoe MDL2 Assets" only when those fonts aren't installed (`binding="same"`, `accept`). Copy it to
`/etc/fonts/conf.d/` or `~/.config/fontconfig/conf.d/`.

On Windows the FontSubstitutes entries would be `"Segoe Fluent Icons"="Iodine"` and
`"Segoe MDL2 Assets"="Iodine"`. Windows applies a substitute even when the original is installed, so add
them only where those fonts aren't.

## Rebuilding

From the repository root run `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine`. See `../source/README.md` for inputs and timing.
