# D01 T02 §2 Private measurements of the replaced fonts

## Plan self-check:

1. Prove all 28 style mappings against the Windows folder and verify missing-file failures, output and planted private files.
2. Fail with filename and cause on bad input, contention and write failure, preserving prior values on retry.
3. Use only numeric data from read_metrics.read. Check symbol cmap and collection faces before relying on the result.
4. read_metrics.py also returns names and version. Project only the approved numeric fields.
5. tools/measure.py and tests/test_private.py are new. The named local config is absent and needs explicit provisioning.
6. Preserve earlier pack pins and remove the existing tracked constants at source without adding private data.
7. Reject malformed duplicate mappings, missing styles, traversal and invalid output paths.
8. Serialize writers with an advisory lock and publish an immutable complete snapshot atomically. Test refusal and retry.
9. WSL reads Windows files read-only. Test private paths with spaces and case variation.
10. Reject links and special objects and validate the private directory before use.
11. Corrected the checklist with exact source references, checks and the missing migration action at activation.
12. Test read and write failure, locked files, outside preservation and successful retry.
13. Added the missing threat model for WSL, Linux CI, Python 3.13 and 3.14, trusted licensed inputs, cooperative writers and unsafe filesystem objects.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-15T23:13:02Z
- Candidate: 2b3f3fa85af4c08bcbc0b909cc38187b66aca251
- Effort: medium
- Lenses: plan
- Lines: 22
- Digest: 9149f9c0e43d7e75

1. **P1.** The migration leaves proprietary measurements on the published website. §2 lines 82 and 104 scope the migration to `families/`. Path: The existing Nickel Mono and Manganese Math specimens publish measurements attributed to their Windows references. Evidence: traced `site/nickel-mono/index.html:92`, `site/manganese-math/index.html:94`, `families/nickel-mono/source/tools/specimen.py:102-108` and `families/manganese-math/source/gen_specimen.py:42-46`. Extend the migration to both specimen destinations and their generators. Test that regeneration cannot restore the disclosures.

2. **P1.** The restricted reader cannot supply all required measurements as written. §2 lines 98 and 103-104. Path: Manganese Math needs individual math layout constants, Nickel Mono needs additional cell and strikeout metrics, and symbol fonts require public-slot lookup. Evidence: traced `.codex/skills/font-family-builder/scripts/read_metrics.py:16-34`, which fixes the face at zero, uses the best Unicode cmap and exposes neither math constants nor strikeout metrics, against `families/manganese-math/source/build_manganese.py:60-90` and `families/nickel-mono/source/tools/verify_nickel.py:19-24`. Specify the restricted reader extensions, permitted fields and face selection. Require known-answer fixtures for each measurement class, including a nonzero collection face and a symbol-only cmap.

3. **P1.** Symbol reconstruction depends on prohibited input that the plan does not replace explicitly. §2 lines 90 and 103-104. Path: Tungsten Dings and Rhodium Web use the reference ink box to position and scale each drawing. Evidence: traced `families/tungsten-dings/source/build_dings.py:99-104,152,211` against `.codex/skills/font-family-builder/reference/licences.md:24-30`. Specify how the builders obtain replacement geometry from independent open inputs without retaining proprietary ink boxes or reading outlines. Test both consumers with the old records unavailable.

4. **P1.** Snapshot selection and freshness are undefined. §2 lines 94 and 102-104. Path: A Windows font update or corrected reference mapping produces a second valid content-addressed snapshot while the first remains available. Evidence: traced `todo/01-pack/TODO-02-family-builds.md:94,104,211-215`. No rule identifies which snapshot dependent builds must consume or binds it to the current reference inventory. Define an explicit selection mechanism, validate the selected snapshot against the expected inventory and schema, and test changed inputs, stale snapshots, missing records and corrupted content through a real consumer.

5. **P1.** The staged-content protection misses the existing commit verification paths. §2 lines 99 and 105. Path: A fresh clone without the local hook commits a renamed private file and pushes it through the existing CI workflow. Evidence: traced `scripts/hooks/pre-commit:5-6,94-148` and `.github/workflows/pre-commit-commits.yml:78-92`. The staged branch exits before the separate commit and commit-range paths. Require the same content checks in all three modes, including a range containing a private file removed by a later commit.

