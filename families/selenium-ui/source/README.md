# Rebuild Selenium UI 1.102

Use the Selawik Glyphs source and the Noto Sans 2.015 variable font. Convert to UFO, interpolate Semilight and Semibold, fit each master, kern, compile and hint. The default masters supply variable line metrics. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py selenium-ui` from the same directory. Allow about two minutes with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/selenium-ui/fonts with this family. Expect `selenium-ui: equal` and exit 0. A stale selection requires a fresh measurement.

The three upright masters take monotonic Greek from the Noto Sans weight axis. The recipe converts quadratic curves to cubics, matches the heights of H and x, builds obliques, interpolates the other two weights, fits measured advances and checks kerning against outline collisions.

Version 1.101 corrected the embedded names and version at source. Semibold Italic now uses its own measured horizontal header line gap in desktop and web formats.
