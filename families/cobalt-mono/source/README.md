<!-- guide: sources="pack/families.json#families.cobalt-mono pack/bases.json#cobalt-mono families/cobalt-mono/source/tools/build_cobalt.py" digest=b9c9d2cd773b7c7ebc50da7a reviewed=2026-12-23 -->
# Building Cobalt Mono

The base comes from the four Cousine 1.241 styles (OFL). The recipe builds and checks all four TTF styles and writes their WOFF2 copies.

Run from the repository root. Allow about 8 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py cobalt-mono
```

## Files

| File | Purpose |
|---|---|
| `tools/build_cobalt.py` | The build: adds and redraws glyphs, adds the zero features, renames, checks widths |
| `tools/gen.py` | Procedural drawing of box drawing, blocks, shades, Braille, legacy symbols, Powerline and prompt symbols from a few cell measurements |
| `tools/kit.py` | Outline helpers (rectangles, strokes, rings, boolean union and difference via skia-pathops) |
| `tools/common.py` | Font table helpers (cmap, glyph insertion, GSUB features, name table) |
| `tools/verify_metrics.py` | Width and vertical-metric comparison with the base |
| `tools/sheet.py`, `tools/tile.py`, `tools/compare.py` | Check pictures |

The same `gen.py`, `kit.py` and `common.py` are used for Tellurium Mono.