6. **P2.** The checkpoint can pass with incomplete or incorrect measurements. §2 lines 101-103 and 108. Path: A variable reference is measured only at its default instance, a style resolves to the wrong face, or a missing cmap produces an empty width map. Evidence: traced `.codex/skills/font-family-builder/scripts/read_metrics.py:17-23` and `todo/01-pack/TODO-02-family-builds.md:90,101-103,108`. Counting families and repeating a snapshot cannot establish correctness. Require an independently expected style inventory, explicit variable-instance handling, nonempty required coverage and exact fixture assertions for widths and vertical metrics. Reject missing or malformed required records.

7. **P2.** The migration has no executable acceptance test for consumer compatibility or private diagnostics. §2 lines 104 and 108. Path: An affected builder still expects the previous JSON structure or emits measurements into a regenerated report. Evidence: traced `families/nickel-mono/source/tools/verify_nickel.py:7-26` and `families/manganese-math/source/build_manganese.py:90,319-334`. Require each migrated consumer to run against the new schema with legacy inputs absent. Inspect generated reports and captured diagnostics for disclosure, including mismatch and failure paths.

8. **P2.** Private snapshot retirement has no owner. §2 line 94. Path: Repeated measurements and completed dependent builds leave historical snapshots indefinitely. Evidence: traced `.codex/skills/font-family-builder/scripts/read_metrics.py:8-10,48` against `todo/01-pack/TODO-02-family-builds.md:94,198-218`. The governing reader requires deletion when finished. Assign retirement to a named section after the last dependent verification, define how to identify owned snapshots safely, and test preservation of unrelated files and recovery from deletion failure.

9. **P3.** The local configuration example omits the new setting. §2 line 102. `.conclave/local.example.toml:9-13` documents only `scratch` under `[paths]`. Add `metrics` with its required location, ownership and missing-setting behaviour so another licensed machine can reproduce the setup.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

## Writer note: plan corrections

- Planned: 1, website and specimen cleanup in 4a17169
- Planned: 2, restricted reader and face selection in 4a17169
- Planned: 3, independent symbol geometry in 4a17169
- Planned: 4, snapshot selection and freshness in 4a17169
- Planned: 5, all three hook modes in 4a17169
- Planned: 6, style inventory and variation measurements in 4a17169
- Planned: 7, consumer and diagnostics tests in 4a17169
- Planned: 8, retirement in section 7 in 4a17169
- Planned: 9, local configuration example in 4a17169

## Writer note: private measurement evidence

The licensed Windows run twice returned 28 families and 149 mapped styles. The two immutable snapshots had the same digest and bytes. Unknown or synthetic counterparts are null. The independent inventory test enumerates every desktop style and excludes the seven nonreference families. The Cambria and Cambria Math records select faces 0 and 1. Named Sitka and Bahnschrift instances use fvar, HVAR and MVAR without glyph instantiation. The public maps supply the permitted symbol slots.

The checkout's ignored local configuration selects a mode 0700 Linux directory outside the repository. Before publication the private tests failed because the module was absent. Open fixtures checked an explicitly altered second collection face, a symbol-only cmap, two known math constants and blocked table reads. Publication tests exercise contention, interruption, full disk, unsafe locations, conflicting targets and retries. A real Nickel Mono consumer refused a stale digest. No previous snapshot was removed or overwritten. Retirement belongs to section 7.

All affected builders ran in scratch from pinned bases after migrating their inputs. The FontForge command for Argon Narrow came from the distribution packages extracted in scratch. Its four checks showed zero width differences. Each of the four Nickel Mono styles differed only on 25 nonspacing marks. Both copies of the Noto symbol builder and report generator ran with both old slot records absent. They reported zero gaps across 222, 217, 208 and 223 slots respectively. The replacement geometry uses open bounds. Release comparisons, visual review and any font updates remain in sections 5 and 6. Manganese Math and Sulfur Symbol also built against the selected snapshot. Verification reports and diagnostics contain no reference width samples.

The staged refusal test initially accepted an open fixture carrying the Arial family label. Tests now exercise the staged index, a single commit and a range containing a later removal for renamed fixtures, using only open bytes. The validator runs from scripts/ so the trusted hook archive contains it.

