<!-- guide: sources="pack/families.json#families.cesium pack/bases.json#cesium families/cesium/source/build_tg.py families/cesium/source/cyrillic.py families/cesium/source/cyrillic_post.py families/cesium/source/respace.py families/cesium/source/tgbuild.py" digest=4ac3f63bca8653772a1a327a222db7efbbd1ed830542e19b8edbca50 reviewed=2026-12-23 -->
# Cesium 2.002

[Current pack checks](../../../docs/quality/cesium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 644 to 650 of 652 shared characters match in width across 4 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

Cesium is a geometric sans for documents and web pages that ask for **Century Gothic**. It keeps some Adventor advances to avoid collisions.

- Version: 2.002 (22 December 2026). Version 1.000 was built on URW Gothic under the AGPL; 2.000 is rebuilt on
  **TeX Gyre Adventor** so its licence matches the other TeX Gyre families in the collection (Platinum, Boron, Cerium).
  The letters look the same (both come from URW's Gothic). Adventor has no Cyrillic, so 2.000 has a **new Cyrillic
  alphabet drawn from Adventor's own letters** (see Cyrillic below).
- Base: **TeX Gyre Adventor** 2.501 by the GUST e-foundry (B. Jackowski, J.M. Nowacki and others), itself based on URW
  Gothic L, the URW digitisation of the ITC Avant Garde Gothic design that Century Gothic was drawn to match. Taken
  unmodified from the `fonts-texgyre` 20180621 package, which carries the GUST release; the four OpenType files are in
  `source/base/` with their README, MANIFEST and history.
- Licence: **GUST Font License** (see `GUST-FONT-LICENSE.txt`), which is the LaTeX Project Public License 1.3c
  (`lppl.txt`) plus a request to rename modified versions. Checked:
  - Modifying and redistributing is allowed under LPPL 1.3c, and embedding in documents and web pages is not limited.
  - The GUST request to rename is met: no font or file name listed in `MANIFEST-TeX-Gyre-Adventor.txt` is used
    (`source/base/` keeps the unmodified originals under their own names, as LPPL asks).
  - LPPL clause 6 is met: the name table and `CHANGES-Cesium.txt` say that this is a modified version, list the
    changes, say the GUST e-foundry does not support it, and point to the unmodified original (included in
    `source/base/`, also at gust.org.pl and ctan.org/pkg/tex-gyre).
  - The TeX Gyre copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - "Century Gothic" and "Avant Garde" are trademarks; Cesium uses neither in any font name.
- Name clash: the name **Cesium** is also used by a commercial display family from Hoefler&Co (2020). It was kept, as
  the collection reports clashes rather than renaming. A designer with H&Co's Cesium installed would see two families
  of the same name.

![TeX Gyre Adventor and Cesium compared](images/before-after.png)

![The four styles](images/styles.png)

![Cyrillic in the four styles](images/cyrillic.png)

## Styles

| Style | File | Based on |
|-------|------|----------|
| Regular (400) | Cesium-Regular | TeX Gyre Adventor Regular |
| Italic (400) | Cesium-Italic | TeX Gyre Adventor Italic |
| Bold (700) | Cesium-Bold | TeX Gyre Adventor Bold |
| Bold Italic (700) | Cesium-BoldItalic | TeX Gyre Adventor Bold Italic |

The four styles form one family, "Cesium", so the B and I buttons in apps work. TeX Gyre Adventor's Bold is URW's Demi
weight, a little lighter than Century Gothic Bold.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web).

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/Vzc2dTcbwYkjw7aF6Yg5Gc
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Spacing adjustments** (see Metric compatibility). Of the 473 characters TeX Gyre Adventor
   shares with Century Gothic, only 342 to 346 per style had Century Gothic's width, and 109 to 119 differed by more
   than 2 % of an em; Adventor's lines were also much closer together (0.93 em against Century Gothic's 1.23 em). Now
   644 to 650 of the 652 shared characters match in each style, Cyrillic included.
