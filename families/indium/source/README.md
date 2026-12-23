<!-- guide: sources="pack/families.json#families.indium pack/bases.json#indium families/indium/source/finish.py families/indium/source/freeze.py" digest=4fb122d9f76bf52b470c8b3f94466aa9 reviewed=2026-12-23 -->
# Building Indium

The open inputs come from Inter 4.1, using 36 static fonts and two variable fonts. The launcher verifies the archive and individual members and stages them in a flat directory. It runs freeze.py for each face and finish.py on the entire family. The serif I, tailed l and open digits are defaults. Use cv08, cv05 and ss01 respectively to recover the original shapes. The [base catalogue](../../../pack/bases.json) records the URLs, versions and required SHA-256 digests.

Use WSL with bubblewrap, uv installed in ~/.local/bin and Python 3.13 available to uv. This family needs no measurement selection.

Run `command -p python3 -I tools/rebuild.py indium` from the repository root. The isolated build writes build/rebuild/indium/fonts and compares every file with the published family. Expect `indium: equal` and exit 0. A standalone run took about 149 seconds with local or cached inputs. See [rebuild checks](../../../docs/rebuild.md) for comparison and retry.

To regenerate the page from families/indium, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/gen.py fonts/ttf/Indium-Regular.ttf specimen`. Refresh the specimen web fonts from fonts/woff2 before running tools/site.py build from the repository root.
