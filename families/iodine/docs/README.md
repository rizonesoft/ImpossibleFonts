# Iodine 1.000

Iodine is the Impossible OS icon font. It stands in for **Segoe Fluent Icons** (Windows 11) and **Segoe MDL2
Assets** (Windows 10). Apps written for Windows draw their toolbar, menu and title-bar icons by asking one of
those fonts for a private-use code point, such as U+E713 for Settings or U+E8BB for Close. Iodine puts an
icon at the same code points, so those apps show a matching picture instead of an empty box.

- Version: 1.000 (15 December 2026).
- Base: **Fluent UI System Icons** by Microsoft, the open-source icon set, taken from the font files in the
  `@fluentui/react-icons` npm package 2.0.348 (`FluentSystemIcons-Regular.ttf` and `-Filled.ttf`).
- Licence: MIT (see `../LICENSE.txt`). Fluent UI System Icons is Copyright (c) 2020 Microsoft Corporation
  under the MIT License; that notice is kept in the font's copyright field and in LICENSE.txt, with
  "Modifications (c) 2026 Rizonetech / Impossible OS" added. MIT has no reserved names.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0),
  font revision 1.000.
- **No outlines come from Segoe Fluent Icons or Segoe MDL2 Assets.** Every Iodine icon is a Fluent UI System
  Icons drawing, sometimes mirrored or turned. From Microsoft's Segoe fonts only the list of filled code
  points, their names and their advance widths and icon size were read, and those files are not part of
  Iodine. The code point names come from Microsoft Learn's public pages for the two fonts.

## Styles

| Style | File |
|-------|------|
| Regular | `fonts/ttf/Iodine-Regular.ttf` (and `fonts/woff2/Iodine-Regular.woff2`) |

Icons come mostly from Fluent's 20-pixel Regular (outline) set; where Segoe's icon is solid (names ending
in Solid or Fill, such as SendFill), the Filled set is used.

## Metric compatibility: matches where it counts

Icon fonts are placed by code point, not by text width, so what matters is that each icon is the same box
and sits in the same place.

- Units per em 2048, every icon 2048 units wide: the same as Segoe Fluent Icons and Segoe MDL2 Assets for all
  but a handful of their icons (MDL2 has 34 wider icons at 3072 units, Segoe Fluent Icons 2 at 2560; Iodine
  draws those at 2048).
- Line metrics: ascent 2048, descent 0, line gap 0 (hhea and OS/2 typo), as in both Segoe fonts, so a
  button's icon sits at the same height.
- Icon size: Fluent icons are drawn on a 20-pixel grid with some padding, smaller than Segoe's. Iodine
  scales every icon by 1.25, which brings the typical icon to the same size as Segoe's (measured as the
  median ink size of Segoe's icons against Fluent's).
- Windows clipping heights are 2304 and 256 (Segoe: 2048 and 0), so the few icons that reach slightly
  past the em after scaling aren't cut off on Windows. Line spacing is unaffected.

## Coverage

Microsoft Learn documents 1,578 icon code points across the two fonts.

| | Documented | Filled in Iodine |
|---|---|---|
| Segoe Fluent Icons | 1,574 | 1,017 (65%) |
| Segoe MDL2 Assets | 1,386 | 904 (65%) |
| Both lists combined | 1,578 | **1,017 (64%)** |

The 1,017 filled code points use 605 different drawings (Segoe repeats many icons under several names).
How they were matched: 891 by a whole Fluent name, 95 by an exact renamed match, 25 by hand after review,
6 by name parts. 70 use a Fluent icon turned or mirrored so it faces the same way as Segoe's: 56 mirrored
(for example back arrows and right-handed keyboards), 11 turned a quarter (the vertical battery levels),
2 turned upside down (opening quote marks) and 1 flipped (down-shift key).

Full lists: `codepoints.csv` (every documented code point, both Segoe names, the Iodine glyph and the
Fluent icon it came from), `gaps.csv` (the 561 missing ones by group), `coverage.txt` (the counts) and
`iodine-map.json`.

