<!-- guide: sources="pack/families.json#families.indium pack/bases.json#indium families/indium/source/finish.py families/indium/source/freeze.py" digest=4fb122d9f76bf52b470c8b3f94466aa9 reviewed=2026-12-23 -->
# Indium 1.000

[Current pack checks](../../../docs/quality/indium.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Indium is the Impossible OS content font: the text people read and type inside apps. It is built for
places where a misread character costs something, such as file names, passwords shown in clear, serial
numbers, IP addresses, tables of figures and form fields. It is a new family, so it does not stand in for
any Microsoft font.

- Version: 1.000 (15 December 2026).
- Base: **Inter 4.1** (Version 4.001) by Rasmus Andersson and the Inter Project Authors, from the official
  release file Inter-4.1.zip (github.com/rsms/inter, release v4.1).
- Licence: SIL Open Font License 1.1 (see `OFL.txt`). Inter declares no Reserved Font Name, but its font
  files carry the trademark line "Inter UI and Inter is a trademark of rsms." Indium therefore removes
  that line and uses the word "Inter" nowhere in its names or file names. The only places it remains are
  the copyright line ("Copyright 2016 The Inter Project Authors", kept as the licence requires, with
  ". Modifications (c) 2026 Rizonetech / Impossible OS." added) and the licence text itself.
- Vendor ID: RZNT. Manufacturer: Rizonetech / Impossible OS. Designer credit: Rasmus Andersson, with
  Indium changes by Rizonetech / Impossible OS.

## Role in the Impossible OS collection

| Font        | Use it for |
|-------------|------------|
| Selenium UI | The system's own chrome: menus, title bars, buttons, dialogs, tabs, tooltips, notifications. Segoe UI stand-in. Latin, monotonic Greek and Cyrillic. |
| Indium      | Content inside apps: forms, tables, data, settings values, file names, any text where I, l and 1 must not be confused, and anything in Vietnamese. Indium Display for large headings. |

Rule of thumb: if the system draws it, use Selenium UI; if the user wrote it or reads it as content, use Indium.
The two are deliberately different in feel: Selenium UI is narrower and calmer for dense chrome,
Indium is larger on the body and more explicit about every character.

## Styles

Thirty-six static fonts and two variable fonts.

| Weight | Indium (text, 14 px and up to ~24 px) | Indium Display (headings, ~24 px and up) |
|--------|-------------|----------------|
| 100 Thin | Indium-Thin, -ThinItalic | IndiumDisplay-Thin, -ThinItalic |
| 200 ExtraLight | Indium-ExtraLight, -ExtraLightItalic | IndiumDisplay-ExtraLight, -ExtraLightItalic |
| 300 Light | Indium-Light, -LightItalic | IndiumDisplay-Light, -LightItalic |
| 400 Regular | Indium-Regular, -Italic | IndiumDisplay-Regular, -Italic |
| 500 Medium | Indium-Medium, -MediumItalic | IndiumDisplay-Medium, -MediumItalic |
| 600 SemiBold | Indium-SemiBold, -SemiBoldItalic | IndiumDisplay-SemiBold, -SemiBoldItalic |
| 700 Bold | Indium-Bold, -BoldItalic | IndiumDisplay-Bold, -BoldItalic |
| 800 ExtraBold | Indium-ExtraBold, -ExtraBoldItalic | IndiumDisplay-ExtraBold, -ExtraBoldItalic |
| 900 Black | Indium-Black, -BlackItalic | IndiumDisplay-Black, -BlackItalic |

Variable fonts: `IndiumVariable.ttf` and `IndiumVariable-Italic.ttf`, family "Indium Variable", with a
weight axis (wght 100 to 900) and an optical size axis (opsz 14 to 32, text to display shapes).

Style linking: in each of "Indium" and "Indium Display", Regular, Italic, Bold and Bold Italic form the
four-style group, so apps' B and I buttons work; the other weights have typographic family names (IDs 16/17).

Files: `fonts/ttf` (hinted, as Inter ships them), `fonts/variable` (unhinted, smart dropout on),
`fonts/woff2` (web, all 38).

## What Indium changes, and why

Inter is an excellent screen font, but in its default form capital I, lower-case l and the digit 1 are
three nearly identical vertical strokes, and 3, 6 and 9 have closed, curly shapes that blur together at
small sizes. Inter already contains better shapes for all of these, hidden behind optional features that
most apps never turn on. Indium makes them the shapes you get when you type, and fixes the places
where Inter's own tables did not follow through.

No outline was redrawn. Every glyph in Indium is Inter's own drawing; the changes are in which glyph a
character uses by default, the feature, kerning and fraction tables that depend on that, and the font's
metadata. That keeps Inter's quality and hinting, and it is the honest scope of this release.

### 1. Capital I with serifs and l with a tail, by default

![I, l and 1 in Inter and Indium](images/1-ambiguity.png)

Typing I now gives Inter's serifed capital I (Inter feature cv08), and typing l gives the tailed l (cv05).
"Illegal", "l1Il" and "Ill" can now be read correctly without context. This covers 17 accented Latin
capital Is (Ì Í Î Ï Ĩ Ī Ĭ Į İ Ǐ Ȉ Ȋ Ḭ Ḯ Ỉ Ị Ɨ), Cyrillic І and Ї, and 12 more l forms (ĺ ļ ľ ŀ ł ƚ ɫ ɬ ḷ ḹ ḻ ḽ).
At 12 to 14 px with hinting, the difference is plainest:

![Small text, hinted](images/2-small.png)

### 2. Open digits by default

![Digits](images/3-digits.png)

The flat-top 3 and the open 4, 6 and 9 (Inter's ss01) are now the default, so 3/8 and 6/9/0 stay apart at
small sizes. The change follows the digits everywhere Inter has a version of them: the typed superscripts,
subscripts and circled numbers (³ ⁴ ⁶ ⁹ ₃ ₄ ₆ ₉ ③ ④ ⑥ ⑨ ➂ ➃ ➅ ➈), and the tabular figures,
numerators and denominators that features reach.

### 3. Pre-built fractions match the digits

![Fractions](images/5-fractions.png)

With Inter's open-digits option on, a typed 3 changes but the ready-made fractions ¼ ¾ ⅓ ⅔ ⅗ ⅙ ⅚ ⅜ ⅘ ⅑ ↉
keep the old shapes, because they are built from separate parts the option never touches. Indium points
those parts at the new digits too (each new digit centred where the old one sat), so ¾ and a typed 3/4 match.

### 4. Kerning for the new defaults

![Kerning](images/4-kerning.png)
<sub>* Inter with cv08 turned on, which is how you would get the same I shapes from Inter.</sub>

Inter kerns its plain I and its serifed I.1, but several accented serifed Is (Ĩ Ī Ĭ Ï Ȉ Ȋ Ḯ) and some
open-digit superscripts and numerators were never given kerning classes. Used as defaults, those gaps
would show: for example ĩ followed by Ī puts the tilde against the macron. Indium gives each such glyph
the kerning class of its base shape, but only where Inter had none, so every pair Inter already kerns stays exactly as Inter has it.

### 5. Windows no longer clips tall and deep characters

Inter's Windows clipping box (usWinAscent/usWinDescent) is its line height, 1984/494 units, but in Regular 134
characters reach above it (Å, Ǘ, the Vietnamese stacked capitals Ấ Ầ Ẩ Ẫ Ắ … Ố Ồ Ổ Ỗ, circled numbers) and 109
reach below it, private-use characters not counted. In GDI-based Windows apps those are cut off. Indium sets the box to the tallest and
deepest glyph in the whole family (2314/706). Line spacing does not change, because the fonts use the
typographic line metrics (USE_TYPO_METRICS), which stay exactly as Inter has them.

### 6. Every feature still works, with honest names

The features that used to turn the new shapes on now give back Inter's originals, and their names in
the font say so, so a user picking from an app's feature menu sees the truth:

| Feature | In Inter | In Indium |
|---------|----------|-----------|
| cv05 | Lower-case l with tail | Plain lower-case l (original) |
| cv08 | Upper-case i with serif | Plain capital I (original) |
| ss01 | Open digits | Closed digits (original) |
| cv02 / cv03 / cv04 | Open four / six / nine | Closed four / six / nine |
| cv09 | Flat-top three | Round-top three |

All other features (ss02 disambiguation and slashed zero, tnum, frac, sups, case, locl for Turkish,
Catalan, Dutch and Romanian, and the rest) work on the new defaults. Features that would have quietly
switched a new default back to the old shape as a side effect no longer do (66 such entries removed).

### 7. Smaller fixes

- Static fonts now have a STAT table (weight and italic), as the variable fonts already did, so apps
  that group styles by STAT see one family.
- Hinted static fonts set the head flag Windows uses for integer sizes, which their hinting assumes.
- The variable fonts get a prep program that turns on smart dropout control, so hairlines don't drop
  out at small sizes.
- 184 lookup coverage tables are kept in glyph order after the changes (OTS and some renderers reject
  them otherwise).

### What was not changed, on purpose

- Greek capital Iota stays plain. Inter gives serifs only to the polytonic forms (Ἰ Ἱ …), not to plain Ι,
  Ί or Ϊ, so freezing its option would have made Greek inconsistent. Greek is exactly as Inter draws it,
  and the Greek entries were removed from cv08 so that feature only affects Latin and Cyrillic.
- Glyphs that Inter builds from I, l or the digit 3 for a different letter keep the plain parts: Roman
  numerals (Ⅰ Ⅲ …), the Dutch Ĳ ligature, Cyrillic З Ӟ Ҙ (built from the digit 3), Ы, Ӏ ӏ, ǉ and the circled Ⓘ.
- Zero stays unslashed by default. Inter's 0 is already much narrower than O; `zero` or `ss02` gives the
  slashed zero where it matters (codes, keys).
- Single-storey a, simplified u, compact f and t and the other optional shapes stay optional.

## Coverage

2,852 characters and 2,937 glyphs, the same as Inter 4.1: 919 Latin (Western, Central and Eastern
European, Turkish, Vietnamese, African Latin, IPA), 340 Greek (monotonic and polytonic), 251 Cyrillic
(Russian, Ukrainian, Belarusian, Bulgarian, Serbian, Macedonian and more), plus punctuation, currency,
arrows, maths, keyboard symbols (⌘ ⌥ ⇧ ⏎ ⌫), and 745 private-use code points that Inter uses
for alternates. Not included: Arabic, Hebrew, Indic and CJK scripts.

## OpenType features

aalt, calt, case, ccmp, cv01 to cv14, dlig, dnom, frac, locl, numr, ordn, pnum, salt, sinf, ss01 to ss08,
subs, sups, tnum, zero, plus kern and mark positioning. Useful ones for apps: `tnum` for columns of
figures, `zero` for a slashed zero, `case` for punctuation that sits right next to capitals, `frac`
for typed fractions. The table above lists the ones whose meaning changed.

## Metric compatibility

Indium is a new family and is not metric-compatible with any Microsoft font. Against Inter: every
glyph keeps Inter's advance width (checked by name for all 2,937 glyphs), but 73 typed characters now
use a different glyph (52 of them with a different width), so text set in Inter will reflow slightly in Indium. The biggest change is
capital I, which is wider with its serifs (903 instead of 550 units, about 0.17 em more per I); l is
564 instead of 496; 6 and 9 are 1191 instead of 1270; 3 is 1270 instead of 1265. Tabular figures
(`tnum`) are all one width, as in Inter. Line height and vertical metrics for layout are unchanged.

## What was checked (15 December 2026)

- **Shaping regression**: every encoded character, plus test strings, shaped with HarfBuzz in Inter
  (with cv05, cv08 and ss01 on) and in Indium (defaults), across 37 feature settings and five languages.
  The only differences are the intended ones: Greek polytonic iotas (now plain), the restore features
  (cv02, cv03, cv04, cv09, salt) and the kerning gaps filled in section 4. Checked for Regular, Italic,
  Display Bold and the variable font (`source/qa/regress.py`, `regress_summary.py`).
- **Visual**: the changed characters in all 18 text styles at 30 px (hinted); sample text at 11, 12, 13,
  14 and 16 px hinted in Regular, Italic, Medium, SemiBold, Bold, Light and Bold Italic, next to Inter;
  the variable fonts at weights 100, 400, 650 and 900 and optical sizes 14 and 32, upright and italic;
  fractions, superscripts, subscripts, circled digits and the kerning pairs at 56 to 200 px.
- **OTS** (OpenType Sanitizer, as used by Chrome and Firefox): all 36 statics, 2 variable fonts and 38
  WOFF2 files pass.
- **fontbakery** (universal profile) on Regular, Italic, Bold, Bold Italic and both variable fonts.
  Remaining FAILs are all inherited from Inter 4.1 and were confirmed by running the same check on
  Inter: zero-width base glyphs (Inter's combining-mark helpers), case-mapping counterparts missing for a
  few rare letters, inconsistent underline thickness across weights, and over-long family-plus-style
  names in the variable font's Display instances. The online name-check could not run here (no access
  to its server).
- **Per-character advance check** (`qa_shape`): no non-mark character with zero width; the results
  match Inter exactly.

## Known rough edges

- Typed I is much wider than in Inter, so I-heavy strings (Roman numerals typed as letters, "III",
  all-caps text) look more spread out. `cv08` gives the plain I back where that matters.
- The Dutch ligature character Ĳ (U+0132) keeps a plain I, while I followed by J typed as two letters gets
  the serif I. Dutch text normally uses the two letters.
- The fraction digits are centred in the slot of the old digit; 6 and 9 in the denominators are a little
  narrower, so ⅙ and ⅚ have slightly more space on the right than ¼.
- Greek capital Iota with breathing marks stays plain like the other Greek capitals; turning on
  `cv08` no longer serifs them (it did in Inter).
- The changes are default-shape and table changes only. No outline was redrawn, so any drawing
  issue in Inter 4.1 is also in Indium.
- The PUA code points Inter uses for alternates are kept; apps should not type them directly.

## Specimen

Private specimen page: https://claude.ai/artifact/Y7fUkNJXJDoYnHjKcmeXX7

`specimen/index.html` shows the family in a browser next to Inter: a type tester, each change, weights, sizes, features and every character. Open it from the unzipped folder.

## Install

- **Windows**: select the files in `fonts/ttf`, right-click, choose "Install for all users".
  Install either the statics or the variable fonts, not both, to avoid duplicate names in font menus.
- **macOS**: open the files in `fonts/ttf` (or `fonts/variable`) and click Install in Font Book.
- **Linux**: copy `fonts/ttf/*.ttf` (or the two variable files) to `~/.local/share/fonts/` or
  `/usr/local/share/fonts/`, then run `fc-cache -f`.
- **Web**:

```css
@font-face { font-family: "Indium"; src: url(IndiumVariable.woff2) format("woff2");
             font-weight: 100 900; font-style: normal; }
@font-face { font-family: "Indium"; src: url(IndiumVariable-Italic.woff2) format("woff2");
             font-weight: 100 900; font-style: italic; }
body { font-family: "Indium", "Selenium UI", system-ui, sans-serif; }
```

The variable fonts choose text or display shapes from the opsz axis automatically in browsers
(`font-optical-sizing: auto`).

## Substitution rule

Indium is a new family, so nothing in Windows or in documents asks for it by name, and there is no
Microsoft font to replace. Impossible OS should name Indium directly in its own app styles. Two optional
rules are useful:

1. Make Indium the system's default sans-serif for content (fontconfig
   `substitution/46-impossible-os-indium.conf`, copied to `/etc/fonts/conf.d/`). `prefer` puts Indium first for the generic name
   only; any font an app names explicitly is still used:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias binding="same">
    <family>sans-serif</family>
    <prefer><family>Indium</family></prefer>
  </alias>
</fontconfig>
```

2. Give pages and apps that ask for Inter the closest match when Inter itself isn't installed.
   `accept` adds Indium after Inter, so a real Inter install still wins. Expect slight reflow (see
   Metric compatibility), since Indium is not width-identical to Inter:

```xml
  <alias binding="same">
    <family>Inter</family>
    <accept><family>Indium</family></accept>
  </alias>
```

Windows-style FontSubstitutes entry for rule 2 (apply only where Inter is not installed, since Windows
applies it even when the original is present):

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Inter"="Indium"
```

## Rebuilding

See `source/README.md`.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The OS/2 vendor ID changed from `NONE` to `RZNT` (and the unique font ID string with it), so all ten Impossible OS families share one vendor ID.
- The licence URL in the name table now reads https://openfontlicense.org, as in the other families (it was the old scripts.sil.org address).
- The specimen section now links the private specimen page.
- The zip was rebuilt with one top folder, as for every family in the collection.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is the [README](../../../README.md) at the repository root.
