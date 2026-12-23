<!-- guide: sources="pack/families.json#families.cobalt-mono pack/bases.json#cobalt-mono families/cobalt-mono/source/tools/build_cobalt.py" digest=b9c9d2cd773b7c7ebc50da7a reviewed=2026-12-23 -->
# Cobalt Mono 1.001

[Current pack checks](../../../docs/quality/cobalt-mono.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 2054 of 2256 shared characters match in width across 4 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

Version 1.001 removes replacement font names from the name table. The drawings, advances and layout tables match version 1.000.

Cobalt Mono is a monospaced substitute for **Courier New**. It builds on **Cousine** and adds terminal and text-interface characters.

- Styles: Regular, Italic, Bold, Bold Italic (standard style linking, so the B and I buttons work).
- Files: `fonts/ttf/` (desktop install), `fonts/woff2/` (web).
- Licence: SIL Open Font License 1.1, see `../OFL.txt`.
- Specimen: https://claude.ai/artifact/4XJME1rvCQAfrW32xcbNcs (a copy is in `../specimen/`).

![Cousine and Cobalt Mono, same text](images/cobalt-before-after.png)

## Base and licence

| | |
|---|---|
| Base | Cousine 1.241 (Steve Matteson, Monotype), from the Google Fonts repository `ofl/cousine` |
| Base licence | SIL OFL 1.1, "Copyright 2026 The Cousine Project Authors". Cousine has no Reserved Font Name. |
| This font | A Modified Version under the same OFL 1.1. Copyright line kept, "Modifications (c) 2026 Rizonetech / Impossible OS" added in the font and in `OFL.txt`. |
| Name table | Family "Cobalt Mono", vendor `RZNT`, version 1.001. The name "Cousine" appears only in the designer, manufacturer and description credits, never as a family or file name. |

## What improved compared with Cousine

Cousine is a good Courier New replacement for documents, but in a terminal or a text interface it
falls apart: half the box-drawing set is missing, the lines it does have sit off-centre, so frames
break between rows, and there is no Braille, no Powerline and no shell prompt symbols.

| Area | Cousine | Cobalt Mono |
|---|---|---|
| Box drawing U+2500 to U+257F | 40 of 128, lines below the cell centre | All 128, redrawn on one geometry. Lines sit on the true cell centre (y 545 of a -615 to 1705 cell) and reach past the cell edge slightly so rows and columns join with no gaps. Light, heavy, double, mixed junctions, dashed, rounded corners and diagonals. |
| Block elements U+2580 to U+259F | 8 of 32 | All 32. Eighths are exact fractions of the cell, so bar charts (`▁▂▃▄▅▆▇█`) step evenly. |
| Shades `░▒▓` | Dot pattern stops 98 units above the cell bottom, so stacked rows show a light seam | Redrawn as 25, 50 and 75 percent dot patterns on a grid that divides the cell exactly, so shaded areas tile with no seam in either direction. |
| Braille U+2800 to U+28FF | None | All 256. Used by terminal graphs (btop, gotop, drawille). |
| Symbols for Legacy Computing | None | 118: the 60 sextants, the eighth lines and boxes, half and triangular shades, checker fills, diagonal fills and the 16 diagonal line pieces. |
| Powerline U+E0A0 to U+E0A3, U+E0B0 to U+E0BF | None | All 20: branch, line number, padlock, column number, solid and thin arrows, half circles, triangles and slashes. Solid pieces bleed 40 units past their flat side so prompt segments meet with no hairline. Thin pieces are clipped to the cell so they never poke into the next row. |
| Prompt symbols | None of these | 31: `✓ ✔ ✗ ✘ ✚ ❯ ➜ ⇒ ⇐ ⇔ ⚡ ⎇ ⌥ ⇧ ⌫ ⎋ ⌘ ★ ☆ ⚙ ⏎ ◆ ◇ ▶ ▷ ◀ ◁ ◉ ◯ ⏵ ⏴`, drawn at the font's own stem weight. |
| Zero | Dotted only | Dotted by default. Use `zero` for a slashed zero or `ss01` (Plain zero) for a plain one. |

In total 537 characters were added and the 48 box, block and shade characters Cousine already had
were redrawn. Nothing else in Cousine changed: letters, numbers, punctuation,
hinting on the original glyphs, and all Latin, Greek, Cyrillic and Hebrew coverage are as they were.

![Zero variants](images/cobalt-zero.png)

![The four styles](images/cobalt-styles.png)

## Coverage

2,819 characters per style: Latin (Western, Central and Eastern European, Vietnamese, 335 Latin
Extended letters), Greek (127), Cyrillic (280), Hebrew (87), plus the terminal set above. No Arabic,
no CJK.

## OpenType features

| Feature | What it does |
|---|---|
| `zero` | Slashed zero |
| `ss01` | Plain zero, the Courier New look |
| `ccmp`, `mark` | From Cousine: accent composition and placement |
| `dlig` | From Cousine: the Hebrew alef-lamed ligature, unchanged |

In CSS: `font-feature-settings: "zero" 1;` or `"ss01" 1;`. In a terminal that supports features
(for example kitty, WezTerm or Windows Terminal) set the feature on the font.

## Metric compatibility with Courier New

**Pass.** A script (`source/tools/verify_metrics.py`) compares every glyph of each Cobalt Mono style
with the matching Cousine style:

- 0 advance widths changed among Cousine's existing glyphs, in all 4 styles.
- Every new glyph uses the same Cousine cell.
- Units per em and the hhea, typo and Windows fields are unchanged from Cousine.

The typographic ascent and descent and the useTypoMetrics flag differ from Courier New. Check line height in the target application.

## How it was checked

- Every added and redrawn glyph, in all 4 styles, rendered to contact sheets with the cell outlined
  (`checks/cobalt-Regular.png`, `-Italic`, `-Bold`, `-BoldItalic`) and looked at one by one.
- Terminal grid renders at 12 to 28 px, Regular and Bold Italic, to check that box lines, blocks,
  Braille, sextants and Powerline segments join across rows and columns with no gaps or overlaps.
- Small sizes 9 to 16 px, Regular and Bold (`checks/small-cobalt*.png`).
- Shade tiling at a size where the cell lands on whole pixels (`checks/cob-shade.png`).
- Zero feature, ss01 and dlig shaping checked with HarfBuzz.
- OTS (the font sanitiser Chrome and Firefox use): pass, all 4 styles.
- Fontbakery `check-universal`: 3 FAILs, and all 3 are inherited from Cousine, which fails the same
  three: U+0374 has zero width, some letters lack an upper or lower case partner, and usWinAscent and
  usWinDescent are smaller than the tallest glyphs. The win metrics are deliberately left alone,
  because changing them would change the line height on Windows and break metric compatibility.
  (One more line was an ERROR because the online name check could not be reached from the build
  machine; it is not a font problem.)
- `checks/build-report.json` lists glyph counts per style.

## Known rough edges

- New glyphs have no TrueType hinting. Cousine's own letters keep their hinting. On Windows with
  ClearType at small sizes, the new symbols may look a little softer than the letters next to them.
  Box lines and blocks are drawn on whole units chosen to land cleanly at common sizes, and look
  sharp at 12 px and up in the checks.
- Box drawing and blocks were moved to the true cell centre. That is what a terminal needs. A
  document that mixed Courier New box characters with text will look slightly different from
  Courier New, because Courier New's own box lines also sit off-centre.
- Prompt symbols are simple geometric drawings. They match the stem weight but are plainer than
  the matching characters in a dedicated icon font. `☆` and `⌫` get heavy in Bold.
- The 1FB00 block's sextants are included, but the newer octants (U+1CD00 and up) and the picture
  characters U+1FBB0 and up (mouse pointers, computer parts) are not.
- Italic styles use upright box drawing, blocks and Powerline, which is what terminals expect.
- The 3 fontbakery FAILs above are inherited and left as they are on purpose.

## Install

- **Windows:** select the four files in `fonts/ttf`, right-click, Install for all users.
- **macOS:** double-click each file and choose Install, or copy them to `~/Library/Fonts`.
- **Linux:** copy to `~/.local/share/fonts/` (or `/usr/share/fonts/truetype/cobalt-mono/`), then run `fc-cache -f`.
- **Web:** use the files in `fonts/woff2`:

```css
@font-face { font-family: "Cobalt Mono"; src: url(CobaltMono-Regular.woff2) format("woff2"); font-weight: 400; font-style: normal; }
@font-face { font-family: "Cobalt Mono"; src: url(CobaltMono-Italic.woff2) format("woff2"); font-weight: 400; font-style: italic; }
@font-face { font-family: "Cobalt Mono"; src: url(CobaltMono-Bold.woff2) format("woff2"); font-weight: 700; font-style: normal; }
@font-face { font-family: "Cobalt Mono"; src: url(CobaltMono-BoldItalic.woff2) format("woff2"); font-weight: 700; font-style: italic; }
```

## Substitution rule

Cobalt Mono answers for Courier New only when Courier New itself is not installed.

**fontconfig** (Linux and Impossible OS), for example `/etc/fonts/conf.d/30-impossible-cobalt-mono.conf`:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <!-- Courier New -> Cobalt Mono. "accept" puts Cobalt Mono after Courier New,
       so the real Courier New still wins when it is installed. -->
  <alias binding="same">
    <family>Courier New</family>
    <accept><family>Cobalt Mono</family></accept>
  </alias>
  <alias binding="same">
    <family>Courier</family>
    <accept><family>Cobalt Mono</family></accept>
  </alias>
</fontconfig>
```

**Windows FontSubstitutes** (applies only when no font called Courier New is installed):

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Courier New"="Cobalt Mono"
```

## Building from source

See `../source/README.md`.

## Collection review (16 December 2026)

Changed when the ten families were checked against each other:

- The zip was rebuilt with one top folder, as for every family in the collection. It also picks up the current check and doc images, which were newer than the old zip. The fonts themselves did not change.

The collection index is the [README](../../../README.md) at the repository root.
