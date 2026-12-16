# Rebuilding measured families

## Run the sans build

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

## Serif and handwriting builds

Select the private snapshot as described above, then use the same isolated shell entry point.

~~~sh
command -p python3 -I tools/rebuild.py calcium germanium platinum boron cerium cesium copper gold silicon
~~~

Each family also builds on its own. The source README lists inputs and a measured runtime. Gold and Silicon keep the advances of their open bases. Gold uses Regular for upright weights other than the directly measured Bold, and Italic for slanted weights. Its modern line box uses the selected horizontal header metrics, with extra room for descenders in GDI. Silicon uses its own mapped record for each size and weight and both variable defaults. The two published variable web files retain the VF suffix.

Calcium builds the original styles from Caladea before fitting and hinting each. Germanium uses Regular and Bold advances for each slope and follows Gelasio’s weight mapping for the intermediate styles. The vertical metrics follow the default master of the same slope. Copper Light and Light Italic take their measurements from Regular and Italic. Platinum, Boron, Cerium and Cesium each use four direct records. The Boron and Cesium Windows line boxes move down where needed to fit basic descenders while keeping the same height.

### Comparison against v2.005

The reference is the sorted list of font paths in the nine family folders at v2.005. The inventory test retains its SHA-256 so shallow checkouts can verify it. All 80 static TTF, six variable TTF and 86 WOFF2 paths are required. The following rules cover every file in the fonts folder of each listed family, including the variable and compressed versions.

| Family | Files | Version | Changed fields |
| --- | ---: | --- | --- |
| Calcium | 8 | 1.100 | None |
| Germanium | 20 | 1.101 | head.fontRevision and names 3, 5, 10 |
| Platinum | 8 | 1.001 | head.fontRevision and names 3, 5, 10 |
| Boron | 8 | 1.001 | head.fontRevision and names 3, 5, 10 |
| Cerium | 8 | 1.001 | head.fontRevision and names 3, 5, 9, 10 |
| Cesium | 8 | 2.001 | head.fontRevision and names 3, 5, 10 |
| Copper | 12 | 1.001 | head.fontRevision and names 3, 5, 10 |
| Gold | 24 | 1.001 | head.fontRevision and names 3, 5, 10 |
| Silicon | 76 | 1.001 | head.fontRevision and names 3, 5, 10 |

Name 10 describes the open design without naming the software font it replaces. Cerium’s designer credit in name 9 retains the designers, TeX Gyre Schola and URW. The complete upstream title is in CHANGES-Cerium.txt. Gold retains EB Garamond credits and licence links. Names 3 and 5 and the head revision identify the corrected releases. Creation timestamps are preserved. The usual checksum and modification date exclusions apply.

Run both synthetic measurement batches with the command below. Linux CI runs the two inputs separately. The test uses only open fonts. It varies the reference values by style, checks line metrics and inherited advances, instances the variable fonts and compares Gold and Silicon to their pinned bases.

~~~sh
uv run --no-project --python 3.13 --with-requirements tools/requirements-build.txt python tests/rebuild_serif.py
~~~

The release check reported equal for all nine families in the checkout and from a relocated directory with Python 3.13 and 3.14 callers. Each caller ran the pinned Python 3.13 generator. The grouped run took about seven minutes with cached inputs. Moving the first point of Germanium A separately in the Regular TTF, upright variable TTF and Regular WOFF2 made each comparison identify the file, glyf and glyph A. Comparison left the staged files intact and passed again after each restoration.

All 172 files passed OpenType Sanitizer and kept the v2.005 shaping results for a sample with accents, ligatures, digits and currency. Both open measurement sets passed for all nine families. The publication rehearsal restored all 1,448 original paths after interruption and simulated disk exhaustion, removed the eight newly introduced paths and verified the retry.

For public FontBakery reports keep check identifiers and outcomes. Keep raw measurement diagnostics in private scratch only. Calcium’s fbsummary.py reads the two local JSON results and prints status comparisons without diagnostic text. The archived reports retain the results of their original runs.

Each open batch publishes one synthetic input for the nine recipes. The web checks compare every desktop and web pair for advances, character mapping, line metrics and variation data, including the two Silicon VF names.

### Rendered inspection of 15b8c97

On 16 December 2026 I opened both families/<slug>/specimen/index.html and site/<slug>/index.html for all nine families in Chromium at 1100 by 720 CSS pixels. I waited for document.fonts.ready, checked the loaded faces and visible versions, captured the initial viewport of each page and inspected the 18 captures in pairs. The site navigation shifts the samples down. The drawings, spacing and line breaks within the samples agreed in both copies. I saw no missing glyphs, clipped marks or unintended collisions in the samples below.

| Family | What passed in both specimens |
| --- | --- |
| Calcium | The circumflex and dot in Việt are distinct. The lowered 2 and checked box remain clear. |
| Germanium | The two sizes of R keep separate legs. The small capitals and 1984 have clear line spacing. |
| Platinum | The thin joins in Aa and the open space between the two blue R forms remain visible. |
| Boron | The heavier serifs in Aa stay separate. Both brown R counters remain open. |
| Cerium | Both green G forms retain an open aperture and a distinct crossbar. |
| Cesium | The glowing Cs remains legible and clear of its frame, caption and number. |
| Copper | The rounded C and handwritten u stay distinct, with clear space above the caption. |
| Gold | The descending tails of both Q forms clear the small capitals below them. |
| Silicon | Both blue R legs clear the single line of small capitals and numerals. |

This inspection covers the displayed samples. The inventory, shaping and table comparisons above cover the full file set.
