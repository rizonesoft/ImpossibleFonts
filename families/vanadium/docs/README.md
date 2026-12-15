# Vanadium 1.100

Vanadium is the Impossible OS sans serif for documents and web pages that ask for **Verdana**. It is a modified
version of **DejaVu Sans 2.37**, chosen because, like Verdana, it is a wide, open, humanist sans made to stay readable
on screens at small sizes.

![DejaVu Sans and Vanadium compared](images/before-after.png)

## Metric compatibility with Verdana (new in 1.100)

From version 1.100 Vanadium is metric-compatible with Verdana: text set in Verdana breaks its lines in the same places.

- **Advance widths.** Every character that Vanadium shares with Verdana has Verdana's advance width in Regular, Bold,
  Oblique and Bold Oblique (886 characters per style). Seven Verdana characters are not in Vanadium (U+058F, U+20BB,
  U+20BE, U+20F0, U+A788, U+FFE5, U+FFE6). Combining accents (U+0300 and similar) stay zero-width: Verdana gives them
  a width, but every modern text engine zeroes the width of a mark, and a wide mark would break accent placement.
- **Line spacing.** The hhea, typo and win line values are Verdana's (ascent 2059, descent 430, line gap 0; typo
  1566 / -423 / 202; USE_TYPO_METRICS off), so the line height is 2,489 units instead of DejaVu's 2,384.
- **How.** Only the space around each glyph changed. Each outline was moved sideways, the width change shared between
  its two side bearings in proportion to them; accented letters follow their base letter; composites, mark anchors,
  ligature carets and maths accent positions moved with them. Kerning was adjusted so that every kerned pair keeps the
  ink-to-ink spacing it had in 1.000 (classes were split where their members moved differently). No outline was
  redrawn and DejaVu's hand hinting is unchanged, except for the scaled symbols below.
- **Scaled symbols.** Where Verdana is much narrower and both side bearings would go deeply negative, the symbol was
  scaled down about its centre instead (□ ▪ ▫ ● and the replacement character �, plus ▣ in Bold and the obliques; in
  ExtraLight □ ▪ ▫ �). Their hinting instructions were removed.
- **ExtraLight** has no Verdana counterpart, so it takes Regular's widths (787 shared characters) and line spacing.
- **Condensed** is unchanged apart from the version number; it stands in for Tahoma, which was not measured.
- Only advance widths and line-spacing values were read from Verdana. No outline, kerning or other data was copied,
  and no Microsoft file is part of Vanadium or its source.
- Checked by script (`metric-check-1.100.txt`): widths match exactly, every outline is identical or moved sideways
  only (apart from the scaled symbols), mark placement by anchor is unchanged, and all kerned pairs keep their spacing exactly.

## Base and licence

- Base: DejaVu Sans 2.37 (the official `dejavu-fonts-ttf-2.37` release from the DejaVu project on GitHub), all nine
  Sans styles.
- Licence: the Bitstream Vera Fonts licence with the DejaVu changes in the public domain, plus the Arev Fonts licence
  for the glyphs that came from Arev. The full text is in `../LICENSE` and in each font's licence name record.
- What that licence requires, and how Vanadium meets it:
  - A modified font must not use the names "Bitstream", "Vera", "Arev" or "Tavmjong Bah" in its name. Vanadium's names
    contain none of them; "DejaVu" has also been removed.
  - The copyright and licence notice must stay with the fonts. It is kept in every font and in `LICENSE`.
  - The fonts must not be sold by themselves. They can be bundled with Impossible OS and given away freely.
- Copyright line in every font: the Bitstream and Tavmjong Bah notices, then `DejaVu changes are in public domain.
  Modifications (c) 2026 Rizonetech / Impossible OS.`

## What it replaces

| Requested font | Served by |
|---|---|
| Verdana, Verdana Bold, Verdana Italic, Verdana Bold Italic | Vanadium Regular, Bold, Oblique, Bold Oblique |
| Tahoma (optional, same designer and feel) | Vanadium Condensed |

## What improved compared with DejaVu Sans

DejaVu Sans already covers about 5,900 characters, so the gains are in its weaker styles and in features.

1. **New OpenType features** in every style except ExtraLight (which gets the last two only):
   - `frac`: type `1/2` or `3/8` and get a real fraction. Only digits next to a slash change.
   - `sups`, `subs`, `sinf`, `numr`, `dnom`: superscript and subscript figures (m², H₂O, 10⁻³).
   - `ordn`: 1ª 2º.
   - `zero`: slashed zero.
   - `ss01` "Clear I and l": serifed capital I and tailed l, so Il1 can be told apart.
2. **Oblique and Bold Oblique fill-ins.** DejaVu's obliques are missing scripts and symbols that the upright has.
   Vanadium adds:
   - 84 Tifinagh and Ogham characters, slanted from the upright.
   - 62 (Oblique) and 120 (Bold Oblique) mathematical sans-serif letters and digits (𝖠𝖡𝖢 𝟣𝟤𝟥 and their bold
     forms). Unicode fixes the style of these characters, so they are copied upright, exactly as the upright font has them.
   - Oblique goes from 5,283 to 5,432 characters, Bold Oblique from 5,341 to 5,548.
