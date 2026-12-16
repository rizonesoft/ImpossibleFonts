# Rebuilding the sans families

## Run the build

Use WSL on a licensed Windows host with uv, Python 3.13 and bubblewrap. Follow [private measurements](private-metrics.md) to set up the private directory, run tools/measure.py and select its digest with IMPOSSIBLE_METRICS. The digest and reference fonts stay on that machine. Run this from the repository root.

~~~sh
command -p python3 -I tools/rebuild.py argon argon-rounded vanadium thallium terbium barium francium iridium selenium-ui
~~~

Use the shell builtin command with -p to select system Python on the default search path. Isolated mode ignores caller Python settings. Install uv in ~/.local/bin or a system bin directory. The launcher ignores caller uv settings and searches these locations itself. The caller can use Python 3.13 or 3.14. The launcher selects Python 3.13 and tools/requirements-build.txt for recipes. The dependency graph builds Argon once before its consumers. Asking for a dependent on its own also builds Argon. A failed comparison stops the batch. Fix the reported cause and rerun the same command. A rebuild starts by replacing that family's disposable work directory.

Each measured recipe gets a new filesystem view containing its Python sources, the verified bases, the runtime and the family's staging area. The parent remeasures the references, verifies the selected snapshot and passes only that family's records through an anonymous memory file. Conversion and hinting run without network access. The parent compares the results against the released files outside the recipe view. Do not publish build intermediates.

Use the following command to diagnose an existing output without running a generator. Substitute any one family slug. Both modes use the same lock and font comparison.

~~~sh
command -p python3 -I tools/rebuild.py --compare-only argon
~~~

## Changes since v2.004

The reference inventory is every file in families/SLUG/fonts at v2.004. Every path remains present. The columns count static TTFs, variable TTFs and WOFF2s. Seconds are approximate standalone wall times on the build host with cached inputs, including predecessor time.

| Family | Version | Static | Variable | WOFF2 | Seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Argon | 1.101 | 8 | 2 | 10 | 49 |
| Argon Rounded | 1.001 | 4 | 0 | 4 | 70 |
| Vanadium | 1.101 | 9 | 0 | 9 | 33 |
| Thallium | 1.001 | 4 | 0 | 4 | 16 |
| Terbium | 1.001 | 18 | 0 | 18 | 77 |
| Barium | 1.001 | 15 | 0 | 15 | 65 |
| Francium | 1.001 | 8 | 2 | 10 | 108 |
| Iridium | 1.001 | 1 | 0 | 1 | 52 |
| Selenium UI | 1.101 | 10 | 2 | 12 | 65 |
| Total | | 77 | 6 | 83 | |

All 166 files change head.fontRevision and name IDs 3, 5 and 10. The generators issue a new unique ID and version and describe each family's design without naming the face it replaces. Vanadium and Thallium also change name IDs 8, 11 and 14. The modification vendor and URL replace reserved branding and the obsolete licence URL was removed. Copyright and licence notices in IDs 0 and 13 remain intact.

SeleniumUI-SemiboldItalic.ttf and SeleniumUI-SemiboldItalic.woff2 also change hhea.lineGap. The old recipe hardcoded the same line gap for every style. This style's selected record differs. The corrected generator uses the corresponding record for each style and the default master for each variable font.

There are no other table changes under the existing comparison rules. In particular, advances, outlines, glyph order, layout features, hinting and OS/2 remain unchanged. The comparator disregards only the head checksum adjustment and modification time. Original creation times are retained. These release differences do not create exceptions in the comparator.

The freshly built Argon drawings replace eleven saved donor files. Barium uses Argon currency signs, Francium and Iridium use symbols, and Argon Rounded rounds the upright faces. Thallium also needs DejaVu Sans Regular for the keyboard drawings. Its source pin is now explicit.

## Verification

Each staged file was checked against the original inventory before adoption. An interrupted replacement on an isolated copy was recovered from the original bytes before repeating the procedure on the reviewed files. Both family and site specimens were opened in Chromium. Moving a point of glyph A in isolated copies of Argon-Regular.ttf, Argon[wght].ttf and Argon-Regular.woff2 caused three separate comparison failures naming the file, glyf and A. Restoring each file returned the comparison to equality.

The two caller runs produced nine distinct equal results apiece for the 166 paths. The complete batch took 5 minutes 42 seconds with Python 3.13 and 5 minutes 45 seconds with Python 3.14. Each recipe ran under the pinned 3.13 interpreter.

Run the open integration test below to exercise two verified fixture snapshots through the real generators. The fixture takes only open font data and changes the A advance and line gap. The B advance serves as a control. It also checks the borrowed ExtraLight record, unchanged condensed spacing, inherited obliques and rounded weights, and independently calculated intermediate widths.

~~~sh
uv run --no-project --python 3.13 --with-requirements tools/requirements-build.txt python tests/rebuild_sans.py
~~~
