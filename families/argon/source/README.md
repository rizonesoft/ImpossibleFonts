<!-- guide: sources="pack/families.json#families.argon pack/bases.json#argon families/argon/source/build_argon.py families/argon/source/build_argon_1100.py families/argon/source/respace.py" digest=a9162a770426ba658c81984a6a26a89b833834e3 reviewed=2026-12-23 -->
# Rebuild Argon 1.102

Arimo upright and italic variable fonts. Both 1.000 intermediates are generated before fitting and hinting the eight static styles. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py argon` from the same directory. Allow about 49 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/argon/fonts with this family. Expect `argon: equal` and exit 0. A stale selection requires a fresh measurement.

Corrected the embedded names and version at source.

From this family folder, run `uv run --no-project --with-requirements ../../tools/requirements.txt python source/specimen_gen.py specimen/f specimen/index.html` to rebuild the page from the base comparison fonts in specimen/f and canonical releases in fonts/woff2.