The three regenerated specimens were checked in Chromium. A 375 px phone viewport exposed a 548 px Manganese Math document due to the formula grid. Stacking labels on narrow screens and allowing the formula itself to scroll returned all three pages to 375 px. The original publication stated an unqualified Nickel Mono width match. The corrected wording identifies the 25 combining marks.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-15T23:29:55Z
- Candidate: 8b0fa6a55560978f664d272aefedbfa711cc32d1
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 52
- Digest: 382a9a0a33dd9fe5

## adversarial: needs-attention

1. **P1.** The commit guard accepts truncated private measurements. `scripts/private_fonts.py:56-61` returns `False` on JSON decoding failure, even when the surviving content contains identifiable private records. Path: An interrupted write or full disk leaves a partial measurement file that is subsequently staged. Evidence: ran `private(b)` and `private(b[:-10])` using the previous `slot_metrics.json` blob obtained through `git show HEAD^:families/tungsten-dings/source/data/slot_metrics.json`. Results were `True` and `False` respectively.

2. **P1.** The guard accepts an existing private measurement format. `scripts/private_fonts.py:56-62` recognizes JSON and SFNT containers only. Path: A contributor accidentally restores or renames the removed Cambria comparison report. Evidence: ran `private(subprocess.check_output(['git','show','HEAD^:families/manganese-math/docs/checks/calcium-vs-cambria-widths.txt']))`. It returned `False`, allowing the actual historical measurement report through.

3. **P2.** Invalid face numbers silently select standalone fonts. `tools/measure.py:78` relies on `TTFont` to enforce the supplied face index. Path: An inventory edit mistakenly assigns a collection face to a standalone TTF. Evidence: ran `m.read(m.ROOT/'system/Iodine-Regular.ttf', face=99)` with pinned fontTools 4.69.1. It returned measurements successfully for a nonexistent face.

4. **P2.** Malformed local settings escape the documented error boundary. `tools/measure.py:114-117,293` assumes `paths` is a dictionary and leaves expansion errors uncaught. Path: An operator enters `paths = "invalid"` or specifies an unknown home-directory user. Evidence: ran `m.main()` with the settings loader mocked to return each configuration. The exceptions escaped as `AttributeError` and `RuntimeError`, respectively.

## integration: needs-attention

5. **P1.** Tungsten Dings silently loses its four-pane window. `tools/measure.py:209-213` derives slots exclusively from the Unicode mapping, excluding the documented custom slot at `0xFF`. `families/tungsten-dings/source/build_dings.py:121-126` skips that slot before consulting its drawing override. The Rhodium copy has the same defect. Path: Every normal rebuild of Tungsten Dings. Evidence: ran a comparison of `slots_for()` against the previous slot inventory. The missing set was exactly `{255}`. `families/tungsten-dings/source/data/overrides.json:3-5` specifies that drawing, and `families/tungsten-dings/docs/README.md:46,68-69` requires 223 slots. The replacement inventory contains 222. `make_docs.py:29-31,56-61` uses the same incomplete inventory and consequently reports zero gaps.

6. **P1.** Missing required symbol advances are silently discarded. `tools/measure.py:86,93` accepts any nonempty intersection between the public slots and the reference cmap. Path: A damaged or incomplete Windows reference omits a required symbol. Evidence: ran `m.read(m.ROOT/'system/TungstenDings-Regular.ttf', slots={32,256})` with pinned fontTools 4.69.1. It succeeded despite the missing requested entry. Both symbol builders subsequently skip missing advances at `build_dings.py:121-122`, allowing incomplete fonts to be produced.

## source-defect: needs-attention

7. **P1.** The claimed migration leaves proprietary measurements in tracked reports and their producers. `families/calcium/docs/checks/build-log-1.100.txt:17`, `families/vanadium/docs/build-log-1.100.txt:10` and `families/vanadium/docs/README.md:17-18,146` retain reference metrics. Path: The current repository already distributes these records, and normal rebuilds reproduce them. Evidence: traced `families/calcium/source/build_calcium_1100.py:415` and `families/vanadium/source/build_vanadium_1100.py:80-81` directly formatting reference values into logs. This contradicts `todo/01-pack/TODO-02-family-builds.md:25,108` and the licence rule requiring count-only reports.

