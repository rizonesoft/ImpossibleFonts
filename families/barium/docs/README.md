<!-- guide: sources="pack/families.json#families.barium pack/bases.json#barium families/barium/source/build_barium.py families/barium/source/respace.py" digest=5a9981d5347d27519d9ce3ea97fc0732 reviewed=2026-12-23 -->
# Barium 1.002

[Current pack checks](../../../docs/quality/barium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 647 of 647 shared characters match in width across 15 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

The names, version and letters are set at source. See [the reproducible build](../source/README.md).

Barium is a DIN-style sans for interfaces, signs and tables that ask for **Bahnschrift**. The audit covers fifteen named styles.

- Version: 1.002 (22 December 2026).
- Greek and Cyrillic: **Sofia Sans** 4.101 by Botio Nikoltchev and Ani Petrova (Lettersoup), from Google Fonts, in its Semi Condensed, Condensed and Extra Condensed widths. The unmodified files are in `source/sofiasans/`.
- Base: **Barlow** 1.408 by Jeremy Tribby (Google Fonts), in its three widths: Barlow, Barlow Semi Condensed and
  Barlow Condensed. The unmodified files used are in `source/barlow/`, `source/barlowsemicondensed/` and
  `source/barlowcondensed/`.
- **Why Barlow and not D-DIN.** The collection's plan named D-DIN as the base. The only copy that could be
  downloaded here was a small D-DIN Exp web font (231 characters) whose licence reserves its names, and the
  other places that host D-DIN could not be reached, so it could not be used. Barlow is a well-kept OFL family
  in the same DIN spirit (it was drawn after California licence plates and road signs), with no reserved
  names, and it comes in three widths, which Bahnschrift needs.
- Licence: **SIL Open Font License 1.1** (see `OFL.txt`). Checked:
  - Modifying and redistributing is allowed under the OFL.
  - Barlow and Sofia Sans declare no Reserved Font Name; Barium uses neither name.
  - The Barlow copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - The Sofia Sans copyright line is added to `OFL.txt` and the name table.
  - 28 currency signs come from Argon (the collection's Arial stand-in, a modified Arimo, also OFL); the Arimo
    copyright line is added to `OFL.txt` and the name table.
  - "Bahnschrift" is Microsoft's font name; Barium does not use the word in any font name.
- Name check: no font called Barium was found (MyFonts, Google Fonts, Fontsource, general web search). "Balium"
  is a different name.

## Styles

| Weight | Normal width | SemiCondensed | Condensed |
|--------|--------------|---------------|-----------|
| Light (300) | Barium-Light | Barium-LightSemiCondensed | Barium-LightCondensed |
| SemiLight (350) | Barium-SemiLight | Barium-SemiLightSemiCondensed | Barium-SemiLightCondensed |
| Regular (400) | Barium-Regular | Barium-SemiCondensed | Barium-Condensed |
| SemiBold (600) | Barium-SemiBold | Barium-SemiBoldSemiCondensed | Barium-SemiBoldCondensed |
| Bold (700) | Barium-Bold | Barium-BoldSemiCondensed | Barium-BoldCondensed |

These are the fifteen styles that Windows lists for Bahnschrift, and the names are grouped the same way: on
Windows, "Barium", "Barium SemiCondensed" and "Barium Condensed" each have Regular and Bold (so the B button
works), and the other weights are families of their own ("Barium Light", "Barium SemiBold Condensed" and so
on), just like "Bahnschrift Light" and "Bahnschrift SemiBold Condensed". Design apps see one family, "Barium",
with fifteen styles.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web). **No variable font**:
Bahnschrift is a variable font, but Barlow's static weights are not drawn point for point alike, so they
cannot be joined into one. The fifteen statics cover every named Bahnschrift style.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/4SCbz1PfQ2MATmZezK7wc4
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

![](images/barium-1-base-and-new.png)

1. **Bahnschrift advances.** Each of the fifteen static styles is compared with the corresponding named instance.
2. **Bahnschrift's weights.** Barlow's weights do not line up with Bahnschrift's, so each Barium style starts
   from the nearest Barlow weight and width and its strokes were made slightly thinner or thicker, chosen by
   rendering the two side by side, until the text has the same darkness as the Bahnschrift style it replaces.
3. **38 new signs and Latin letters per style**, for text that used to fall back to another font. The Greek and Cyrillic letters came later and have a part of their own:
   - 28 currency signs (₹ ₦ ₵ ₴ ₸ ₺ ₽ ₿ ₩ ₪ ₫ and others), taken from Argon and scaled to Barium's weight;
   - №, ⁰, ― (horizontal bar), ∶ (ratio), Ṣ ṣ and the African Latin letters Ɔ ɔ Ǝ ǝ, built from Barlow's own
     letters and marks.
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em (as Bahnschrift), hinting for Windows,
   Bahnschrift-style family grouping, STAT table with weight and width axes, vendor ID RZNT, embedding set to
   installable.

## Metric compatibility with Bahnschrift

Checked by script against the fifteen named Bahnschrift styles. The current results are in
[the width audit](../../../docs/widths.md). `docs/checks/metric-check-1.000.txt` records the first build, before Greek and Cyrillic.

- **Advance widths.** All 647 characters that Barium and Bahnschrift share have the same width, in all fifteen styles. That includes every Greek and Cyrillic letter of Barium.
- **Line spacing.** The eight numeric fields agree with Bahnschrift. The useTypoMetrics flag differs, so applications may choose different metrics.
- **How.** Each outline moved sideways, with the width change shared between its side bearings. Where a style
  was on the whole narrower than its Barlow width, the letters were first narrowed with their stems kept at
  weight. Where a single character's width was too narrow (34 to 100 glyphs per style, mostly J T W Y, %,
  fractions and currency signs, listed in `docs/checks/build-log-1.000.txt`), it was narrowed the same way.
  Kerning was adjusted so kerned pairs keep their spacing.
