<!-- guide: sources="tools/rebuild.py tools/stage.py tools/speed.py" digest=f3967958c95ce0543a4eb9a4 reviewed=2026-12-24 -->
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

## Changes from v2.004 to v2.005

This comparison describes the sans rebuild at v2.005. Later Selenium UI releases add monotonic Greek in 1.102 and Cyrillic and explicit tabular figures in 1.103. The latter uses two more pinned variable inputs from Source Sans 3. Version 1.104 uses that same italic input for drawn Latin forms. Allow about four minutes for its cached rebuild.

The reference inventory is every file in families/SLUG/fonts at v2.004. Every path remains present. The columns count static TTFs, variable TTFs and WOFF2s. Seconds are approximate standalone wall times on the build host with cached inputs, including predecessor time.

| Family | Version | Static | Variable | WOFF2 | Seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Argon | 1.102 | 8 | 2 | 10 | 49 |
| Argon Rounded | 1.001 | 4 | 0 | 4 | 70 |
| Vanadium | 1.101 | 9 | 0 | 9 | 33 |
| Thallium | 1.001 | 4 | 0 | 4 | 16 |
| Terbium | 1.002 | 18 | 0 | 18 | 77 |
| Barium | 1.001 | 15 | 0 | 15 | 65 |
| Francium | 1.002 | 10 | 2 | 12 | 108 |
| Iridium | 1.001 | 1 | 0 | 1 | 52 |
| Selenium UI | 1.104 | 10 | 2 | 12 | 65 |
| Total | | 79 | 6 | 85 | |

The current sans recipes produce 170 files. In the original migration all 166 files changed head.fontRevision and name IDs 3, 5 and 10. The generators issue a new unique ID and version and describe each family's design without naming the face it replaces. Vanadium and Thallium also change name IDs 8, 11 and 14. The modification vendor and URL replace reserved branding and the obsolete licence URL was removed. Copyright and licence notices in IDs 0 and 13 remain intact.

SeleniumUI-SemiboldItalic.ttf and SeleniumUI-SemiboldItalic.woff2 also change hhea.lineGap. The old recipe hardcoded the same line gap for every style. This style's selected record differs. The corrected generator uses the corresponding record for each style and the default master for each variable font.

There are no other table changes under the existing comparison rules. In particular, advances, outlines, glyph order, layout features, hinting and OS/2 remain unchanged. The comparator disregards only the head checksum adjustment and modification time. Original creation times are retained. These release differences do not create exceptions in the comparator.

The freshly built Argon drawings replace eleven saved donor files. Barium uses Argon currency signs, Francium and Iridium use symbols, and Argon Rounded rounds the upright faces. Thallium also needs DejaVu Sans Regular for the keyboard drawings. Its source pin is now explicit.

Barium, Iridium and Copper 1.002 and Francium 1.003 fit their Greek and Cyrillic from pinned variable fonts before hinting: Sofia Sans for Barium and Iridium, Playpen Sans for Copper and Commissioner for Francium. All four recipes use [one module](../families/barium/source/display_scripts.py), which the launcher stages for the other three. The widths of the original fonts come from the private selection. The generated files are not changed by hand.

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

Platinum, Boron and Cerium 1.002 keep the TeX Gyre outlines and add Cyrillic from the pinned P052, URW Bookman and C059 files before hinting. All three recipes use [one module](../families/platinum/source/cyrillic_urw.py), which the launcher stages for Boron and Cerium.

Nickel Mono 1.002 keeps the Inconsolata masters and adds Cyrillic from the pinned Source Code Pro roman before the italics are slanted. See its [recipe](../families/nickel-mono/source/README.md).

Germanium 1.105 retains the Gelasio masters and adds Greek and Cyrillic from both pinned Source Serif 4 sources before cutting the static weights. See its [recipe](../families/germanium/source/README.md).

Calcium builds the original styles from Caladea. It adds Greek and Cyrillic from Silicon’s pinned Source Serif 4 sources before hinting each style. Both families fit the letters in [one module](../families/calcium/source/alphabets.py), so a change of it changes both, and `tools/source_serif.py` publishes them together. Germanium uses Regular and Bold advances for each slope and follows Gelasio’s weight mapping for the intermediate styles. The vertical metrics follow the default master of the same slope. Copper Light and Light Italic take their measurements from Regular and Italic. Platinum, Boron, Cerium and Cesium each use four direct records. The Boron and Cesium Windows line boxes move down where needed to fit basic descenders while keeping the same height.