2. **146 new characters per style**, for characters Adventor lacked. Century Gothic has some of them. Most are built from
   Adventor's own parts:
   - modern Greek with accents: ά έ ή ί ό ύ ώ, ϊ ϋ ΐ ΰ, Ά Έ Ή Ί Ό Ύ Ώ, Ϊ Ϋ, the tonos ΄ and dialytika tonos ΅, the
     Greek question mark ; and ano teleia · (Adventor had the Greek letters but no precomposed accented ones);
   - superscripts ⁰ ⁴ to ⁹ and ⁺ ⁻ ⁼ ⁽ ⁾ ⁿ, subscripts ₀ to ₉ and ₊ ₋ ₌ ₍ ₎, modifier letters ᵃ ᵇ ᵈ ᵉ ᵍ ᵏ ᵐ ᵒ ᵖ ᵗ ᵘ
     ᵛ, and denominator figures for the fraction feature;
   - fractions ⅓ ⅔ ⅕ ⅖ ⅗ ⅘ ⅙ ⅚ ⅛ ⅜ ⅝ ⅞ ⅟ and care of ℅;
   - ĸ ŉ Ŧ ŧ, ‼ ‥ ‾ ‛, ₨ ₣ ₧, ↨, and ʹ ʺ ˉ;
   - the **Venda letters** Ḓ ḓ Ḽ ḽ Ṋ ṋ Ṱ ṱ (Tshivenḓa, an official South African language), as Cesium 1.000 had them.
     They are drawn as the letter plus the circumflex below for apps that draw characters one by one, and split back
     into letter and mark when shaped, so they kern like the plain letter.

   44 more are **box drawing, block and DOS-era symbols** from the Windows WGL4 set, drawn new as simple geometric
   shapes at Century Gothic's widths: the double-line box set ═ ║ ╒ … ╬, the half blocks ▀ ▄ ▌ ▐, ► ◄ ◘ ◙, ☺ ☻ ☼ ♀ ♂ ♫
   and ⌂. Box lines and blocks run to the win limits so they join from line to line in Windows apps.
3. **OpenType features fitted to Century Gothic:**
   - Century Gothic has no ligatures, so Adventor's ff fi fl ffi ffl fk and Dutch IJ ij ligatures moved from `liga`
     (on by default) to `dlig` (optional): default text keeps Century Gothic's line lengths.
   - Adventor's `frac` only knew the ready-made ½ ¼ ¾. It is replaced with one that builds any fraction (1/2, 3/4,
     15/16) and changes only the figures next to a slash, so it can be turned on for a whole paragraph.
   - New `numr`, `dnom`, `sups`, `subs`, `sinf` and `ordn` (1ª 2º and No. → №), as Cesium 1.000 had them.
   - Adventor's own features are kept: kerning, mark positioning, small caps (`smcp`, `c2sc`), old-style, lining,
     tabular and proportional figures, slashed zero and its stylistic sets.
4. **Cyrillic drawn new: 94 letters per style** (see Cyrillic below), at Century Gothic's widths.
5. **Font tables cleaned up**: TrueType outlines at 2048 units per em (as Century Gothic), hinting for Windows, style
   linking, a GDEF table (TeX Gyre has none) so combining marks are treated as marks, a STAT table, vendor ID RZNT,
   embedding set to installable, a visible .notdef box (TeX Gyre's is blank), and the italic caret slope set from the
   italic angle.

## Metric compatibility with Century Gothic

The private comparison checks shared advances and vertical spacing. The reference fonts and their measurements remain on the licensed host.

- **Advance widths.** Of the 652 characters Cesium and Century Gothic share (Cyrillic included):

  | Style | Same width as Century Gothic | Keep their own width |
  |-------|------|------|
  | Regular | 650 of 652 (99.7 %) | ſ Ξ |
  | Italic | 646 of 652 (99.1 %) | ſ Ξ χ ΐ ϊ ℓ |
  | Bold | 649 of 652 (99.5 %) | ί ΐ ϊ |
  | Bold Italic | 644 of 652 (98.8 %) | Σ Ξ α ά ί χ ΐ ϊ |

  All 94 Cyrillic letters have Century Gothic's width in every style. Cesium 1.000 matched about 93.5 % of the
  characters it shared with Century Gothic. Century Gothic has 16 characters Cesium does not: private-use codes.
- **Line spacing.** The Windows line box moves down to accommodate descenders while preserving its height.
- **How.** Only the space around each glyph changed: each outline moved sideways, with the width change shared
  between its side bearings in proportion to them. Accented letters follow their base letter. Component offsets and
  mark anchors moved with the outlines (checked: 0 mark placement differences). Kerning was redone so every kerned
  pair keeps its original ink-to-ink spacing (1,043, 1,037, 1,020 and 1,042 pairs in Regular, Italic, Bold and Bold
  Italic, all exact).
- **Where matching Century Gothic's widths would harm TeX Gyre Adventor's design, and what was chosen:**
  - The letters in the table above **keep Adventor's width**: Century Gothic's width for them is so much narrower
    that the letter would run into its neighbours. Text in these letters runs a little longer than in Century Gothic.
  - A few wide symbols were **scaled down uniformly** to fit Century Gothic's narrower widths: ≈ ∙ ℮ ∞ ∫ ◊ ∕ ♠ ♣, the
    shades and the full block in all styles; ₧ in all but Bold; ℅ in Regular and Bold; ♥ ▪ ▫ ◦ in Bold and Bold
    Italic; ∆ in Bold.
  - The horizontal bar ― was shortened to fit Century Gothic's width (its thickness is unchanged).
  - The space and no-break space keep Century Gothic's widths, which differ from each other in Regular and Italic.
- **Kerning:** Century Gothic has no kerning. Cesium keeps Adventor's kerning, so apps that kern (browsers,
  LibreOffice, Word with kerning on) set pairs like AV or To slightly tighter than Century Gothic. This can move a
  line break. Some advances differ even when kerning is off.
