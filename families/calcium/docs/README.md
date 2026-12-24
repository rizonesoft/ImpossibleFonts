<!-- guide: sources="pack/families.json#families.calcium pack/bases.json#calcium families/calcium/source/build_calcium.py families/calcium/source/build_calcium_1100.py families/calcium/source/build_carbon.py families/calcium/source/finish_new.py families/calcium/source/respace.py" digest=332f36440c0ee63fd7d6f3468c4aea89d171381d10b0bfa8bfddeee5 reviewed=2026-12-24 -->
# Calcium 1.103

[Current pack checks](../../../docs/quality/calcium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 771 to 781 shared characters match in width per style across 4 directly compared styles. All line fields match. Shaping and fallback can change line breaks.

Calcium is a document serif for files that ask for **Cambria**. The direct comparisons cover Regular, Italic, Bold and Bold Italic.

- Version: 1.103 (24 December 2026). See Version history at the end.
- Base: **Caladea 1.001** by Andrés Torresi and Carolina Giovagnoli (Huerta Tipográfica), from the official
  Google Fonts repository (github.com/google/fonts, `ofl/caladea`). Caladea is described as metric-compatible
  with Cambria, but measured against Cambria 6.99 it is not (see Metric compatibility with Cambria). From 1.100,
  all four styles of Calcium are spaced to Cambria's own widths and use Cambria's line spacing.
- Licence: SIL Open Font License 1.1 (see `../OFL.txt`). Caladea's licence names no Reserved Font Name, and
  Calcium uses its own name anyway. Caladea's copyright line is kept, with "Modifications (c) 2026
  Rizonetech / Impossible OS" added. The copyright and designer fields still credit Caladea's designers.
- Manufacturer Rizonetech / Impossible OS (rizonetech.com), vendor ID `RZNT`, font revision 1.103.

## Styles

| Style | File | Style linking |
|-------|------|---------------|
| Regular | `Calcium-Regular.ttf` | Regular |
| Italic | `Calcium-Italic.ttf` | Italic |
| Bold | `Calcium-Bold.ttf` | Bold |
| Bold Italic | `Calcium-BoldItalic.ttf` | Bold Italic |

The four styles form one family named "Calcium", so the B and I buttons in apps switch between them.
Each font has a STAT table (weight and italic axes), which Caladea doesn't have.
From 1.100 the fonts use 2048 units per em, as Cambria does, and are hinted by ttfautohint (all glyphs, the new ones
included); `fonts/woff2` holds the same fonts for the web.

![Caladea's widths and Cambria's widths](images/7-cambria-widths.png)

## Metric compatibility with Cambria (1.100)

The private comparison checks shared advances and vertical spacing. The reference fonts and their measurements remain on the licensed host.

**Why the first release differed.** Calcium 1.000 retained Caladea's advances and line spacing. The direct comparison with Cambria found differences in all four styles that could change line and page breaks.

**What 1.100 changes.**

- **Advance widths and line spacing.** All four styles use the matching Cambria record for shared letters and line spacing. Combining marks stay at zero width.
  ![Line spacing](images/10-line-spacing.png)
- **Figures.** Default digits line up in columns. The pnum feature selects proportional figures.
  ![Figures](images/8-figures.png)
- **How the widths were matched.** Only the space around each glyph changed: each outline moved sideways, with the
  width change shared between its side bearings in proportion to them (the same code as Argon, Germanium and Vanadium
  1.100, `source/respace.py`). Accented letters follow their base letter; mark anchors and composite offsets move with
  the outline; combining marks keep zero width. Every kerned pair keeps exactly the gap between the two letters' ink it
  had in 1.000 (`checks/kerned-gaps-1.100.txt`: 9,272 of 9,272 pairs in Regular, 11,460 of 11,460 in Bold, 12,738 of 12,738 in
  Italic and 13,599 of 13,599 in Bold Italic).
- **A few glyphs were narrowed.** Where Cambria's width is narrower than Caladea's drawing plus a little space, the
  glyph was squeezed sideways only, keeping at least a quarter of its old side space. Letters are narrowed by no more
  than 15% and symbols by no more than 28%; past that a glyph keeps its shape and overhangs its width evenly, as
  Cambria's own ƒ does.
  - Regular: M (96.6%), U and its accented letters (96.9%), ƒ (85%, overhangs), the horizontal bar ― (82%), ₦ (84%).
  - Bold: ƒ (85%, overhangs), the modifier macron ˉ (85%), ₦ (90%), ₩ (95%), ₱ (89%), and ‼, whose two marks are each
    narrowed to 80% and set closer together so the pair stays clear of its neighbours.
  - Italic: M (92%), ƒ (85%, overhangs), the underscore and double underscore (86% and 83%), the overline ‾ (77%),
    ₤ (99%), ₦ (73%), ₱ (74%), ₽ (90%), ™ (93%).
  - Bold Italic: ƒ (85%, overhangs), £ (92%), ¥ (93%), the underscore and double underscore (84% and 82%), ˉ (74%),
    ― (81%), ‾ (80%), ₤ (98%), ₦ (75%), ₱ (72%), ₽ (88%), ™ (92%), Ω (97%), ∩ (99.9%).
  The spacing accents that accented letters are built from (˜ ˝ ¯) are never narrowed, so ã ñ ő ā keep Caladea's
  accents; where Cambria gives them less room they overhang instead. The italic fraction slash ⁄ also only moves: it
  is drawn to reach under its neighbours, as in Caladea. Accents on the narrowed U and M stay centred.
  ![Narrowed glyphs, 1.000 and 1.100](images/11-narrowed-glyphs.png)
- **Tall capitals and the Windows line.** The tallest stacks use smaller top accents to stay inside the Windows line box.
  ![Stacked capitals](images/9-stacked-capitals.png)

Checks for 1.100 (`checks/verify-*-1.100.txt`, against 1.000 scaled to 2048 units): every changed outline is a
sideways move except the narrowed and lowered glyphs above; mark placement is unchanged except on the narrowed U and
M letters (80 placements in Regular, 8 in Italic, none in Bold and Bold Italic), where the accents stay centred on the
narrower letter.

Set next to 1.000, text in 1.100 runs longer, because Cambria is a wider design than Caladea: about 4% in Regular,
2% in Bold, 2.5% in Italic and 1% in Bold Italic, in a mixed sample. Hinted text at 11 to 20 px in all four styles is
in `checks/sizes-1.100.png`.

## Checked against Caladea (1.000)

The 1.000 check below still describes how Calcium's added characters were fitted around Caladea without changing it.
From 1.100, widths and line spacing differ from Caladea on purpose, as described above.

Checked with `source/verify.py` against Caladea, all four styles (reports in `checks/verify-*.txt`):

- every Caladea glyph keeps its glyph id, advance width, side bearing, outline and hinting bytes (0 changes);
- line metrics (hhea, OS/2, head, post), `fpgm`, `prep`, `cvt` and `gasp` are identical;
- every Caladea character maps to the same glyph as before (0 cmap changes);
- 189 new characters in Regular and Bold, 194 in the italics, all added after Caladea's last glyph.

So in 1.000 a document laid out in Calcium exactly as it does in Caladea.

Shaping about 120,000 test strings per style with default features (every pair of Caladea's characters plus
sample text) gives identical results except for one string: the Vietnamese sample, which now renders
instead of showing boxes. Characters Caladea didn't have can't move existing text, because they were boxes
before.

## What changed from Caladea

### 1. Vietnamese

Caladea covers Western and Central European languages. Of the 146 letters Vietnamese uses it had only the
58 it shares with those languages (such as à á â ã ă đ), so Vietnamese text was full of boxes and fallback
letters. Calcium adds the other 88:
Ơ ơ Ư ư with the horn, every letter with the dot below (ạ ặ ệ ộ ợ ự ỵ ...) and the hook above (ả ẩ ể ổ ở ử ỷ ...),
and the stacked circumflex-plus-tone forms (ấ ầ ẩ ẫ ậ, ế ề ể ễ ệ, ố ồ ổ ỗ ộ). Capitals use the flatter
`.case` accents Caladea already draws for capitals. Together with the letters in section 2, that is 106 new letters in Regular and Bold and 110 in the italics.

Text typed with separate combining accents (as some phones and keyboards send it) is also handled: the
`ccmp` feature turns letter + accent into the finished letter, and the `mark` feature positions any other
combination over the right place on the letter.

On Windows, text above the line is cut off at the font's ascent (usWinAscent). The tallest stacked capitals
(Ắ Ằ Ẳ, Ǘ Ǚ Ǜ, Ẫ Ễ Ỗ and others) would reach above it, so their top accents are set a little lower and, where
needed, slightly smaller. See Metric compatibility with Cambria.

![Vietnamese before and after](images/1-vietnamese.png)

### 2. More European and Pinyin letters

- Pinyin tone letters with the caron: Ǎ ǎ Ǐ ǐ Ǒ ǒ Ǔ ǔ, and ü with tones Ǖ ǖ Ǘ ǘ Ǚ ǚ Ǜ ǜ.
- Ţ ţ (T with cedilla, still used in older Romanian and Gagauz text).
- In the italics, Caladea had no Romanian ș ț Ș or Latvian ļ (Regular and Bold did). Calcium Italic and Bold
  Italic draw them with the italic's own comma below, and the combining comma below U+0326 now works there.
- Schwa Ə ə (Azerbaijani, and pronunciation guides).

![Languages before and after](images/2-languages.png)

### 3. Superscripts, subscripts and real fractions

Caladea had only ¹ ² ³ ⁴ ⁿ, so x⁵, footnote numbers above 4, and chemistry such as H₂O and CO₂ fell back to
another font or showed as boxes. Calcium adds ⁰ ⁵–⁹ ⁺ ⁻ ⁼ ⁽ ⁾ and the full subscript set ₀–₉ ₊ ₋ ₌ ₍ ₎,
drawn from Caladea's own figures and thickened slightly so they don't look faint next to the text.

The same small figures power four OpenType features: superiors (`sups`), scientific inferiors (`sinf`),
subscripts (`subs`), numerators (`numr`) and denominators (`dnom`). The `frac` feature now turns any typed
fraction such as 27/32 or 3/16 into a stacked fraction. Caladea's `frac` only knew 1/2, 1/4, 3/4 and
similar, and with Calcium those are built the same way as every other fraction, so they all match.
The precomposed ½ ¼ ¾ characters are still Caladea's own.

![Figures and fractions before and after](images/3-figures-fractions.png)

### 4. Tabular nine

From 1.100 the default figures are the tabular ones (see Metric compatibility with Cambria). In 1.000:
in Regular and Bold, Caladea's tabular figures feature (`tnum`, what spreadsheets and "tabular lining" settings
use) switched 0 to 8 to fixed-width figures but left 9 at its normal width, so columns of numbers containing 9s
didn't line up. Calcium adds the missing tabular 9, so all ten figures share one width per style.

