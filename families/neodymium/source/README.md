# Building Neodymium

The base comes from Noto Sans CJK 2.004 (OFL). The nine inputs are the Light, Regular and Bold collections, the variable collection and the HK, JP, KR, SC and TC variable OTFs. The comparison covers every collection face and the regional web fonts.

Run from the repository root. Allow about 135 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py neodymium
```
