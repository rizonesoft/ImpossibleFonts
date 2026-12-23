<!-- guide: sources="pack/families.json#families.argon-rounded pack/bases.json#argon-rounded families/argon-rounded/source/build_argon_rounded.py families/argon-rounded/source/respace.py" digest=cd99c11c4f53cda164b3c22e97fc0732 reviewed=2026-12-23 -->
# Argon Rounded 1.001

[Current pack checks](../../../docs/quality/argon-rounded.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 240 of 241 shared characters match in width across 1 directly compared style. All line fields match. Only Bold has a direct counterpart. Shaping and fallback can change line breaks.

Corrected the embedded names and version at source. See [the reproducible build](../source/README.md).

Argon Rounded is a rounded sans for signs, labels and buttons. Bold substitutes for **Arial Rounded MT Bold**. Regular, Medium and SemiBold complete the family.

- Version: 1.001 (16 December 2026).
- Base: **Argon** 1.101, the collection's own Arial stand-in, which is a modified version of **Arimo** by
  Steve Matteson (Google Fonts). Arial Rounded MT Bold is Arial with its corners rounded, so the closest match
  is Argon with its corners rounded. The rebuild makes the four upright Argon faces that it needs, and `source/argon/` holds their licence. (Nunito, a rounded OFL
  sans, was also tried and set aside: its letter shapes are not Arial's.)
- Licence: **SIL Open Font License 1.1** (see `OFL.txt`). Checked:
  - Modifying and redistributing is allowed under the OFL.
  - Arimo and Argon declare no Reserved Font Name.
  - The Arimo copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - "Arial" is a trademark of Monotype; Argon Rounded does not use the word in any font name.
- Name check: no font called "Argon Rounded" was found. Other fonts named **Argon** exist (by Fontastica and by
  Unio on MyFonts, and Monaspace Argon by GitHub), and Argon Rounded will sit near them in a font list. The
  collection's own Argon uses the same name. Reported, not renamed, as the naming rules ask.

## Styles

| Style | Windows family / style | File |
|-------|------------------------|------|
| Regular (400) | Argon Rounded / Regular | ArgonRounded-Regular |
| Medium (500) | Argon Rounded Medium / Regular | ArgonRounded-Medium |
| SemiBold (600) | Argon Rounded SemiBold / Regular | ArgonRounded-SemiBold |
| Bold (700) | Argon Rounded Bold / Regular | ArgonRounded-Bold |

Arial Rounded MT Bold is a family of its own on Windows, named "Arial Rounded MT Bold" with a single Regular
style, so documents ask for it by that family name. Argon Rounded Bold is named the same way ("Argon Rounded
Bold", style Regular), so the substitution can point at it. Design apps see one family, "Argon Rounded", with
four weights. There are no italics: Arial Rounded MT Bold has none.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web). No variable font: the
rounding gives each weight a different number of points, so the weights cannot be joined into one.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/DogqoecLzLQCBSFGa9jsMM
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

![](images/argon-rounded-1-base-and-new.png)

1. **Rounded corners.** Every corner of Argon was rounded by script: outer corners get a radius of up to half
   the stem, inner corners a small one, so stroke ends, joins and the points of A V W M are soft while the
   letters keep Argon's shapes and spacing. About 23,800 corners in about 2,245 glyphs per weight.
2. **Arial Rounded MT Bold's widths and line spacing** in Argon Rounded Bold (see Metric compatibility).
3. **Four weights instead of one**, and Argon's full character set: about 3,170 characters, against Arial
   Rounded MT Bold's few hundred. Greek, Cyrillic, Vietnamese, WGL4 symbols and box drawing all work.
4. **Font tables**: TrueType outlines at 2048 units per em, hinting for Windows, STAT table, vendor ID RZNT,
   embedding set to installable.

## Metric compatibility with Arial Rounded MT Bold

Checked by script. Results are in `docs/checks/metric-check-1.000.txt`.

- **Bold advances.** The exception among 241 shared characters is the Greek letter pi.
- **The one exception, π (U+03C0).** Bold keeps Argon's advance for pi to leave enough room beside the neighbouring letters. Its advance differs from the reference.
- **Line spacing.** All four weights take Arial Rounded MT Bold's hhea, typo and win values, with
  USE_TYPO_METRICS off as in that font, so every weight spaces lines alike.
- **Regular, Medium and SemiBold** keep Argon's widths (which are Arial's at Regular), since Arial Rounded has
  no such weights to match.
- **How.** In Bold each outline moved sideways, with the width change shared between its side bearings, and
  kerning was adjusted so kerned pairs keep their spacing. A few letters (X Y Ý Ÿ x and the underscore and
  overline) sit tighter than in Argon.
- Only advance widths and line-spacing values were read from Arial Rounded MT Bold (into a private file, with
  `tools/measure.py`). No outline, kerning or other data was copied, and no Microsoft file is part of Argon
  Rounded, its source or its zip.

## Coverage

About 3,170 characters per weight, the same as Argon: Latin (including Vietnamese and African Latin), Greek,
Cyrillic, Hebrew, figures, currency, punctuation, math signs, WGL4 symbols, box drawing and block elements.
Nothing that Arial Rounded MT Bold has is missing.

## How it was checked

- `fontbakery check-opentype`: 0 WARN and 2 FAIL (`docs/checks/fontbakery.txt`). Both FAILs are on
  ArgonRounded-Bold and come from naming it like Arial Rounded MT Bold: fontbakery expects a file named
  "-Bold" to be styled Bold in its fsSelection and macStyle flags, but it is styled Regular in its own
  "Argon Rounded Bold" family on purpose, as Microsoft's font is. This is intended.
- Metric check against Arial Rounded MT Bold (`docs/checks/metric-check-1.000.txt`).
- Every glyph drawn on proof sheets and looked over; waterfalls from 9 to 16 px with Windows-style hinting
  (`docs/checks/waterfall-*.png`).

## Known rough edges

- Curved stroke ends (as in c e s and the tail of g) are only partly rounded: the rounding works on corners,
  and a cut across a curve is a shallower corner, so it gets a smaller radius than a straight stem end.
- Because Argon Rounded Bold is styled Regular in its own family, pressing B on it in Word makes a fake bold,
  exactly as with Arial Rounded MT Bold.

## Install

- **Windows:** select the four files in `fonts/ttf`, right-click and choose Install for all users.
- **Linux:** copy the .ttf files to `/usr/share/fonts/impossible-os/` (or `~/.local/share/fonts/`) and run
  `fc-cache -f`.
- **Web:** use the woff2 files, one `@font-face` rule per weight:

```css
@font-face {
  font-family: "Argon Rounded";
  src: url("ArgonRounded-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
}
@font-face {
  font-family: "Argon Rounded";
  src: url("ArgonRounded-Bold.woff2") format("woff2");
  font-weight: 700;
  font-display: swap;
}
.button { font-family: "Arial Rounded MT Bold", "Argon Rounded", sans-serif; font-weight: 700; }
```

## Substitution

To have documents that ask for Arial Rounded MT Bold use Argon Rounded Bold:
- **Linux (fontconfig):** copy `substitution/46-impossible-os-argon-rounded.conf` to `/etc/fonts/conf.d/` and
  run `fc-cache -f`. Arial Rounded MT Bold is still used where it is installed.
- **Windows:** import `substitution/argon-rounded-font-substitutes.reg` (adds
  `"Arial Rounded MT Bold"="Argon Rounded Bold"` under FontSubstitutes). Windows applies a substitute even when
  the original is installed, so import it only where Arial Rounded MT Bold is not installed.

See `CHANGES-Argon-Rounded.txt` for the list of changes from Argon, and `source/` for the scripts that make them.
