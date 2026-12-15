# Conventions for a family built from an open-source base

These are the rules a finished family has to meet. They came out of building a 35-family
replacement set for proprietary system fonts. The rules are general; swap in your own
collection name, vendor ID and naming theme.

## Naming
- Give every family its own new name. Pick a theme for a collection and keep it (for example,
  chemical elements: Argon, Titanium, Cobalt Mono). Add "Mono", "Narrow", "Rounded", "Math",
  "UI", "Symbol" or "Dings" where it says what the family is.
- Before you settle a name, search for existing fonts with the same name (Google Fonts, GitHub,
  foundry sites). Report a clash in the README and to the user. Don't rename on your own.
- Never use a Reserved Font Name (RFN) or trademark of the base, or the name of the font you
  replace, in any name-table entry or file name. See licences.md.
- File names: `<FamilyNoSpaces>-<Style>.ttf` (for example `CobaltMono-BoldItalic.ttf`).
  Variable fonts: `<FamilyNoSpaces>[wght].ttf` and `<FamilyNoSpaces>-Italic[wght].ttf`.

## Name table (Windows platform, 3/1/0x409)
| ID | Content |
|---|---|
| 0 | The base's copyright line(s), kept word for word, then `Modifications (c) <year> <you>.` |
| 1/2 | Family / style for the RIBBI four (Regular, Italic, Bold, Bold Italic). Other weights: ID 1 = "Family Weight", ID 2 = Regular or Italic |
| 3 | Unique ID: `<version>;<VENDOR>;<PostScriptName>` |
| 4 | Full name: "Family Style" ("Family" alone for Regular) |
| 5 | `Version 1.000` (match head.fontRevision) |
| 6 | PostScript name: `FamilyNoSpaces-Style`, ASCII 33-126 minus `[](){}<>/%`, 63 chars max |
| 7 | Remove (it holds the base's trademark) unless it is your own |
| 8/9 | Manufacturer: you. Designer: you plus the base designers by name ("Your Name; original design by A. Designer"). Leave the base font's name out (names_audit.py forbids it); the README and the kept copyright say what it is based on |
| 10 | Description: your own words. Never a find-and-replace of the base's text |
| 11/12 | Your URL / designer URL, or remove them |
| 13/14 | Licence text summary and licence URL from the base's licence |
| 16/17 | Typographic family/style when there are more than four styles |
| 25 | Variable-font PostScript name prefix |
- Remove Mac (platform 1) names; fontbakery flags them.
- OS/2.achVendID: your own four-letter vendor ID (register one at Microsoft if you publish widely).
  Never keep the base's vendor ID.
- OS/2.fsType = 0 (installable) unless the base licence says otherwise.
- Style linking: fsSelection bits (ITALIC 0, BOLD 5, REGULAR 6, USE_TYPO_METRICS 7) and
  head.macStyle must agree with the style name. Only Regular sets bit 6. usWeightClass matches
  the style (Thin 100 ... Black 900).

## Versions
- 1.000 for a first release. 1.100, 1.200 for respacing or fixes; 2.000 for a rebuilt base or a
  changed design. Bump ID 5, ID 3 and head.fontRevision together. Keep a Version history section
  in the README.

## Folder layout (one folder per family)
```
<slug>/
  fonts/ttf/        static fonts
  fonts/variable/   if built
  fonts/woff2/      one per TTF
  source/           build scripts, base files (or where to get them), family.json
  docs/README.md    see templates/family-README.md
  docs/checks/      validator reports, metric-check report, glyph sheets, waterfalls
  docs/images/      before/after pictures for the README
  specimen/index.html + specimen/f/*.woff2 (self-hosted, nothing from other hosts)
  samples/          sample text and rendered PNGs
  substitution/     <priority>-<slug>.conf and <slug>.reg
  OFL.txt / LICENSE / COPYING / GUST-FONT-LICENSE.txt   (the base licence, kept)
  CHANGES-<Family>.txt   when the licence asks for a list of changes (GUST/LPPL)
  <FamilyNoSpaces>-<version>.zip   made by package_check.py --zip
```

## What "improved" means
Only claim an improvement you made and can show: added glyphs (count and blocks), fixed
glyphs (before/after picture), new features (frac, case, tnum, ss01...), better hinting at
small sizes (waterfall before/after), added weights. Never call a family "better than" the
font it replaces; say what it matches and what differs.

## Private data
Widths and metrics read from a proprietary font are private working data. Keep the JSON out of
the family folder, never commit it, and delete it when the build is done. Reports in
docs/checks/ may say "widths match for 3,212 glyphs"; they never list the reference's numbers.
