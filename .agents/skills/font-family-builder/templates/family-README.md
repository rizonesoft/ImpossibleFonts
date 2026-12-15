# {{FAMILY}} {{VERSION}}

TODO: One paragraph: what the family is for, what it stands in for, and the base it was built from.

## What it replaces

- TODO: Font(s) it stands in for, and whether it is metric-compatible (same advance widths and line spacing) or only a look-alike.

## Base and licence

- TODO: Base: name, version, where it came from (URL + commit or release), licence.
- TODO: Reserved Font Names and trademarks of the base, and how they were removed from every name record and file name.
- TODO: Copyright notice kept; "{{COPYRIGHT_ADD}}" added.

## Name clash

- TODO: Existing fonts with the same or a similar name (found by search). Report; don't rename on your own.

## Metric compatibility with {{REPLACES}}

- TODO: Per style: characters checked, how many match, which differ and why (counts and glyph names only, never the reference font's numbers).
- TODO: Line spacing: which values were copied (hhea, typo, win) and the USE_TYPO_METRICS setting.
- TODO: How it was done: outlines moved sideways only, kerning gaps kept, symbols scaled where they could not fit.

## What improved compared with {{BASE}}

- TODO: Each improvement, with a before/after image in docs/images/.

## Coverage

- TODO: Code points, scripts and languages; what the replaced font covers that this does not (report, don't draw everything).

## OpenType features

- TODO: Features kept and added (frac, sups, subs, numr, dnom, ordn, zero, case, pnum/tnum, ss01...).

## Styles and files

| Style | File | Weight class | Style linking |
|---|---|---|---|

## How it was checked

- TODO: Script checks: verify_respace (widths, outlines, hinting, mark placement, kerned ink gaps), check_metrics, names_audit, OTS, fontbakery (FAILs explained one by one), fc-match tests of the substitution snippet.
- TODO: Hand checks: every glyph of every style on sheets in docs/checks/, sample text at 9-16 px (waterfall), display sizes, hinted rendering.

## Known rough edges

- TODO: Honest list.

## Install

- TODO: Windows, macOS, Linux (fontconfig) steps.

## Substitution rule

- TODO: fontconfig snippet (binding="same", <accept>) and the .reg FontSubstitutes lines, with the warning that Windows applies them even when the original is installed.

## Building

- TODO: Commands to rebuild from source/, the inputs needed, and which private reference data (widths only) is NOT included.

## Version history

- {{VERSION}}: first release.
