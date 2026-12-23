<!-- guide: sources="pack/families.json#families.titanium pack/bases.json#titanium families/titanium/source/build_titanium.py" digest=0178e3be41bf36561e5ece82 reviewed=2026-12-23 -->
# Titanium 1.002

[Current pack checks](../../../docs/quality/titanium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 2360 to 2366 of 2788 shared characters match in width across 4 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

Version 1.002 supplies the missing PANOSE family, serif and proportion values in Regular from the three matching styles. GDI can now select the real Bold, Italic and Bold Italic files. Drawings and spacing are unchanged.

Version 1.001 removes replacement font names from the name table. The drawings, advances and layout tables match version 1.000.

Titanium is the Impossible OS serif for documents, books and reports that ask for **Times New Roman**. It keeps the advances of Tinos.

- Version: 1.002 (21 December 2026).
- Base: **Tinos** 1.340, from the official Google Fonts repository (github.com/google/fonts, `ofl/tinos`).
  Tinos was designed as a substitute for Times New Roman.
- Licence: SIL Open Font License 1.1 (see `OFL.txt`). Tinos has no Reserved Font Name. The Tinos
  copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added. The Tinos
  trademark notice was removed from the name table because this family is not called Tinos.

## Styles

| Weight | Upright | Italic |
|--------|---------|--------|
| 400 Regular | Titanium-Regular | Titanium-Italic |
| 700 Bold | Titanium-Bold | Titanium-BoldItalic |

The four styles form one family, "Titanium", so the B and I buttons in apps work. No variable font:
Tinos only exists as four static styles, and Times New Roman has only these four.

Files: `fonts/ttf` (hinted with ttfautohint for Windows), `fonts/woff2` (web).

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/RxnT3LFpr347naxca7QDct
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

Tinos was designed for Times New Roman documents, but as a typesetting font it is thin: no small caps,
no old-style or tabular figure choices that work, no fraction or superior features. Titanium adds them,
each built from the font's own drawings (capitals, figures and superiors) so they match the style.
None of these changes any existing glyph's width or shape; they only appear when an app turns the
OpenType feature on.

1. **Small caps** (`smcp` and `c2sc`) for Latin, Greek and Cyrillic, 740 glyphs per style.
   They are scaled from the capitals and then thickened so their stems match the lowercase, rather than
   looking thin like fake small caps. ß becomes SS, and capital ẞ works with `c2sc`. Small caps have their
   own kerning (scaled from the capitals' kerning) and accent positions.
   ![](images/1-small-caps.png)
2. **Old-style figures** (`onum`) and **proportional figures** (`pnum`). Tinos lists these features but
   they did nothing useful. ![](images/2-figures.png)
3. **Real tabular figures** (`tnum`). Tinos kerns 1 against 1 (up to 152 units), so "1111" in a table
   was narrower than "2222" even with tabular figures on. Titanium's tabular figures are separate glyphs
   with no kerning, so columns of numbers line up. They work with old-style figures, fractions,
   numerators and denominators too.
4. **Fractions** (`frac`, plus `numr` and `dnom`): type 3/4 and get a proper fraction.
5. **Superiors, inferiors and ordinals** (`sups`, `subs`, `sinf`, `ordn`): E = mc², H₂O, 1ª, 2º.
   ![](images/3-fractions-sups.png)
6. **Case-sensitive forms** (`case`) and **slashed zero** (`zero`). ![](images/4-case-zero-tnum.png)
7. **Invisible characters are invisible.** Tinos drew ink in the line separator, paragraph separator,
   medium math space, word joiner and zero-width no-break space. They are now empty (their widths are kept).
8. **Font tables cleaned up**: script records for default, Latin and Cyrillic text so features work in
   every language, a STAT table so apps group the styles, vendor ID RZNT, fresh hinting from ttfautohint.

Not added: standard ligatures (fi, fl). Tinos's f doesn't collide with i or l, and Times New Roman
doesn't use them by default, so they would change nothing a reader notices.

## Metric compatibility: passed

Checked by script (`source/verify_metrics.py`) for every style against Tinos 1.340:

- Advance widths: 0 of 3,285 base glyphs changed.
- Outlines: 0 changed, apart from the five invisible characters above.
- Shaping: 564 test lines (English, European languages, Greek, Cyrillic, numbers, punctuation,
  kerning pairs) shaped with HarfBuzz with default features: 0 differences in glyphs or positions.
- The vertical metrics match Tinos. The four direct comparisons also agree on all nine line indicators with Times New Roman.

## Coverage

3,011 characters, about 4,110 glyphs per style (Tinos has 3,285). Latin (including Vietnamese),
Greek, Cyrillic, Hebrew, plus symbols, the same as Tinos. Titanium adds no new characters, only
new forms (small caps and figure styles) reached through OpenType features.

OpenType features: c2sc, case, ccmp, dlig, dnom, frac, lnum, numr, onum, ordn, pnum, sinf, smcp, subs,
sups, tnum, zero, and kerning and mark positioning from Tinos.

## How it was checked

- Every new glyph in every style was drawn out on glyph sheets and looked at
  (`docs/checks/ti-*.png`: three sheets per style).
- Text was rendered at 9 to 16 px next to Tinos in all four styles: same line lengths, comparable
  hinting. Display sizes were checked at 120 px and above.
- OTS (the font sanitiser browsers use): all four styles pass.
- Fontbakery: report in `docs/checks/fontbakery.txt`. The failures that remain are inherited from
  Tinos and kept on purpose, because changing them would change line spacing or break compatibility:
  vertical metrics that differ from Google's recommendations, underline thickness and typo ascender
  that differ between styles (as in Times New Roman), a zero-width U+0488 combining sign, and three
  rare letters without a case partner (U+1D8E, U+2184, U+A794). Fontbakery's failures for kerning
  between tabular 1s, missing STAT and ink in invisible characters, which Tinos had, are fixed.

## Known rough edges

- Small caps and old-style figures are derived from the existing capitals and figures by scaling and
  thickening, not drawn by hand. They are clean and even at text sizes; at poster sizes a type designer
  would see that the serifs on small caps are slightly heavier than on the lowercase.
- In Bold, numerators and denominators (used by `frac`) are a little light, because they come from
  Tinos's own superior figures, which are drawn light.
- Tinos's original hinting was replaced by ttfautohint. At 9 to 16 px on Windows the result looks
  comparable, but it is not identical to Tinos's hand-tuned hints.
- Greek and Cyrillic small caps follow the capitals' shapes; a native reader has not reviewed them.

## Install

- **Windows**: open `fonts/ttf`, select the four files, right-click and choose Install (or Install for
  all users).
- **macOS**: double-click each file in `fonts/ttf` and click Install Font in Font Book.
- **Linux**: copy the four files to `~/.local/share/fonts/` (or `/usr/share/fonts/` for everyone) and
  run `fc-cache -f`.
- **Web**: use the files in `fonts/woff2`:

```css
@font-face { font-family: "Titanium"; src: url("Titanium-Regular.woff2") format("woff2"); font-weight: 400; font-style: normal; }
@font-face { font-family: "Titanium"; src: url("Titanium-Italic.woff2") format("woff2"); font-weight: 400; font-style: italic; }
@font-face { font-family: "Titanium"; src: url("Titanium-Bold.woff2") format("woff2"); font-weight: 700; font-style: normal; }
@font-face { font-family: "Titanium"; src: url("Titanium-BoldItalic.woff2") format("woff2"); font-weight: 700; font-style: italic; }
body { font-family: "Times New Roman", Titanium, serif; font-feature-settings: normal; }
.small-caps { font-variant-caps: small-caps; }
```

## Substitution rule

Use Titanium for Times New Roman only when Times New Roman itself is not installed.

Linux (fontconfig), for example in `/etc/fonts/conf.d/30-impossible-titanium.conf`:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Times New Roman</family>
    <accept><family>Titanium</family></accept>
  </alias>
  <alias binding="same">
    <family>Times</family>
    <accept><family>Titanium</family></accept>
  </alias>
</fontconfig>
```

`accept` puts Titanium after Times New Roman, so a real Times New Roman still wins.

Windows (only on a system without Times New Roman), registry key
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`:

```
"Times New Roman"="Titanium"
```

## Building from source

`source/` holds the build scripts. With Python 3, fontTools 4.69, skia-pathops, ttfautohint-py and
brotli installed, and the four Tinos 1.340 TTFs in a folder:

```
python3 source/build_titanium.py TINOS_DIR OUT_DIR
python3 source/verify_metrics.py TINOS_DIR/Tinos-Regular.ttf OUT_DIR/ttf/Titanium-Regular.ttf
```

`glyphsheet.py` and `rtext.py` draw the glyph sheets and sample lines used for checking.

## Collection review (16 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `IMOS` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The "Rough edges" heading was renamed "Known rough edges", as in the other families.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is the [README](../../../README.md) at the repository root.
