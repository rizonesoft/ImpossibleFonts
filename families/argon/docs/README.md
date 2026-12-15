# Argon 1.100

Argon is the Impossible OS sans serif for documents and web pages that ask for **Arial**. It is a modified version of
**Arimo 1.341**. Every character Argon shares with Arial has exactly Arial's width, and lines are spaced like Arial's,
so text set in Arial keeps its line breaks and page length when Argon stands in for it.

- Version: 1.100 (15 December 2026). See Version history at the end.

![Arimo and Argon compared](images/before-after.png)

## Base and licence

- Base: Arimo 1.341, variable `wght` 400–700, roman and italic, from the official Google Fonts repository
  (`google/fonts`, folder `ofl/arimo`). Designer: Steve Matteson.
- Licence: SIL Open Font License 1.1. The full text is in `../OFL.txt`. Arimo declares **no Reserved Font Name**,
  but the name "Arimo" has been removed from every name-table record anyway, and the fonts are called Argon.
- Copyright line in every font: `Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo).
  Modifications (c) 2026 Rizonetech / Impossible OS.`
- Argon is free to use, bundle, modify and redistribute under the OFL. It must not be sold by itself.

## What it replaces

| Requested font | Served by |
|---|---|
| Arial, Arial Bold, Arial Italic, Arial Bold Italic | Argon Regular, Bold, Italic, Bold Italic |
| Arial (any weight 400–700 in CSS) | Argon variable fonts |
| Helvetica, Helvetica Neue (optional, same metrics as Arial) | Argon |

## What improved compared with Arimo

All 160 new characters are drawn to fit Arimo: box drawing and blocks use Arimo's own cell and line weight, arrows
reuse Arimo's arrow shaft, and the letter-like additions are built from Arimo's own outlines at both masters, so they
follow the weight axis.

1. **160 new characters** (3,010 → 3,170 mapped characters):
   - 88 box-drawing characters Arimo lacked: heavy and mixed heavy/light lines, dashed lines, rounded corners ╭╮╯╰,
     diagonals ╱╲╳ and half lines. With Arimo's 40 light/double ones, the whole U+2500 block is now covered, so
     terminal and tree output (`tree`, `htop`, Markdown tables) no longer falls back to another font.
   - 24 block elements (▁▂▃▅▆▇ ▉▊▋▍▎▏ ▔▕ and the quadrants ▖▗▘▙▚▛▜▝▞▟). The block range is now complete, so
     sparklines and progress bars render.
   - Arrows ↖↗↘↙ and double arrows ⇐⇑⇒⇓⇔⇕.
   - Keyboard symbols ⌘ ⌥ ⇧ ⌫ ⏎ ↵ ⇥ ⇤ ⎋ for shortcut hints in menus and docs.
   - Interface marks ✓ ✔ ✗ ✘, triangles △ ▽ ▷ ◁ ▶ ◀, diamonds ◆ ◇, stars ★ ☆, midline ellipsis ⋯, diameter ⌀.
   - Bitcoin sign ₿.
   - Vulgar fractions ⅐ ⅑ ⅕ ⅖ ⅗ ⅘ ⅙ ⅚ ↉ (Arimo had only ¼ ½ ¾ ⅓ ⅔ ⅛ ⅜ ⅝ ⅞).
   - Capitals Ꞔ Ᶎ Ↄ, so the lowercase ꞔ ᶎ ↄ that Arimo already had now have their case partners.
2. **OpenType features** Arimo did not have:
   - `frac`: type `1/2` or `11/16` and get a real fraction. Only digits next to a slash change, so years and times in the
     same paragraph stay normal.
   - `sups`, `subs`, `sinf`, `numr`, `dnom`: superscript and subscript figures and signs (x², H₂O).
   - `ordn`: 1ª 2º.
   - `zero`: slashed zero, to tell 0 from O in codes and serial numbers.
   - `ss01` "Clear I and l": serifed capital I and tailed l, so Il1 and "Illinois" read without guessing. Arial
     itself has this problem; the alternates are opt-in, so default text looks exactly like Arimo.
   - `case`: brackets, hyphens, dashes, guillemets, ¡ ¿, middle dot, bullet and @ move up to sit with capitals.
