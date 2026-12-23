<!-- guide: sources="pack/families.json#families.copper pack/bases.json#copper families/copper/source/build_copper.py families/copper/source/respace.py" digest=c870865e532e9401425016189b0933aa reviewed=2026-12-23 -->
# Building Copper

The open base is Comic Neue. Greek and Cyrillic come from Playpen Sans, fitted by `families/barium/source/display_scripts.py`, which the isolated build copies in. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. Light and Light Italic borrow the Regular and Italic reference records. Keep the original widths where fitting would cause collisions.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py copper` from the repository root. A standalone run took about 7 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/copper/fonts. Expect `copper: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/copper, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/specimen_copper.py .` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
