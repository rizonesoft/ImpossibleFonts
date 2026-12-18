# Francium 1.001

[Current pack checks](../../../docs/quality/francium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 583 to 588 shared characters match in width per style across 8 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

Corrected the embedded names and version at source. See [the reproducible build](../source/README.md).

Francium is an American gothic for headings, reports, signs and forms. Eight static styles correspond to **Franklin Gothic** styles.

- Version: 1.001 (16 December 2026).
- Base: **Libre Franklin** 3.000 by Pablo Impallari, Rodrigo Fuenzalida and Nhung Nguyen (Impallari Type,
  Google Fonts), itself an interpretation of Morris Fuller Benton's 1902 Franklin Gothic. The unmodified
  variable files are in `source/librefranklin/`.
- Licence: **SIL Open Font License 1.1** (see `OFL.txt`). Checked:
  - Modifying and redistributing is allowed under the OFL.
  - Libre Franklin declares no Reserved Font Name; Francium uses none of its names.
  - The Libre Franklin copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - 39 symbols come from Argon (the collection's Arial stand-in, a modified Arimo, also OFL); the Arimo
    copyright line is added to `OFL.txt` and the name table.
  - Office's Franklin Gothic is ITC Franklin Gothic, a Monotype font; Francium does not use the words in
    any font name.
- Name check: no font called Francium was found (MyFonts, Google Fonts, Fontsource, general web search).

## Styles

| Style | Stands in for | File |
|-------|---------------|------|
| Medium (500) | Franklin Gothic Medium | Francium-Medium |
| Medium Italic (500) | Franklin Gothic Medium Italic | Francium-MediumItalic |
| Demi (600) | Franklin Gothic Demi | Francium-Demi |
| Demi Italic (600) | Franklin Gothic Demi Italic | Francium-DemiItalic |
| Heavy (800) | Franklin Gothic Heavy | Francium-Heavy |
| Heavy Italic (800) | Franklin Gothic Heavy Italic | Francium-HeavyItalic |
| Medium Cond (500) | Franklin Gothic Medium Cond | Francium-MediumCond |
| Demi Cond (600) | Franklin Gothic Demi Cond | Francium-DemiCond |

The names are grouped the way Office groups Franklin Gothic: on Windows each weight is its own family
("Francium Medium", "Francium Demi", "Francium Heavy", "Francium Medium Cond", "Francium Demi Cond"), with
the italic linked to its upright, so the I button works. Design apps see one family, "Francium", with eight
styles. Franklin Gothic Book was not part of this release, so Francium has no Book style.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web) and
`fonts/variable` (Francium Variable and Francium Variable Italic, weight 100 to 900, unhinted).
Francium Variable keeps Libre Franklin's own widths across the whole range; use the static styles where
Franklin Gothic's widths matter.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/Lv9dLGiqxr7AwekAzCnqBM
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

![](images/francium-1-base-and-new.png)

1. **Franklin Gothic's widths and line spacing, style by style** (see Metric compatibility). Libre Franklin is
   wider and lighter than Office's Franklin Gothic, so text set in it ran longer. Each style was made from the
   Libre Franklin weight whose stems match the Franklin Gothic style, then narrowed and scaled to Franklin
   Gothic's proportions.
2. **True condensed styles.** Medium Cond and Demi Cond are narrowed with their stems kept at weight, so they
   read as condensed cuts rather than squeezed text.
3. **New characters in every style**, for text that used to fall back to another font:
   - the box drawing and block elements, drawn to fill the character cell;
   - 39 arrows and WGL4 symbols (← ↑ → ↓ ■ □ ▲ ▼ ○ ● ♠ ♣ ♥ ♦ ♪ ☺ and others), taken from Argon and scaled to
     Francium's weight;
   - ſ (long s), ‼ ‛ ‗ ‾ ⁿ ℅, the ligatures ﬀ ﬃ ﬄ and a soft hyphen, built from Libre Franklin's own parts.
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em, hinting for Windows, Office-style
   family grouping, STAT table, vendor ID RZNT, embedding set to installable.

## Metric compatibility with Franklin Gothic

Checked by script against the eight Franklin Gothic styles. Results are in `docs/checks/metric-check-1.000.txt`.

- **Advance widths.** Every character that a Francium style shares with its Franklin Gothic style takes that
  style's exact width: 588 in Medium, 584 in Medium Italic, 583 in each of the other six. Each Franklin
  Gothic style has 69 to 79 characters Francium does not (Greek, and in some styles private-use symbols, see
  Coverage).
- **Line spacing.** The hhea, typo and win values match Franklin Gothic's, with USE_TYPO_METRICS off as in
  Franklin Gothic, so lines are the same distance apart in every app.
- **How.** Each outline moved sideways, with the width change shared between its side bearings. Where Franklin
  Gothic's width was too narrow for the letter, it was narrowed with its stems kept at weight (75 to 145
  glyphs per style, listed in `docs/checks/build-log-1.000.txt`). Small marks (guillemets, the middle dot,
  dashes) were scaled down evenly instead, so their shapes stay open. Kerning was adjusted so kerned pairs
  keep their spacing.