3. **Hinted static fonts.** Arimo ships unhinted. Argon's static TTFs are hinted with ttfautohint (Windows
   compatibility mode), which keeps stems crisper at 9–16 px on Windows.
4. **Four static weights per style** (Regular, Medium, SemiBold, Bold, each with italic) cut from the variable fonts,
   so apps without variable-font support can still pick Medium and SemiBold.

## Metric compatibility with Arial

Version 1.100 was checked against Arial itself (Regular, Bold, Italic and Bold Italic, version 7.07), not only against
Arimo. Results are in `metric-check-1.100.txt`; the build log, with every changed glyph, is `build-log-1.100.txt`.

- **Advance widths.** All 2,571 characters Argon shares with Arial now have Arial's exact width in each of the four
  styles. Arimo differed in 269 characters in Regular, 290 in Bold, 267 in Italic and 279 in Bold Italic. Ordinary
  Latin text (Basic Latin, Latin-1 apart from µ in Bold, and Latin Extended-A), figures and punctuation already matched; the changes are
  in Hebrew (about 80 per style, including ₪ and ℵ ℶ ℷ ℸ), rare Latin letters and modifier letters (about 160 per
  style, mostly Latin Extended-D/E and phonetic letters), about 25 Greek and Cyrillic letters (for example Ͱ ͱ ͷ and
  Ԕ to ԯ), and a few signs: ƒ (much wider in Arial), ‖, ⁿ, ₾, and in Bold µ and the currency signs ₶ ₷ ₸ ₺ ₻ ₼.
- **Weights 500 and 600.** Arial has only Regular and Bold. The variable fonts match Arial at 400 and 700; in between,
  widths move smoothly between the two, and the Medium and SemiBold statics follow them (checked: every width lies
  between Arial Regular's and Arial Bold's).
- **Combining accents** stay zero-width, as before. Arial gives some of them a width, but text engines zero the width
  of a mark, and a wide mark would break accent placement.
- **Line spacing.** The hhea, typo and win values are now Arial's: hhea 1854 / -434 / 67, typo 1491 / -431 / 307
  (Italic -425), win 1854 / 434, with USE_TYPO_METRICS off as in Arial. 1.000 kept Arimo's values (typo 1854 / -434
  / 67 with USE_TYPO_METRICS on, win 2136 / 797), so lines in Windows GDI apps were about 28% taller than Arial's. The
  1.000 notes said Arial's real values could not be confirmed; they were read from Arial itself for 1.100.
- **How.** Only the space around each glyph changed. Each outline moved sideways, the width change shared between its
  side bearings in proportion to them, in both the Regular and Bold masters, with the variation data corrected so
  every weight in between is also a pure sideways move. Accented letters follow their base letter; mark anchors,
  ligature carets and component positions moved with them. No glyph needed scaling.
- Only advance widths and line-spacing values were read from Arial. No outline, kerning or other data was copied,
  and no Microsoft file is part of Argon or its source.
- Checked by script at weights 400 and 700, upright and italic: widths match Arial, every outline is identical or
  moved sideways only (no exceptions), mark placement by anchor is unchanged (7,098 base and mark pairs per style,
  apart from the one case under Known rough edges), and all kerned pairs that involve a moved glyph (90 to 95 per
  style) keep their spacing exactly. The eight static fonts were checked against Arial's widths too, and their
  character maps and glyph lists are unchanged from 1.000.
- The 1.000 check against Arimo (`metric-check.txt`) still describes 1.000; from 1.100 Argon differs from Arimo
  exactly where Arimo differed from Arial.

## What was not changed, and why

- **Kerning and outlines are untouched**, apart from the sideways moves above.
- **Kerning between 1 and 1** is kept. Fontbakery flags it, but Arimo and Arial both kern this pair, and removing it
  would change line widths.