### Comparison against v2.005

The reference is the sorted list of font paths in the nine family folders at v2.005. The inventory test retains its SHA-256 so shallow checkouts can verify it. All 80 static TTF, six variable TTF and 86 WOFF2 paths are required. The following rules cover every file in the fonts folder of each listed family, including the variable and compressed versions.

| Family | Files | Version | Changed fields |
| --- | ---: | --- | --- |
| Calcium | 8 | 1.101 | None |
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

## Math, symbols, monospace and Indium

With the same private selection, run the seven recipes together or pass a single slug. Indium needs no selection. The individual source guides give the exact commands, prerequisites and measured times.

~~~sh
command -p python3 -I tools/rebuild.py manganese-math sulfur-symbol nickel-mono lutetium-mono indium tungsten-dings rhodium-web
~~~

The launcher verifies each open input before use. Manganese Math and Sulfur Symbol use the same STIX Two Math 2.12 file from the Expo package. A different upstream binary carrying the same version includes 149 extra unmapped glyphs. Lutetium also needs DejaVu Sans for keyboard symbol proportions. Indium consumes the flat Inter 4.1 inputs, including both variable fonts. It retains the RZNT vendor and licence links. Only Tungsten uses the additional Noto Sans input. Rhodium reads the shared Tungsten source with just its own four open inputs and one layout record.

### Comparison against v2.006

The published inventory and every staged path were checked against the previous tag. The 132 paths comprise 62 static TTFs, four variable TTFs and 66 WOFF2 files. The table comparison disregards only the head modification time and checksum adjustment. Equal files may have different binary hashes after compression or a new build timestamp.

Six families move to 1.001. In each, head.fontRevision and name IDs 3 and 5 record the release, and ID 10 describes the open design without naming the replaced font. Licence and author entries are unchanged. The table below lists every additional difference across desktop and web.

| Family | Files | Other changes |
| --- | ---: | --- |
| Manganese Math | 2 | OS/2.sTypoAscender now uses the selected value scaled to the STIX em. |
| Sulfur Symbol | 2 | None. Adobe advances, including Euro, and the symbol maps are unchanged. |
| Nickel Mono | 36 | None. Static weights, variable axes, hints and spacing are unchanged. |
| Lutetium Mono | 8 | glyf changes only bar, uni2016 and uni2223 to fit the Windows descent. |
| Indium | 76 | Equal at 1.000, including the 36 static and two variable faces and their web copies. |
| Tungsten Dings | 6 | Three faces have the placement changes described below. |
| Rhodium Web | 2 | One face has the same placement changes. |

Manganese retains the STIX advances and Windows box. Dimensional MATH values use the target em and percentages keep their units. The typographic ascent correction was checked independently against the selected record. Sulfur takes its line box from the scaled Windows ascent and descent.

The shared symbol recipe centers each open drawing in its own advance and line box. It takes 96 percent of the smaller of the available width and height ratios, preserving aspect ratio. Eleven drawings exceeded their cells before this change. All 867 non-space slots now fit, with one deliberately blank space per face. The four fonts change glyf, loca, hmtx left bearings, hhea minimum bearings and maximum extent, and head bounds. All advances and assignments are unchanged. The public maps retain drawing provenance without reporting private scale factors.

Nickel uses the Regular cell, line box and average, and the Italic angle for sloped faces. Underline and strike positions and thicknesses interpolate from Regular and Bold at the three masters, with a 40 unit minimum thickness. Lutetium inherits the Regular modal advance and preserves the original distinction between nonspacing and cell-width accents. Its compact line box can still clip the top of the grave accent in all styles and the dotted i and j in the two bold styles in applications that clip to Windows metrics. Keeping those existing ascenders preserves the design and line pitch. The vertical bar and its derivatives now fit at the bottom.

### Verification and visual inspection

Run the open fixture suite on Linux with the isolated launcher prerequisites.

~~~sh
uv run --no-project --python 3.13 --with-requirements tools/requirements-build.txt python tests/rebuild_remaining.py
~~~

