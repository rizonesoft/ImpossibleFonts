<!-- guide: sources="pack/families.json#families.francium pack/bases.json#francium families/francium/source/build_francium.py families/francium/source/respace.py" digest=374630168637f872cfa8ec2497fc0732 reviewed=2026-12-23 -->
# Rebuild Francium 1.003

The two Libre Franklin variable fonts and symbols from the freshly built Argon SemiBold and Bold faces. Greek comes from Commissioner, fitted by `families/barium/source/display_scripts.py`, which the isolated build copies in. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py francium` from the same directory. Allow about 108 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/francium/fonts with this family. Expect `francium: equal` and exit 0. A stale selection requires a fresh measurement.

Book starts from weight 400 in each pinned Libre Franklin file, scaled to the existing Medium capital height. The initial upright l and H stems measured 162 and 185 design units against Medium at 232.5 and 265. Italic measured 161.2 and 185.1 against 232.1 and 264.7. The median ratio of target to draft advances for A through Z and a through z rounded to 0.92 in both designs. The builder compensates for narrowing on the weight axis, restores italic slant and then fits individual advances and kerning. Only the layout reader handles licensed inputs.

Run `python.exe tools/francium_windows.py` from Windows Python to check both family models without changing the registry. With a Book STAT value at 400 the legacy request for Book Italic selected the upright file. The static Book designs keep the standard weight and width values elidable and identify the Book cut with a private BKST design axis in STAT. The upright links to the italic at ital 1. Legacy and typographic requests select the appropriate files.

The new faces use 20 December 2026 at midnight UTC for both timestamps. Existing creations stay fixed. All modification times use that date, including compressed output. Compare all 24 files byte for byte with build/rebuild/francium/fonts after rebuilding.

A standalone rebuild retains the private selection. After the last consumer, run `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` and `command -p python3 -I tools/rebuild.py --all --retire` from the repository root with the same selection. Require all 35 distinct equal results and verified selection retirement. An already absent selection does not prove a build. Measure again and repeat both commands in that case.