- **U+A717 has zero width**, inherited from Arimo. It is a modifier tone letter; giving it width would break the
  metric match, so it stays.
- No new scripts were added. Arimo's Latin, Greek, Cyrillic and Hebrew coverage is unchanged.

## Coverage

- 3,170 characters: Latin (including Vietnamese and most European languages), Greek, Cyrillic, Hebrew, plus the
  symbol blocks listed above.
- Static fonts: 3,494 glyphs (roman), 3,499 (italic).

## OpenType features

GSUB: `aalt case ccmp dlig dnom frac locl numr ordn sinf ss01 subs sups zero`. GPOS: `kern mark mkmk` (from Arimo).

## Weights and files

| File | Weight | Style linking |
|---|---|---|
| `fonts/ttf/Argon-Regular.ttf` | 400 | Argon / Regular |
| `fonts/ttf/Argon-Italic.ttf` | 400 | Argon / Italic |
| `fonts/ttf/Argon-Bold.ttf` | 700 | Argon / Bold |
| `fonts/ttf/Argon-BoldItalic.ttf` | 700 | Argon / Bold Italic |
| `fonts/ttf/Argon-Medium.ttf`, `-MediumItalic.ttf` | 500 | family "Argon Medium", typographic family "Argon" |
| `fonts/ttf/Argon-SemiBold.ttf`, `-SemiBoldItalic.ttf` | 600 | family "Argon SemiBold", typographic family "Argon" |
| `fonts/variable/Argon[wght].ttf`, `Argon-Italic[wght].ttf` | 400–700 | variable |
| `fonts/woff2/` | all of the above | for the web |

## How it was checked

- Every new glyph, in all eight styles, was rendered to sheets and looked at, together with the Arimo glyphs around it.
- For 1.100, text and Hebrew at 28 and 56 px next to Arial: same line lengths, and the moved glyphs were looked at in
  context in Regular, Bold and Bold Italic.
- Unchanged glyphs were checked by script (`metric-check.txt`), not by eye one by one, because they are Arimo's own
  outlines and widths.
- Sample text with all features was rendered at 9, 11, 13 and 16 px with hinting, and at 40–120 px for display.
- OTS (the browser font sanitiser) passes for all 10 fonts and all 10 web fonts (1.100).
- Fontbakery `check-universal`: the failures inherited from Arimo remain (1-1 kerning, U+A717 zero width).
  Reports: `fontbakery-static.txt`, `fontbakery-variable.txt` (1.100).
- New in 1.100, on purpose: fontbakery reports that the win line limits do not cover every glyph, that the typo and
  hhea values differ, and that the italics' typo descender differs from the uprights'. All three come from using
  Arial's own values, which matching its line spacing needs. The two ERROR lines in the variable report are the
  online family-name check, whose service could not be reached from the build machine; they are not font problems.

## Known rough edges

- **Arial's widths on Arimo's shapes.** Arial's Hebrew is narrower than Arimo's, so Argon's Hebrew letters now sit
  closer together, most of all in Bold (for example א touches its neighbours in some pairs). Some rare
  letters overlap their neighbours slightly where Arial's are much narrower, for example ꝵ, Ꝝ, ⱽ, ỻ, Ԙ and the
  modifier letters ᵻ ᶦ ᶧ. ƒ now sits in Arial's much wider space.
- **Clipping in older Windows apps.** Arial's win limits (1854 / 434) are lower than Arimo's. The box-drawing
  characters (which are drawn taller than the line so that rows join) and 55 to 92 rare characters per style, such as Ǻ, Ȁ,
  stacked Greek accents and ℊ, reach past them, so Windows GDI apps may trim their tips. Browsers and modern apps do
  not clip.
- Latin combining accents placed on the Hebrew presentation form אּ (U+FB30) sit up to 131 units further left than in
  1.000. That combination does not occur in real text.
