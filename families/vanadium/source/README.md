<!-- guide: sources="pack/families.json#families.vanadium pack/bases.json#vanadium families/vanadium/source/build_vanadium.py families/vanadium/source/build_vanadium_1100.py families/vanadium/source/respace.py" digest=992ed8a7f367e73672867653f4e219b5833834e3 reviewed=2026-12-23 -->
# Rebuild Vanadium 1.101

DejaVu Sans 2.37, including Condensed and ExtraLight. ExtraLight borrows Regular measurements and the condensed styles retain their own spacing. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py vanadium` from the same directory. Allow about 33 seconds with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/vanadium/fonts with this family. Expect `vanadium: equal` and exit 0. A stale selection requires a fresh measurement.

Corrected the embedded names and version at source. Preserved licence and copyright records while removing reserved names from descriptive and vendor fields.

From this family folder, run `uv run --no-project --with-requirements ../../tools/requirements.txt python source/specimen_gen.py specimen/f specimen/index.html` to rebuild the page from the local comparison and release fonts.
