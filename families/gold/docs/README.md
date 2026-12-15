# Gold 1.000

Gold is the Impossible OS Garamond: a classic Renaissance old-style serif for books, invitations,
certificates and formal documents. It stands in for **Garamond** (the Monotype Garamond that comes with
Microsoft Office) on systems where Garamond is not installed. Lines are spaced like Garamond's, and Gold
has a true Bold Italic, which Garamond lacks. Unlike most families in this collection, Gold does **not**
take Garamond's character widths (see Metric compatibility for why), so text set in Garamond reflows a
little.

- Version: 1.000 (15 December 2026).
- Base: **EB Garamond** 1.003 (variable, weight 400 to 800, upright and italic) by Georg Duffner and
  Octavio Pardo, from the official Google Fonts repository (github.com/google/fonts, `ofl/ebgaramond`,
  commit 106a4a6d377987459ae5e68673a4570f13b957fb). The two unmodified files are in `source/base/`.
- Licence: SIL Open Font License 1.1 (see `OFL.txt`). Checked: EB Garamond declares no Reserved Font Name,
  so a renamed, modified version may be distributed under the OFL. The copyright line "Copyright 2017 The EB
  Garamond Project Authors" is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added. The name
  "EB Garamond" is no longer used in any font name. "Garamond" alone is a historical typeface name, not a
  trademark of Monotype's font, and Gold does not use it in its font names either.
- Name check: other fonts called **Gold** exist (by FontMesa, sold on MyFonts, Fontspring and FontShop; by
  TypeType; and one on YouWorkForThem). None is a system font, but a font manager could show two "Gold"
  families if one of them is installed. The name was kept, as the collection's naming rules ask (clashes are
  reported, not renamed).

## Styles

Two variable fonts (weight 400 to 800) and ten static fonts:

| Weight | Upright | Italic |
|--------|---------|--------|
| 400 Regular | Gold-Regular | Gold-Italic |
| 500 Medium | Gold-Medium | Gold-MediumItalic |
| 600 SemiBold | Gold-SemiBold | Gold-SemiBoldItalic |
| 700 Bold | Gold-Bold | Gold-BoldItalic |
| 800 ExtraBold | Gold-ExtraBold | Gold-ExtraBoldItalic |

Regular, Italic, Bold and Bold Italic form the four-style family "Gold", so the B and I buttons in apps work.
Medium, SemiBold and ExtraBold appear as "Gold Medium", "Gold SemiBold" and "Gold ExtraBold" in older Windows
apps, and under "Gold" in apps that read typographic family names.

**The missing Bold Italic.** Garamond as shipped with Office has Regular, Italic and Bold only. When a
document asks for Garamond Bold Italic, Windows slants the Bold by machine. Gold has a real Bold Italic
(EB Garamond's italic at weight 700), so a document that falls back to Gold gets true italic letterforms in
bold, not a slanted upright.

Files: `fonts/ttf` (static, hinted with ttfautohint for Windows), `fonts/variable` (unhinted, as EB Garamond
ships), `fonts/woff2` (web, all twelve).

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/BA4MD1WXhthAVjkVNcEERH
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Garamond's line spacing.** EB Garamond spaces lines 1.305 em apart (1.437 em in older Windows apps);
   Garamond spaces them 1.125 em apart. Gold uses Garamond's 1.125 em (hhea and typo 862 / -263 / 0,
   USE_TYPO_METRICS on), so a page set in Garamond keeps its number of lines. See Metric compatibility for the
   older Windows apps.
2. **Ten static fonts with Windows hinting** from the variable fonts, including a true Bold Italic (above), with
   proper style names and linking, so Gold installs and behaves like a normal four-style family in Office.
