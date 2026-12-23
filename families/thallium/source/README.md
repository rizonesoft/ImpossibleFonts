<!-- guide: sources="pack/families.json#families.thallium pack/bases.json#thallium families/thallium/source/tools/build_thallium.py families/thallium/source/tools/respace.py" digest=79ad35b37f6142f4547d35e40ff0f6f9 reviewed=2026-12-23 -->
# Rebuild Thallium 1.001

DejaVu Sans Condensed 2.37 and DejaVu Sans Regular for the missing keyboard symbols. Obliques share the corresponding upright widths. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py thallium` from the same directory. Allow about 16 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/thallium/fonts with this family. Expect `thallium: equal` and exit 0. A stale selection requires a fresh measurement.

Corrected the embedded names and version at source. Preserved licence and copyright records while removing reserved names from descriptive and vendor fields.
