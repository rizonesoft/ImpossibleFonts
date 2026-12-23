<!-- guide: sources="pack/families.json#families.tellurium-mono pack/bases.json#tellurium-mono families/tellurium-mono/source/tools/build_tellurium.py" digest=06bcf429a1a0067def3850dc reviewed=2026-12-23 -->
# Building Tellurium Mono

The base comes from Cascadia Code 2407.024 upright and italic variable fonts (OFL). This produces the two variable fonts and ten static instances. The intermediate report stays in build/.

Run from the repository root. Allow about 34 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py tellurium-mono
```

## What the build does

1. Moves every ligature lookup out of `calt` into a new `dlig` feature, keeping in `calt` only the
   `ď` contextual spacing and the Arabic forms.
2. Rescales the block elements and Symbols for Legacy Computing (U+2580 to U+259F, U+1FB00 to
   U+1FBFF, U+1CC00 to U+1CEBF) from the GDI cell (-480 to 2226) to the typographic line (-480 to 1900).
3. Draws Powerline, 31 legacy pieces and 16 prompt symbols at the three masters (200, 400, 700)
   and stores them as variable glyphs where the outlines are compatible, flat otherwise.
4. Renames everything to Tellurium Mono and makes the static instances.

`gen.py`, `kit.py` and `common.py` are shared with Cobalt Mono.

From the family directory, run `uv run --no-project --python 3.13 --with-requirements ../../tools/requirements-build.txt python -I source/tools/specimen.py tellurium specimen` after the isolated build. The page reads the release version from the variable font.