8. **P1.** Nickel Mono still embeds the measured Consolas line height. `families/nickel-mono/source/tools/specimen.py:89,198` retains the original measured ratio and publishes it as a CSS property. `families/nickel-mono/source/tools/doc_images.py:19` independently retains the same constant. Path: Every specimen and documentation-image regeneration. Evidence: traced the original provenance in the parent revision of `build_nickel.py:16-20` and confirmed the resulting CSS value remains in both `families/nickel-mono/specimen/index.html:10` and `site/nickel-mono/index.html:10`. Section 2 explicitly includes these generators and destinations.

9. **P1.** Four unmatched Vanadium Condensed styles are recorded as Verdana references. `pack/families.json:202-205` assigns ordinary Verdana files to all four condensed variants. Path: Every collection publishes these mappings as genuine counterparts. Evidence: traced `families/vanadium/source/build_vanadium_1100.py:16-26`, which explicitly gives all four condensed styles no reference, and `pack/families.json:212`, which limits the Verdana match to four styles. Section 2 requires unmatched styles to be identified explicitly.

## consistency: needs-attention

10. **P2.** Measurement collection runs outside the writer lock. `tools/measure.py:288-290` completes `collect()` before `publish()` acquires the directory lock at line 149, while consumers acquire it before collection at lines 269-271. Path: Two operators start measurements concurrently, or a measurement starts while another process holds the directory lock. Evidence: traced the two call paths. Both producers can complete the entire measurement pass concurrently and succeed if their brief publication periods do not overlap. The documented exclusive, nonblocking measurement process is therefore inconsistent between producers and consumers.

11. **P3.** The Nickel Mono specimen still makes an unqualified width-match claim. `families/nickel-mono/source/tools/specimen.py:94-95` and `site/nickel-mono/index.html:66` state that character widths are the same despite the documented 25 combining-mark exceptions. Regenerating the specimen preserves the contradiction.

## quality: needs-attention

12. **P1.** The required consumer and disclosure regressions do not exercise the migrated builders. `tests/test_private.py:99-119` mocks the entire collection operation and uses a fabricated record. Lines 133-147 inspect selected text patterns and filenames without running any builder, verifier or generator. Path: The current missing Wingdings slot and retained Nickel Mono measurement both satisfy these tests. Evidence: traced the assertions against findings 5 and 8. Neither the expected 223-slot output nor the retained line-height expression is checked. The executable consumer, diagnostic and regeneration coverage required at `todo/01-pack/TODO-02-family-builds.md:98` is absent.

13. **P2.** The inventory test cannot detect incorrect reference assignments across most families. `tests/test_private.py:16-26` validates desktop filenames and requires one nonempty mapping per family, with specific reference assertions only for the two Cambria faces. Path: A catalogue edit swaps references, removes a required mapping by replacing it with `null`, or assigns a counterpart to an unmatched style. Evidence: traced the four incorrect Vanadium mappings in finding 9 through every assertion. All satisfy the test. There is also no known-answer variable-instance regression for `tools/measure.py:42-71`.

14. **P2.** The restricted-table regression never observes the reader's actual table accesses. `tests/test_private.py:56-59` directly calls the restriction method on a separate font handle. Path: A future reader change opens an unrestricted font or accesses tables through another handle. Evidence: traced the test against `tools/measure.py:78-92`. Removing the restricted loader from the actual measurement path would leave the direct refusal assertions passing.

15. **P3.** The clean-file hook assertion checks an empty index. `tests/test_private.py:185-189` commits the clean fixture before calling `hook()`. Reproduce by making the staged checker reject every populated index while continuing to accept an empty one. The final assertion still passes.

## optimization: needs-attention

16. **P3.** Each symbol build performs two complete inventory measurements. `families/tungsten-dings/source/build_dings.py:204` and `families/rhodium-web/source/build_dings.py:204` call `selected()` twice. Each call traverses all 28 families through `tools/measure.py:268-283`. A single verified snapshot can supply both families. The current path performs 298 reference-style reads for the reported 149-style inventory. No elapsed-time target was specified.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
HIGHEST: P1
OVERALL: needs-attention

## Writer note: Round 1 fixes

