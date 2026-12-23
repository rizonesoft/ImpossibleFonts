<!-- guide: sources="pack/families.json#families.barium pack/bases.json#barium families/barium/source/build_barium.py families/barium/source/respace.py" digest=5a9981d5347d27519d9ce3ea97fc0732 reviewed=2026-12-23 -->
# Rebuild Barium 1.002

Barlow, Barlow Semi Condensed and Barlow Condensed with currency symbols from freshly built Argon faces. Greek and Cyrillic come from three widths of Sofia Sans: Semi Condensed for the normal styles, Condensed for SemiCondensed and Extra Condensed for Condensed, because those need the least change of width. `source/display_scripts.py` fits them. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py barium` from the same directory. Allow about 65 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/barium/fonts with this family. Expect `barium: equal` and exit 0. A stale selection requires a fresh measurement.

The names, version and letters are set at source.
