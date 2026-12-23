<!-- guide: sources="pack/families.json#families.neodymium pack/bases.json#neodymium families/neodymium/source/build_neodymium.py" digest=f81fcc0bb4b986affa2d48a8 reviewed=2026-12-23 -->
# Building Neodymium

The base comes from Noto Sans CJK 2.004 (OFL). The nine inputs are the Light, Regular and Bold collections, the variable collection and the HK, JP, KR, SC and TC variable OTFs. The comparison covers every collection face and the regional web fonts.

Run from the repository root. Allow about 135 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py neodymium
```

From the family directory, run `uv run --no-project --python 3.13 --with-requirements ../../tools/requirements-build.txt python -I source/make_specimen.py fonts/variable ../../build/rebuild/neodymium/base specimen` after the isolated build. The script selects each Variable member by its installed name and retains the CSS family aliases.

Generate in the candidate tree with its existing specimen folder. The generator rejects linked trees, stages the two inputs and runs each subsetter in its own process group with a 180 second deadline. The original page and subsets stay in place until all fifteen subsets are ready. After an interruption keep build/neodymium-specimen-recovery.json and the corresponding retired files and rerun the same command to recover before rebuilding.
