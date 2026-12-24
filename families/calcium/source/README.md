<!-- guide: sources="pack/families.json#families.calcium pack/bases.json#calcium families/calcium/source/build_calcium.py families/calcium/source/build_calcium_1100.py families/calcium/source/build_carbon.py families/calcium/source/finish_new.py families/calcium/source/respace.py" digest=3998def10c0ee63fd7d6f34694de5762d171381d10b0bfa8bfddeee5 reviewed=2026-12-24 -->
# Building Calcium

Caladea supplies Latin. Silicon’s pinned Source Serif 4 variable fonts supply Greek and Cyrillic through alphabets.py at optical size 12 and weights 400 and 700. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. First build the four Caladea styles, finish the outlines and static style tables, then fit the measured advances and hint the final fonts.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py calcium` from the repository root. A standalone run took about 7 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/calcium/fonts. Expect `calcium: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/calcium, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/gen.py specimen` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.

## Complete publication and recovery

A change of alphabets.py also changes Germanium. Then build both families and publish them with `python3 tools/source_serif.py publish PRIOR CANDIDATE`, whose record is docs/reviews/02-fonts/source-serif/publication.json. The steps below serve a change of Calcium alone.

Save a byte-for-byte prior tree of the 42 paths in tools/calcium.py OUTPUTS before rebuilding. Build in a separate staging directory with the same layout and the repository tools. Regenerate the specimen there with the command above, then run the site, pack, widths and quality tools. Review all differences and record the SHA-256 of each checked candidate file by relative path in docs/reviews/02-fonts/calcium/publication.json in the writer checkout. Keep measurements outside both trees.

From the repository root run `python3 tools/calcium.py publish PRIOR CANDIDATE` with those two directories. The publisher locks the root, checks the reviewed bytes and prior files, and reads back the entire inventory. For an interrupted specimen or full publication run `python3 tools/calcium.py recover` in the affected root. Preserve any intervening edits before reconciling them. Retry only after recovery and validation.
