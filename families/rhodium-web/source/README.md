<!-- guide: sources="pack/families.json#families.rhodium-web pack/bases.json#rhodium-web" digest=7fd739a6a181b4bc reviewed=2026-12-23 -->
# Building Rhodium Web

The open inputs come from Noto Sans Symbols 2, Noto Sans Symbols, Noto Sans Math and Noto Emoji. The [shared source](../../tungsten-dings/source/) contains the builder, mappings and specimen scripts. Use only the Rhodium record. The [base catalogue](../../../pack/bases.json) records the URLs, versions and required SHA-256 digests.

Use WSL with bubblewrap, uv installed in ~/.local/bin and Python 3.13 available to uv. On the licensed Windows host follow [private measurements](../../../docs/private-metrics.md) from the repository root. Configure the private directory and run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py`. Select its private digest with IMPOSSIBLE_METRICS. Remeasure if stale. Never publish the selection or the record.

Run `command -p python3 -I tools/rebuild.py rhodium-web` from the repository root. The isolated build writes build/rebuild/rhodium-web/fonts and compares every file with the published family. Expect `rhodium-web: equal` and exit 0. A standalone run took about 6 seconds with local or cached inputs. See [rebuild checks](../../../docs/rebuild.md) for comparison and retry.

The shared data directory records Unicode slot assignments and reviewed drawing overrides. Variable bases use weight 400 and default values on other axes. Each picture is scaled uniformly to 96 percent of the limiting dimension and centered within its advance and line box. The Windows symbol map carries both the private-use codes and the low-byte mirror.

To regenerate documentation, review sheets, samples and the specimen for this family alone, run the following from the repository root after the build. Use the verified web fonts in specimen/f.

~~~sh
for script in make_docs make_samples gen_specimen; do
    uv run --no-project --with-requirements tools/requirements-build.txt python -I families/tungsten-dings/source/"$script.py" build/rebuild/rhodium-web/build families rhodium-web
done
~~~

Each script stages its full output, rejects linked destinations and restores the previous files if a replacement fails. After a process interruption the next invocation first restores and verifies the original files. If recovery fails, keep the .symbol-publication directory in the output root, correct the destination or available space and rerun the command. The sample text pairs hex slot labels with pasteable symbol codes. The images show each occupied slot at 16, 24 and 40 pixels.
