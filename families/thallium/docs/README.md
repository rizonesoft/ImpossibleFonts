<!-- guide: sources="pack/families.json#families.thallium pack/bases.json#thallium families/thallium/source/tools/build_thallium.py families/thallium/source/tools/respace.py" digest=79ad35b37f6142f4547d35e40ff0f6f9 reviewed=2026-12-23 -->
# Thallium 1.001

[Current pack checks](../../../docs/quality/thallium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 2978 to 2980 of 2989 shared characters match in width across 2 directly compared styles. Some line fields differ. Only Regular and Bold have counterparts. Shaping and fallback can change line breaks.

Corrected the embedded names and version at source. Preserved licence and copyright records while removing reserved names from descriptive and vendor fields. See [the reproducible build](../source/README.md).

Thallium is a condensed sans for dialogs and web pages that ask for **Tahoma**. It builds on DejaVu Sans Condensed.

- Styles: Regular, Bold, Oblique and Bold Oblique, linked as one family "Thallium" so the B and I buttons work.
  Tahoma itself has only Regular and Bold; Windows makes a slanted copy when italic is asked for. Thallium has real
  oblique files instead.
- Files: `fonts/ttf/` (desktop install) and `fonts/woff2/` (web).
- Licence: the Bitstream Vera licence with DejaVu's public-domain changes and the Arev licence, see `../LICENSE`.
- Specimen: https://claude.ai/artifact/JhjAa1UQwxhjK482xE7GnT (a copy is in `../specimen/`).

![DejaVu Sans Condensed and Thallium, the same text, then the added characters and features](images/before-after.png)

## What it replaces

| Requested font | Served by |
|---|---|
| Tahoma, Tahoma Bold | Thallium Regular, Thallium Bold |
| Tahoma Italic and Bold Italic (made up by Windows) | Thallium Oblique, Thallium Bold Oblique |

The collection's earlier mapping of Tahoma to Vanadium Condensed (which only looked like Tahoma) is replaced by Thallium.

## Base and licence

| | |
|---|---|
| Base | DejaVu Sans Condensed 2.37, the four Condensed styles from the official `dejavu-fonts-ttf-2.37` release |
| Base licence | Bitstream Vera Fonts licence (Bitstream outlines), Arev Fonts licence (glyphs from Arev, Tavmjong Bah), DejaVu changes in the public domain. Full text in `../LICENSE` and in each font. |
| What the licence asks, and how Thallium meets it | A modified font must not carry the names "Bitstream", "Vera" or "Arev" (Thallium's names don't, and "DejaVu" was removed too); the copyright and licence notice stays with the fonts (kept in every font and in `LICENSE`); the fonts may not be sold by themselves (they ship with Impossible OS and are given away). |
| This font | Copyright lines kept, "Modifications (c) 2026 Rizonetech / Impossible OS." added. Vendor `RZNT`, version 1.001, unique ID `1.001;RZNT;Thallium-Regular` (and so on per style). Embedding: installable (fsType 0). |
| Name check | No existing typeface called "Thallium" was found in a web search. |

## Matching Tahoma

Only Tahoma's advance widths and line-spacing values were read, from Derick's own copies of Tahoma Regular and Bold.
No outline, kerning or other data was taken, and no Tahoma file or number read from it is part of this package or its
source.

| | Result (checked by script, `checks/metric-check.txt`) |
|---|---|
| Advance widths | Regular and Bold have direct comparisons. The obliques have no direct counterpart. |
| Kept different on purpose | Combining accents stay zero-width so they sit on the letter before them, and 7 invisible format characters (line and paragraph separators U+2028 and U+2029, U+2061 to U+2064, the object replacement U+FFFC) stay zero-width as in every modern font; Tahoma gives them a width. One Arabic mark (U+065A) likewise. |
| Line spacing | Tahoma's hhea and typo values, and Tahoma's Windows line height, in all four styles (USE_TYPO_METRICS off), so the line height is Tahoma's everywhere. DejaVu's descenders reach lower than Tahoma's, and Windows (GDI) apps cut off anything below the Windows descent, so the bottoms of g, j, p, q and y would have been clipped. The Windows ascent and descent were therefore moved down together, keeping their total: every Latin-1 and Latin Extended-A character now fits, and the line height is unchanged. Text sits a hair lower in its line than Tahoma's does in GDI apps. |
| How | Only the space around each glyph changed. Each outline moved sideways, the change shared between its two side bearings; accented letters follow their base letter; anchors and composites moved with them. Kerning was adjusted so every kerned pair keeps its ink-to-ink spacing (all 1,217 pairs in Regular, 721 in Bold, 473 and 788 in the obliques, exact). DejaVu's hand hinting is kept. |
| Where outlines changed | Ten symbols could not fit Tahoma's narrower width without their sides going far past the advance, so they were scaled down about their centre: ⇅ ■ □ ▪ ▫ ● ◌ ○ ◙ ♥, plus ▣ ℻ in Bold, ℥ ▣ ℻ in Oblique and ℡ ℥ ▣ ℻ in Bold Oblique. |

## What improved compared with DejaVu Sans Condensed

| Area | DejaVu Sans Condensed | Thallium |
|---|---|---|
| Widths and line spacing | Its own | Most advances match Tahoma. The Windows limits differ. |
| Fractions (`frac`) | None | Type 1/2 or 21/32 and get a real fraction |
| Superscript and subscript (`sups`, `subs`, `sinf`, `numr`, `dnom`, `ordn`) | None | Digits, signs and letters for x², H₂O, 1st, nº |
| Slashed zero (`zero`) | None | 0 with a slash, for codes and serial numbers |
| Distinct I and l (`ss01`) | I and l look alike | I with serifs and l with a tail, for passwords and codes |
| Keyboard symbols | Most present | ⎋ (Escape) added |
| Currency | No bitcoin or manat sign | ₿ and ₼ added |
| Obliques | Tifinagh, Ogham and the maths letters missing | Tifinagh and Ogham slanted from the upright (84 characters); maths letters and digits whose style Unicode fixes copied from the upright (62 in Oblique, 120 in Bold Oblique) |

![All four styles](images/styles.png)

## Coverage

5,921 characters in Regular, 5,901 in Bold, 5,432 in Oblique and 5,548 in Bold Oblique: Latin (Western, Central and
Eastern European, Vietnamese, African and phonetic letters), Greek with polytonic accents, Cyrillic, Armenian,
Georgian, Hebrew letters, Lao, Tifinagh, Ogham, basic Arabic and N'Ko (upright only), maths operators and letters, arrows,
box drawing, Braille and many symbols.

Tahoma has 783 characters that DejaVu Sans Condensed does not, and Thallium does not draw them either: about 280
Arabic letters from the Arabic Supplement and Extended blocks, 86 Thai, 34 Hebrew points and cantillation marks,
about 250 rare Latin and phonetic letters and tone marks, about 70 supplemental punctuation marks (U+2E00 block),
and a few currency signs (₶ ₷ ₻ ₾ ⃀ ⃁). Text in those falls back to another font.

## OpenType features

Kept from DejaVu: `kern`, `mark`, `mkmk`, `ccmp`, `liga`, `dlig`, `hlig`, `locl`, `case`, `salt`, `aalt`, Arabic
`init`, `medi`, `fina`, `rlig`. Added: `frac`, `numr`, `dnom`, `sups`, `subs`, `sinf`, `ordn`, `zero`, `ss01`
("Distinct I and l").

## Known rough edges

- 783 Tahoma characters are not drawn (see Coverage).
- To keep Tahoma's widths, 182 glyphs in Regular and 193 in Bold now overhang their advance by more than 30 units
  (1.5% of the em) on one side: mostly rare Greek, Cyrillic and Arabic letters. They can touch a neighbour in tight
  pairs; ordinary Latin text is not affected. In the obliques the count is higher (315 and 242) because slanted letters
  such as X, Z, v, x and y always overhang a little; that is normal for an oblique.
- In Windows GDI apps a few rare characters still reach past the Windows top or bottom limit and can lose a sliver: Vietnamese capitals with two stacked accents, some Arabic, Greek and phonetic letters. All of Latin-1 and Latin Extended-A fits.
- Bold digits and the percent sign are noticeably wider than DejaVu's, because Tahoma Bold's are.
- The obliques are slanted romans, not a true italic (Tahoma has none either).
- Hinting is DejaVu's own; glyphs that moved sideways keep it, the ten scaled symbols lost theirs.

## Checks done

- Widths, outlines, mark placement and kerned spacing against Tahoma by script (`checks/metric-check.txt`).
- Every added glyph drawn to sheets in all four styles and looked over (`checks/added-glyphs-*.png`).
- Sample text in Regular and Bold at 9, 11, 13 and 16 px, hinted (`checks/small-sizes.png`), and at 14 and 40 px.
- OTS (the browser font sanitiser): all 4 TTF and 4 WOFF2 files pass (`checks/ots.txt`). The original run covered OTS only.
- What each build step did per style is in `checks/build-log.txt`.

## Install

- **Impossible OS and Linux**: copy `fonts/ttf/*.ttf` to `~/.local/share/fonts/` or `/usr/share/fonts/thallium/` and run `fc-cache -f`.
- **Windows**: select the files in `fonts/ttf/`, right-click, Install (or Install for all users).
- **macOS**: open the files and click Install Font, or drop them into Font Book.
- **Web**: use `fonts/woff2/`, for example
  `@font-face { font-family: "Thallium"; src: url(Thallium-Regular.woff2) format("woff2"); font-weight: 400; }`
  (one rule per style).

## Substitution rule

fontconfig (`config/45-thallium.conf`):

```xml
<!-- See the width ledger for the measured styles. -->
<alias binding="same"><family>Tahoma</family><accept><family>Thallium</family></accept></alias>
```

Windows FontSubstitutes (`config/thallium.reg`), only on a system where Tahoma is **not** installed, because Windows
applies a substitute even when the original font is present:

```
"Tahoma"="Thallium"
```

## Samples

`../samples/sample-text.txt` and `../samples/waterfall.png` (9 to 72 px).

## Rebuilding

Follow [the source instructions](../source/README.md) from the repository root.
