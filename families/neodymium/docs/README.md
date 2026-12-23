<!-- guide: sources="pack/families.json#families.neodymium pack/bases.json#neodymium families/neodymium/source/build_neodymium.py" digest=f81fcc0bb4b986affa2d48a8 reviewed=2026-12-23 -->
# Neodymium 1.001

[Current pack checks](../../../docs/quality/neodymium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Neodymium is the Impossible OS font for Chinese, Japanese and Korean. It stands in for the Windows
CJK fonts (**Microsoft YaHei**, **Microsoft JhengHei**, **Meiryo**, **Yu Gothic**, **Malgun Gothic**,
and their UI variants) on systems where they are not installed, and it is the CJK fallback for
every other Impossible OS sans.

- Version: 1.001 (20 December 2026).
- Base: **Noto Sans CJK 2.004** by Adobe and Google (the same design as Adobe's Source Han Sans),
  from github.com/notofonts/noto-cjk: the static OpenType collections for Light, Regular and Bold,
  the variable OpenType collection, and the five variable region subsets.
- Licence: SIL Open Font License 1.1 (see `OFL.txt`). The name tables say "Noto is a trademark of
  Google Inc.", and the variable fonts declare **Source** as an Adobe Reserved Font Name, so neither
  "Noto" nor "Source" appears in any of this family's names or file names. Adobe's copyright line is
  kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added. The trademark records
  (name ID 7) and the base's vendor URL are removed.

## Families inside each collection

Every regional design of the base is kept, because the same character is written differently in
Japan, Korea, mainland China, Taiwan and Hong Kong (compare 直 骨 角 写 遍 次 今 令 关 门 in
`docs/checks/forms.png`).

| Family | Stands in for | Line spacing |
|--------|---------------|--------------|
| Neodymium SC | Microsoft YaHei, DengXian (Simplified Chinese) | 1.448 em, as the base |
| Neodymium TC | Microsoft JhengHei (Traditional Chinese, Taiwan) | 1.448 em |
| Neodymium HK | Hong Kong forms, chosen by the language tags zh-HK and zh-MO | 1.448 em |
| Neodymium JP | Meiryo, Yu Gothic (Japanese) | 1.448 em |
| Neodymium KR | Malgun Gothic (Korean) | 1.448 em |
| Neodymium UI SC / TC / HK / JP / KR | Microsoft YaHei UI, JhengHei UI, Meiryo UI, Yu Gothic UI | **1.32 em** (new) |
| Neodymium Mono SC / TC / HK / JP / KR | MS Gothic, NSimSun, MingLiU, MingLiU_HKSCS, GulimChe (fixed-width) | 1.448 em (Regular and Bold only) |

## Files

| File | What's in it | Size |
|------|--------------|------|
| `fonts/otc/Neodymium-Light.ttc` | 10 faces: 5 regions + 5 UI, Light | 18.2 MB |
| `fonts/otc/Neodymium-Regular.ttc` | 15 faces: 5 regions + 5 Mono + 5 UI, Regular | 19.5 MB |
| `fonts/otc/Neodymium-Bold.ttc` | 15 faces: 5 regions + 5 Mono + 5 UI, Bold | 20.1 MB |
| `fonts/variable/Neodymium-VF.ttc` | 10 variable faces (5 regions + 5 UI), weight 100 to 900, named instances Thin, Light, DemiLight, Regular, Medium, Bold, Black | 32.7 MB |
| `fonts/woff2/Neodymium{SC,TC,HK,JP,KR}-VF.woff2` | One variable web font per region, holding only that region's characters | 3.5 to 7.5 MB |

Why these formats: an OpenType collection lets all the regional faces share one copy of the
outlines, so 15 faces cost about the same disk space as one. Adding the five UI faces made each
collection only about 8 KB bigger. The static Light/Regular/Bold match the weights Windows ships
(YaHei and JhengHei Light/Regular/Bold, Malgun Gothic Semilight/Regular/Bold, Meiryo
Regular/Bold), and apps that can't use variable fonts (GDI, older Office, Java) still see three
real weights. The variable collection gives everything else all seven weights. The base's other
static weights (Thin, DemiLight, Medium, Black) would add about 80 MB; I can add them if wanted.

## What changed from the base (improvements)

1. **New UI faces with tighter line spacing.** The base's 1.448 em line is generous for body text
   but makes menus, lists and dialog rows look loose next to Selenium UI. The "Neodymium UI" faces
   use ascent/descent 1050/-270 (1.32 em), measured to clear every ideograph, kana, hangul and Latin
   letter in all three weights (tallest ideograph top 870, lowest bottom -138; Latin up to 1132/-284,
   which still fits under the Windows clipping box). Like Microsoft's own "UI" fonts, this is a
   separate family, so documents set in the normal faces keep their layout.
   See `docs/images/1-ui-line-spacing.png` (4 lines take 127 px instead of 139 px at 24 px).
   - USE_TYPO_METRICS is set on the UI faces so DirectWrite, browsers and FreeType use the 1.32 em
     line. usWinAscent/usWinDescent stay at the base's 1160/288, so GDI apps keep their old spacing
     and nothing is ever clipped.
2. **Clear, consistent names**: one family per region ("Neodymium SC", not "Noto Sans CJK SC"),
   localised Chinese names renamed too, Light faces grouped with their region through the
   typographic family name, PostScript names `NeodymiumSC-Regular`, `NeodymiumUISC-Bold`, and so on.
3. **CFF names** (the outline table's own font name, full name, family name and notice) renamed,
   which the base's name table alone doesn't cover and some PDF tools read. All faces in a
   collection share one outline table, so its internal name is `NeodymiumJP-<weight>` for every
   face, exactly as the base uses its JP name for all of them.
4. **Variable fonts fixed for Windows and fontbakery**: the base's old Mac name records are removed and
   the Regular bit is set in OS/2 (the base leaves it off while naming the face Regular), which
   clears two fontbakery failures the base has.
5. Vendor ID RZNT, version 1.001 in every face.

The outlines, kerning, OpenType features and region forms are Adobe's and Google's, unchanged.

## Coverage

Per face (Regular SC shown; the other regions are the same size): 44,810 code points.

| Block | Code points |
|-------|-------------|
| CJK Unified Ideographs | 20,976 (all) |
| CJK Extension A | 6,582 (all) |
| CJK Extension B and later | 2,365 (the ones used in Hong Kong and Taiwan, plus common names) |
| Hangul syllables | 11,172 (all) |
| Hiragana and Katakana | 189 |
| Latin-1 Supplement | 96 (all) |
| Latin Extended-A | 30 (only some) |
| Greek | 49 (no accented letters) |
| Cyrillic | 66 |

Plus CJK punctuation, fullwidth and halfwidth forms, Bopomofo, Kanbun, enclosed and squared CJK,
Ideographic Description Characters, vertical forms and Vietnamese Latin.

## Features

Substitution (GSUB): `locl` (picks regional forms by language tag), `vert`/`vrt2` (vertical writing),
`ccmp`, `liga`, `dlig`, `calt`, `aalt`, `hist`, `ruby`, `fwid`/`hwid`/`pwid` (full, half and
proportional widths), `ljmo`/`vjmo`/`tjmo` (old Hangul jamo). The JP faces also have `jp78`, `jp83`, `jp90` (older Japanese forms) and `nlck`.
Positioning (GPOS): `kern` and `vkrn`, `palt`/`vpal` (proportional CJK punctuation), `halt`/`vhal`
(half-width punctuation), `mark`. All as the base.

## Metric compatibility

Not metric-compatible with any Windows CJK font, and it couldn't be without redrawing them:
ideographs, kana and hangul are 1 em wide in all of them, so **CJK text keeps the same width**, but
Latin letters, digits and line spacing differ. Neodymium's line is 1.448 em and Neodymium UI's
is 1.32 em; I didn't have the Windows fonts here to measure theirs side by side.

## What was checked (15 December 2026)

Hand-checking 65,000 glyphs in 15 faces isn't practical, so I sample-checked by block and region:

- **Region forms**: 直 骨 角 写 遍 次 今 令 关 门 化 誤 起 冷 糸 説 in all five regions, base and
  Neodymium side by side (`docs/checks/forms.png`). Every region shows its own forms and matches its base.
- **Blocks** (`docs/checks/blocks.png`): Latin and digits, Vietnamese, Greek and Cyrillic, hiragana
  and katakana with small kana, Japanese kanji, hangul, Simplified, Traditional and Hong Kong
  Cantonese sentences, Extension A, fullwidth Latin, CJK punctuation and symbols, halfwidth katakana.
  All render, except the Greek accented ά, which the base doesn't have either.
- **Weights** (`docs/checks/weights.png`): Light, Regular, Bold SC; Mono in all five regions.
- **Small sizes** (`docs/checks/sizes.png`): 9 to 16 px menu text in SC and JP.
- **Line spacing**: ascent and descent measured on Bold SC (the boldest static) for ideographs,
  kana, hangul, Latin, Vietnamese, fullwidth forms and punctuation, before choosing 1050/-270.
- **Names**: every name record and CFF name in all 50 faces read back; no "Noto", and "Source" only
  in Adobe's copyright line.
- **OpenType Sanitizer**: all four collections and the five web fonts pass (`docs/checks/ots.txt`).
- **fontbakery check-universal** on Neodymium UI SC Regular and the variable SC font, each next to its
  base (`docs/checks/fontbakery.txt`). UI SC Regular: 3 FAILs, the same 3 as the base. Variable SC:
  2 FAILs (a zero-width combining circle and the file size) against the base's 4. The one ERROR in
  each run is fontbakery's online name check, which couldn't connect.
- **fontconfig**: `substitution/46-neodymium.conf` tested with `fc-match`: YaHei UI → Neodymium UI SC,
  Meiryo → Neodymium JP, Malgun Gothic Bold → Neodymium KR Bold, MS Gothic → Neodymium Mono JP,
  MingLiU_HKSCS → Neodymium Mono HK, and sans-serif picks SC, TC, HK, JP or KR from the language tag.

## Known rough edges

- **Latin coverage is thin**, as in the base: only 30 of 128 Latin Extended-A letters and no accented
  Greek, so Polish, Czech, Turkish or Greek text falls back to the next font (Selenium UI or Indium
  on Impossible OS). Vietnamese is complete.
- The UI faces' tighter line only shows in DirectWrite, browsers and FreeType apps. GDI apps keep
  the 1.448 em line because the Windows clipping box is unchanged (raising the risk of clipped
  accents wasn't worth it).
- fontbakery flags `ps-cff-name-mismatch` on every face except JP, because the collection's faces share
  one outline table (see improvement 3). The base has the same result; splitting the table would add
  about 16 MB per face.
- No Mono faces in Light or in the variable collection (the base has none).
- Large: about 58 MB for the three static collections. Install just Regular and Bold if space matters.
- Not metric-compatible with the Windows fonts it replaces (see above).

## Specimen

`specimen/index.html` in this folder (self-contained, works offline; web fonts in `specimen/f/`),
and a private preview page: https://claude.ai/artifact/16NxqYcHxXL9dE4WoBtobb

## Install

Choose Neodymium JP Variable or Neodymium UI JP Variable. Replace JP with KR, SC, TC or HK for other regions. The axis starts at Thin (100). Choose Regular (400) for normal text. Static names stay the same. Replace the previous variable files and update saved family names and CSS local() references. Filenames, specimen aliases and URLs stay the same. Impossible OS installs the static files only.

- **Windows 10/11**: right-click `Neodymium-Light.ttc`, `Neodymium-Regular.ttc` and
  `Neodymium-Bold.ttc` → *Install for all users*. Add `Neodymium-VF.ttc` only for apps that use
  variable fonts. DirectWrite selects Regular (400) by family name alone. The underlying variation resource defaults to Thin (100).
- **Linux**: copy the three `.ttc` files (or only `Neodymium-VF.ttc`) to `/usr/share/fonts/neodymium/`,
  then run `fc-cache -f`.
- **Web**: one `@font-face` per region with its woff2, `font-weight: 100 900`, and `lang` attributes
  on your pages so the browser picks the right region.

## Substitution rule

- fontconfig: `substitution/46-neodymium.conf` (copy to `/etc/fonts/conf.d/`). Aliases with
  `binding="same"`, so they apply only when the Windows font is absent, plus language rules that put
  the right region first for `sans-serif` (zh-cn and zh-sg → SC, zh-tw → TC, zh-hk and zh-mo → HK,
  ja → JP, ko → KR) and Neodymium SC as the default CJK fallback.
- Windows: `substitution/neodymium-font-substitutes.reg`. Windows applies FontSubstitutes even when
  the original is installed, so import it only where those fonts are absent.

## Rebuilding

```
pip install fonttools brotli
python3 source/build_neodymium.py otc NotoSansCJK-Regular.ttc Neodymium-Regular.ttc   # also Light, Bold, VF .ttc
python3 source/build_neodymium.py otf NotoSansSC-VF.otf NeodymiumSC-VF.otf SC         # region fonts, then woff2
```

Each static collection takes about 8 minutes (it re-shares the outline tables across all faces).

Name note: I found no other font called Neodymium (only a set of vector lettering artwork on
Creative Market by that name, not an installable font).
