<!-- guide: sources="pack/families.json#families.molybdenum pack/bases.json#molybdenum families/molybdenum/source/build_molybdenum.py families/molybdenum/source/finish.py" digest=4d13561f4f53cda100c8c29269090f09 reviewed=2026-12-23 -->
# Molybdenum 1.001

[Current pack checks](../../../docs/quality/molybdenum.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Molybdenum is the Impossible OS stand-in for Microsoft's **Marlett**. Marlett is the small symbol font Windows and
older Windows programs use to draw parts of the interface: the minimise, maximise, restore and close buttons, scroll
and drop-down arrows, menu check marks and bullets, the layers of classic check boxes and radio buttons, and the size
grip in a window's corner. Programs (and Wine-style compatibility layers) ask for those by letter, such as "r" for
the close button. Molybdenum puts a matching picture in each of those slots.

| Style | File |
|-------|------|
| Regular | `fonts/ttf/Molybdenum-Regular.ttf` (and `fonts/woff2/Molybdenum-Regular.woff2`) |

- Version: 1.001 (18 December 2026).
- Base: none. **Every drawing is new**, built in `source/build_molybdenum.py` from rectangles, triangles, circles
  and strokes. Only the positioning check uses installed Marlett. No reference drawing or measurement file is a build input.
- Licence: SIL Open Font License 1.1 (`../OFL.txt`), copyright Rizonetech / Impossible OS, no Reserved Font Name.
  This matches the rest of the collection; it is the one licence choice in this family that was made for Derick
  rather than by him.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0).

## Where the slot list comes from

Microsoft documents only that Marlett draws window buttons, menu glyphs and radio buttons, not which letter is which.
The slot list here comes from the public table of Marlett's characters in Wikipedia's "Marlett" article, which gives
each slot and the nearest Unicode character. ReactOS's wiki has a similar list but could not be read from here.
The Windows check below also verifies both right-to-left grip slots.

## Metric compatibility with Marlett

Each glyph advances one em on a 2048-unit grid. The ascent is one em, with zero descent and line gap. On the tested Windows host, at both 13 and 16 px, the advance and all four visible edges of each of the 36 symbols matched Marlett within one pixel. The extra space is blank and advances one em. Marlett has no mapped space on this host.

From WSL run `python3 tools/windows_fonts.py molybdenum` with Windows Python 3.13 or newer available as python.exe. It loads the font privately and verifies both selected faces against their files. It compares monochrome GDI renders at the two sizes. In each face x is the horizontal reflection of o (light) and y reflects p (shadow). Windows draws distinct left and right grips through DrawFrameControl. Changing the selected font leaves that API's controls unchanged. Direct text in the same caption rectangles shows the two faces independently.

The check box uses a 15-unit grid and the radio rings use a 12-unit grid. Their shared edges stay together because the layers use common coordinates without independent stem snapping or dropout pixels. See the [assembled controls](../samples/molybdenum-controls.png).

Character map: the Windows symbol map at U+F0xx and the Mac map at 0x00 to 0xFF, with the symbol character set
flag, as Marlett has.

## Slots

36 symbols plus space. The full list is in `molybdenum-mapping.md` and `molybdenum-mapping.csv`.

| Keys | What they draw |
|---|---|
| 0 1 2 r s | Minimise, maximise, restore, close and help (?) buttons |
| 3 4 5 6 | Scroll arrows left, right, up, down (6 is also the drop-down arrow) |
| 7 8 9 w | Down arrow to a bar; small right, down and left arrows (submenu and menu arrows) |
| t u v | Spin button up and down; up-down arrow |
| a b | Menu check mark; check box check mark |
| c d e f g | Check box: inner frame (top-left, bottom-right), outer frame (top-left, bottom-right), face |
| j k l m n i h | Radio button: outer ring halves, inner ring halves, face, dot; small menu bullet |
| o p x y | Size grip, light and shadow lines; the same for right-to-left windows |
| q | Horizontal line |
| W | A window picture |

## What it adds or changes

- **W** is a plain window picture (a frame with a title bar). In Marlett this slot is the old Windows logo, which
  can't be copied, so Molybdenum draws a neutral window in its place.
- **s** (help) is a question mark drawn from a ring, a neck and a dot, in the same weight as the other buttons.

## OpenType features

None. Marlett has none.

## How it was checked

- Every slot rendered at 11 to 32 px, hinted, and looked at (`checks/review/molybdenum-slots.png`).
- Check boxes, radio buttons, caption buttons and the size grip assembled from their layers at 13, 16, 26 and
  44 px (`checks/review/molybdenum-controls.png`): the layers meet without gaps or overlaps.
- Hinted with ttfautohint 1.8.4 in symbol mode.
- OTS sanitiser: pass for TTF and WOFF2 (`checks/ots.txt`).
- fontbakery universal profile: `checks/fontbakery-summary.txt`.
- Rebuilt from `source/`: the new file is byte-for-byte the same.

## Name clashes

No font called "Molybdenum" was found. (Mark Molybdn is a type designer's name, not a font.)

## Known rough edges

- Other sizes, smoothing modes and Windows versions can rasterize these strokes differently. The two-size check covers placement. It does not require identical drawings.
- The neutral window at W deliberately differs from the original logo. Unlisted symbols have no mapping.

## Specimen

`../specimen/index.html` (open from a local web server so the fonts load). The same page is published as a private
Claude page, linked from `../specimen/README.md`. Sample text and pictures are in `../samples/`.

## Install

- **Impossible OS and other Linux systems:** copy `Molybdenum-Regular.ttf` to `~/.local/share/fonts/` (or
  `/usr/share/fonts/`), then run `fc-cache -f`. Add the substitution rule below.
- **Windows:** right-click `Molybdenum-Regular.ttf` and choose Install for all users. Windows already has Marlett,
  so this is only useful for testing.
- **Web:** `@font-face{font-family:"Molybdenum";src:url(Molybdenum-Regular.woff2) format("woff2")}`, then use the U+F0xx codes from the mapping table.

## Substitution rule

`../substitution/46-impossible-os-molybdenum.conf` (fontconfig) makes Molybdenum answer for "Marlett" only when
Marlett isn't installed (`binding="same"`, `accept`). Copy it to `/etc/fonts/conf.d/` or
`~/.config/fontconfig/conf.d/`.

`../substitution/molybdenum-substitutes.reg` adds `"Marlett"="Molybdenum"` to Windows' FontSubstitutes key. Windows
applies a substitute even when the original is installed and draws its own window frames with Marlett, so never use
it on a Windows system that has Marlett.

## Rebuilding

See `../source/README.md`.
