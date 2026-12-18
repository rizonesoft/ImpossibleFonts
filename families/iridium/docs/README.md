# Iridium 1.001

[Current pack checks](../../../docs/quality/iridium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 513 of 513 shared characters match in width across 1 directly compared style. All line fields match. Shaping and fallback can change line breaks.

Corrected the embedded names and version at source. See [the reproducible build](../source/README.md).

Iridium is a heavy condensed face for headlines, posters and banners that ask for **Impact**.

- Version: 1.001 (16 December 2026).
- Base: **Anton** 2.116 by Vernon Adams and the Anton Project Authors (Google Fonts). The unmodified file is in
  `source/anton/`.
- Licence: **SIL Open Font License 1.1** (see `OFL.txt`). Checked:
  - Modifying and redistributing is allowed under the OFL.
  - Anton declares no Reserved Font Name, so a modified version may use any name; Iridium uses none of Anton's.
  - The Anton copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - 31 symbols come from Argon (the collection's Arial stand-in, itself a modified Arimo, also OFL); the Arimo
    copyright line is added to `OFL.txt` and the name table.
  - "Impact" is the font's own name (Monotype); Iridium does not use the word in any font name.
- Name check: **Iridium LT** is a commercial serif by Adrian Frutiger, sold by Linotype (MyFonts). It is not a
  system font, but a font manager could show "Iridium" and "Iridium LT" side by side if both are installed.
  The name was kept, as the collection's naming rules ask (clashes are reported, not renamed).

## Styles

| Style | File |
|-------|------|
| Regular (400) | Iridium-Regular |

Impact has only one style, and so does Iridium. Apps that make a fake bold or italic from it do the same as
they do with Impact.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web). No variable font:
Anton has a single weight.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/QSZ1mvS8veEM3M8BSsenPF
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

![](images/iridium-1-base-and-new.png)

1. **Impact's widths and line spacing** (see Metric compatibility). All 513 characters Iridium and Impact
   share now take Impact's width.
2. **Impact's proportions.** Anton's capitals are much taller in relation to its line than Impact's. Anton's
   outlines were made shorter so the capitals stand as tall as Impact's, and the horizontal strokes were
   thickened again so the letters keep Anton's weight.
3. **88 new characters**, for text that used to fall back to another font:
   - the box drawing and block elements that DOS and terminal text use (─ │ ┌ ╬ █ ░ ▒ ▓ and the rest),
     drawn to fill the character cell so lines join up;
   - 31 WGL4 symbols: arrows, card suits, smileys, ♪ ♫, ⌂ ⌐ ⌠ ⌡, ○ ● ◘ ◙, taken from Argon Bold and
     scaled and thickened to Iridium's weight;
   - ‼ ‛ ‗ ‾ ⁿ ℅ and the ligatures ﬀ ﬃ ﬄ, built from Anton's own letters and marks.
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em (as Impact), hinting for Windows, STAT
   table, vendor ID RZNT, embedding set to installable, old Macintosh name records removed.

## Metric compatibility with Impact

Checked by script against Impact. Results are in `docs/checks/metric-check-1.000.txt`.

- **Advance widths.** All 513 characters that Iridium and Impact share take Impact's exact width. Impact has
  170 more characters that Iridium does not (Greek, Cyrillic and 7 private-use symbols, see Coverage).
- **Line spacing.** The hhea, typo and win values match Impact's, with USE_TYPO_METRICS off as in Impact,
  so lines are the same distance apart in every app.
- **How.** Each outline moved sideways, with the width change shared between its side bearings. Where Impact's
  width was too narrow for Anton's letter, the letter was narrowed with its vertical stems kept at weight
  (73 glyphs, listed in `docs/checks/build-log-1.000.txt`, among them k v w x y z J, quotes and fractions);
  some small marks (quotes, guillemets, accents) were scaled down evenly instead, so their counters stay
  open. Kerning was adjusted so kerned pairs keep their spacing.
- **Where matching Impact would harm Anton's design:** nothing was left unmatched. Three letters (Ĵ ĵ and the
  small-cap ĵ) sit noticeably tighter than in Anton.
- Only advance widths and line-spacing values were read from Impact (into a private file, with
  `tools/measure.py`). No outline, kerning or other data was copied, and no Microsoft file is part of
  Iridium, its source or its zip.

## Coverage

1,066 characters (Anton has 978): Western, Central and Eastern European Latin, Vietnamese, figures, currency,
punctuation, WGL4 symbols, box drawing and block elements.

Not covered, though Impact has them:
- **Greek and Cyrillic.** Anton has neither, and drawing them in Anton's style is design work beyond this
  release. Greek and Cyrillic text falls back to another font.
- **Impact's 7 private-use symbols** (U+F000 to U+F006). They have no standard meaning.

## How it was checked

- `fontbakery check-opentype`: 0 FAIL, 0 WARN (`docs/checks/fontbakery.txt`).
- Metric check against Impact (`docs/checks/metric-check-1.000.txt`).
- Every glyph drawn on proof sheets and looked over; a waterfall from 9 to 16 px with Windows-style hinting
  (`docs/checks/waterfall-Regular.png`).

## Known rough edges

- The symbols taken from Argon (arrows, suits, smileys) look a little lighter and rounder than Iridium's
  letters; they were drawn for a regular-width sans.
- At very small sizes (9 to 11 px) the double-line box drawing can show one-pixel gaps.
- Iridium's capitals are shorter than Anton's, so Iridium is not a drop-in replacement for Anton.

## Install

- **Windows:** right-click `fonts/ttf/Iridium-Regular.ttf` and choose Install for all users.
- **Linux:** copy the .ttf file to `/usr/share/fonts/impossible-os/` (or `~/.local/share/fonts/`) and run
  `fc-cache -f`.
- **Web:** use the woff2 file:

```css
@font-face {
  font-family: "Iridium";
  src: url("Iridium-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
h1 { font-family: Impact, "Iridium", sans-serif; }
```

## Substitution

To have documents that ask for Impact use Iridium:
- **Linux (fontconfig):** copy `substitution/46-impossible-os-iridium.conf` to `/etc/fonts/conf.d/` and run
  `fc-cache -f`. Impact is still used where it is installed.
- **Windows:** import `substitution/iridium-font-substitutes.reg` (adds `"Impact"="Iridium"` under
  FontSubstitutes). Windows applies a substitute even when the original is installed, so import it only where
  Impact is not installed.

See `CHANGES-Iridium.txt` for the list of changes from Anton, and `source/` for the scripts that make them.