- The build uses private layout measurements only. All drawings come from open sources.

## Coverage

1,439 characters (1,801 glyphs) per style (TeX Gyre Adventor has 1,199 characters): Western, Central and Eastern
European Latin, the South African Latin-script languages including Venda, Vietnamese, modern Greek, Cyrillic
(Russian, Ukrainian, Belarusian, Bulgarian, Serbian, Macedonian), figures, currency, punctuation, arrows, math
symbols, and the WGL4 box drawing and symbol set.

Not covered, though Century Gothic has them:
- 16 private-use code points.

## Cyrillic

TeX Gyre Adventor has no Cyrillic, and URW Gothic's Cyrillic (which Cesium 1.000 used) is under the AGPL, so it could
not be carried over. Cesium 2.000 has a new Cyrillic alphabet, U+0400 to U+045F without Ѐ Ѝ ѐ ѝ, plus Ґ ґ (94 letters), drawn by
`source/cyrillic.py` from Adventor's own shapes, so it shares their stroke weight, curves and geometry:

- Letters that look the same as Latin or Greek ones reuse them: А В Е К М Н О Р С Т Х Ѕ І Ј, Г from Γ, Л from Λ, Ф
  from Φ, and the lowercase а е о р с у х ѕ і ј from Adventor's lowercase.
- Lowercase letters that are small capitals in form (к л м н т в и я ъ ь and others) are built from Adventor's own small
  capitals, which sit exactly at its x-height.
- The rest are put together from Adventor's parts: И and Я are mirrored N and R; Э, Є from C; З from the figure 3; Ж
  from two K arms; Ш Щ Ц Џ П from Adventor's stems and bars; Ю from a stem and O; Б Ь Ъ Ы from P's bowl; Ч from U; Ћ
  Ђ ћ ђ from T, h and j; Љ Њ from Л, Н and the soft-sign bowl; б from o with a rising neck, like Adventor's 6; д ф from
  Adventor's d, p and v. Accents (Ё Ї Й Ў Ѓ Ќ and lowercase) use Adventor's own acute, breve and dieresis.
- The italics are Adventor's oblique: each letter is drawn upright and slanted at Adventor's 10.5 degrees.
- Each letter is scaled sideways to Century Gothic's width for it, keeping the stroke weight, so the spacing is even
  and every Cyrillic letter has Century Gothic's advance width.
- Kerning comes from the Latin letters with the same sides (Г kerns like T on the right, Д like A, and so on), keeping
  their ink-to-ink gaps (about 820 to 860 pairs per style). Combining accents attach to Cyrillic letters through mark
  anchors, and the capitals take part in capital spacing (`cpsp`). Apps apply all of these to Cyrillic text since 2.002.
- The stress mark on а е и о у ы э ю я і ї and their capitals stands where the acute stands over Latin letters.

No outline or other data was taken from Century Gothic's Cyrillic: only its advance widths were read.

## How it was checked

- Sample text (Latin, accents, Greek, Cyrillic, Vietnamese, Venda, fractions, superscripts and subscripts, ordinals, box
  drawing and symbols, the optional ligatures) was set in all four styles next to TeX Gyre Adventor, Cesium 1.000 and
  (locally only) Century Gothic and looked at.
