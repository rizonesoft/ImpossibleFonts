# Building Molybdenum

Every glyph is drawn in `build_molybdenum.py`. There is no base font.

Follow the [Molybdenum build example](../../../CONTRIBUTING.md#how-do-i-change-a-drawing) from the repository root for the pinned dependencies, font generation, mapping table, samples, review sheets, local specimen and pack. Keep the mapping CSV input and the UI font inputs in the temporary directory shown there. Both generators copy their inputs to the family, so using their destinations as inputs would try to copy each file onto itself.

The rebuild gives the released font byte for byte (checked).

## Files

- `build_molybdenum.py`: the drawings, one line or a few per slot, on a 0 to 1 square (one em). Check box frames
  use a 15-unit grid and radio rings a 12-unit grid so their layers fit together.
- `finish.py`: sets the hinted-font flag, keeps shared layer edges on the same grid, restores the Windows symbol names after hinting and writes the WOFF2.
- `sheet_molyb.py`, `sheet.py`: review sheets.
- `make_docs.py`: mapping table and samples.
- `gen_specimen.py`: the specimen page.