3. **ExtraLight fill-ins.** DejaVu's ExtraLight has 1,986 characters and shows boxes for most symbols. Vanadium adds 778
   glyphs (553 new characters, 1,986 → 2,539) that are drawn the same in DejaVu's Book and Bold, so their design does not
   depend on weight: box drawing and blocks, geometric shapes, arrows, card suits, dominoes, I Ching hexagrams and
   similar. They are copied from Book.
4. **Keyboard symbols.** ⎋ (Escape) in every style; ExtraLight also gets ⌘ ⌥ ⇧ ⌫ ⏎ ↵ ⇥ ⇤.
5. **Currency.** ₿ (Bitcoin) and ₼ (Azerbaijani manat) in all nine styles, drawn from DejaVu's own strokes.

## What was not changed, and why

- **Every existing DejaVu outline and its TrueType hinting is unchanged** (in 1.100 the outlines moved sideways to
  take Verdana's widths, and the few scaled symbols above lost their hinting). The character map and the hinting
  tables (fpgm, prep, cvt, gasp) are DejaVu's. In 1.000 the advance widths, kerning and mark positions were DejaVu's
  too; 1.100 changes them only as described under Metric compatibility. In 1.000 the only header values
  that changed were the ones recalculated from the new glyphs (minimum right side bearing, maximum extent, number of
  width records). See `base-identity-check.txt`. This keeps DejaVu's careful hand hinting, which is the main reason it
  reads well on screens.
- Line spacing values (win, typo and hhea) were DejaVu's in 1.000 and are Verdana's from 1.100.
- No new scripts beyond the oblique and ExtraLight fill-ins.

## Coverage

| Style | DejaVu Sans | Vanadium |
|---|---|---|
| Regular, Condensed Regular | 5,918 | 5,921 |
| Bold, Condensed Bold | 5,898 | 5,901 |
| Oblique, Condensed Oblique | 5,283 | 5,432 |
| Bold Oblique, Condensed Bold Oblique | 5,341 | 5,548 |
| ExtraLight | 1,986 | 2,539 |

Scripts: Latin, Greek, Cyrillic, Armenian, Georgian, Hebrew, Arabic (upright only), N'Ko (upright only), Lao,
Tifinagh, Ogham, Canadian Syllabics, Braille, and a large set of symbols, maths and box drawing.

## OpenType features

Kept from DejaVu: `aalt case ccmp dlig hlig liga locl salt`, plus `init medi fina rlig` for Arabic in the uprights.
Added: `frac sups subs sinf numr dnom ordn zero ss01` (ExtraLight: `zero ss01` only).

## Styles and files

| File | Family (style) | Weight |
|---|---|---|
| `Vanadium-Regular.ttf` | Vanadium (Regular) | 400 |
| `Vanadium-Bold.ttf` | Vanadium (Bold) | 700 |
| `Vanadium-Oblique.ttf` | Vanadium (Italic slot, typographic style "Oblique") | 400 |
| `Vanadium-BoldOblique.ttf` | Vanadium (Bold Italic slot, "Bold Oblique") | 700 |
| `Vanadium-ExtraLight.ttf` | Vanadium ExtraLight, typographic family Vanadium | 200 |
| `VanadiumCondensed-*.ttf` | Vanadium Condensed, the same four styles | 400 / 700 |

`fonts/woff2/` has the same nine fonts for the web.

## How it was checked

- A script compares every Vanadium font with its DejaVu original glyph by glyph (`base-identity-check.txt`):
  no existing glyph, width, mapping, kerning or hinting table changed.
- Every added glyph was rendered and looked at in each style it was added to, next to the DejaVu glyphs around it:
  the manat and Bitcoin signs, the slashed zero and the I and l alternates in all weights, the oblique fill-ins, and
  the ExtraLight fill-ins.
- Sample text was rendered with hinting at 9, 11, 13 and 16 px for Regular, Bold, ExtraLight and Condensed Oblique,
  and at display sizes for the features.
- OTS (the browser font sanitiser) passes for all nine fonts.
- Fontbakery `check-universal` (`fontbakery.txt`): every remaining FAIL is inherited from DejaVu Sans and would need a
  change to DejaVu's own glyphs, hinting or line spacing to fix, which would undo the point above. They are: nested and
  duplicate components, U+FFFC with no outline, prep without the smart-dropout instructions, win and typo line metrics
  that differ, a line gap that differs across the family, trailing spaces in the licence text, no STAT table, and a
  few lowercase letters without capitals. The 2 ERRORs come from fontbakery failing to read DejaVu's MATH table, not
  from the font.

## Known rough edges

- **Verdana's spacing on DejaVu's shapes.** Letters that DejaVu draws narrower than Verdana, such as I and J, now sit
  in wider spaces. Where Verdana is narrower, some rare letters and signs overlap their neighbours slightly: for
  example ₠ ₯ ₧ ₴, Ѽ ѽ ҩ ҵ, ﬗ, the Armenian marks ՛ ՜ ՞, Greek iota with accents and Ж.
- **Marks with no anchor** (about 4,000 per style, mostly spacing modifier letters and rare combining marks that DejaVu
  positions by overhang, not by anchor) move with their base glyph's right side bearing, so their placement can shift
  slightly. Marks positioned by anchors are unchanged.
- **Clipping in older Windows apps.** Verdana's win ascent and descent (2059 / 430) are a little smaller than DejaVu's.
  In GDI apps that clip to them, a few stacked accents (Ǖ Ǘ Ǚ Ǜ Ȫ) and some descenders and comma-below marks in Bold
  (g j y by 12 units, Ģ ķ) can lose a pixel at the edge. DirectWrite, macOS and Linux do not clip.
- **ExtraLight symbols are Book weight.** The 778 copied glyphs are noticeably heavier than ExtraLight text. They are
  far better than empty boxes, but a light redraw would look better. Some symbols that differ between Book and Bold (for
  example ● ⇒ ⚀) and all Arabic are still missing from ExtraLight.
- **ExtraLight has no fraction or superscript features**, because DejaVu ExtraLight lacks superior figures 5 to 9.
- **Obliques still lack Arabic and N'Ko.** Slanting a right-to-left script is not good practice, so those were left out.
- **New glyphs are not hinted.** DejaVu's hand hinting covers every original glyph; the few new ones rely on the
  renderer's own smoothing. They looked fine at 11 to 16 px.
- Not added: ₾ (Georgian lari) and ⃀ (som).
- `frac` treats a date such as 2025/12/15 as a fraction if the feature is turned on for it. Leave `frac` off for dates.

## Specimen

A private specimen page (side by side with the base, features, styles, sizes and every character): https://claude.ai/artifact/BvtqepyFWzD654EuxgJKWQ. A copy of the page and its fonts is in `../specimen/`; `source/specimen_gen.py` rebuilds it.

## Install

- **Windows:** select the TTFs in `fonts/ttf`, right-click, Install for all users.
- **macOS:** open each TTF and click Install, or copy them to `~/Library/Fonts`.
- **Linux:** copy `fonts/ttf/*.ttf` to `~/.local/share/fonts/vanadium/` and run `fc-cache -f`.
- **Web:**
  `@font-face { font-family: "Vanadium"; src: url(Vanadium-Regular.woff2) format("woff2"); font-weight: 400; }`
  and one rule each for Bold (700), Oblique (`font-style: italic`) and Bold Oblique.

## Substitution rule

Vanadium stands in for Verdana **only when Verdana is not installed**. From 1.100 it matches Verdana's widths, so
documents keep their layout.

fontconfig (`/etc/fonts/conf.d/30-impossible-vanadium.conf`):

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Verdana</family>
    <accept><family>Vanadium</family></accept>
  </alias>
  <alias binding="same">
    <family>Tahoma</family>
    <accept><family>Vanadium Condensed</family></accept>
  </alias>
</fontconfig>
```

`accept` only adds Vanadium after any installed Verdana, so a real Verdana still wins. Keep `binding="same"`: the
widths now match, but a document should still use the real Verdana when it is there.

Windows (`HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`), for systems without Verdana:

```reg
Windows Registry Editor Version 5.00

[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Verdana"="Vanadium"
```

Add this entry only on systems where Verdana is not installed.

## Rebuilding

`source/build_vanadium.py DEJAVU_TTF_DIR OUT_DIR` rebuilds all nine fonts from the DejaVu 2.37 release (Python 3,
fontTools, skia-pathops). `source/verify_vanadium.py DEJAVU_TTF_DIR OUT_DIR` repeats the identity check. `build-log.txt`
lists what was added to each style.

Version 1.100 is built from the 1.000 fonts: `source/msmetrics.py VERDANA.TTF OUT.json` (run once per Verdana style,
on your own licensed copy) reads only the advance widths and line-spacing values into JSON;
`source/build_vanadium_1100.py VANADIUM_1000_TTF_DIR JSON_DIR OUT_DIR` respaces the fonts (using `source/respace.py`)
and writes `build-log-1.100.txt`; `source/verify_respace.py OLD.ttf NEW.ttf REF.json` repeats the checks. The JSON
files and Verdana itself are not included.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `IMPO` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is `README.md` in the parent `impossible-fonts` folder.

## Version history

- **1.100 (15 December 2026):** spaced to Verdana's advance widths and line spacing (see Metric compatibility), with
  kerning adjusted to keep every pair's spacing. ExtraLight takes Regular's widths; Condensed is unchanged apart from
  the version. The description record no longer calls Vanadium a modified version of itself (it now names DejaVu Sans
  2.37). OTS passes for all nine fonts; fontbakery reports the same findings as 1.000 (`fontbakery.txt`).
- **1.000 (15 December 2026):** first release.
