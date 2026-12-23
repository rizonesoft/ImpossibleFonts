<!-- guide: sources="pack/families.json#families.terbium pack/bases.json#terbium families/terbium/source/tools/build_terbium.py families/terbium/source/tools/respace.py" digest=25178843e95878398a3481110ff0f6f9 reviewed=2026-12-23 -->
# Rebuild Terbium 1.002

Fira Sans static faces. The four directly matched styles provide width ratios for other weights. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py terbium` from the same directory. Allow about 77 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/terbium/fonts with this family. Expect `terbium: equal` and exit 0. A stale selection requires a fresh measurement.

Corrected the embedded names and version at source.