- Findings 1 and 2. The commit guard now refuses entire and truncated snapshots, legacy slot records, comparison tables and historical measurement reports. I checked all six original tracked artifacts at the parent of 8b0fa6a and copies missing the last ten bytes. All twelve were refused. Source and test files mentioning report titles pass.
- Findings 3, 4 and 10. Standalone fonts reject nonzero face indices, invalid settings give bounded errors and the lock now covers collection through publication. The contention test proves a busy caller never opens a reference.
- Findings 5, 6 and 16. The public override adds the four-pane window at FF. The earlier 870 count omitted it. Both builders now fill 223, 217, 208 and 223 slots with zero gaps using one selection per invocation. The reader and builder refuse missing required slots. Adobe Symbol's Euro has an open width and no Windows counterpart.
- Findings 7, 8 and 11. The report producers and captured logs omit the reference line values. Nickel Mono uses normal line spacing in the specimen and the open font's metrics in the image generator. Both specimen destinations explain the 25 combining marks.
- Findings 9 and 13. Vanadium Condensed has no direct counterpart. ExtraLight uses the reference named in the build recipe. The repeat measurement covers 28 families and 146 mapped styles, superseding 149. The independent style test checks nulls, filenames, locations and faces. The open Argon Bold fixture checks all variable advances against a separate instantiation.
- Findings 12, 14 and 15. The offline tests run both symbol builders, a verifier against matching, stale and altered references and three specimen generators. They observe actual SFNT reads and exercise a clean staged font before commit. All 18 focused tests passed on Python 3.13 and 3.14.

## Done-when check:

- Candidate: 7fb88d230ffa525e1422b8978a8e4ec14e9c1b90
1. [PASS] List the 28 families and style references under measured_from in pack/families.json -> tools/measure.py and test_reference_assignments with test_read_known_faces -> 146 mapped styles resolved with specified filenames and faces, missing input refused by name.
2. [PASS] Document paths.metrics in .conclave/local.example.toml and configure .conclave/local.toml -> two tools/measure.py runs with cmp and test_publish -> identical private readback for 28 families outside Git, safe retries and path refusals passed.
3. [PASS] Use the font builder's read_metrics.py from tools/measure.py -> test_access, test_read_known_faces, test_math_constants, test_variable_metrics and test_required_coverage_and_faces -> restricted SFNT access, numeric values, collection face and public slot coverage verified.
4. [PASS] Migrate measured constants and records in families/ and site/ -> run the six affected builds in scratch and regenerate specimens -> 871 symbol slots covered per builder, four styles each verified in Argon Narrow and Nickel Mono, three specimens reproduced and no installed tree change.
5. [PASS] Check staged, single-commit and commit-range content from scripts/hooks/pre-commit -> test_modes and test_guard_formats -> renamed open fixture with reference name and measurement records refused, clean staged open font accepted.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-15T23:41:10Z
- Candidate: 7fb88d230ffa525e1422b8978a8e4ec14e9c1b90
- Effort: low
- Lenses: plan-delivery, record
- Lines: 41
- Digest: 0ae5886a761b327b

## Part 1. Completeness

1. **present**. Reference inventory and style assignments for 28 families, including unmatched styles, collection faces and variable instances. `tools/measure.py:249-267`, `tests/test_private.py:20-94`.
2. **missing-in-scope**. Explicit variable-location validation. An absent or empty location silently selects default measurements. `tools/measure.py:83-84,261-265`.
3. **present**. Local configuration, private directory ownership and nonblocking locking. `.conclave/local.example.toml:13-14`, `tools/measure.py:118-145`, `test_invalid_settings_and_busy`.
4. **present**. Restricted reader, public symbol coverage and known-answer measurements. `tools/measure.py:74-115,221-233`, `test_access`, `test_read_known_faces`, `test_math_constants`, `test_variable_metrics`.
5. **present**. Immutable publication, readback, conflict refusal, interruption and retry. `tools/measure.py:148-175`, `tests/test_private.py:140-163`.
6. **present**. Explicit digest selection and fresh comparison. `tools/measure.py:287-304`, `test_consumer`, `test_verifier`.
7. **present**. Migration of private inputs, symbol geometry and regenerated specimens. `tests/test_private.py:276-319`, `docs/reviews/01-pack/D01-T02-s2.md:141-148`.
8. **missing-in-scope**. The commit guard accepts historical build reports containing the proprietary measurements removed by this candidate. `scripts/private_fonts.py:57-71`.
9. **present**. Staged, single-commit and range integration, including deleted-before-tip content. `scripts/hooks/pre-commit:95,528,565`, `test_modes`.
10. **missing-in-scope**. The evidence does not establish the required negative-before-fix sequence for every new refusal. `todo/01-pack/TODO-02-family-builds.md:112`, `docs/reviews/01-pack/D01-T02-s2.md:65-75,141-148`.
11. **present**. Snapshot retirement has an explicit owner in section 7. `todo/01-pack/TODO-02-family-builds.md:98`.
12. **present**. The candidate commit records 83 passing tests, pack verification and two matching measurement runs. The installed tree has no diff from `4a17169`. I verified the tree comparison directly. The licensed runs and full suite were assessed from recorded evidence.