The two public layout sets exercise the measured recipes, web counterparts, mono instances and public symbol maps. The Indium check shapes the default alternates, reverse switches, kerning and fractions against Inter, including both variable designs. The recovery test uses a disposable Rhodium checkout. It exercises missing and stale selections, a busy lock, an unsafe shared source link, damaged maps, an interrupted worker, storage failure and a short source copy. The published files and inputs survive and the retry succeeds.

Before adoption, the 132 staged files passed OpenType Sanitizer and shaping checks. An interrupted publication and a simulated full disk near the end of a second attempt each recovered the complete original inventory in a disposable copy. A successful retry and the actual publication were checked by file content and mode.

Chromium loaded both the family specimen and site page for every row at 1100 by 720. The observations apply to both copies. The additional site navigation shifts the page down.

| Family | Observations |
| --- | --- |
| Manganese Math | The superscript i and pi are distinct. The template now selects Manganese for MathML. |
| Sulfur Symbol | Greek letters, the sum, integral and radical are legible on two separate lines. |
| Nickel Mono | The dashboard columns align and the box corners join in both sample panels. |
| Lutetium Mono | The lit Lu clears the card border, number and caption. |
| Indium | The serif I and tailed l distinguish the lower sample from Inter above. |
| Tungsten Dings | The computer, hand, face, tick, telephone and sun fit beside the text. |
| Rhodium Web | The globe, pin, ship, circle and heart clear the clipboard on the next line. |

FreeType samples at 12, 16 and 24 pixels showed joined terminal lines, adjacent blocks and visible dots on the bold letters. Symbol samples at 16, 24 and 40 pixels showed distinct drawings without visible collisions. The bounds tests cover all slots, including those outside the visible samples.

The grouped rebuild returned seven equal results for all 132 paths in 3 minutes 37 seconds. The relocated batch took 3 minutes 56 seconds from Python 3.13 and 3 minutes 59 seconds from Python 3.14 with conflicting caller settings. Both used pinned Python 3.13 workers. Moving a point in A separately in NickelMono-Regular.ttf, NickelMono[wght].ttf and NickelMono-Regular.woff2 caused three exit 1 results from the compare-only command. Each named the family, path, glyf and A, left the staged files untouched and returned to equality after restoration.

The wider open layout exposed gaps in Lutetium's horizontal joins. Extending joining edges only where the grid grew repaired those samples without changing any file in the licensed comparison. The standalone verifier now checks all four styles against their first-stage inputs and rejects damaged widths, outlines and hinting. The symbol sample sheets include the 33 previously omitted slots per face from 0x80 through 0xA0. Visual inspection of these rows showed distinct glyphs at all three sizes. The generated maps and sample codes are checked against the pinned public assignments.

The paired suite also compares the decoded web outlines, hints, math constants, post table and complete character maps, applies layout assertions to both containers and shapes decoded Indium web fonts. Separate web mutations changed a MATH constant and moved one Rhodium drawing. Both were detected.

The symbol generators use a recovery journal for each invocation. After an interrupted replacement, the next invocation restores and verifies every original before generating new assets. If storage is unavailable during rollback, the other originals are still recovered and the journal stays in place for the next attempt. This protects local generation on the supported Linux filesystem. A reader looking between individual replacements can still see a partial set before recovery.

Both open sets check terminal joins for the static faces and all supported Nickel variable weights in TTF and WOFF2. They compare upright and italic drawings across the box, block, braille, Powerline and legacy computing ranges at each weight.

## Argon Narrow and Bismuth

Use Linux x86-64, bubblewrap and the Python setup above. Install xfonts-utils for Bismuth and check that /usr/bin/bdftopcf reports 1.1. Only Argon Narrow needs the selected private snapshot. To run independently, give either slug alone.

~~~sh
command -p python3 -I tools/rebuild.py argon-narrow bismuth
~~~

Bismuth verifies the converter version inside the worker before generating any PCF. Open workers also check for overlap between the configured private directory and runtime mounts.

