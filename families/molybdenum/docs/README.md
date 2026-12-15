# Molybdenum 1.000

Molybdenum is the Impossible OS stand-in for Microsoft's **Marlett**. Marlett is the small symbol font Windows and
older Windows programs use to draw parts of the interface: the minimise, maximise, restore and close buttons, scroll
and drop-down arrows, menu check marks and bullets, the layers of classic check boxes and radio buttons, and the size
grip in a window's corner. Programs (and Wine-style compatibility layers) ask for those by letter, such as "r" for
the close button. Molybdenum puts a matching picture in each of those slots.

| Style | File |
|-------|------|
| Regular | `fonts/ttf/Molybdenum-Regular.ttf` (and `fonts/woff2/Molybdenum-Regular.woff2`) |

- Version: 1.000 (15 December 2026).
- Base: none. **Every drawing is new**, built in `source/build_molybdenum.py` from rectangles, triangles, circles
  and strokes. Nothing comes from Marlett, and we never had a copy of it.
- Licence: SIL Open Font License 1.1 (`../OFL.txt`), copyright Rizonetech / Impossible OS, no Reserved Font Name.
  This matches the rest of the collection; it is the one licence choice in this family that was made for Derick
  rather than by him.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, embedding allowed (fsType 0).

## Where the slot list comes from

Microsoft documents only that Marlett draws window buttons, menu glyphs and radio buttons, not which letter is which.
The slot list here comes from the public table of Marlett's characters in Wikipedia's "Marlett" article, which gives
each slot and the nearest Unicode character. ReactOS's wiki has a similar list but could not be read from here.
Two slots need a decision (see "Known rough edges").

## Metric compatibility with Marlett

Marlett is drawn to fill a square: Windows picks a Marlett size equal to the button's height, so each picture fills
its button. Molybdenum is built the same way: 2048 units per em, every glyph exactly one em wide, ascent one em,
descent zero, no line gap. A 13 px Molybdenum glyph covers a 13 x 13 px button with its picture placed where
Windows expects it. Marlett's exact outline positions are not known (no copy), so a picture can sit a pixel or two
off where Marlett's sits.

The check box and radio button layers line up with each other on a fixed grid (13 units for the check box frames,
12 for the radio rings), so a program that paints them on top of each other in different colours builds a whole
control (`../samples/molybdenum-controls.png`).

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

- No copy of Marlett was available, so positions and stroke weights are Molybdenum's own, not measured.
  Interfaces will look right but not pixel-identical to Windows.
- **x and y** (right-to-left size grips): public listings give both as the lower-left grip and footnote y as "bold".
  Molybdenum makes x the light lines and y the shadow lines, the same pairing as o and p.
- **0x60** and the rest of the unlisted slots are empty. If a program asks for one of them it gets nothing, which is
  what the public listing implies.
- Not tested with a real Windows program here (no Windows on this system).

## Specimen

`../specimen/index.html` (open from a local web server so the fonts load). The same page is published as a private
Claude page, linked from `../specimen/README.md`. Sample text and pictures are in `../samples/`.

## Install

- **Impossible OS and other Linux systems:** copy `Molybdenum-Regular.ttf` to `~/.local/share/fonts/` (or
  `/usr/share/fonts/`), then run `fc-cache -f`. Add the substitution rule below.
- **Windows:** right-click `Molybdenum-Regular.ttf` and choose Install for all users. Windows already has Marlett,
  so this is only useful for testing.
- **Web:** `@font-face{font-family:"Molybdenum";src:url(Molybdenum-Regular.woff2) format("woff2")}`, then type the
  key letters in an element set in Molybdenum.

## Substitution rule

`../substitution/46-impossible-os-molybdenum.conf` (fontconfig) makes Molybdenum answer for "Marlett" only when
Marlett isn't installed (`binding="same"`, `accept`). Copy it to `/etc/fonts/conf.d/` or
`~/.config/fontconfig/conf.d/`.

`../substitution/molybdenum-substitutes.reg` adds `"Marlett"="Molybdenum"` to Windows' FontSubstitutes key. Windows
applies a substitute even when the original is installed and draws its own window frames with Marlett, so never use
it on a Windows system that has Marlett.

## Rebuilding

See `../source/README.md`.