3. **Characters EB Garamond lacked**:
   - upright and italic: reversed comma quote ‛ (U+201B), drawn as its own outline, slanted in the italic;
   - upright: double low line ‗ (U+2017), which Garamond has;
   - italic: 33 characters the upright had and the italic did not, now mapped to the italic's own glyphs:
     superscript figures ¹ ² ³ ⁰ ⁴ to ⁹ (from the italic superiors), small capital letters ᴀ ᴄ ᴅ ᴇ ᴊ ᴋ ᴍ ᴏ ᴘ ᴛ
     ᴜ ᴠ ᴡ ᴢ ʙ ɢ ɪ ɴ ʀ ʏ ʜ ʟ (from the italic small caps) and the hyphenation point ‧.
   ![](images/gold-1-added-characters.png)
4. **Font tables cleaned up**: new names, vendor ID RZNT, embedding set to installable, a STAT table in every
   static font.

Everything EB Garamond already had is kept unchanged: its outlines and widths (checked, 0 changes at all
five weights), small caps, petite caps, old-style and lining figures, fractions, superiors and inferiors,
ordinals, historical ligatures, swashes and its seven stylistic sets.

![](images/gold-2-styles.png)

## Metric compatibility with Garamond

Checked against Garamond 2.40 (Regular, Italic and Bold). Results in `docs/checks/metric-check-1.000.txt`.

- **Line spacing: matches.** hhea and typo 862 / -263 / 0 at 1000 units per em is Garamond's hhea
  1765 / -539 / 0 at 2048 units: lines 1.125 em apart in browsers, DirectWrite apps (current Word, for
  example), macOS and Linux, as with Garamond.
- **Older Windows (GDI) apps: close, not identical.** GDI apps space lines by the win values. Garamond's are
  1765 / 539 (1.125 em). EB Garamond's descenders reach lower than Garamond's (g, j, p, q, y go to about
  -260 to -317), so Garamond's win values would cut the bottoms off ordinary letters in those apps. Gold uses
  890 / 320 (1.21 em), which covers every Western and Central European letter at every weight. In GDI apps
  Gold's lines are therefore about 7.5% further apart than Garamond's.
- **Advance widths: not matched, on purpose.** Monotype Garamond and EB Garamond are different drawings of
  Garamond's type, with different proportions (Monotype's italic in particular is much narrower). Measured on
  the 73 basic letters, figures and punctuation, fitting EB Garamond into Garamond's widths would have
  squeezed or spread 32 of them noticeably in Regular, 46 in Bold and 68 in Italic, which would visibly
  spoil the design. Gold keeps EB Garamond's own widths and spacing. In plain prose, compared with Garamond,
  Gold Regular runs about 3% narrower, Bold about 1% narrower, Bold Italic about 1% narrower than Garamond's
  slanted Bold, and Italic about 9% wider. A document laid out in Garamond will rewrap, and long italic
  passages may run longer.
- Only advance widths and line-spacing values were read from Garamond (into JSON, with
  `source/msmetrics.py`), to measure the above. No outline, kerning or other data was copied, and no
  Microsoft file is part of Gold, its source or its zip.

## Coverage

2,093 characters upright and 2,006 italic (EB Garamond: 2,091 and 1,972): Latin for Western, Central and
Eastern European languages and Vietnamese, Greek (with polytonic) and Cyrillic, plus a wide set of
IPA, historical and typographic characters.

Not covered, though Garamond has them: the 76 DOS-era symbols in Windows' WGL4 set: box drawing (─ │ ┌ ═ ║ …),
blocks and shades (█ ▀ ▄ ░ ▒ ▓), card suits, smileys and the like (☺ ☻ ♠ ♣ ♥ ♦ ♪ ♫ ► ◄ ○ ● ◘ ◙), and ↨ ∟ ∩ ≡
⌂ ⌐ ⌠ ⌡. Nobody sets these in Garamond on purpose; they fall back to another font.

OpenType features: aalt, c2pc, c2sc, case, dlig, dnom, frac, hist, hlig, liga, lnum, locl, numr, onum, ordn,
pcap, pnum, rlig, sinf, smcp, ss01 to ss07, subs, sups, swsh, tnum (the italic also has init and fina), plus
kerning and mark positioning from EB Garamond.

## How it was checked

- `source/verify_gold.py`: every one of EB Garamond's glyphs keeps its advance width and outline in all ten
  static fonts (0 changes); lists the added glyphs and characters; prints the line metrics next to
  Garamond's.
