# Validation: what to check before a family is done

Run `scripts/run_checks.sh FAMILY_DIR family.json [PRIVATE_REFS_DIR]` for the automated part,
then do the hand checks. Record every result in docs/README.md under "How it was checked".

## Automated
| Check | Tool | Pass |
|---|---|---|
| Font tables are valid for browsers | OTS (`ots` from opentype-sanitizer) on every TTF, OTF, WOFF2 | no failures |
| General font quality | fontbakery check-universal (and check-googlefonts for OFL fonts if you like) | no FAIL you can't explain; each remaining FAIL explained in the README |
| Names, vendor, fsType, style linking, no RFN/trademark/proprietary copyright | `names_audit.py fonts/ --config family.json` | exit 0 |
| Widths and line spacing match the reference | `check_metrics.py` | every shared code point matches, or the differences are listed and explained |
| Respacing moved outlines only | `verify_respace.py base.ttf new.ttf ref.json` | exit 0 |
| Symbol cmap | `symbol_cmap.py check FONT` | (3,0) subtable, F020-F0FF filled, mirror at 0x20-0xFF |
| Substitution rule works | `test_fontconfig.py fonts/ttf substitution/xx.conf "Arial=Argon" "sans\-serif=..."` | every request resolves to the new family |
| Specimen self-hosted | `check_site.py specimen/` | no loads from other hosts, no missing local files |
| Package complete, no private data | `package_check.py FAMILY_DIR family.json` | PASS |

## By eye (not optional)
- Render every glyph of every style: `glyph_sheet.py FONT OUT_PREFIX`. Open each PNG with the
  Read tool and look. Common faults: empty or zero-width glyphs, glyphs pushed off the cell,
  wrong mark position, outlines with stray points, open contours, a style whose weight jumps.
- Sample text at 9, 10, 11, 12, 13, 14, 16 px: `waterfall.py FONT OUT.png LABEL` (FreeType, hinted).
  Look for stems that vanish, uneven spacing, letters that touch.
- Display sizes 32-96 px for joins, curves and overshoots.
- Kerning: render "AVATAR To Ty Wa ff fi fl" and similar pairs before and after respacing
  (`render_text.py`). Compare.
- Marks: render "àéîõü ąę čšž ḱṃ" and check the accents sit where the base had them.
- Figures: "0123456789" in default, tnum, onum, frac ("1/2 3/4 12/25") if the features exist.
  A frac feature must change only digits around a slash (see lessons.md).
- Box drawing and blocks in monospace fonts: lines must join cell to cell with no gaps.
- Symbol fonts: compare the mapping table against the slot list picture by picture.

## Things you cannot check here, and say so
- Windows GDI and DirectWrite rendering, ClearType, and how Word/LibreOffice lay out a real
  document. Ask the user to test on Windows, or say "not tested on Windows".
- macOS Core Text rendering.
- A .fon (Windows bitmap) font opening in Windows.
- Printing.
