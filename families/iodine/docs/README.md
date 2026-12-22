# Iodine 1.003

[Current pack checks](../../../docs/quality/iodine.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Iodine is the Impossible OS icon font. It stands in for **Segoe Fluent Icons** (Windows 11) and **Segoe MDL2
Assets** (Windows 10). Apps written for Windows draw their toolbar, menu and title-bar icons by asking one of
those fonts for a private-use code point, such as U+E713 for Settings or U+E8BB for Close. Iodine puts an
icon at the same code points, so those apps show a matching picture instead of an empty box.

- Version: 1.003 (22 December 2026).
- Base: **Impossible Symbols**, the icons of Impossible SDK (MIT, Copyright (c) 2026 Rizonesoft). Ten code points use **Fluent UI System Icons** by Microsoft, from the `@fluentui/react-icons` npm package 2.0.348.
- Licence: MIT (see `../LICENSE.txt`). Fluent UI System Icons is Copyright (c) 2020 Microsoft Corporation
  under the MIT License; that notice is kept in the font's copyright field and in LICENSE.txt, with
  "Modifications (c) 2026 Rizonetech / Impossible OS" added. MIT has no reserved names.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0),
  font revision 1.003.
- Microsoft Learn supplies the documented Segoe code points and names. Iodine sets an em advance for each icon and fits the open drawing to that cell. The build uses no Segoe font files or measurements.

## Styles

| Style | File |
|-------|------|
| Regular | `fonts/ttf/Iodine-Regular.ttf` (and `fonts/woff2/Iodine-Regular.woff2`) |

Every icon uses the Regular drawing for a 20 px grid. Icons whose Segoe name asks for a solid shape, such as SendFill, are drawn solid.

## Icon spacing

Every icon advances one em. The builder measures control bounds in the open Fluent drawings, relative to the center of each source em. It uses the median span to keep small symbols in proportion and reduces the scale for larger drawings. Each Fluent side has at least half a pixel of clearance at 16 px. The left bearing follows the transformed outline.

The SDK 20 px grid maps to one em and the font includes exact 20 ppem grayscale coverage for renderers that use embedded strikes. Other settings use the scalable outlines. CalculatorBackspace stands at U+E94F only. The four backspace keys U+E750, U+E925, U+E926 and U+EB96 have their own SDK drawings since version 1.003.

Version 1.001 keeps the existing 1,019 mappings, including two spaces. It fixes 298 horizontal overruns in version 1.000 and removes replacement names from the description. The icon map, advances, line spacing and substitution rules stay unchanged. The Windows clipping metrics now fit one em.

## Coverage

Microsoft Learn documents 1,578 icon code points across the two fonts.

| | Documented | Filled in Iodine |
|---|---|---|
| Segoe Fluent Icons | 1,574 | 1,560 (99%) |
| Segoe MDL2 Assets | 1,386 | 1,370 (99%) |
| Both lists combined | 1,578 | **1,560 (99%)** |

Version 1.002 filled 1,021 of them. Impossible SDK now supplies 1,550 assignments with 1,549 drawings: Windows lists DefenderApp at two code points. Ten more keep their Fluent drawing, because the SDK drawing for them went back for a clearer version. Thirteen additional legacy aliases share approved glyphs outside the documented lists.

See `sources.csv` for every source and alias, `codepoints.csv` for the two documented name lists, `gaps.csv` for the missing slots, `coverage.txt` for the counts and `iodine-map.json` for the mapping.

### Gaps (18)

| Why it is empty | Names |
|---|---|
| The drawing went back to Impossible SDK (14) | see `gaps.csv` |
| Impossible SDK has no drawing yet (4) | DoublePortrait, DoubleLandscape, SinglePortrait, SingleLandscape |

The 14 are PLAP, ConnectApp, SpatialVolume0, Dial8, Dial9, Dial13, Dial14, Lexicon, PowerButtonUpdate2, HWPScratchOut, OverwriteWordsFill, CopilotVoice and the two DuplexPortraitTwoSidedShortEdge pages. [The review](../../../docs/reviews/02-fonts/D02-T01-s10.md) gives the reason for each.

## What Iodine adds over its sources

The SDK draws the symbols for its own programs. Iodine makes them a font that Windows programs can ask for by Segoe code point:

1. Each approved drawing stands at the code points that Microsoft documents for its name.
2. Every new or changed drawing was judged on its own at 16 to 80 px, on light and dark, by a reviewer of another model family than the artist. 24 of 1,573 were sent back.
3. A **space** stands at U+0020 and U+00A0, as in the Segoe fonts.

## OpenType features

None. Icons are reached only by code point, as in Segoe Fluent Icons and Segoe MDL2 Assets. The glyph names
use SDK and Fluent icon names (for example `sdk.Settings`), so tools that show glyph names say what each is.

## How it was checked

Version 1.003 passed the coverage check at 20 px for every SDK drawing, in the desktop and web font: each pixel equals the SDK rendering. The [review sheets](../../../docs/reviews/02-fonts/iodine/) show every approved symbol at 16, 20, 32 and 48 px.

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

- 18 documented code points are gaps (above). Apps show an empty box there, or another installed icon
  font's icon.
- Ten icons still use Fluent's drawing, which is a little rounder than the rest: Dictionary, GotoToday, Component, PDF, MyNetwork, SkipForward30, TextEdit, StatusCircleSync, SpeedHigh2 and MicrophoneSolidBold. SkipBack10 already has its SDK drawing, so the two skip buttons of a player do not match yet.
- At 16 px the lines stay one pixel wide, so on Windows 10 style apps the icons look like Windows 11's.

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
  Iodine fills (1,568 names).

## Substitution rule

`../substitution/46-impossible-os-iodine.conf` (fontconfig) makes Iodine answer for "Segoe Fluent Icons" and
"Segoe MDL2 Assets" only when those fonts aren't installed (`binding="same"`, `accept`). Copy it to
`/etc/fonts/conf.d/` or `~/.config/fontconfig/conf.d/`.

On Windows the FontSubstitutes entries would be `"Segoe Fluent Icons"="Iodine"` and
`"Segoe MDL2 Assets"="Iodine"`. Windows applies a substitute even when the original is installed, so add
them only where those fonts aren't.

## Rebuilding

From the repository root run `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine`. See `../source/README.md` for inputs and timing.
