<!-- guide: sources="pack/families.json#families.iridium pack/bases.json#iridium families/iridium/source/build_iridium.py families/iridium/source/respace.py" digest=63d5612bd00131e64061bf3097fc0732 reviewed=2026-12-23 -->
# Rebuild Iridium 1.002

Anton Regular with symbols from freshly built Argon Bold. The selected cap height sets the vertical scale. Greek and Cyrillic come from Sofia Sans Extra Condensed, fitted by `families/barium/source/display_scripts.py`, which the isolated build copies in. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py iridium` from the same directory. Allow about 52 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/iridium/fonts with this family. Expect `iridium: equal` and exit 0. A stale selection requires a fresh measurement.

The names, version and letters are set at source.
