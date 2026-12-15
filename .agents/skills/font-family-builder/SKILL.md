---
name: font-family-builder
description: Build, respace, rename, check and package a font family derived from an open-source base (OFL, Apache, GPL+font exception, GUST, Bitstream Vera, MIT), often as a metric-compatible stand-in for a proprietary font such as Arial, Calibri, Wingdings or Terminal. Use when asked to make a new font family from an open font, match another font's widths or line spacing, rename a font and clean its name table, make a symbol/dingbat/icon font with a symbol cmap, write fontconfig or Windows FontSubstitutes rules, make a specimen page, or validate and zip a font release.
---

# Font family builder

You turn an open-source font into a new, properly named family, optionally matched to a
proprietary font's metrics, and ship it with docs, specimen, substitution rules and checks.
Scripts are in `scripts/` (run them with `python3`, paths relative to this skill's folder);
detailed rules are in `reference/`. Read the reference file for a step before you do it.

## Hard rules
1. **Licence first.** Check the base's licence from its own source before building
   (reference/licences.md). Don't use AGPL, GPL without the font exception, non-commercial or
   unlicensed fonts as a base. Keep the base's copyright and licence text.
2. **New names only.** No Reserved Font Name, trademark or the replaced font's name in any
   name-table entry or file name. Rewrite name IDs 7-12 by hand, never by find-and-replace.
   Search for existing fonts with the chosen name; report a clash, don't rename on your own.
3. **Proprietary fonts are read for numbers only.** `read_metrics.py` may open a licensed copy to
   read advance widths, vertical metrics and code points. Never copy outlines, bitmaps, hinting,
   kerning or tables; never ship the file; keep the metrics JSON outside the family folder and
   delete it at the end. Reports give counts and glyph names, not the reference's numbers.
   Symbol slot lists come from public docs and Unicode mappings, not the font file.
4. **Metric-compatible bases stay compatible.** If the base already matches the target
   (Arimo/Arial, Tinos/Times New Roman, Cousine/Courier New, Carlito/Calibri, Caladea/Cambria,
   Gelasio/Georgia), widths of existing glyphs must not change. Prove it with check_metrics.py.
5. **Look at everything.** Render every glyph of every style and small-size waterfalls, and
   open the PNGs (Read tool) before calling anything done. Run OTS on every font file.
6. **Say what you didn't test** (Windows GDI/DirectWrite, Word, macOS, printing, .fon files).
7. Only claim improvements you made and can show with a before/after.

## Workflow
1. **Plan**: name, base, licence, what it replaces, styles. Copy `templates/family.json`, fill it
   in, then `scripts/new_family.py ROOT family.json` to make the folder and README skeleton
   (reference/conventions.md).
2. **Build** on the base with fontTools; `scripts/fontlib.py` has helpers (glyph copy, names,
   features). Set names, vendor ID, fsType 0, style linking, version (conventions.md).
3. **Match metrics** if needed (reference/metric-matching.md):
   `read_metrics.py REF.ttf --out PRIVATE/` then `respace.py BASE.ttf PRIVATE/REF.json OUT.ttf`
   (variable font: add `--ref-max PRIVATE/REF-BOLD.json`), then `verify_respace.py BASE OUT REF.json`
   and `check_metrics.py report.txt OUT=REF.json`.
4. **Special kinds** (symbol, icon, emoji, CJK, math, bitmap, rounded): reference/special-families.md.
   Symbol cmap: `symbol_cmap.py apply FONT slots.csv OUT` and `symbol_cmap.py check OUT`.
5. **Web fonts and specimen**: `make_web.py fonts/woff2 fonts/ttf/*.ttf`;
   `make_specimen.py FAMILY_DIR family.json`; `check_site.py FAMILY_DIR/specimen`.
6. **Substitution**: `make_substitution.py family.json FAMILY_DIR/substitution`, then
   `test_fontconfig.py FAMILY_DIR/fonts/ttf FAMILY_DIR/substitution/NN-slug.conf "Arial=Argon"`.
7. **Check** (reference/validation.md): `run_checks.sh FAMILY_DIR family.json [PRIVATE]` runs OTS,
   fontbakery (if installed), names_audit.py, check_metrics.py, glyph sheets and waterfalls.
   Then look at every sheet, test kerning, marks, figures and features with `render_text.py`.
8. **Document**: fill docs/README.md from templates/family-README.md; explain every remaining
   fontbakery FAIL (inherited from the base, or caused by copied metrics).
9. **Package** (reference/packaging.md): `package_check.py FAMILY_DIR family.json --zip OUT_DIR`.
   It fails on missing parts, external loads in the specimen, private metrics JSON or name problems.
10. Delete the private metrics folder. Report: what was built, what matches, what improved,
    licence notes, name clashes, what wasn't tested, the zip path.

## Scripts
| Script | Does |
|---|---|
| new_family.py | folder layout + README skeleton from family.json |
| fontlib.py | fontTools helpers for building (import it) |
| read_metrics.py | widths + vertical metrics of a reference font to private JSON |
| respace.py | move outlines to reference widths; kerning, marks, carets, MATH, vertical metrics, one-axis VFs |
| verify_respace.py | outlines only shifted, marks and hinting unchanged, widths as targeted |
| check_metrics.py | shippable width/line-spacing match report |
| names_audit.py | name table, vendor, fsType, style linking, forbidden names, proprietary copyright |
| symbol_cmap.py | (3,0) symbol cmap at F020-F0FF + mirror; mapping CSV/MD |
| make_web.py | WOFF2 files |
| make_specimen.py | self-hosted specimen/index.html |
| check_site.py | no external loads, no missing local files in a page or site |
| make_substitution.py | fontconfig alias snippet + Windows FontSubstitutes .reg |
| test_fontconfig.py | fc-match test of a snippet in an isolated config |
| glyph_sheet.py, waterfall.py, render_text.py | PNGs to look at: all glyphs, 9-16 px text, shaped text with features |
| run_checks.sh | the automated checks into docs/checks/ |
| package_check.py | checklist, privacy and names gate; optional zip |

Pitfalls that already happened are in reference/lessons.md. Read it once per project.
