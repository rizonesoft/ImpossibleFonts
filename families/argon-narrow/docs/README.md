# Argon Narrow 1.000

Argon Narrow is the Impossible OS font for text set in **Arial Narrow**: forms, tables, labels and
documents that ask for Arial Narrow. It has Arial Narrow's advance width for every character the two
fonts share and Arial Narrow's line spacing, so lines, columns and page counts stay put. It adds
superior and inferior figures, fractions, a slashed zero, a clearer I and l and Romanian comma-below
letters.

- Styles: Regular, Italic, Bold and Bold Italic, linked as one family "Argon Narrow".
- Files: `fonts/ttf/` (4 files for desktop install) and `fonts/woff2/` (4 files for the web).
- Licence: GNU General Public License version 2 with the font exceptions, see `../License.txt` and `../COPYING`.
- Specimen: https://claude.ai/artifact/MsCZA5pNzrH42Atb3Y35av (a copy is in `../specimen/`).

![The unmodified base and Argon Narrow, same text, same features turned on](images/argon-narrow-before-after.png)

## Base and licence

| | |
|---|---|
| Base | Liberation Sans Narrow 1.07.6 sources (their name table says 1.07.5; original design by Oracle Corporation, contributed to the Liberation project), from the upstream `liberation-sans-narrow` sources, commit `5462920f` |
| Base licence | GNU GPL v2 with two exceptions: (a) documents that embed the font are not covered by the GPL, and (b) a source-access rule for physical products. Copyright 2010 Oracle and/or its affiliates. |
| This font | A modified version under the same licence. The embedding exception (a) is **extended to Argon Narrow**, as the licence allows, so documents that embed Argon Narrow are not covered by the GPL. The Oracle copyright line is kept and "Modifications (c) 2026 Rizonetech / Impossible OS" is added. Because it is GPL, the editable sources and build scripts ship in `../source/`. |
| Trademark | LIBERATION is a trademark of Red Hat, Inc. The licence does not let a modified version use it, so it is not in Argon Narrow's family name, file names, name table or specimen. It appears only here and in `../source/README.md` to say where the design comes from, and in the upstream `License.txt` and `AUTHORS`, which ship with the font. Argon Narrow is not made or endorsed by Red Hat or Oracle. |
| Not mixed with Argon | Argon (built on Arimo) is under the OFL. No glyphs were copied between Argon and Argon Narrow, so the two licences never mix in one font. |
| Name table | Family "Argon Narrow", vendor `RZNT`, version 1.000, usWidthClass 3 (condensed). Upstream's trademark line (name ID 7) was removed. |
| Name check | No font family called "Argon Narrow" was found. "Argon" is used by several unrelated commercial fonts, by Monaspace Argon (GitHub) and by a display font sold as "ARGON Unique Narrow Display". The name was kept, as agreed for the collection, and is noted here. |

## Matching Arial Narrow: what now matches

The base was drawn to Arial Narrow's widths, but 5 to 9 characters per style had drifted. A script
(`source/tools/verify_argon_narrow.py`) compared every shared character with Arial Narrow's own numbers:

| | Result |
|---|---|
| Characters shared with Arial Narrow | 656 in each style; Arial Narrow has none that Argon Narrow lacks |
| Advance widths | **0 differences** in all four styles. Fixed from the base: macron ¯ (widened to 1024), modifier macron ˉ, micro µ, ohm Ω, й, ў, left arrow ←, increment ∆, bullet operator ∙, Ǻ ǻ (Bold) and the no-break space (Bold). Each outline was kept centred in its new width. |
| Line spacing | Same as Arial Narrow: hhea 1916 / -434 / 0, typo 1491 / -431 / 269 (Italic -425 / 275), Windows ascent and descent per style (Regular 1888 / 431, Bold 1910 / 431, Italic 1873 / 431, Bold Italic 1916 / 434), USE_TYPO_METRICS off. |
| xAvgCharWidth | Same (741 Regular and Italic, 803 Bold and Bold Italic) |
| Underline and strikeout | Same as Arial Narrow, including Bold Italic's thicker underline |
| Italic angle | **Kept at -12 degrees**, the true slant of the outlines; Arial Narrow says -9.7. Changing only the number would make carets and synthetic layout lean the wrong amount. Layout and line breaks are not affected. |

Arial Narrow's font files were used only to read these numbers. No outline, glyph or other data from
them is in this package, and they are not part of any release.

## What improved compared with the base

