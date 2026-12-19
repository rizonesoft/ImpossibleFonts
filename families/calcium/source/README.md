# Building Calcium

Caladea supplies Latin. Silicon’s pinned Source Serif 4 variable fonts supply Greek and Cyrillic through alphabets.py at optical size 12 and weights 400 and 700. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. First build the four Caladea styles, finish the outlines and static style tables, then fit the measured advances and hint the final fonts.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py calcium` from the repository root. A standalone run took about 7 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/calcium/fonts. Expect `calcium: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/calcium, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/gen.py specimen` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