![Tabular nine before and after](images/4-tabular-nine.png)

### 5. Punctuation that suits capitals

Caladea's `case` feature (on when you switch text to all capitals in InDesign, and in browsers with
`font-feature-settings: "case"`) only raised the accents. Calcium adds 19 capital-height alternates: the hyphen, soft hyphen,
en and em dashes, parentheses, brackets and braces, the four guillemets, the bullet, the middle dot, ¡ ¿ and @
sit centred on the capitals instead of on the lowercase letters, so "(SALE – 50%)" doesn't look low.

![Case-sensitive punctuation before and after](images/5-case.png)

### 6. Spaces, hyphens, symbols and currency signs

- **Spaces and invisible characters:** en and em spaces and the rest of U+2000 to U+200A, the narrow no-break
  space U+202F (French and South African number formatting), the medium mathematical space U+205F, and the
  zero-width space, joiner, non-joiner, word joiner and direction marks (U+200B to U+200F, U+2060, U+FEFF).
  Before, documents that used them showed boxes or wrong gaps.
- **Hyphen** U+2010, **non-breaking hyphen** U+2011 and **figure dash** U+2012, built from Caladea's hyphen
  and en dash.
- **Checklist and shape symbols:** ☐ ☑ ☒ ✓ ✔ ✗ ✘ ● ○ ■ □ ▪ ▫ ▲ ▼ ► ◄ ★ ☆ ◦ ‣, all drawn to one box size and
  stroke weight matched to each style.
