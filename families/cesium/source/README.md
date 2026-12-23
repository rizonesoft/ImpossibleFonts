<!-- guide: sources="pack/families.json#families.cesium pack/bases.json#cesium families/cesium/source/build_tg.py families/cesium/source/cyrillic.py families/cesium/source/cyrillic_post.py families/cesium/source/respace.py families/cesium/source/tgbuild.py" digest=4ac3f63bca8653772a1a327a222db7efbbd1ed830542e19b8edbca50 reviewed=2026-12-23 -->
# Building Cesium

The open base is TeX Gyre Adventor. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. Retain the Cyrillic expansion. Shift the Windows line box down for descenders without changing its height.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py cesium` from the repository root. A standalone run took about 14 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/cesium/fonts. Expect `cesium: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/cesium, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/specimen_cesium.py .` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
