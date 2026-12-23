<!-- guide: sources="pack/families.json#families.gold pack/bases.json#gold families/gold/source/build_gold.py" digest=2cdd4c794933d593d4e89f5f reviewed=2026-12-23 -->
# Building Gold

The open base is EB Garamond. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. Retain EB Garamond advances. Use Regular line spacing for upright styles except Bold, which has its own measurements. Italic supplies all slanted weights. Keep the taller Windows line box for descenders.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py gold` from the repository root. A standalone run took about 58 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/gold/fonts. Expect `gold: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/gold, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/make_specimen.py gd fonts/ttf/Gold-Regular.ttf specimen` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