- **Currency signs:** Russian ruble ₽, Philippine peso ₱, naira ₦, won ₩, tenge ₸, bitcoin ₿, Turkish lira ₺
  and dong ₫, drawn from Caladea's own letters.

![Symbols and currency before and after](images/6-symbols-currency.png)

## Coverage

| | Caladea | Calcium |
|---|---|---|
| Characters | 435 (430 italics) | 794 in every style |
| Glyphs | 464 Regular and Bold, 459 italics | 904 Regular, 903 Bold, 892 Italic and Bold Italic |

### Greek and Cyrillic

Microsoft lists Armenian, Cyrillic, Greek and Latin and Windows code pages 1250, 1251, 1252, 1253, 1254, 1257 and 1258 for [Cambria](https://learn.microsoft.com/en-us/typography/font-list/cambria). Calcium retains Latin including Vietnamese and Pinyin. The lists below draw on the [Greek](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1253.TXT) and [Cyrillic](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1251.TXT) mappings. Coverage excludes Armenian and polytonic Greek and makes no promise of complete code pages.

- Monotonic Greek has 69 letters including final sigma, tonos and dialytika. ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ αβγδεζηθικλμνξοπρςστυφχψω ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ
- Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian share a set of 96 Cyrillic letters in upper and lower case. АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ ЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ абвгдеёжзийклмнопрстуфхцчшщъыьэюя ђѓєѕіїјљњћќѝўџґ
- Additional characters include the Greek question mark, tonos, dialytika tonos and ano teleia (U+037E, U+0384, U+0385 and U+0387) and the Ukrainian apostrophe U+02BC. The apostrophe and Bulgarian Ѝ and ѝ supplement the Windows Cyrillic list.

Source Serif 4 supplies both scripts under the SIL OFL 1.1. See the project and Adobe notices in [OFL.txt](../OFL.txt). The recipe matches cap and x heights to Calcium, fits accents and descenders inside the Windows line box and adjusts donor kerning to the new spacing. The letters keep the bearings of Source Serif 4, so the tail of an italic letter may reach past its own width, and the kerning floor compares ink where both letters have some. Set the text language to select Bulgarian, Serbian and Macedonian forms through `locl`. In upright Bulgarian text, т keeps its plain form. The m-shaped form would need twice the width that Cambria gives this letter. Native readers have yet to review these alphabets.

## OpenType features

Kept from Caladea: `aalt case ccmp frac locl ordn sups tnum`, `kern` and `mark`, and in the italics also
`liga` (fi, fl). Extended: `case`, `ccmp`, `frac`, `sups`, `tnum` and `mark`.
New: `numr`, `dnom`, `subs`, `sinf`, and from 1.100 `pnum` in every style (proportional figures, since the default
figures are now tabular).

## How it was checked

- Every glyph of every style rendered to sheets and looked at (`checks/all-*.png`), new glyphs at large size
  (`checks/new-*.png`), Vietnamese running text (`checks/viet.png`), stacked capitals against the Windows
  clipping line (`checks/fit.png`), comma-below letters (`checks/comma-below.png`) and mixed samples
  (`checks/misc1.png`).
- Sample text at 9, 10, 11, 12, 13, 14 and 16 px with hinting, and at 24 and 40 px, Calcium against Caladea
  (`checks/sizes.png`).
- `verify.py` metric check (above), OTS sanitiser (pass, all four styles), and fontbakery's universal profile
  compared with Caladea (`checks/fontbakery-summary.txt`).
- For 1.100 the team checked each style against Cambria, compared outlines, verified kerned gaps and ran FontBakery
  compared with 1.000 (`checks/fontbakery-summary-1.100.txt`). Text at 18 to 40 px next to 1.000, every
  narrowed glyph in running text, the stacked capitals in all four styles, and hinted text at 11 to 20 px were looked at.

fontbakery: 4 ERROR, 4 FAIL, 16 WARN, against Caladea's 4, 11 and 20. Fixed: case mapping (Caladea's italics had
capital Ļ and Ț but not lowercase ļ and ț), Mac name entries, the STAT italic axis and the empty
DSIG table. What is left is inherited from Caladea: nested components inside Caladea's own accented letters
(changing them would change its hinting), and WARNs on contour counts, the width of math signs, the soft
hyphen, and a few unreachable glyphs. The 4 ERRORs are an online name-check service this computer couldn't
reach. Calcium 1.000 added no new FAIL or WARN.