- `source/verify_respace.py` against Century Gothic's widths: the widths in the table above, 0 mark placement
  differences, every kerned pair keeps its spacing, in all four styles. (The report lists only Cesium's own widths.)
- Rebuilding from `source/` gives byte-identical font tables (apart from the build date). The metric report lists б Ђ ђ under outline exceptions only because duplicate points were removed
  from them after spacing.
- OTS (the font sanitiser browsers use): all four TTF and all four WOFF2 files pass.
- Fontbakery (`check-universal`, report in `docs/checks/fontbakery.txt`): 268 checks pass. What remains:
  - typo ascender differs from hhea ascender, win ascent differs between styles and is lower than the tallest
    glyphs, and underline thickness differs between styles: on purpose, they are Century Gothic's values (see Known
    rough edges);
  - space and no-break space differ in width in Regular and Italic: as in Century Gothic;
  - ə without a capital Ə: inherited from TeX Gyre Adventor;
  - the 4 ERRORs are fontbakery failing to reach its online name-check service, not a font problem.

## Known rough edges

- **Cyrillic is new work** and has not been reviewed by a native reader. There are no Bulgarian or Serbian local forms
  (`locl`), no Cyrillic small capitals and no Cyrillic in the old-style or stylistic sets. The italic is an oblique, as
  in Adventor, so it has none of the cursive forms (д, т as m) that a true Cyrillic italic often uses.
- **Clipping in older Windows apps.** Century Gothic's win limits are lower than some of Adventor's glyphs: Å Ǻ Ů Ǘ Ǚ
  Ǜ and the stacked Vietnamese capitals above, and cedilla, ogonek and comma-below letters, ∑ ∏ √ and some math signs
  below. In Bold and Bold Italic the brackets ( ) [ ] { } also reach about 65 units below the win descent, because the
  accented capitals leave no room to lower it further. GDI apps that clip to those limits can cut them; browsers,
  DirectWrite, macOS and Linux do not clip.
- The Greek accents, the new superscripts, subscripts and fractions and the Venda letters were placed by rule from
  Adventor's own parts and have not been reviewed by a native Greek or Venda reader.
- The box drawing and symbol glyphs are plain geometric drawings, drawn to sit with Adventor's letters but not in its
  own hand. They stay upright in the italics.
- Stressed Cyrillic capitals rise above the Windows line, as Adventor's accented Latin capitals do.
- With the optional `dlig` ligatures on, lines are slightly shorter than Century Gothic's.
- Hinting is ttfautohint's, not hand-tuned.

## Install

- **Windows:** right-click each file in `fonts/ttf` and choose Install for all users. To have documents that ask for
  Century Gothic use Cesium on a system without Century Gothic, import `substitution/cesium-font-substitutes.reg` (as
  administrator) and sign out and in again. Windows substitutes even when the original font is present, so do this
  only where Century Gothic is not installed.
- **Linux (Impossible OS):** copy `fonts/ttf/*.ttf` to `/usr/share/fonts/truetype/cesium/` (or `~/.local/share/fonts/`),
  copy `substitution/46-impossible-os-cesium.conf` to `/etc/fonts/conf.d/`, then run `fc-cache -f`.
- **Web:** use the files in `fonts/woff2` with `@font-face`.

## Substitution rule

`substitution/46-impossible-os-cesium.conf` (fontconfig) adds Cesium after Century Gothic with `binding="same"`, so
documents asking for Century Gothic get Cesium wherever Century Gothic itself is not installed:

```xml
<alias binding="same">
  <family>Century Gothic</family>
  <accept><family>Cesium</family></accept>
</alias>
```

Windows registry (`substitution/cesium-font-substitutes.reg`, under
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`):

```
"Century Gothic"="Cesium"
```

## Building

See [the source instructions](../source/README.md) for the pinned inputs, private selection and isolated rebuild command.

## Release 2.002

2.002 connects the Cyrillic letters to the kerning, accent placement, capital spacing and figure features already in the font. Earlier releases listed them for Latin and Greek only, so Cyrillic text was set without them. Kerned Cyrillic lines are shorter than in 2.001. Glyph drawings and advance widths are unchanged.

## Release 2.001

2.001 corrects the embedded description and release identifiers without changing glyph drawings or spacing.