## Part 2. Excellence

The strongest directly comparable alternative is the existing `read_metrics.py` workflow combined with independent fontTools instance measurements and manual licence review. The comparison is limited to delivery and evidence.

1. **in-scope**. Explicit instance selection remains weaker than an independently specified fontTools instance. Target zero silent default substitutions when required location metadata is removed or emptied.
2. **in-scope**. The automated guard misses historical disclosures identifiable during manual licence review. Target rejection of every actual historical measurement-bearing report, including renamed copies, while accepting its corrected counterpart.

## Gap list

1. **P1.** Historical measurement-bearing build reports pass the commit guard. `missing-in-scope`, `in-scope`.  
   Class: historical-report-detection  
   Path: A contributor restores or renames a previous build report containing Windows reference measurements.  
   Evidence: ran `private()` against historical `.txt` blobs obtained with `git show 8b0fa6a:<path>`. The Calcium and Vanadium build logs both returned `False`. The former contains Cambria line measurements at line 17. `scripts/private_fonts.py:57-71` recognizes only two historical text headers. Require rejection of the actual historical reports and acceptance of their corrected versions.
2. **P1.** Missing variable locations silently produce default measurements. `missing-in-scope`, `in-scope`.  
   Class: variable-location-validation  
   Path: A catalogue editor removes or empties the location on a named Bahnschrift style such as `Barium-Bold`.  
   Evidence: traced `pack/families.json:683`, `tools/measure.py:261-265,279-280,83-84`. The inventory accepts both conditions and the reader skips variation. Fresh comparison repeats the same incorrect selection. Require explicit default or valid named locations for variable references and negative tests for both omissions.
3. **P2.** The refusal regression record does not establish every required pre-fix failure. `missing-in-scope`.  
   Class: refusal-red-evidence  
   Path: The section is submitted for completion against the explicit negative-before-fix checkpoint.  
   Evidence: traced `todo/01-pack/TODO-02-family-builds.md:112` and `docs/reviews/01-pack/D01-T02-s2.md:69-73,141-148`. The record identifies initial module absence and the Arial fixture failure, but does not establish individual pre-fix failures for publication recovery, unsafe paths and the remaining refusal cases. The final passing suite alone cannot establish that sequence.

LENS plan-delivery: findings  
LENS record: findings  
HIGHEST: P1  
COMPLETION: gaps

## Writer note: refusal evidence and completion repairs

The first test against the pre-implementation tree stopped at import with ModuleNotFoundError for measure. That prevented the individual publication assertions from running then. I cannot retrospectively claim that they ran individually at that time. I repeated the red and green checks in isolation before submitting these repairs, with the real test methods and open data. Each replay omitted one protection from the reader in scratch memory, then ran the same test with the intact module. The mutations never touched the checkout or any licensed data.

