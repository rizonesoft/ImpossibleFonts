<!-- guide: sources="pack/families.json#families.francium pack/bases.json#francium families/francium/source/build_francium.py families/francium/source/respace.py" digest=374630168637f872cfa8ec2497fc0732 reviewed=2026-12-23 -->
# Francium 1.003

[Current pack checks](../../../docs/quality/francium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 652 to 657 shared characters match in width per style across 10 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

The names, version and letters are set at source. See [the reproducible build](../source/README.md).

Francium is an American gothic for headings, reports, signs and forms. Ten static styles correspond to **Franklin Gothic** styles.

- Version: 1.003 (22 December 2026).
- Greek: **Commissioner** 1.012 by Kostas Bartsokas, from Google Fonts. The unmodified variable file is in `source/commissioner/`.
- Base: **Libre Franklin** 3.000 by Pablo Impallari, Rodrigo Fuenzalida and Nhung Nguyen (Impallari Type,
  Google Fonts), itself an interpretation of Morris Fuller Benton's 1902 Franklin Gothic. The unmodified
  variable files are in `source/librefranklin/`.
- Licence: **SIL Open Font License 1.1** (see `OFL.txt`). Checked:
  - Modifying and redistributing is allowed under the OFL.
  - Libre Franklin declares no Reserved Font Name; Francium uses none of its names.
  - The Libre Franklin copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - Commissioner has no Reserved Font Name either. Its copyright line is added to `OFL.txt` and the name table.
  - 39 symbols come from Argon (the collection's Arial stand-in, a modified Arimo, also OFL); the Arimo
    copyright line is added to `OFL.txt` and the name table.
  - Office's Franklin Gothic is ITC Franklin Gothic, a Monotype font; Francium does not use the words in
    any font name.
- Name check: no font called Francium was found (MyFonts, Google Fonts, Fontsource, general web search).

## Styles

| Style | Stands in for | File |
|-------|---------------|------|
| Book (400) | Franklin Gothic Book | Francium-Book |
| Book Italic (400) | Franklin Gothic Book Italic | Francium-BookItalic |
| Medium (500) | Franklin Gothic Medium | Francium-Medium |
| Medium Italic (500) | Franklin Gothic Medium Italic | Francium-MediumItalic |
| Demi (600) | Franklin Gothic Demi | Francium-Demi |
| Demi Italic (600) | Franklin Gothic Demi Italic | Francium-DemiItalic |
| Heavy (800) | Franklin Gothic Heavy | Francium-Heavy |
| Heavy Italic (800) | Franklin Gothic Heavy Italic | Francium-HeavyItalic |
| Medium Cond (500) | Franklin Gothic Medium Cond | Francium-MediumCond |
| Demi Cond (600) | Franklin Gothic Demi Cond | Francium-DemiCond |

Legacy Windows applications see a separate Francium Book family with its own italic. Applications using typographic names see Book and Book Italic among ten static Francium styles. The STAT table identifies Book as the design and Regular as weight 400. Making Book the weight label caused DirectWrite to return the upright for a legacy italic request. The older styles retain their original STAT tables.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web) and
`fonts/variable` (Francium Variable and Francium Variable Italic, weight 100 to 900, unhinted).
Francium Variable keeps Libre Franklin's own widths across the whole range; use the static styles where
Franklin Gothic's widths matter.

## Specimen

Open [the specimen](../specimen/index.html) in a browser to compare the ten styles and edit the samples.

## What was improved

![](images/francium-1-base-and-new.png)

1. **Book and Book Italic** start from weight 400 of the two Libre Franklin designs. Both preserve the lighter strokes at the same capital height as Medium. See the [design measurements](../source/README.md).

2. **True condensed styles.** Medium Cond and Demi Cond are narrowed with their stems kept at weight, so they
   read as condensed cuts rather than squeezed text.
3. **New characters in every style**, for text that used to fall back to another font:
   - the box drawing and block elements, drawn to fill the character cell;
   - 39 arrows and WGL4 symbols (← ↑ → ↓ ■ □ ▲ ▼ ○ ● ♠ ♣ ♥ ♦ ♪ ☺ and others), taken from Argon and scaled to
     Francium's weight;
   - ſ (long s), ‼ ‛ ‗ ‾ ⁿ ℅, the ligatures ﬀ ﬃ ﬄ and a soft hyphen, built from Libre Franklin's own parts.
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em, hinting for Windows, Office-style
   family grouping, vendor ID RZNT, embedding set to installable.

## Metric compatibility with Franklin Gothic

The [width report](../../../docs/widths.md) lists exact matches per static style. The builder adjusts side bearings and fits individual outlines where needed. It retains the open design’s kerning with spacing adjustments. No licensed drawings or kerning tables enter the build. Kerning, mark placement, fallback and application settings can still change wrapping. Book supplies missing above-mark anchors for b, d, f, k, p, q, v, x, B, F, P, Q, V and X. The new capital anchors share the clearance between the base and line edge. A sample including Q with combining acute and q with combining diaeresis fits at 12, 16, 24 and 48 px. Applications that clip to Windows line metrics can still trim stacked accents on capitals such as Ắ. The previous styles preserve their shaping, including missing attachment on combinations such as Q with acute in Medium.

## Coverage

1,085 characters per static style (Libre Franklin has 918): Western, Central and Eastern European Latin, Vietnamese, Greek, Cyrillic, figures, currency, punctuation, WGL4 symbols, box drawing and block elements.

### Which Greek letters does it have?

It has the 73 characters of monotonic Greek. Libre Franklin already drew Δ, Ω, μ and π, and they stay as they were. The others are fitted from Commissioner, with the stems of each Francium style and the advances of Franklin Gothic. The variable fonts keep the proportions of Commissioner over the whole weight range, as their Latin keeps those of Libre Franklin.

No native reader has reviewed the Greek letters.

### What does Franklin Gothic cover that this font does not?

[Microsoft's Franklin Gothic page](https://learn.microsoft.com/en-us/typography/font-list/franklin-gothic) lists code pages 1250 (Eastern Europe), 1251 (Cyrillic), 1252 (Latin 1), 1253 (Greek), 1254 (Turkish) and 1257 (Baltic), with the DOS pages of the same languages. It names no script tags.

Not covered, though Franklin Gothic has them:
- **Private-use symbols** in some Franklin Gothic styles (up to 9). They have no standard meaning.

## Historical checks for 1.000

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

- **Windows:** select the ten files in `fonts/ttf`, right-click and choose Install for all users.
- **Linux:** copy the .ttf files to `/usr/share/fonts/impossible-os/` (or `~/.local/share/fonts/`) and run
  `fc-cache -f`.
- **Web:** use the woff2 files, one `@font-face` rule per style:

```css
@font-face {
  font-family: "Francium";
  src: url("Francium-Book.woff2") format("woff2");
  font-weight: 400;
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
- **Windows:** import `substitution/francium-font-substitutes.reg`. It adds six FontSubstitutes entries:
  Franklin Gothic Book, Medium, Demi, Heavy, Medium Cond and Demi Cond, each to the Francium family of the same
  name. Windows applies a substitute even when the original is installed, so import it only where Franklin
  Gothic is not installed.

See `CHANGES-Francium.txt` for the list of changes from Libre Franklin, and `source/` for the scripts that make
them.
