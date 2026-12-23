<!-- guide: sources="pack/families.json#families.silicon pack/bases.json#silicon families/silicon/source/build_silicon.py families/silicon/source/tgbuild.py" digest=a3f860337a525f8f3626c019b1f8ea0d reviewed=2026-12-23 -->
# Building Silicon

The open base is Source Serif 4. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. Keep Source Serif 4 advances at the selected optical size and weight. Use the mapped line measurements for all 36 static styles and both variable defaults.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py silicon` from the repository root. A standalone run took about 291 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/silicon/fonts. Expect `silicon: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/silicon, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/make_specimen.py silicon fonts/ttf/SiliconText-Regular.ttf specimen source/specimen_config.py` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
