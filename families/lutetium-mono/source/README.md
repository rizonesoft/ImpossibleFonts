# Building Lutetium Mono

The open inputs come from DejaVu Sans Mono 2.37 in four styles, plus DejaVu Sans 2.37 for keyboard symbol proportions. All four styles take the modal Regular advance. Keep zero advances at zero and repeat the selected line spacing, moving the Windows box to fit descenders if needed. Combining accents with an existing cell keep a cell. The [base catalogue](../../../pack/bases.json) records the URLs, versions and required SHA-256 digests.

Use WSL with bubblewrap, uv installed in ~/.local/bin and Python 3.13 available to uv. On the licensed Windows host follow [private measurements](../../../docs/private-metrics.md) from the repository root. Configure the private directory and run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py`. Select its private digest with IMPOSSIBLE_METRICS. Remeasure if stale. Never publish the selection or the record.

Run `command -p python3 -I tools/rebuild.py lutetium-mono` from the repository root. The isolated build writes build/rebuild/lutetium-mono/fonts and compares every file with the published family. Expect `lutetium-mono: equal` and exit 0. A standalone run took about 10 seconds with local or cached inputs. See [rebuild checks](../../../docs/rebuild.md) for comparison and retry.

To compare a style after rebuilding, run source/tools/verify_respace.py with the staged build/stage1 TTF and the corresponding final TTF. The verifier uses the same selection. The specimen is static HTML in specimen/index.html.
