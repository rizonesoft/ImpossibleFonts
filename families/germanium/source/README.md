# Building Germanium

The open base is Gelasio. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. The two Gelasio variable sources supply the drawings. Fit Regular and Bold at the endpoints. The intermediate advances follow the design’s nonlinear weight axis. The vertical metrics of each slope come from its Regular or Italic default.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py germanium` from the repository root. A standalone run took about 30 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/germanium/fonts. Expect `germanium: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/germanium, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/make_specimen.py fonts/ttf/Germanium-Regular.ttf specimen` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
