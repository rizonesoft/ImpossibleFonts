# Building Titanium

The base comes from the four Tinos 1.340 styles (OFL). The recipe builds four TTF styles and their WOFF2 copies.

Run from the repository root. Allow about 33 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py titanium
```
