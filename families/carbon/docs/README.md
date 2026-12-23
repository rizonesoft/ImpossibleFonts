<!-- guide: sources="pack/families.json#families.carbon pack/bases.json#carbon families/carbon/source/build_calcium.py families/carbon/source/build_carbon.py families/carbon/source/finish_new.py" digest=c491a5cb9d80f753b8a2e017875b571f10b0bfa8 reviewed=2026-12-23 -->
# Carbon 1.000

[Current pack checks](../../../docs/quality/carbon.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

[Measured widths](../../../docs/widths.md). 2112 to 2114 of 2120 shared characters match in width across 4 directly compared styles. Some line fields differ. Shaping and fallback can change line breaks.

Carbon is a document sans serif for files that ask for **Calibri**. Its base is Carlito.

- Version: 1.000 (15 December 2026).
- Base: **Carlito 1.104** by Łukasz Dziedzic (tyPoland), from the official Google Fonts repository
  (github.com/google/fonts, `ofl/carlito`). Carlito was designed as a substitute for Calibri.
- Licence: SIL Open Font License 1.1 (see `../OFL.txt`). **"Carlito" is a Reserved Font Name**, so it
  appears nowhere in Carbon's family, style, full or PostScript names or in any file name. Carlito's
  copyright line is kept, with "Modifications (c) 2026 Rizonetech / Impossible OS" added
  (Rizonetech / Impossible OS is the manufacturer in the name table, website rizonetech.com).
  The copyright and designer fields still credit Carlito as the original, which the OFL allows.
- Vendor ID `RZNT`, font revision 1.000.

## Styles

| Style | File | Style linking |
|-------|------|---------------|
| Regular | `Carbon-Regular.ttf` | Regular |
| Italic | `Carbon-Italic.ttf` | Italic |
| Bold | `Carbon-Bold.ttf` | Bold |
| Bold Italic | `Carbon-BoldItalic.ttf` | Bold Italic |

The four styles form one family named "Carbon", so the B and I buttons in apps switch between them.
Each font has a STAT table (weight and italic axes), which Carlito doesn't have.
`fonts/ttf` keeps Carlito's TrueType hinting; `fonts/woff2` holds the same fonts for the web.

## Metric compatibility: PASS

Checked with `source/verify.py` against Carlito, all four styles (reports in `checks/verify-*.txt`):

- every Carlito glyph keeps its glyph id, advance width, side bearing, outline and hinting bytes (0 changes);
- line metrics (hhea, OS/2, head), `fpgm`, `prep`, `cvt` and `gasp` are identical;
- every Carlito character maps to the same glyph as before (0 cmap changes);
- 26 new characters were added, all after Carlito's last glyph.

The hhea ascent, descent and line gap differ from Calibri. Check pagination before printing.

The only layout change is deliberate: Greek kerning (improvement 1 below). Shaping 3.1 million test
strings with default features (every pair of Carlito's characters below U+2000, plus sample text)
gives identical results except for 1,529 to 1,626 strings per style, all of them involving Greek letters.
Microsoft Word only kerns when "Kerning for fonts" is switched on, so Word documents are not affected;
browsers and LibreOffice kern by default, so Greek text there sets a little tighter, as it does in Calibri.

## What changed from Carlito

### 1. Greek capitals and accented Greek are kerned

Carlito kerns Greek capital pairs such as ΤΑ, but not a capital followed by a lowercase Greek letter, and not
accented capitals. So words like Τα, Τύπος, Ύδρα, Άγιος and Γάτα had a visible gap after the first letter that
the Latin equivalents (Ta, Yo, Ag) don't have. Carbon fills in kerning only where Carlito has none, copying the
value of the Latin look-alike pair (Τα from Ta, Ύδ from Yo and so on, accented letters from their base
letter). In Regular, for example, the space after Τ in Τα shrinks from 998 to 816 units, the same as Ta. Pairs Carlito already kerned are left alone. 716 new pairs in Regular, 800 in Italic, Bold and Bold Italic.

![Greek kerning before and after](images/1-greek-kerning.png)

### 2. Checkboxes, ticks and simple shapes

Calibri documents and templates often use ☐ ☑ ☒ ✓ ✗ and ▲ ▼ ► ◄ for checklists and status columns.
Carlito has none of them, so they fell back to another font with a different size and weight.
Carbon draws them to match its own □ and ● (same box size, same stroke):

☐ ☑ ☒ (U+2610–2612), ✓ ✔ ✗ ✘ (U+2713, 2714, 2717, 2718), ■ (U+25A0), ▲ ▼ ► ◄ (U+25B2, 25BC, 25BA, 25C4),
★ ☆ (U+2605, 2606) and the triangular bullet ‣ (U+2023), drawn at the size and height of Carlito's bullet.

![Symbols before and after](images/2-symbols.png)

### 3. Hyphens, primes and leaders

- **Soft hyphen** U+00AD, **hyphen** U+2010 and **non-breaking hyphen** U+2011 (web pages, PDFs and
  LibreOffice documents use U+2011 to keep words such as "e-mail" on one line; in Carlito it showed as a
  missing-glyph box). All three use Carlito's hyphen and
  its kerning.
- **Prime** ′ U+2032 for feet and minutes (Carlito had the double prime ″ but not the single one), built from
  the same stroke as Carlito's double prime.
- **One-dot and two-dot leaders** ․ ‥ (U+2024, 2025), **hyphenation point** ‧ (U+2027) and **bullet operator**
  ∙ (U+2219, centred on the minus sign so it lines up in formulas).

### 4. Currency signs

Russian ruble ₽ (U+20BD), Turkish lira ₺ (U+20BA) and bitcoin ₿ (U+20BF), drawn from Carlito's P, L and B.

![Punctuation and currency before and after](images/3-punctuation-currency.png)

## Coverage

| | Carlito | Carbon |
|---|---|---|
| Characters | 2,117 | 2,143 |
| Glyphs | 2,783 (2,782 Bold Italic) | 2,809 (2,808 Bold Italic) |

Scripts: Latin (Western, Central and Eastern European, Vietnamese, Pinyin), Greek (monotonic and polytonic)
and Cyrillic, all from Carlito.

## OpenType features

All of Carlito's features are kept unchanged: `c2sc calt case ccmp dlig dnom frac liga lnum locl numr onum
ordn pnum salt sinf ss01–ss04 subs sups tnum`, plus `kern`. A combining accent on a letter without a drawing of its own is not positioned. The new soft hyphen, hyphen,
non-breaking hyphen and leaders take part in kerning like the hyphen and period they are built from.

## How it was checked

- Every glyph of every style rendered to sheets and looked at (`checks/all-*.png`), new glyphs at large size
  (`checks/new-*.png`) and in running text (`checks/context.png`, `checks/zoom.png`).
- Sample text at 9, 10, 11, 12, 13, 14 and 16 px with hinting, and at 24 and 40 px, Carbon against Carlito
  (`checks/sizes.png`).
- `verify.py` metric check (above), OTS sanitiser (pass, all four styles), and fontbakery's universal profile
  compared with Carlito (`checks/fontbakery-summary.txt`).

fontbakery: 4 ERROR, 16 FAIL, 52 WARN, against Carlito's 4, 17 and 48. Every FAIL is inherited from Carlito
and most can't change without breaking Calibri compatibility (winAscent, typo/hhea ascender mismatch).
One FAIL is fixed (missing STAT table). The ERRORs are an online name-check service this computer couldn't
reach. Carbon adds one WARN, "font has a soft hyphen", kept on purpose because Calibri documents contain soft
hyphens and they should not print as boxes.

## Known rough edges

- **New glyphs are not hinted.** Carlito's own glyphs keep their hinting. The 26 new glyphs have none, so at
  9 to 12 px on Windows with ClearType they look slightly softer than the letters around them. At 100% zoom
  in Word this is barely visible; it shows most on ☑ ☒ at small sizes.
- **Symbols stay upright in the italics.** ☐ ☑ ✓ ▲ ★ are drawn upright in all four styles so checklists line up.
  Carlito's own □ is slanted in the italics; Carbon leaves it as it is.
- **Not added:** manat ₼ and lari ₾ and other rare currency signs, and IPA capitals such as Ɥ.
  Carlito's zero-width ♩ (U+2669) is kept as it is, because its width is part of the metrics.
- **Greek kerning is borrowed, not designed.** It copies Latin look-alike pairs, which works for
  Τα, Ύδ and Γά but can't know Greek-only pairs such as Λλ. A type designer should review it.
- **No true small capitals.** Carlito's `c2sc` maps one glyph only; apps' small-caps buttons fake them.

## Specimen

Private specimen page: https://claude.ai/artifact/Sba7bBbn96odMmtDfBZQG4
A copy of the page and its fonts is in `specimen/` (open it from a local web server so the fonts load).

## Install

- **Windows:** select the four files in `fonts/ttf`, right-click, Install for all users.
- **macOS:** open each file and click Install Font.
- **Linux:** copy `fonts/ttf/*.ttf` to `/usr/share/fonts/truetype/carbon/` (or `~/.local/share/fonts/`) and run `fc-cache -f`.
- **Web:** use `fonts/woff2` with `@font-face { font-family: "Carbon"; src: url(Carbon-Regular.woff2) format("woff2"); }`
  and the same for the other three styles with `font-weight: 700` and `font-style: italic`.

## Substitution rule (Calibri → Carbon)

fontconfig (`substitution/46-impossible-os-carbon.conf`, copy to `/etc/fonts/conf.d/`). Calibri is still used
where it is installed, because `accept` adds Carbon after it:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>Calibri</family>
    <accept><family>Carbon</family></accept>
  </alias>
</fontconfig>
```

Windows-style FontSubstitutes entry (apply only on systems without Calibri, since Windows applies it
even when the original is present):

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Calibri"="Carbon"
```

## Rebuilding

See `../source/README.md`. The build is reproducible: running it again gives fonts identical to these
except for the build date in the `head` table.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `NONE` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- A Specimen section with the private specimen page link was added.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is the [README](../../../README.md) at the repository root.