New in 1.100, on purpose: fontbakery reports that the typo line gap isn't 0, that the typo ascender doesn't equal
the hhea ascender, and that the typo ascender is lower than À. All three come from using Cambria's own line-spacing
values, which matching Cambria's line spacing needs. Nothing else changed. The online name check was left out of the 1.100 run.

## Known rough edges

- **Hinting is automatic.** Caladea's hand-made TrueType hinting couldn't survive the move to 2048 units per em and
  the respacing, so 1.100 is hinted by ttfautohint, every glyph alike. Small sizes look even, but not identical to
  Caladea's at 9 to 12 px on Windows.
- **A few stacked capitals have smaller top accents** (see Metric compatibility with Cambria), so they stay inside the line on Windows.
- **A few glyphs are narrower** than Caladea drew them, mostly symbols and currency signs, and ƒ, the italic
  fraction slash and some spacing accents overhang their width (see Metric compatibility with Cambria for the list).
- **Symbols stay upright in the italics,** so checklists and tables line up.
- **Italic Ə** follows Caladea's italic e, so it looks like a rotated italic e rather than a roman Ə.
- **The middle dot** now has Cambria's width in all four styles (in 1.000 Caladea's italic middle dot was 4 units wide).
- **No fi/fl ligatures in Regular and Bold.** Caladea draws them, but turning `liga` on would change line
  breaks, because the ligature is narrower than f + i.
