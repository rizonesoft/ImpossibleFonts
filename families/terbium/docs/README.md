<!-- guide: sources="pack/families.json#families.terbium pack/bases.json#terbium families/terbium/source/tools/build_terbium.py families/terbium/source/tools/respace.py" digest=25178843e95878398a3481110ff0f6f9 reviewed=2026-12-23 -->
# Terbium 1.002

[Current pack checks](../../../docs/quality/terbium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

All 18 hinted faces now request integer pixel sizes. Each upright weight with a Regular legacy style sets the Regular flag, including separate weight families such as Terbium Light. The glyphs and advances stay unchanged.

[Measured widths](../../../docs/widths.md). 603 of 603 shared characters match in width across 4 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

Corrected the embedded names and version at source. See [the reproducible build](../source/README.md).

Terbium is a humanist sans for interfaces and documents that ask for **Trebuchet MS**. It builds on Fira Sans.

- Styles: 18, Thin to Black, each with an italic. Regular, Italic, Bold and Bold Italic are linked as one family
  "Terbium" so the B and I buttons work; the other weights are grouped under the same typographic family name.
- Files: `fonts/ttf/` (desktop install) and `fonts/woff2/` (web).
- Licence: SIL Open Font License 1.1, see `../OFL.txt`.
- Specimen: https://claude.ai/artifact/XrjP4ewwHHrUMptNUgzh5j (a copy is in `../specimen/`).

![Fira Sans and Terbium, the same text, then the added characters](images/before-after.png)

## What it replaces

| Requested font | Served by |
|---|---|
| Trebuchet MS (Regular, Bold, Italic, Bold Italic) | Terbium Regular, Bold, Italic, Bold Italic |

## Base and licence

| | |
|---|---|
| Base | Fira Sans 4.203 (the 18 static styles in Google Fonts' `ofl/firasans`) |
| Base licence | SIL Open Font License 1.1, no Reserved Font Name. Full text in `../OFL.txt` and in each font. |
| Trademark | "Fira Sans" is a trademark of the Mozilla Foundation. Terbium does not use the name: the trademark line (name ID 7) was removed and the description says Terbium is a modified version of Fira Sans and is not made or endorsed by Mozilla. |
| This font | Copyright lines kept, "Modifications (c) 2026 Rizonetech / Impossible OS." added. |
| Identity | Vendor `RZNT`, version 1.002, unique ID `1.002;RZNT;Terbium-Regular`. Embedding: installable (fsType 0). |
| Name check | No typeface called "Terbium" was found in the main font libraries, but a web search shows a small textured display font sold online under the name "Terbium". It is a different kind of font and, as far as the search shows, not a registered name, so the name was kept as agreed for the collection. Worth knowing before any public release. |

## Matching Trebuchet MS

Only Trebuchet MS's advance widths and line-spacing values were read, from Derick's own copies. No outline or other
data was taken, and no Trebuchet MS file or number read from it is part of this package or its source.

| | Result (checked by script, `checks/metric-check.txt`) |
|---|---|
| Widths, Regular, Bold, Italic, Bold Italic | Every Trebuchet MS character that Terbium has (603 per style) has exactly Trebuchet MS's width in the matching style. |
| Widths, other 14 weights | Trebuchet MS has no light or heavy weights, so these carry the same width changes in proportion: the light weights follow Regular, Medium and SemiBold blend Regular and Bold, the heavy weights follow Bold. Text in, say, Terbium Light sets close to Trebuchet MS but not exactly. |
| Not covered | 96 Trebuchet MS characters: the Armenian letters (Fira Sans has no Armenian and drawing a full script was out of scope) and the rare currency signs ₻ and ₾. |
| Line spacing | Trebuchet MS's hhea and typo values in all 18 styles, and Trebuchet MS's Windows line height (USE_TYPO_METRICS off), so lines are as far apart as in Trebuchet MS. To stop Windows (GDI) apps cutting off the bottoms of g, j, p, q and y, the Windows ascent and descent were moved down together, keeping their total. |
| How | Only the space around each glyph changed: outlines moved sideways, accents and kerning follow them. Kerning between letters is the same ink-to-ink distance as in Fira Sans (6,429 pairs upright, 6,082 italic, all exact). Mark placement unchanged (0 differences). |
| Symbols squeezed to fit | ™ and ℮ in every style, and № in some, were scaled down slightly because Trebuchet MS's width for them is narrower than Fira's drawing. |

## What improved compared with Fira Sans

| Area | Fira Sans | Terbium |
|---|---|---|
| Widths and line spacing | Its own | Four measured styles match advances. Windows limits differ. |
| Trebuchet MS characters | 23 missing | Added: ˉ ‐ ‗ ‛ ′ ″ ‼ ‾ ₣ ₤ ₧ ₸ ₼ ℅ ﬀ ﬃ ﬄ ﬆ □ ▪ ▫ ● ◦ |
| Keyboard keys | Some missing | ⎋ ⌘ ⌥ ↵ ⇤ ⇥ added, to match the rest of the collection |
| Currency and shapes | No bitcoin sign | ₿ added, and ■ ○ to complete the shape set |
| Hinting | Fira's hinting, made for Fira's spacing | Rehinted with ttfautohint after respacing, for clean text on Windows at small sizes |

Fira Sans's own OpenType features all stay: small caps, old-style and tabular figures, fractions, superscripts,
slashed zero, and its stylistic sets.

![All 18 styles](images/styles.png)

## Coverage

1,718 characters in every style: Latin for Western, Central and Eastern European languages and Vietnamese, Greek with
polytonic accents, Cyrillic (Russian, Ukrainian, Serbian, Bulgarian and more), punctuation, currency, arrows, maths
and the shapes above.

## OpenType features

`aalt`, `c2sc`, `calt`, `case`, `ccmp`, `dlig`, `dnom`, `frac`, `liga`, `lnum`, `locl`, `mgrk`, `numr`, `onum`,
`ordn`, `pnum`, `salt`, `smcp`, `ss01` to `ss04` (`ss04` in some weights), `subs`, `sups`, `tnum`, `zero`, plus
`kern`, `cpsp`, `mark`, `mkmk`.

## Known rough edges

- Trebuchet MS is more open in places, so around 40 to 70 characters per style end up with a tight or slightly
  overlapping side (for example % @ ? s and the S-family accents in the italics). Their widths are right; in normal
  text this is barely visible, but they can touch a neighbour in very tight letterspacing.
- In Windows GDI apps, accented capitals such as Å, Ő and Ű and some cedillas and ogoneks can lose a sliver at the top
  or bottom, more in the heavy weights. Fira Sans itself does the same at Trebuchet MS's line height. Browsers,
  DirectWrite apps, macOS and Linux don't clip.
- The italic franc sign ₣ has a wider gap on its right than its neighbours.
- ℅ is built from scaled c and o, so it is a little lighter than the letters around it.
- No Armenian, ₻ or ₾ (see above).

## Checks done

- Widths, outlines, mark placement and kerning against Trebuchet MS by script (`checks/metric-check.txt`).
- Every added glyph drawn to sheets and looked over in Thin, Regular, Italic, Bold and Black Italic (`checks/added-glyphs-*.png`).
- Sample text at 9, 11, 13 and 16 px, hinted (`checks/small-sizes.png`), and at 40 px.
- OTS (the browser font sanitiser): all 18 TTF and 18 WOFF2 files pass (`checks/ots.txt`). The original run covered OTS only.
- What each build step did per style is in `checks/build-log.txt`.

## Install

- **Impossible OS and Linux**: copy `fonts/ttf/*.ttf` to `~/.local/share/fonts/` or `/usr/share/fonts/terbium/` and run `fc-cache -f`.
- **Windows**: select the files in `fonts/ttf/`, right-click, Install (or Install for all users).
- **macOS**: open the files and click Install Font, or drop them into Font Book.
- **Web**: use `fonts/woff2/`, for example
  `@font-face { font-family: "Terbium"; src: url(Terbium-Regular.woff2) format("woff2"); font-weight: 400; }`
  (one rule per style).

## Substitution rule

fontconfig (`config/45-terbium.conf`):

```xml
<!-- See the width ledger for the measured styles. -->
<alias binding="same"><family>Trebuchet MS</family><accept><family>Terbium</family></accept></alias>
```

Windows FontSubstitutes (`config/terbium.reg`), only on a system where Trebuchet MS is **not** installed, because
Windows applies a substitute even when the original font is present:

```
"Trebuchet MS"="Terbium"
```

## Samples

`../samples/sample-text.txt` and `../samples/waterfall.png` (9 to 72 px).

## Rebuilding

Follow [the source instructions](../source/README.md) from the repository root.
