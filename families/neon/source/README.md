<!-- guide: sources="pack/families.json#families.neon pack/bases.json#neon families/neon/source/build_neon.py" digest=3558d7d2bd4ce837aa21f6ae reviewed=2026-12-23 -->
# Building Neon

The base comes from Noto Emoji 3.002 variable and Noto Color Emoji 2.057 in bitmap and COLRv1 formats (OFL). The recipe matches the colour and monochrome glyphs and builds the desktop and web fonts.

Run from the repository root. Allow about 55 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py neon
```