- **Upright Bulgarian т** keeps its plain form, because the m-shaped form does not fit into the width.
- **Still missing:** Armenian, polytonic Greek, currency signs ₡ ₪ ₭ ₮ ₴ ₵ ₹ ₼ ₾ and other rarer ones; a mark on top
  of another mark when typed as separate combining accents on a capital with a horn (the finished letters work).

## Specimen

Private specimen page: https://claude.ai/artifact/Anj39Mtpirr9v2ZEhiFWxJ
A copy of the page and its fonts is in `specimen/` (open it from a local web server so the fonts load).

## Install

- **Windows:** select the four files in `fonts/ttf`, right-click, Install for all users.
- **macOS:** open each file and click Install Font.
- **Linux:** copy `fonts/ttf/*.ttf` to `/usr/share/fonts/truetype/calcium/` (or `~/.local/share/fonts/`) and run `fc-cache -f`.
- **Web:** use `fonts/woff2` with `@font-face { font-family: "Calcium"; src: url(Calcium-Regular.woff2) format("woff2"); }`
  and the same for the other three styles with `font-weight: 700` and `font-style: italic`.

## Substitution rule (Cambria → Calcium)

fontconfig (`substitution/46-impossible-os-calcium.conf`, copy to `/etc/fonts/conf.d/`). Cambria is still used
where it is installed, because `accept` adds Calcium after it:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Cambria</family>
    <accept><family>Calcium</family></accept>
  </alias>
</fontconfig>
```

Windows-style FontSubstitutes entry (apply only on systems without Cambria, since Windows applies it
even when the original is present):

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Cambria"="Calcium"
```

## Rebuilding

See [the source instructions](../source/README.md) for the pinned inputs, private selection and isolated rebuild command.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `NONE` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- A Specimen section with the private specimen page link was added.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is the [README](../../../README.md) at the repository root.

## Version history

- **1.103 (24 December 2026)** keeps Greek and Cyrillic letters apart. The space between two letters is now measured on every row of their ink. Until 1.102 it was measured on every 32nd row, so some pairs stood a few units closer than the 56 that the kerning promises. The letters themselves, their advances, the line metrics and all other text are unchanged.
- **1.102 (23 December 2026)** spaces Greek and Cyrillic evenly. In the italics, letters with a tail such as р, у, б and Т had been pushed aside and narrowed until the tail fitted into their own width. In upright Bulgarian text, т no longer takes a form squeezed to half its width. Advances, line metrics and the other letters are unchanged.
- **1.101 (19 December 2026)** adds 170 characters across all four styles. Regular matches Cambria’s advances for all 781 shared characters. Bold, Italic and Bold Italic match for 771 shared characters each.
- **1.100 (15 December 2026):** measured against Cambria 6.99 and 6.98. Regular spaced to Cambria's exact widths (all 611
  shared characters); all four styles use Cambria's line spacing and 2048 units per em; default figures are tabular as
  in Cambria, with `pnum` for proportional figures; tall stacked capitals refitted under the Windows line; hinted with
  ttfautohint. Later the same day, Bold, Italic and Bold Italic were matched to Cambria 6.98's exact widths too
  (601 shared characters each), with the narrowed glyphs listed under Metric compatibility with Cambria.
- **1.000 (15 December 2026):** first release, on Caladea 1.001 with Caladea's widths and line spacing.