- The new symbols (arrows, checks, stars, keys, box drawing) are the same in every weight and stay upright in italic.
  That follows Arimo's own convention for symbols, but ★ or ⌘ next to bold text will look lighter than the text.
- The `case` shifts are a fixed amount per glyph; they are measured from each glyph's own outline, but have not been
  tuned by an optician's eye for every combination.
- The midline ellipsis ⋯ is Arimo's ellipsis raised to the minus sign's height, and ⌀ is drawn geometrically. Both are
  plain but consistent.
- `frac` treats a date such as 2025/12/15 as a fraction if the feature is turned on for it. That is how most fonts
  behave; leave `frac` off for dates.
- Hinting is automatic (ttfautohint). It is a clear gain over Arimo's unhinted fonts, but it is not hand-tuned like
  Arial's own hinting.

## Specimen

A private specimen page (side by side with the base, features, styles, sizes and every character): https://claude.ai/artifact/5riPb3ViJ4L8NTiDED761i. A copy of the page and its fonts is in `../specimen/`; `source/specimen_gen.py` rebuilds it.

## Install

- **Windows:** select the TTFs in `fonts/ttf`, right-click, Install for all users.
- **macOS:** open each TTF and click Install, or copy them to `~/Library/Fonts`.
- **Linux:** copy `fonts/ttf/*.ttf` (or the variable fonts) to `~/.local/share/fonts/argon/` and run `fc-cache -f`.
- **Web:** use the WOFF2 files, for example
  `@font-face { font-family: "Argon"; src: url(Argon[wght].woff2) format("woff2"); font-weight: 400 700; }`.

## Substitution rule

Argon stands in for Arial **only when Arial is not installed**.

fontconfig (`/etc/fonts/conf.d/30-impossible-argon.conf`):

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Arial</family>
    <accept><family>Argon</family></accept>
  </alias>
  <alias binding="same">
    <family>Helvetica</family>
    <accept><family>Argon</family></accept>
  </alias>
</fontconfig>
```

`accept` only adds Argon after any installed Arial, so a real Arial still wins.

Windows (`HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`), for systems without Arial:

```reg
Windows Registry Editor Version 5.00

[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Arial"="Argon"
```

Add this entry only on systems where Arial is not installed.

## Rebuilding

`source/build_argon.py ARIMO_DIR OUT_DIR` rebuilds everything from Arimo's two variable fonts (Python 3, fontTools,
ttfautohint-py, skia-pathops). `source/verify_argon.py ARIMO_DIR OUT_DIR` repeats the metric check.

Version 1.100 is built from the 1.000 fonts. `source/msmetrics.py ARIAL.TTF OUT.json` (run once per Arial style,
on your own licensed copy) reads only the advance widths and line-spacing values into JSON. Then:

```
python3 source/build_argon_1100.py ARGON_1000_FONTS_DIR ARIAL_JSON_DIR OUT_DIR
python3 source/verify_respace.py OLD_INSTANCE.ttf NEW_INSTANCE.ttf ARIAL.json
```

`build_argon_1100.py` uses `source/respace.py` (the same code as Germanium 1.100 and Vanadium 1.100);
`verify_respace.py` also needs uharfbuzz. The JSON files and Arial itself are not included.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `IMPO` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is `README.md` in the parent `impossible-fonts` folder.

## Version history

- **1.100 (15 December 2026):** spaced to Arial's advance widths and line spacing, checked against Arial itself (see
  Metric compatibility). Name table corrected: the line "Argon is a trademark of Google Inc." (name ID 7) was removed,
  because Argon is not a trademark of Google and the base's trademark line does not apply to it; the description
  (name ID 10) said Argon was "a modified version of Argon" and now says it is a modified version of Arimo, with the
  new metric match; the vendor URL (name ID 11) now points to rizonetech.com instead of the base's, and the base
  designer's studio URL (name ID 12) was removed, as in Titanium. All three slips came from the 1.000 build.
- **1.000 (15 December 2026):** first release.