The launcher downloads the [FontForge 20251009 Linux AppImage](https://github.com/fontforge/fontforge/releases/tag/20251009) to build/tools. Its SHA-256 is bf72ec45305c663da7d2288822b7d2cfc37846716322bdca4075273c0cef8294. Each run verifies the cached bytes and the staged copy, extracts into a fresh directory without FUSE in a separate network namespace and checks the extracted tree including link text and executable bits. The recipe sees the verified runtime read-only. A previous extraction is never used.

When a server says that it is busy (429 or 503), a download waits 5, 20 and 60 seconds before three more tries, or as long as the server asks, up to two minutes. The whole download still has 300 seconds. Any other refusal ends it at once.

For a cache mismatch, move the affected digest file out of build/tools for inspection and retry with access to the official release. For an incomplete conversion, recover free space or the missing dependency and repeat the command. The launcher rebuilds its staging area and releases its lock even after a failed worker. No recipe writes the published folders. The open checks in tests/rebuild_fontforge.py use synthetic changes to public advances and metrics, including the useTypo flag, and exercise both recipes without licensed files.

### Comparison against v2.007

The sorted inventory of 69 font paths is pinned in tests/test_rebuild.py. The four Liberation Sans Narrow SFDs, small_figures.pe, five bitmap bases and the Terminus, X11 and Liberation attribution and licence files remain unchanged. Two successive builds gave identical bytes across all outputs.

- Argon Narrow 1.001 has four TTFs and four WOFF2s. Bismuth 1.001 has ten TTFs and ten WOFF2s. For all 28 files the name changes are limited to the unique ID, version and design description (3, 5 and 10). Both generators now describe their own typefaces. The head revision and checksum adjustment changed, as did the modified date in the four Narrow TTFs and all 14 web fonts. All other tables match, including drawings, components, hinting, positioning, mappings and style links.
- Each of the ten Bismuth OTBs comes from the newly generated BDF. The embedded BDF version and name IDs 3 and 5 changed. The unique ID now uses the version, vendor and PostScript name. The generator removes the variable FFTM timestamp table and sets both head dates to 16 December 2026. The revision and checksum changed. EBLC, EBDT and all remaining tables match.
- The ten BDFs, ten decompressed PCFs and one FON differ only in the version string. The ten compressed PSFs are byte-identical. The CP437 mapping CSV uses LF throughout, with no changed mapping.

### Readback and rendered checks

OpenType Sanitizer accepted the 28 outline files. HarfBuzz returned the same glyphs, advances and offsets as v2.007 for Argon Narrow in both formats and all styles with fractions, superior figures, ss01, Romanian local forms, kerning and slashed zero switched on and off separately. The verifier checks each Unicode cmap and pins all 695 character-to-glyph assignments in v2.007 independently of the selected widths. All 656 shared advances per style matched the selection. The angle follows each open SFD.

The [Bismuth readback](../families/bismuth/docs/checks/verify.txt) covers ten sizes. It pins the ordered Unicode table of the v2.007 8x8 PSF to catch changes to the mapping source itself. It checks all 256 OEM slots in each FON strike and the PSF pixels and Unicode aliases. It compares BDF bounds and rows and uses FreeType to compare PCF, OTB and outline mappings, advances and pixels with the source cells. The two outline formats omit the blank null control and were checked with and without hinting.

Chromium loaded both family specimens and both site copies at 1100 by 720. The condensed Ar and the adjacent text stayed separate on both Narrow pages. A separate 34 px rendering of all four styles showed clear accents and comma marks, with no collisions in AVATAR. Both Bismuth pages showed a blue console preview with intact rules and readable symbols. The ten standalone samples exposed a short line beside the card suits. The sample generator now gives all eight box rows 32 cells. The regenerated images show continuous right borders from 4x6 through 10x18.

The publication drill compared contents and modes for 1,026 paths. It restored every original after a simulated interruption halfway through and a disk-full error near the end, then verified a clean retry and 157 replacements. In disposable staged copies, moving A in each Narrow format and shifting a Bismuth OTB drawing identified glyf and EBDT respectively. Separate single-byte changes in BDF, PCF, PSF and FON identified each file. Compare-only preserved every mutation and returned equality after each restoration. Both relocated callers, Python 3.13 and 3.14, reproduced both families.

The [hosted FontForge job](https://github.com/rizonesoft/ImpossibleFonts/actions/runs/49812065468/job/153471470428) for 8aa1a55636780d5743d5f393f433a27e0d62cb69 passed on Linux at 2026-12-16T13:52:18Z. All six jobs in the same pack run passed, including Windows registration.

## Width comparison

After the normal file comparison, the rebuild checks the desktop and web style inventories and the public layout digest for each of the 28 families with counterparts. This also works offline for Carbon, Titanium and Cobalt Mono. The digest covers the public character to glyph mappings, advances, units per em, line fields and selection flags. A change can preserve aggregate counts while altering individual advances. Both containers must agree with the catalogue on the head revision and name ID 5. The licensed audit also checks one aggregate coverage digest over the shared public characters across all paired styles. Exchanging two covered characters can otherwise leave every count unchanged. The digest includes no reference-only characters, paths or metrics.

To verify a release on a licensed host, follow [private measurement and retirement](private-metrics.md). Run the full batch and compare the standalone audit output with [the ledger](widths.md) before retirement. For a deliberate change, review the affected public styles, update the version and measurement date, then capture the audit output in scratch. An outdated ledger or catalogue gives a nonzero exit even when the report prints. Review each changed row, update the public digest, classification and description in the catalogue, and update the guides, specimen sources and substitution comments together. Rebuild the site and pack and run the audit again. Never use an incomplete report.

On 16 December 2026 the one-unit Argon Regular desktop mutation reduced the equal count from 2,571 to 2,570 and raised the maximum difference to 1/2048 em. Germanium Regular fell from 445 to 444 with the same maximum as before. The audit rejected each desktop change and each separate web change, held all control rows fixed and passed again after restoration. The 36 fontconfig files retain their XML mappings and the registry retains its directives. Only the registry comments change in the installed tree from v2.008.

### Reviewing publication numbers

The licensed ledger includes each Cesium style's Cyrillic comparison. Its count comes from the open font's Cyrillic letters. Every one must also be present in the reference and match in advance.

The publication tests compare measured claims with ledger rows. A separate inventory in `tests/publication_numbers.json` records a digest of complete paragraphs containing numbers or count words per public source or destination, including generator data and metadata. It detects numerical edits outside the known comparison sentences. Keeping the surrounding statements catches changes to units or qualifiers even when the digits stay the same. This also notices unrelated edits in these paragraphs, including CSS dimensions. It does not certify their meaning.

For an intentional change, inspect the source and regenerated copies, verify each new count against its underlying measurement and update only the reviewed entries. To display the current public digests, run `PYTHONPATH=tests uv run --no-project --with-requirements tools/requirements.txt python -c 'import test_widths as t; print(t.publication_inventory())'`. Do not refresh the inventory to clear a failed test without reviewing the changed figures.

## Iodine

The isolated recipe uses two verified Fluent fonts and the reviewed SDK source under the family. See [the Iodine recipe](../families/iodine/source/README.md). The desktop and web builds include scalable outlines and a 20 ppem grayscale strike for approved drawings.

To adopt a later set, draft its pin with `python tools/symbols.py draft-pin` and its cards with `python tools/symbols.py draft-cards`, then run `python tools/symbols.py judge build/DRAFT`. It sends the cards to the reviewer in batches of twelve, checks every answer and continues where an interrupted run stopped. `python tools/symbols.py install build/DRAFT` writes the reviewed inputs. Until the new font is published, `python tools/symbols.py status` exits nonzero.

Keep a copy of the prior outputs in a separate directory. Build a second full candidate with the regenerated family, both specimens, documentation, catalogue, site and pack. Run the isolated rebuild, symbol tests, site and pack checks there. Inspect all changed outputs and record the verified SHA-256 values for the files in `tools/iodine.py` in the writer's [publication inventory](reviews/02-fonts/iodine/publication.json). Review these together with the pin and licence evidence. Never take the inventory from the staging directory. The publisher requires the complete set of reviewed Iodine files and checks any changed shared output against the same inventory.

Every publisher asks for a checked candidate. Commit the candidate in its own worktree and push that commit to a branch `waiting/<name>`. When Pack has passed there, `python tools/stage.py github CANDIDATE` finds the pack check, the site check and the whole suite in that run and leaves a receipt for exactly that tree. Without GitHub, `bosun run -- python tools/stage.py check CANDIDATE` runs the same three here and takes about an hour. Without the receipt, or after any later change, `publish` and `amend` refuse the candidate and change nothing.

From the checkout run `python tools/iodine.py publish PRIOR CANDIDATE`. The prior tree and current checkout must match, including absence of the new sources table in a 1.001 upgrade. Publication holds the directory lock used by pack builds. It journals both versions under `build/iodine-recovery.json`, retires the actual prior files into private folders under build and installs into vacant paths only. A failed publication rolls back. If interrupted, retain both trees and use `python tools/iodine.py recover`. A competing save blocks recovery until the edit has been preserved and reconciled. Check the retired files for late edits by applications with open handles.

After the green stamp run `python tools/os_sync.py release VERSION "WHAT CHANGED" --adopt` with the next version and verify the tag, system tree, release assets and OS adoption request. A notification failure is retried by repeating the command at the same commit. The tag and message keys are stable.

## Bismuth 1.002 compared with v2.016

The Unicode 6x8, 8x8 and 16x8 sizes now draw U+040D and U+045D in BDF, PCF, OTB, TTF and WOFF2. The outlines drop redundant Macintosh names. The 20 FON version strings changed and every other byte matches v2.016. All 2,560 CP437 cells still match in GDI and the classic console. The comparison above describes the earlier 1.001 release.

## Speed and size limits

Each family has a budget in `tests/fixtures/speed.json`: the bytes of its files, its glyphs, its layout lookups, the points of its largest glyph, its instructions, and the time to load it and to lay out text. The file holds what was measured. The check computes the limits: a tenth more for a count, double and half a unit more for a time. Times count in units of the same work on a fixed small font, so they compare between computers.

Check the published fonts with the first command, and print new values with the second. Both take one to three minutes and write nothing.

~~~sh
uv run --no-project --with-requirements tools/requirements.txt python tools/speed.py check
uv run --no-project --with-requirements tools/requirements.txt python tools/speed.py measure
~~~

A family over its budget is named with the value and the limit. First look for the cause: a doubled table, an outline that lost its curves, a lookup for each letter. Raise the budget only when the font is meant to cost more, such as a new script. Copy the changed lines of that family from `measure` into the file, and give the reason in the commit message.

`tools/rebuild.py` prints the build time of each family, in units of a fixed hashing task. A family may take double its recorded time, and `--all` one and a half times the sum. A family without a recorded time counts as over it. The run compares every font first and then ends with 1. The same file holds the longest minutes of each job in `.github/workflows/pack.yml`, and a test keeps every job's limit above them and at most double, rounded up to five minutes.

## Checking the installed pack

Use Linux x86-64 with bubblewrap and uv. The checker has its own environment because FontBakery requires a different FreeType binding from the pack builder.

~~~sh
uv run --no-project --python 3.13 --with-requirements tools/requirements-quality.txt python tools/quality.py --check
uv run --no-project --python 3.13 --with-requirements tools/requirements-quality.txt python tests/quality_checks.py
~~~

To refresh the reports, inspect each new finding privately, update the relevant cause in tools/quality-notes.json and replace --check with --write. Review the [ledger](quality/ledger.json) and family report changes before committing. Never publish raw checker output. The ledger records the input file hash and index, family and per-face outcomes in the order of [the pinned profile](../tools/quality-profile.json). P, S, I, W and F mean pass, skip, information, warning and failure. Each failure also carries a SHA-256 digest over the complete sorted multiset of diagnostic messages, including codes. A substitution or extra occurrence changes the digest. A checker error, incomplete report, failed XML conversion or OTS rejection cannot be accepted as an explanation.

FontBakery checks sibling styles together. OTS checks each desktop outline file and each separately extracted TTC face. The collection also goes through OTS as a container. Neither outline checker accepts Windows bitmap libraries, so each Bismuth FON strike is decoded and compared to the BDF source across all 256 CP437 slots. The FontBakery 1.1 workarounds read Windows symbol maps when there is no Unicode map, treat absent optional MATH coverage as empty in the reachability check and enumerate the CFF glyph order for the monospace width check. No font bytes change. FreeType separately renders every mapped symbol with the symbol map selected.

In CI, shard 0 handles standalone fonts, container checks and FON. Shards 1 through 5 handle Japanese, Korean, Simplified Chinese, Traditional Chinese and Hong Kong TTC faces respectively. All six jobs must pass. Each shard reports only the groups and outline faces it scanned. Only the full command can write reports. A write reuses a complete group when its family, file names, indices, face hashes and checker inputs match the prior ledger. Changing a face or adding or removing a member rescans its whole group. The ledger stores SHA-256 hashes of quality_worker.py, quality-profile.json, quality-notes.json and requirements-quality.txt. A missing or different fingerprint of the first, second or last invalidates all groups. The notes explain results and change none. The initial fingerprints for this migration came from the exact ledger and four inputs at b9ee602. Container and bitmap checks still run on every write. An explicit check always scans its full selection, including unchanged groups.

To recheck a repaired family, append `--group "Neodymium Mono JP"` to the first command, using the exact group name from the ledger. This runs the sibling and face checks for that group and rechecks all TTC and FON containers. Other groups retain their recorded results until their shard or the full check runs.

Publication locks the checkout, stages and verifies the complete directory and exchanges it atomically. After an interruption rerun --write to recover the previous tree before regenerating. If either tree was edited, preserve both docs/quality and build/quality-publication and reconcile the changed files with the pending record first. Check mode does not perform recovery or write reports.

## Variable family migration

Argon, Germanium, Gold, Tellurium Mono and Neodymium use separate installed variable identities. The last two use the same offline sandbox as the measured recipes with no private inputs. Run `command -p python3 -I tools/rebuild.py argon germanium gold tellurium-mono neodymium` with a fresh licensed selection. Use each source README for specimen generation, then regenerate the site, pack, widths and quality reports in the candidate directory.

Keep two separate trees of the publication files with checkout-relative names. PRIOR holds the output files before the change, including the catalogue with the isolated recipes. CANDIDATE holds the complete checked replacements. Inspect paths and both SHA-256 columns in `docs/reviews/02-fonts/variable/publication.json` independently of those trees. Run `python tools/variable.py publish PRIOR CANDIDATE` in the checkout. The writer compares both inventories and current bytes under the root lock before writing. Keep both trees until verification finishes.

After interruption or a failed rollback keep `build/variable-recovery.json` and the retired files in build. Run `python tools/variable.py recover` with the original review inventory. A changed file stops recovery. Preserve that edit separately and reconcile it with its author before restoring the corresponding reviewed state. Recovery checks the entire prior set before a retry. If rollback already succeeded there is no journal and the publish command checks the complete prior set again.

Run `python.exe tools/variable_windows.py` from WSL with Windows Python 3.14 and DirectWrite. The reader uses a private collection in a temporary directory. It checks 182 selections including all ten regional family-only requests at Regular 400 and the underlying Thin 100 resource defaults. Run `node tools/site/variable.mjs` after the browser setup in tools/site to verify the actual fonts rendered for both copies. The portable tests compare decompressed table data against commit 390e1d6cc880dd0383d09d7482c78c98cc4613f3, excluding the release fields, changed identity strings and head checksum and modification time.

## Francium publication and recovery

The checkout already contains the promoted result. To publish a later one, commit the new files in a worktree of their own, and commit its [publication record](reviews/02-fonts/francium/publication.json) in the checkout first. Use Linux with an ext4 filesystem and /proc. From the checkout root run the following in Bash, with the commit of the new files as `$candidate`.

~~~sh
scratch=$(mktemp -d)
git worktree add --detach "$scratch/prior" HEAD
git worktree add --detach "$scratch/candidate" "$candidate"
bosun run -- python tools/stage.py check "$scratch/candidate"
uv run --no-project --with-requirements tools/requirements.txt python tools/francium.py publish "$scratch/prior" "$scratch/candidate"
~~~

The command takes the destination lock and checks both sides and the installed result against docs/reviews/02-fonts/francium/publication.json. A null prior hash denotes a new file. An interrupted write uses an unnamed inode until the bytes are verified. If `build/francium-recovery.json` exists, preserve intervening edits separately, resolve any conflicting path with its owner and run `uv run --no-project --with-requirements tools/requirements.txt python tools/francium.py recover`. Recovery verifies the reviewed pairs and restores the complete prior set including absence of new files. Compare the reviewed paths with the retained prior directory before retrying. Keep the inputs until pack, site, quality, archive and isolated builds have passed.