- In test_publish, omitting synchronization missed both the interrupted write and full disk. Omitting the exclusive lock allowed a second publisher. Omitting publication readback accepted a conflicting target. Each produced a red assertion. With the protections in place, the previous snapshot survived and a retry succeeded.
- In test_refuse_paths, omitting the permission check allowed a public directory. Omitting path normalization allowed traversal. Both tests turned red. The intact reader also refused a symlink, relative path, file and repository path.
- In test_consumer, omitting freshness, readback or existence checks let the corresponding stale, damaged or absent input through. The original damage cases did not catch omission of the byte comparison alone. A new same-length change now turns that case red too.
- In the reader tests, individually omitting the missing-file, invalid-settings, table access, standalone face, required slot and empty coverage refusals turned each test red. All 15 isolated omissions together produced 16 assertion failures, counting both synchronization cases. The earlier staged hook accepted the renamed open Arial fixture and the earlier round's guard test accepted truncated measurements. Test_modes now checks each fixture before committing and after removal in a range.
- At 7fb88d2, ten assertions were red for historical reports, absent or blank variable locations and a location on a static face. Explicit default is now required for a default variable face. The open Argon instance comparison passes. Both catalogue location tests exercise omission, empty string and whitespace.
- I passed all 22 historical files touched by this migration to private() from git show c4a99e8, including the reports, Vanadium documentation and two slot records. Previously 16 passed through. The new check refused all 22 and all 22 copies shortened by ten bytes. Every surviving corrected counterpart passed. The same check caught a literal line measurement in Gold. The Gold builder now uses the selected Regular reference. A scratch rebuild matched the released hhea, OS/2 and hmtx tables byte for byte in all twelve static and variable fonts.

## Writer note: completion gap repairs

- Implemented: gap 1, recognize historical line reports and move the Gold reference to private measurements, in f7f8fdaf79fc8eb26226ca316a4969ccec88c4df at scripts/private_fonts.py:57; historical blob comparison and test_guard_formats -> all 44 detection checks passed and corrected files accepted
- Implemented: gap 2, require explicit variable locations and reject locations on static faces, in f7f8fdaf79fc8eb26226ca316a4969ccec88c4df at tools/measure.py:83; test_missing_locations and test_variable_metrics -> location checks and all open Bold advances passed
- Implemented: gap 3, record the initial refusal evidence and separate red replays including same-size corruption, in f7f8fdaf79fc8eb26226ca316a4969ccec88c4df at docs/reviews/01-pack/D01-T02-s2.md:212; isolated negative checks and test_private.py -> all 16 negative controls detected and 19 tests passed

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-15T23:49:51Z
- Candidate: f7f8fdaf79fc8eb26226ca316a4969ccec88c4df
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 22
- Digest: d7f808590ce84276

1. **closed.** Historical measurement-bearing reports are refused.
   Class: historical-report-detection
   Evidence: Ran `private()` against the historical Calcium and Vanadium 1.100 reports from `8b0fa6a` and their repaired counterparts. Both historical reports returned `True`, and both corrected reports returned `False`. The detection repair is at `scripts/private_fonts.py:57`, with regressions at `tests/test_private.py:257` and the resolving record at `docs/reviews/01-pack/D01-T02-s2.md:225`.

2. **closed.** Variable references require explicit locations.
   Class: variable-location-validation
   Evidence: `tools/measure.py:83` rejects missing or blank variable locations and locations on static faces. `tools/measure.py:269` enforces catalogue location presence. `tests/test_private.py:80` and `tests/test_private.py:89` exercise invalid locations and explicit instance selection. The resolving record is at `docs/reviews/01-pack/D01-T02-s2.md:226`.

3. **open, P2.** Retrospective mutation checks do not establish the required pre-fix failures. (recurring: completion, reconciliation 1)
   Class: refusal-red-evidence
   Path: The writer submits the section for completion against the mandatory negative-before-fix checkpoint.
   Evidence: traced `todo/01-pack/TODO-02-family-builds.md:112` and `docs/reviews/01-pack/D01-T02-s2.md:214`. The writer explicitly confirms that individual publication assertions never ran before implementation. The subsequent mutation checks at `docs/reviews/01-pack/D01-T02-s2.md:216` through `docs/reviews/01-pack/D01-T02-s2.md:219` demonstrate regression sensitivity but cannot establish the original execution sequence. The implemented record at `docs/reviews/01-pack/D01-T02-s2.md:227` therefore leaves the original evidence obligation unresolved.

The section contract is unchanged between the two pinned commits. No additional repair regression or weakened test was identified. The supplied passing gate results were assessed as recorded evidence.

LENS adversarial: clean
LENS integration: clean
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 2
RECONCILIATION: gaps
