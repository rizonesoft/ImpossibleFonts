<!-- guide: sources="pack/families.json#families.molybdenum pack/bases.json#molybdenum families/molybdenum/source/build_molybdenum.py families/molybdenum/source/finish.py" digest=4d13561f4f53cda100c8c29269090f09 reviewed=2026-12-23 -->
# Building Molybdenum

Every glyph is drawn in `build_molybdenum.py`. There is no base font.

Follow the [Molybdenum build example](../../../CONTRIBUTING.md#how-do-i-change-a-drawing) from the repository root for the pinned dependencies, font generation, mapping table, samples, review sheets, local specimen and pack. Use `python3 tools/molybdenum.py build` from the checkout root. It stages the mapping CSV, UI fonts and generated files separately before publishing. Use `python3 tools/molybdenum.py recover` if rollback is interrupted.

The rebuild gives the released font byte for byte (checked).

## Files

- `build_molybdenum.py`: the drawings, one line or a few per slot, on a 0 to 1 square (one em). Check box frames
  use a 15-unit grid and radio rings a 12-unit grid so their layers fit together.
- `finish.py`: sets the hinted-font flag, keeps shared layer edges on the same grid, restores the Windows symbol names after hinting and writes the WOFF2.
- `sheet_molyb.py`, `sheet.py`: review sheets.
- `make_docs.py`: mapping table and samples.
- `gen_specimen.py`: the specimen page.
