<!-- guide: sources="pack/families.json#families.boron pack/bases.json#boron families/boron/source/build_tg.py families/boron/source/respace.py families/boron/source/tgbuild.py" digest=80b107cdae1d75935249cbdc0542e19b8edbca50 reviewed=2026-12-23 -->
# Boron 1.002

[Current pack checks](../../../docs/quality/boron.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 646 to 649 of 652 shared characters match in width across 4 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

Boron is a sturdy old-style serif for headings, school documents and posters that ask for **Bookman Old Style**.

- Version: 1.002 (22 December 2026).
- Base: **TeX Gyre Bonum** 2.004 by the GUST e-foundry (B. Jackowski, J.M. Nowacki and others), itself based on
  URW Bookman (URW Bookman L). Taken unmodified from the `fonts-texgyre` 20180621 package, which carries the GUST release; the four
  OpenType files are in `source/base/`.
- Cyrillic: **URW Bookman** 1.00 by URW++, taken unmodified from [the repository that carries the URW++ authorization](https://github.com/twardoch/urw-core35-fonts/tree/a082838f2d2fabd376db60a50708a73cb13c1995) and used under its LaTeX Project Public License 1.3c choice. The files URWBookman-Light, URWBookman-LightItalic, URWBookman-Demi and URWBookman-DemiItalic are in `source/base/`.
- Licence: **GUST Font License** (see `GUST-FONT-LICENSE.txt`), which is the LaTeX Project Public License 1.3c
  (`lppl.txt`) plus a request to rename modified versions. Checked:
  - Modifying and redistributing is allowed under LPPL 1.3c.
  - The GUST request to rename is met: no font or file name listed in `MANIFEST-TeX-Gyre-Bonum.txt` is used
    (`source/base/` keeps the unmodified originals under their own names, as LPPL asks).
  - LPPL clause 6 is met: the name table and `CHANGES-Boron.txt` say that this is a modified version, list the
    changes, say the GUST e-foundry does not support it, and point to the unmodified original (included in
    `source/base/`, also at gust.org.pl and ctan.org/pkg/tex-gyre).
  - The TeX Gyre copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added.
  - "Bookman" is a name used by several foundries (ITC Bookman is a trademark of International Typeface Corporation); Boron does not use the word in any font name.
- Name check: a free LED-style display font called **Boron** by Typodermic (Ray Larabie) is offered on dafont.com and 1001fonts.com, and Typodermic also sells **Silicone**. Neither is a system font, but a font manager could show two "Boron" families if the Typodermic one is installed. The name was kept, as the collection's naming rules ask (clashes are reported, not renamed).

## Styles

| Style | File |
|-------|------|
| Regular (400) | Boron-Regular |
| Italic (400) | Boron-Italic |
| Bold (700) | Boron-Bold |
| Bold Italic (700) | Boron-BoldItalic |

The four styles form one family, "Boron", so the B and I buttons in apps work. Bookman Old Style has the same four styles.

Files: `fonts/ttf` (TrueType, hinted with ttfautohint for Windows), `fonts/woff2` (web). No variable font:
TeX Gyre Bonum has no variable masters.

## Specimen

Interactive specimen (private page, open from your Claude account): https://claude.ai/artifact/7sm32aAPaXa1TNiKCoeSem
A copy of the page and its web fonts is in `specimen/` (open `specimen/index.html` in a browser).

## What was improved

1. **Spacing adjustments** (see Metric compatibility). TeX Gyre Bonum's letters and figures already had
   Bookman Old Style's widths, so ordinary text ran to the same length. Its arrows, math signs, Greek, № and a few rare
   letters did not: 39 to 68 of the 429 characters the two fonts shared differed per style
   (31 to 59 of them by more than 2% of an em), and the 129 characters TeX Gyre Bonum lacked fell back to other fonts.
   Now 646 to 649 of the 652 shared characters match in each style.
   ![](images/boron-1-widths.png)
2. **108 new glyphs per style** built from TeX Gyre Bonum's own parts, for characters TeX Gyre Bonum lacked. Bookman Old Style has some of them:
   - modern Greek with accents: ά έ ή ί ό ύ ώ, ϊ ϋ ΐ ΰ, Ά Έ Ή Ί Ό Ύ Ώ, Ϊ Ϋ, the tonos ΄ and dialytika tonos ΅,
     the Greek question mark ; and ano teleia · (TeX Gyre Bonum had the Greek letters but no precomposed accented ones);
   - superscripts ⁰ ⁴ to ⁹ and ⁺ ⁻ ⁼ ⁽ ⁾ ⁿ, subscripts ₀ to ₉ and ₊ ₋ ₌ ₍ ₎, modifier letters ᵃ ᵇ ᵈ ᵉ ᵍ ᵏ ᵐ ᵒ ᵖ ᵗ ᵘ ᵛ;
   - fractions ⅓ ⅔ ⅕ ⅖ ⅗ ⅘ ⅙ ⅚ ⅛ ⅜ ⅝ ⅞ ⅟ and care of ℅;
   - ĸ ŉ Ŧ ŧ, ‼ ‥ ‾ ‛ ‗ ―, ₨ ₣ ₧, ∆ ∏ ∕ ∙ ≡ ⌐ ↔ ↕ ↨, and ′ ″ ʹ ʺ ˉ as their own glyphs.
   ![](images/boron-2-added-characters.png)
3. **77 box drawing, block and DOS-era symbols** that Bookman Old Style has (the Windows WGL4 set): ─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼ and
   the double-line set ═ ║ ╔ … ╬, blocks ▀ ▄ █ ▌ ▐ and shades ░ ▒ ▓, ■ □ ▪ ▫ ▬ ▲ ► ▼ ◄ ○ ● ◘ ◙, ☺ ☻ ☼ ♀ ♂ ♠ ♣ ♥ ♦ ♫,
   ∟ ⌂ ∩ ∫ ⌠ ⌡. TeX Gyre Bonum had none of them. They are drawn new as simple geometric shapes at Bookman Old Style's widths, with
   box lines and blocks running to the win limits so they join from line to line in Windows apps.
   ![](images/boron-3-box-drawing-and-symbols.png)
4. **Font tables cleaned up**: TrueType outlines at 2048 units per em (as Bookman Old Style), hinting for Windows, style
   linking, a GDEF table (TeX Gyre has none) so combining marks are treated as marks, STAT table, vendor ID RZNT,
   embedding set to installable, a visible .notdef box (TeX Gyre's is blank), old Macintosh name records removed.

TeX Gyre Bonum's OpenType features are kept: small caps (`smcp`, `c2sc`), old-style, lining, tabular and proportional
figures, fractions, slashed zero, ligatures and its stylistic sets.

## Metric compatibility with Bookman Old Style

The private comparison checks shared advances and vertical spacing. The reference fonts and their measurements remain on the licensed host.

- **Advance widths.** Of the 652 characters Boron and Bookman Old Style share:

  | Style | Same width as Bookman Old Style | Keep their own width |
  |-------|------|------|
  | Regular | 649 of 652 | Γ γ µ |
  | Italic | 647 of 652 | Ĳ Π λ χ µ |
  | Bold | 647 of 652 | Δ Σ ŀ ſ µ |
  | Bold Italic | 646 of 652 | Ĳ Π λ μ ℓ µ |

  Bookman Old Style has about 19 more characters that Boron does not, among them a few control and private-use codes (see Coverage).
- **Line spacing.** All four styles preserve the reference line height. Regular and Bold shift the Windows line box down to protect descenders.
- **How.** Only the space around each glyph changed: each outline moved sideways, with the width change shared
  between its side bearings in proportion to them. Accented letters follow their base letter. Component
  offsets moved with the outlines (checked: 0 mark placement differences). Kerning was redone so every kerned
  pair keeps its original ink-to-ink spacing (1,234, 1,187, 1,262 and 1,213 pairs in Regular, Italic, Bold and Bold Italic, all exact).
- **Where matching Bookman Old Style's widths would harm TeX Gyre Bonum's design, and what was chosen:**
  - The letters in the table above **keep TeX Gyre Bonum's width**: Bookman Old Style's width for them is so much narrower that
    the letter would run into its neighbours. They are mostly Greek letters, which TeX Gyre Bonum draws wider than Bookman Old Style;
    µ, ℓ, Ĳ, ŀ and ſ in some styles. Text in these letters runs a little longer than in Bookman Old Style.
  - A few wide symbols were **scaled down uniformly** to fit Bookman Old Style's narrower widths: care of ℅, estimated ℮ and peseta ₧ in every style, and also infinity ∞, numero №, increment ∆, ″ and ʺ in some styles.
  - The horizontal bar ― was shortened to fit Bookman Old Style's width (its thickness is unchanged).
  - The capital Greek letters with tonos (Ά Έ Ή …) are packed into Bookman Old Style's widths with the tonos close to the
    letter; the tonos still hangs a little to the left of the advance, as in many fonts.
  - The space and no-break space keep Bookman Old Style's widths, which differ from each other in some styles, as in Bookman Old Style.
- The build uses private layout measurements only. All drawings come from open sources.

## Coverage

1,332 characters per style (TeX Gyre Bonum has 1,053): Western, Central and Eastern European Latin, Vietnamese, modern
Greek, Cyrillic, figures, currency, punctuation, arrows, math symbols, and the WGL4 box drawing and symbol set.

### Cyrillic

[Microsoft's page for Bookman Old Style](https://learn.microsoft.com/en-us/typography/font-list/bookman-old-style) lists code page 1251 and the DOS Cyrillic pages 855 and 866. Boron 1.002 adds the 96 letters of Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian in all four styles, and the Ukrainian apostrophe U+02BC.

The letters come from [URW Bookman](https://github.com/twardoch/urw-core35-fonts/tree/a082838f2d2fabd376db60a50708a73cb13c1995), the later URW++ release of the design that TeX Gyre Bonum is based on. H and x have the same size in both, so the letters needed no change of scale or weight. Each one takes the advance of Bookman Old Style. A letter too wide for that advance is narrowed, and a narrower one grows by up to 15 percent. The upright strokes keep their weight either way. The narrowest is Љ in Regular, drawn at 76 percent of its natural width. Bookman Old Style has no Ѝ ѝ, so they take the widths of И и. The kerning is the donor's own, corrected so that each pair keeps its gap. It also opens pairs that would stand closer than the donor's letters do. An application without kerning sets those pairs as tight as the cells allow. Kerning is the one thing that can move a line break against Bookman Old Style, in an application that has kerning turned on.

The donor has no regional forms, so Bulgarian, Serbian and Macedonian text shows the Russian shapes. No native reader has reviewed the Cyrillic letters.

### Not covered

Not covered, though Bookman Old Style has them:
- A few control and private-use code points.

OpenType features: aalt, c2sc, dlig, frac, liga, lnum, locl, onum, pnum, salt, smcp, ss01 to ss04, tnum, zero,
plus kerning from TeX Gyre Bonum. Accented letters are drawn whole. A combining accent on another letter is not positioned.

## How it was checked

- Every glyph was drawn out on glyph sheets in all four styles and looked at, with the new glyphs and every
  glyph whose width changed checked closely, and the new Greek, fraction, superscript and symbol glyphs set in
  running text and at 120 px.
- Text at 9 to 16 px with the Windows hinting: `docs/checks/waterfall-*.png`.
- `source/verify_respace.py` against Bookman Old Style's widths: the widths in the table above, 0 mark placement differences,
  every kerned pair keeps its spacing, in all four styles. (The report lists only Boron's own widths.)
- OTS (the font sanitiser browsers use): all four fonts pass.
- Fontbakery (`check-universal`, report in `docs/checks/fontbakery.txt`). What remains:
  - typo ascender differs from hhea ascender, and the vertical metrics differ slightly from style to style:
    on purpose, they are Bookman Old Style's values;
  - win ascent and descent lower than the tallest and deepest glyphs: on purpose, see Known rough edges;
  - space and no-break space differ in width in some styles: as in Bookman Old Style;
  - ə without a capital Ə: inherited from TeX Gyre Bonum;
  - the name check could not reach its online service.

## Known rough edges

- **Clipping in older Windows apps.** Bookman Old Style's win limits are lower or shallower than some of TeX Gyre Bonum's glyphs:
  Ǻ Ǘ Ǚ Ǜ and the stacked Vietnamese capitals (Ẩ Ể Ổ, up to about 470 units above), Å in Regular and Bold, and comma-below and cedilla letters (Ģ Ķ Ļ Ņ Ŗ Ș Ț), ą ę and a few Greek letters below. GDI apps that clip to those limits can cut them; browsers, DirectWrite, macOS and Linux do not clip.
- The Greek accents and the new superscripts, subscripts and fractions were placed by rule from TeX Gyre Bonum's own parts
  and have not been reviewed by a native Greek reader. No polytonic Greek.
- The box drawing and symbol glyphs are plain geometric drawings, drawn to sit with TeX Gyre Bonum's letters but not in its own hand.
- Hinting is ttfautohint's, not hand-tuned.

## Install

- **Windows:** right-click each file in `fonts/ttf` and choose Install for all users. To have documents that
  ask for Bookman Old Style use Boron on a system without Bookman Old Style, import `substitution/boron-font-substitutes.reg`
  (as administrator) and sign out and in again.
- **Linux (Impossible OS):** copy `fonts/ttf/*.ttf` to `/usr/share/fonts/truetype/boron/` (or `~/.local/share/fonts/`),
  copy `substitution/46-impossible-os-boron.conf` to `/etc/fonts/conf.d/`, then run `fc-cache -f`.
- **Web:** use the files in `fonts/woff2` with `@font-face`.

## Substitution rule

`substitution/46-impossible-os-boron.conf` (fontconfig) adds Boron after Bookman Old Style with `binding="same"`, so
documents asking for Bookman Old Style get Boron wherever Bookman Old Style itself is not installed:

```xml
<alias binding="same">
  <family>Bookman Old Style</family>
  <accept><family>Boron</family></accept>
</alias>
```

Windows registry (`substitution/boron-font-substitutes.reg`, under
`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes`):

```
"Bookman Old Style"="Boron"
```

## Building

See [the source instructions](../source/README.md) for the pinned inputs, private selection and isolated rebuild command.

## Release 1.002

1.002 adds the 96 Cyrillic letters and the Ukrainian apostrophe. The earlier characters keep their outlines, widths, kerning and features.

## Release 1.001

1.001 corrects the embedded description and release identifiers without changing glyph drawings or spacing.
