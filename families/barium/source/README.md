# Rebuild Barium 1.001

Barlow, Barlow Semi Condensed and Barlow Condensed with currency symbols from freshly built Argon faces. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py barium` from the same directory. Allow about 65 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/barium/fonts with this family. Expect `barium: equal` and exit 0. A stale selection requires a fresh measurement.

Corrected the embedded names and version at source.