- **Where matching Bahnschrift would harm Barlow's design:** nothing was left unmatched.
- Only advance widths and line-spacing values were read from Bahnschrift (into a private file, with
  `tools/measure.py`), plus the darkness of rendered text, compared side by side to pick each style's
  stroke weight. No outline, kerning or other data was copied, and no Microsoft file is part of Barium, its
  source or its zip.

## Coverage

728 characters per style (Barlow has 525): Western, Central and Eastern European Latin, Vietnamese, Greek, Cyrillic, figures, a wide set of currency signs, punctuation and the basic math signs.

### Which Greek and Cyrillic letters does it have?

It has the 73 characters of monotonic Greek and the 96 letters of Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian, plus the Ukrainian apostrophe. Barlow already drew Δ, Ω, μ and π, and they stay as they were. The others are fitted from Sofia Sans, with the stems of Barium and the advances of Bahnschrift. Text marked as Bulgarian gets the Bulgarian shapes, for example of в, д, ж, к and л. Sofia Sans has no Serbian or Macedonian forms, so that text shows the Russian ones. The Bulgarian т with three stems is left out, because its stems close up in the cell of the standard letter, so those texts show the standard т.

No native reader has reviewed the Greek and Cyrillic letters.

### What does Bahnschrift cover that this font does not?

[Microsoft's Bahnschrift page](https://learn.microsoft.com/en-us/typography/font-list/bahnschrift) lists Latin, Greek and Cyrillic with Bulgarian, Macedonian and Serbian forms, and code pages 1250 (Eastern Europe), 1251 (Cyrillic), 1252 (Latin 1), 1253 (Greek), 1254 (Turkish), 1257 (Baltic) and 1258 (Vietnamese).

Not covered, though Bahnschrift has them:
- **Serbian and Macedonian forms**, and the Cyrillic and Greek letters outside the seven languages above.
- **Most African Latin letters**: Ɓ Ɗ Ɖ Ɛ ɛ Ƒ Ɣ ɣ Ƙ ƙ Ʋ ʋ Ƴ ƴ Ʒ ʃ and a few more. Only Ɔ ɔ Ǝ ǝ were added.

## How it was checked

- `fontbakery check-opentype` on all fifteen styles: 0 FAIL, 0 WARN (`docs/checks/fontbakery.txt`).
- Metric check against Bahnschrift (`docs/checks/metric-check-1.000.txt`).
- Every glyph drawn on proof sheets and looked over; waterfalls from 9 to 16 px with Windows-style hinting
  (`docs/checks/waterfall-*.png`).

## Known rough edges

- The currency signs taken from Argon are Arial-like rather than DIN-like, and a few (₨, ₧) are wide.
- Bahnschrift can be set at any weight and width in between the named styles; Barium has only the fifteen
  named styles.

## Install

- **Windows:** select the fifteen files in `fonts/ttf`, right-click and choose Install for all users.
- **Linux:** copy the .ttf files to `/usr/share/fonts/impossible-os/` (or `~/.local/share/fonts/`) and run
  `fc-cache -f`.
- **Web:** use the woff2 files, one `@font-face` rule per style, with `font-stretch` for the widths:

```css
@font-face {
  font-family: "Barium";
  src: url("Barium-Regular.woff2") format("woff2");
  font-weight: 400;
  font-stretch: 100%;
  font-display: swap;
}
@font-face {
  font-family: "Barium";
  src: url("Barium-SemiBoldCondensed.woff2") format("woff2");
  font-weight: 600;
  font-stretch: 75%;
  font-display: swap;
}
body { font-family: Bahnschrift, "Barium", sans-serif; }
```

SemiCondensed is `font-stretch: 87.5%` and Condensed is `75%`.

## Substitution

To have documents that ask for Bahnschrift use Barium:
- **Linux (fontconfig):** copy `substitution/46-impossible-os-barium.conf` to `/etc/fonts/conf.d/` and run
  `fc-cache -f`. Bahnschrift is still used where it is installed.
- **Windows:** import `substitution/barium-font-substitutes.reg`. It adds twelve FontSubstitutes entries:
  "Bahnschrift" to "Barium", and each of the eleven other Bahnschrift family names (such as "Bahnschrift Light
  SemiCondensed") to the Barium family of the same name. Windows applies a substitute even when the original is
  installed, so import it only where Bahnschrift is not installed.

See `CHANGES-Barium.txt` for the list of changes from Barlow, and `source/` for the scripts that make them.