| Area | Base | Argon Narrow |
|---|---|---|
| Widths | 5 to 9 characters per style differed from Arial Narrow | All 656 shared characters match |
| Line spacing | Its own values, with USE_TYPO_METRICS | Arial Narrow's values in every style, so GDI and DirectWrite apps space lines as with Arial Narrow |
| Superior figures | ¹ ² ³ only; ⁴ ⁵ ⁷ ⁸ drawn but not reachable | All of ⁰ to ⁹ plus ⁺ ⁻ ⁼ ⁽ ⁾ (⁰ ⁶ ⁹ and the signs newly drawn to match) |
| Inferior figures | None | ₀ to ₉ and ₊ ₋ ₌ ₍ ₎ (27 new characters in all) |
| OpenType features | Kerning only | `sups`, `subs`, `sinf`, `numr`, `dnom`, `frac`, `ordn`, `zero`, `ss01`, `locl` |
| Fractions | Only the precomposed ½ ¼ ¾ | Any fraction, typed as 15/16, with `frac`; only figures next to the slash change |
| 0 and O, I l 1 | Plain zero, plain I and l | Slashed zero (`zero`), and `ss01` "Clear I and l" gives I serifs and l a tail |
| Romanian | Ş ş Ţ ţ show with cedillas | With the language set to Romanian or Moldovan, they become Ș ș Ț ț |
| Shared glyphs | · and ∙ were one glyph; no-break space reused the space | Each has its own glyph, so each can have Arial Narrow's own width |
| Hinting | Upstream's TrueType instructions | Re-hinted with ttfautohint in Windows-compatible mode, including the new glyphs |
| Variations table | None | STAT table, so apps group the four styles correctly |

![Argon Narrow features](images/argon-narrow-features.png)

## Coverage

695 characters (720 glyphs) in every style: the WGL4 set (Western, Central and Eastern European,
Baltic, Turkish, Greek and Cyrillic) plus the new superiors and inferiors. Vietnamese and the
extended Latin of Argon are not included.

## OpenType features

`sups` superscript, `subs` and `sinf` subscript, `numr` and `dnom` fraction figures, `frac` fractions,
`ordn` ordinals (1ª 2º), `zero` slashed zero, `ss01` clear I and l, `locl` Romanian and Moldovan
comma-below letters. All are off by default except `locl`, which the app turns on from the text's
language. Kerning (GPOS) is unchanged from the base.

![Argon Narrow styles](images/argon-narrow-styles.png)

## Known rough edges

- The italic angle says -12 degrees where Arial Narrow says -9.7 (see above).
- In Bold, the no-break space is 934 units wide while the space is 467, because Arial Narrow Bold has the same two widths. Text that uses no-break spaces will look looser in Bold, exactly as with Arial Narrow.
- The slash of the slashed zero is a little shorter in Bold, to keep it inside the narrow counter.
- New superiors, inferiors and signs are drawn from the existing figures by scaling and weight correction, not hand-drawn.
- Kerning between figures is kept from the base, so figures in tables can shift by a few units.
- No Vietnamese, and no Greek or Cyrillic beyond WGL4.
- fontbakery still reports the deliberate Arial Narrow values (Windows metrics, line gap, underline thickness, the Bold no-break space) and the inherited figure kerning; see `checks/build-report.json`.

## Checks done

- Every glyph of all four styles drawn to sheets and looked over (`checks/argon-narrow-*.png`), with extra checks on the re-centred characters and all new glyphs.
- Sample text at 9, 10, 11, 12, 13, 14 and 16 px in all four styles, hinted (`checks/small-argon-narrow.png`).
- Every feature rendered with a shaping engine and checked: superiors, inferiors, fractions such as ½ and 15/16, ordinals, slashed zero, ss01 and Romanian `locl`.
- OTS (the browser font sanitiser): all 4 TTF and 4 WOFF2 files pass.
- fontbakery universal profile: remaining items are listed in `checks/build-report.json`, all deliberate Arial Narrow values or inherited from the base.

## Install

- **Impossible OS and Linux**: copy `fonts/ttf/*.ttf` to `~/.local/share/fonts/` or `/usr/share/fonts/argon-narrow/` and run `fc-cache -f`.
- **Windows**: select the files in `fonts/ttf/`, right-click, Install (or Install for all users).
- **macOS**: open the files and click Install Font, or drop them into Font Book.
- **Web**: use the files in `fonts/woff2/`, for example
  `@font-face { font-family: "Argon Narrow"; src: url(ArgonNarrow-Regular.woff2) format("woff2"); font-weight: 400; }`
  and one rule each for Bold (700), Italic and Bold Italic.

## Substitution rule

fontconfig (`config/45-argon-narrow.conf`):

```xml
<!-- Argon Narrow: same widths and line spacing as Arial Narrow -->
<alias binding="same"><family>Arial Narrow</family><accept><family>Argon Narrow</family></accept></alias>
```

Windows FontSubstitutes (`config/argon-narrow.reg`), only on a system where Arial Narrow is **not**
installed, because Windows applies a substitute even when the original font is present:

```
"Arial Narrow"="Argon Narrow"
```

## Build

See `../source/README.md`. The build runs from the upstream FontForge sources in `source/src/` and
needs FontForge (command line), Python 3 with fontTools, ttfautohint-py and brotli.