- The added glyphs were drawn at 110 to 120 px at weights 400 and 800, upright and italic, from both the
  static and the variable fonts (the variable ‛ follows the weight).
- Text at 9 to 16 px with the Windows hinting: `docs/checks/waterfall-*.png`.
- OTS (the font sanitiser browsers use): all twelve fonts pass.
- Fontbakery (`check-universal`, report in `docs/checks/fontbakery.txt`, statics first, then the variable
  fonts). What remains:
  - win ascent and descent lower than the tallest and deepest glyphs: on purpose (see above and Known rough
    edges);
  - a few letters without a case partner and stylistic sets without names, and in the variable fonts a few
    interpolation warnings (Ɩ, ƥ, a flat acute): inherited from EB Garamond;
  - the name check could not reach its online service.

## Known rough edges

- **Clipping in older Windows apps.** 26 to 42 characters, depending on the weight, reach above the win
  limit of 890 (stacked Vietnamese capitals, Ǻ and similar rare accented capitals), and in ExtraBold one rare
  symbol reaches below -320. No Western or Central European letter does. GDI apps that clip to
  those limits can cut them; browsers, DirectWrite, macOS and Linux do not clip.
- **Tight lines with stacked accents.** With Garamond's 1.125 em spacing, stacked Vietnamese capital accents
  can touch the descenders of the line above, as they would in Garamond.
- Widths differ from Garamond's (see Metric compatibility).
- The italic still lacks some IPA and archaic Greek characters that the upright has, because EB Garamond has
  no italic drawing for them; they fall back to the upright in most apps.
- Hinting is ttfautohint's, not hand-tuned. The variable fonts are unhinted, as EB Garamond ships them.

## Install

- **Windows**: open `fonts/ttf`, select the ten files, right-click and choose Install. (Or install the two
  files in `fonts/variable` instead; don't install both sets.)
- **macOS**: double-click the files in `fonts/ttf` (or `fonts/variable`) and click Install Font.
- **Linux**: copy the files to `~/.local/share/fonts/` (or `/usr/share/fonts/`) and run `fc-cache -f`.
- **Web**:

```css
@font-face { font-family: "Gold"; src: url("Gold[wght].woff2") format("woff2"); font-weight: 400 800; font-style: normal; }
@font-face { font-family: "Gold"; src: url("Gold-Italic[wght].woff2") format("woff2"); font-weight: 400 800; font-style: italic; }
body { font-family: Garamond, Gold, serif; }
.small-caps { font-variant-caps: small-caps; }
```

## Substitution rule

Use Gold for Garamond only when Garamond itself is not installed.

Linux (fontconfig): `substitution/46-impossible-os-gold.conf`, for example copied to `/etc/fonts/conf.d/`:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Garamond</family>
    <accept><family>Gold</family></accept>
  </alias>
</fontconfig>
```

Windows (only on a system without Garamond): `substitution/gold-font-substitutes.reg`, which sets under
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`:

```
"Garamond"="Gold"
```

## Building from source

With Python 3, fontTools 4.69, ttfautohint-py and brotli installed:

```
python3 source/build_gold.py source/base OUT_DIR
python3 source/verify_gold.py source/base OUT_DIR [GARA.json]
```

`build_gold.py` writes `OUT_DIR/variable`, `OUT_DIR/unhinted`, `OUT_DIR/ttf` and `OUT_DIR/build-log.txt`.
The optional `GARA.json` (from `source/msmetrics.py GARA.TTF GARA.json`, run on your own licensed copy of
Garamond) only adds Garamond's line metrics to the report; it is not included. `source/sheet.py`, `zoom.py`,
`waterfall.py` and `docimages.py` draw the check sheets and the pictures in these docs.
`python3 source/make_specimen.py gd OUT_DIR/variable/Gold[wght].ttf specimen` writes the specimen page (its web fonts go in `specimen/f/`).

## Version history

- **1.000 (15 December 2026):** first release.