### Gaps (561)

| Group | Code points |
|---|---|
| Other Windows-only icons (Streetside, kiosk hardware, Insider, Defender panels and similar) | 145 |
| Touch-keyboard and input method keys (Japanese, Chinese, Korean IME, accent keys) | 74 |
| Signal, Wi-Fi and SIM animation frames, VPN, DirectAccess | 64 |
| Printing: stapling, hole punching, duplex, margins, booklet | 60 |
| Device pictures (HoloLens, Kinect, dock, pen and touch states) | 45 |
| Handwriting panel and text editing (insert, join, split words) | 41 |
| Status overlays and badges | 33 |
| Phone dialer and call controls | 28 |
| Snap layouts and Task View | 18 |
| Media and playback variants | 14 |
| Controller buttons (A, B, X, Y, sticks, triggers) | 11 |
| Battery and charging variants | 10 |
| Quarter and three-quarter rating stars | 8 |
| Sparkle and Copilot icons | 7 |
| Calculator keys | 3 |

Most have no counterpart in Fluent UI System Icons, and drawing them new is a separate job. Four were
left empty on purpose after review, because the closest Fluent icon would mislead: RotationLock (U+E755),
Wheel (U+EE94), TrafficLight (U+EF31) and ConstructionCone (U+E98F).

Segoe Fluent Icons 1.56 also fills 459 code points below U+E700 that Microsoft doesn't document;
apps can't rely on them, so they aren't targeted.

## What Iodine adds over Fluent UI System Icons

Fluent UI System Icons is a set of named icons, each at its own code point in Fluent's own scheme, so a
Windows app asking for U+E713 gets nothing from it. Iodine's work is the mapping:

1. **Segoe code points.** Each of the 1,017 code points holds the Fluent icon that means the same thing,
   matched by name and then checked by eye against the name on review sheets (`checks/review/`).
2. **Hand corrections.** About 120 matches were fixed or added by hand after review: chevrons and
   page arrows, gripper bars, devices, signal bars (one bar in Segoe is the weakest signal, so it maps to
   Fluent's lowest bar icon), half stars that face the right way, checkboxes and radio buttons in their
   checked and filled forms, solid carets, and the vertical battery levels turned upright.
3. **Segoe's size and placement** (see Metric compatibility).
4. A **space** at U+0020 and U+00A0, as in the Segoe fonts.

## OpenType features

None. Icons are reached only by code point, as in Segoe Fluent Icons and Segoe MDL2 Assets. The glyph names
are Fluent's icon names (for example `Settings.regular`), so tools that show glyph names say what each is.

## How it was checked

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

- 561 documented code points are gaps (above). Apps show an empty box there, or another installed icon
  font's icon.
- Fluent's style is a little rounder and lighter than Segoe MDL2's, so on Windows 10-style apps the icons
  look like Windows 11's.
- Segoe's few wide icons (3072 and 2560 units) are drawn in a normal 2048 box.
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
  Iodine fills (1,025 names).

## Substitution rule

`../substitution/46-impossible-os-iodine.conf` (fontconfig) makes Iodine answer for "Segoe Fluent Icons" and
"Segoe MDL2 Assets" only when those fonts aren't installed (`binding="same"`, `accept`). Copy it to
`/etc/fonts/conf.d/` or `~/.config/fontconfig/conf.d/`.

On Windows the FontSubstitutes entries would be `"Segoe Fluent Icons"="Iodine"` and
`"Segoe MDL2 Assets"="Iodine"`. Windows applies a substitute even when the original is installed, so add
them only where those fonts aren't.

## Rebuilding

See `../source/README.md`. In short:

```
FLUENT_FONTS=path/to/fluent/fonts/ python3 -I source/build_iodine.py source/data/auto_map.json fonts/ttf/Iodine-Regular.ttf 1.25
python3 -I source/make_woff2.py fonts/ttf/Iodine-Regular.ttf fonts/woff2/Iodine-Regular.woff2
```

Rebuilding from the shipped scripts gives the same cmap and outlines as the released font. Needs fontTools.
