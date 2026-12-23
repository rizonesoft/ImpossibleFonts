<!-- guide: sources="pack/families.json#families.manganese-math pack/bases.json#manganese-math families/manganese-math/source/build_manganese.py" digest=7726cd409826824c3089d1b0 reviewed=2026-12-23 -->
# Building Manganese Math

The open inputs come from STIX Two Math 2.12 from @expo-google-fonts/stix-two-math 0.4.0. The upstream static release has a different glyph inventory despite the same version. Keep the STIX advances and Windows box, scale dimensional MATH constants and line fields to the STIX em, and preserve percentages. The [base catalogue](../../../pack/bases.json) records the URLs, versions and required SHA-256 digests.

Use WSL with bubblewrap, uv installed in ~/.local/bin and Python 3.13 available to uv. On the licensed Windows host follow [private measurements](../../../docs/private-metrics.md) from the repository root. Configure the private directory and run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py`. Select its private digest with IMPOSSIBLE_METRICS. Remeasure if stale. Never publish the selection or the record.

Run `command -p python3 -I tools/rebuild.py manganese-math` from the repository root. The isolated build writes build/rebuild/manganese-math/fonts and compares every file with the published family. Expect `manganese-math: equal` and exit 0. A standalone run took about 8 seconds with local or cached inputs. See [rebuild checks](../../../docs/rebuild.md) for comparison and retry.

To regenerate the page from families/manganese-math, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/gen_specimen.py fonts/ttf/ManganeseMath-Regular.ttf specimen/index.html`. Refresh the specimen web fonts from fonts/woff2 before running tools/site.py build from the repository root.
