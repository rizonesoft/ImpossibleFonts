<!-- guide: sources="pack/families.json#families.selenium-ui pack/bases.json#selenium-ui families/selenium-ui/source/build.py families/selenium-ui/source/prep.py families/selenium-ui/source/recipe.py families/selenium-ui/source/respace.py" digest=be759cab4d24ae0ab2322b5f352668f7241910597c37ca81 reviewed=2026-12-23 -->
# Rebuild Selenium UI 1.104

Use the Selawik Glyphs source, the Noto Sans 2.015 variable font and both Source Sans 3 version 3.052 variable fonts. Convert to UFO, interpolate Semilight and Semibold, fit each master, kern, compile and hint. The default masters supply variable line metrics. See [the input pins](../../../pack/bases.json) for versions, addresses and SHA-256 checksums.

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap installed. From the checkout root, follow [private measurements](../../../docs/private-metrics.md) to configure an owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and export IMPOSSIBLE_METRICS as the resulting digest without its file extension. Keep the snapshot private.

Run `command -p python3 -I tools/rebuild.py selenium-ui` from the same directory. Allow about five minutes with cached inputs, including any Argon build. The command verifies its inputs, runs offline after fetching the pinned bases and compares every output under build/rebuild/selenium-ui/fonts with this family. Expect `selenium-ui: equal` and exit 0. A stale selection requires a fresh measurement.

The three upright masters take monotonic Greek from the Noto Sans weight axis. The recipe converts quadratic curves to cubics, matches the heights of H and x, builds obliques, interpolates the other two weights, fits measured advances and checks kerning against outline collisions.

Version 1.101 corrected the embedded names and version at source. Semibold Italic now uses its own measured horizontal header line gap in desktop and web formats.

Source Sans 3 supplies Cyrillic at the three drawing weights, including the language alternates. Keep the drawn italic outlines separate from the Latin slant. Fit each localized form to the advance of the corresponding default letter. Generate tnum components after fitting, centering the unchanged digit in the widest digit cell for each master. Apply tnum after fraction and script substitutions, then select a separate tabular slashed zero when zero is enabled.

For 1.104 the pinned Source Sans 3 italic also supplies e, f, k, v, w, x, y, z, æ, œ and ę. Select weights 315, 435 and 900 by matching the thickness of the f stem at 30% of x-height, in five-unit steps. Scale each master from the two x-heights. Undo the common shear before positioning the outlines, then apply it once with the other Latin letters. Reuse the Selawik advances and anchors for accents. Centre each ordinal underline on the finished letter after spacing. The Greek shapes retain the ten degree slant.