- **Where matching Franklin Gothic would harm Libre Franklin's design:** nothing was left unmatched. A few
  accented capitals (Ą, Ǿ, Ў, the Vietnamese horn letters Ư Ứ Ừ Ử Ự) and in the italics ĝ ğ ġ Ľ Ť Ź Ż sit
  tighter than in Libre Franklin.
- The weights were chosen so the stems match Franklin Gothic's: Medium from Libre Franklin weight 560, Demi
  from 690, Heavy from 840. The condensed styles start from a heavier instance so their stems, once narrowed,
  are as thick as the uprights'.
- Only advance widths and line-spacing values were read from Franklin Gothic (into a private file, with
  `tools/measure.py`). No outline, kerning or other data was copied, and no Microsoft file is part of
  Francium, its source or its zip.

## Coverage

1,016 characters per style (Libre Franklin has 918): Western, Central and Eastern European Latin, Vietnamese,
Cyrillic, figures, currency, punctuation, WGL4 symbols, box drawing and block elements.

Not covered, though Franklin Gothic has them:
- **Greek** (69 characters). Libre Franklin has no Greek, and drawing it is design work beyond this release.
- **Private-use symbols** in some Franklin Gothic styles (up to 9). They have no standard meaning.

## How it was checked

- `fontbakery check-opentype` on the static styles: 0 FAIL, 1 WARN (`docs/checks/fontbakery.txt`). The WARN
  is about the STAT table listing an italic axis value in the upright styles; it does not affect how the
  fonts work.
- `fontbakery check-opentype` on the variable fonts: 0 FAIL, 0 WARN (`docs/checks/fontbakery-variable.txt`).
- Metric check against Franklin Gothic (`docs/checks/metric-check-1.000.txt`).
- Every glyph drawn on proof sheets and looked over; waterfalls from 9 to 16 px with Windows-style hinting
  (`docs/checks/waterfall-*.png`).

## Known rough edges

- The symbols taken from Argon are Arial-like rather than Franklin-like.
- At very small sizes the double-line box drawing can show one-pixel gaps.
- Francium Variable is not width-compatible with Franklin Gothic; it is for the web and design work.

## Install

- **Windows:** select the eight files in `fonts/ttf`, right-click and choose Install for all users.
- **Linux:** copy the .ttf files to `/usr/share/fonts/impossible-os/` (or `~/.local/share/fonts/`) and run
  `fc-cache -f`.
- **Web:** use the woff2 files, one `@font-face` rule per style:

```css
@font-face {
  font-family: "Francium";
  src: url("Francium-Medium.woff2") format("woff2");
  font-weight: 500;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Francium";
  src: url("Francium-Demi.woff2") format("woff2");
  font-weight: 600;
  font-style: normal;
  font-display: swap;
}
h1 { font-family: "Franklin Gothic Demi", "Francium", sans-serif; font-weight: 600; }
```

Or the variable font: `src: url("FranciumVariable[wght].woff2") format("woff2"); font-weight: 100 900;`.

## Substitution

To have documents that ask for Franklin Gothic use Francium:
- **Linux (fontconfig):** copy `substitution/46-impossible-os-francium.conf` to `/etc/fonts/conf.d/` and run
  `fc-cache -f`. Franklin Gothic is still used where it is installed.
- **Windows:** import `substitution/francium-font-substitutes.reg`. It adds five FontSubstitutes entries:
  Franklin Gothic Medium, Demi, Heavy, Medium Cond and Demi Cond, each to the Francium family of the same
  name. Windows applies a substitute even when the original is installed, so import it only where Franklin
  Gothic is not installed.

See `CHANGES-Francium.txt` for the list of changes from Libre Franklin, and `source/` for the scripts that make
them.
