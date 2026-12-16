# D01 T02 §2 Private measurements of the replaced fonts

## Plan self-check:

1. Run individual negative command assertions on the existing implementation before production edits. Compare actual snapshots, repeat output and first and second sync failure recovery.
2. Name each operation safely, test busy and unsafe directories, preserve complete published data and retry without overwriting unrelated objects.
3. The kept review explains the original import error. No new evidence can change it. Reverify all accepted behavior and bind the new diagnostic proof to its actual baseline.
4. Exercise main and capture stderr, stdout and exit status. Retain the existing success format for build consumers.
5. The catalogue has 28 families and 146 named matches. The ignored private directory now exists.
6. Keep prior snapshots, the digest format, released font data and the earlier review chain intact.
7. Test configuration shape, invalid catalogue entries, missing references, special paths, interrupted writes and readback conflicts.
8. Keep the nonblocking directory lock covering measurement and publication. A busy caller must not start measuring.
9. The reader targets Python 3.13 and 3.14 on WSL, with open fixtures in Linux CI.
10. Verify the existing path, ownership and link checks. No writes to Windows or into Git.
11. Each obligation has an observable result, a named source and a cheaper shortcut to avoid.
12. Check each command failure before and after the repair, including retry after the durable link already exists.
13. The threat model covers trusted licensed inputs, cooperative processes and filesystem hazards. It excludes malicious concurrent replacement.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-15T23:52:06Z
- Candidate: de89a041e4b8b7c402d42ad36c1d6f7037073405
- Effort: medium
- Lenses: plan
- Lines: 16
- Digest: cfe49f3b00dbe495

1. **P1.** The renamed Windows font guard can accept proprietary fonts. Section lines 94, 107 and 113 require protection against Windows font files, but the acceptance test exercises only Arial. Require coverage of Windows families outside the current detection list and collection faces, with independent expected refusals. Path: A contributor accidentally stages a renamed Windows font. Evidence: ran `python3` with `TTFont('system/Iodine-Regular.ttf')`, substituted family labels in memory and called `scripts.private_fonts.private()`. Arial returned `True`, while Candara, Corbel and Constantia returned `False`. The fixed list at `scripts/private_fonts.py:8-13` permits those files.

2. **P1.** A valid but incorrect reference font can produce trusted measurements. Section lines 98, 100 and 109 check catalogue assignments, filenames, face indexes and freshness without requiring verification of the actual reference identity. Require independent family and style identity checks, including collection faces and variable references, and a substituted-font regression. Path: A licensed reference is replaced with another valid font under the expected filename. Evidence: traced `tools/measure.py:74-115,276-303` and `tests/test_private.py:49-72`. The reader discards the returned font identity, and both publication and consumer verification measure the same incorrect input.

3. **P2.** The synthetic Vanadium reference contradicts the inventory contract. Section lines 92, 98 and 109 require explicit identification of synthetic or unmatched styles. Require an explicit borrowed-reference designation and test its interpretation by consumers. Path: The width checker compares Vanadium ExtraLight against Verdana Regular and could present it as a direct counterpart. Evidence: traced `families/vanadium/docs/README.md:26`, `pack/families.json:199-201`, `tests/test_private.py:47` and `docs/private-metrics.md:7`. The catalogue and regression encode ExtraLight identically to Regular despite the documented absence of a counterpart.

4. **P2.** The command evidence requirement cannot be satisfied for every listed failure. Section lines 102, 114 and 117 require individual pre-fix failures against the unchanged baseline, including behaviours already implemented correctly. Separate genuinely failing command cases from existing passing protections and retain baseline results for both. Path: The writer runs the mandatory pre-fix checkpoint for an unset metrics directory. Evidence: ran `python3` with `tools.measure.main()` and the existing missing-configuration exception. It printed `measure: configure paths.metrics outside the repository` and returned `1`. `tools/measure.py:127-129,321-323` already provides that actionable refusal. The baseline and candidate implementation are identical.

5. **P2.** Commit and range refusal tests can pass when the hook permits the commit. Section lines 100 and 113 require all three modes, but the retained regression checks only diagnostic text for single commits and ranges. Require nonzero exit status for each forbidden fixture independently in each mode, including deletion before the range tip, and successful clean commit and range controls. Path: CI invokes the hook against a commit or push range containing private data. Evidence: traced `tests/test_private.py:381-390`. The staged assertion checks status, while the other modes accept a warning followed by exit zero. The combined range can also stop at the first forbidden fixture without proving detection of the others.

6. **P2.** The publication checkpoint does not prove recovery from an interrupted write or failed link. Section lines 96, 102, 110 and 114 require recovery before and after publication, but allow the existing first-sync failure to stand in for all pre-link failures. Require separate short or failed writes, flush failure and link failure, checking directory contents, preservation of earlier snapshots, lock release and successful retry. Path: WSL storage fills during writing or fails to create the final directory entry. Evidence: traced `tools/measure.py:168-179` and `tests/test_private.py:168-172`. Both existing interruption cases inject failure at `fsync`, after writing and flushing, and never exercise a failing link.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## Writer note: plan corrections

The six findings are included in the dated correction. Existing controls retain their original behavior. Negative cases run against de89a04 before changing the implementation. The first chain documents the original historical limitation.

## Writer note: command baseline before production changes

Run on d1b8cad with only tests/test_private.py changed, before editing the implementation. The implementation files matched de89a04. Reproduce on this test commit with `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -v -s tests -p test_private.py`. The suite ran 34 tests with 33 assertion failures.

- Command.test_before_link was red independently for a failed write, a short write and a failed flush. Command.test_disk_full, test_link, test_directory_sync, test_readback and test_interrupted were also red. The short write published an incomplete target in the fixture and an interrupt escaped main.
- Command.test_configuration, test_directory, test_contention, test_inventory and test_missing_input were red. Command.test_wrong_font was red for both a different family and an incorrect style.
- CommitCheck.test_modes was red for Candara, Corbel, Constantia and a second collection face in each of the three modes. The twelve failures were missing nonzero exit codes.
- Inventory.test_reference_assignments, test_styles and test_borrowed_style were red for unmarked borrowing. Private.test_reference_identity was red for a wrong static font, variable font and collection face.
- Existing controls passed for the unset directory, a wrong borrowing label, clean staged and committed data, Arial and both measurement fixtures in all modes. The retained lower-level tests include publication, path safety and stale consumer coverage.

## Writer note: verification after the command repair

- Baseline 9268e9f contains the tests and all 33 red assertions against unchanged production code. The repair verifies the full name and location, distinguishes a borrowed reference, and keeps names out of the snapshot. Four further assertions exposed valid but incorrect locations before exact catalogue checks. The borrowed consumer test reads the tagged record through the normal selection path.
- The private command rejected every faulty operation with the expected exit and diagnostic. Disk, short-write, flush, link, synchronization, interruption and readback tests all retained the earlier snapshot. A retry reused the complete inode after the simulated directory sync failure. The real host measured 28 families twice with the same digest, comprising 145 direct references and one borrowed style.
- Tests staged renamed open fixtures, checked the individual commits and checked each introduction through its removal in a separate range. Clean controls passed. All 22 original historical reports and slot records and their truncated copies were detected. The pack remained unchanged.
- The seven affected builders ran in scratch with the selected snapshot. Both symbol builds filled all 871 slots. The four Argon Narrow styles had no shared width differences. Each of the four matched Nickel Mono styles differed on the 25 combining marks. Earlier clipping and drawing limitations remain documented for the family rebuilds.
- A further disclosure regression caught the Gold specimen. Both generators now reproduce the same page without reference data. The documentation omits the raw Gold and Nickel Mono line limits. The Gold comparison describes reflow independently from vertical spacing. Chromium rendered both samples at desktop width and the page fit a 375 pixel viewport.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:03:48Z
- Candidate: 163c4e1b3a11306c45ffee8c637b1e9a24a6e1a1
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 32
- Digest: d51128834678d7d1

## adversarial: needs-attention

1. **P1.** The commit guard still accepts Windows fonts. `scripts/private_fonts.py:8-15` omits Ink Free and Lucida Sans Unicode, both shipped with [Windows 11](https://learn.microsoft.com/en-us/typography/fonts/windows_11_font_list). Renaming either file does not prevent accidental inclusion. Path: A developer accidentally stages a licensed Windows font while preparing family inputs. Evidence: ran `python3 -B` with `TTFont('system/Iodine-Regular.ttf')`, changed name ID 1 in memory and passed the serialized bytes to `private()`. Both names returned `False`, while Candara returned `True`. All three hook modes share this detector.

2. **P2.** A malformed public slot map escapes the command's error handler. `tools/measure.py:296-297,403` assumes the decoded overrides are a dictionary. Path: A maintainer edits `overrides.json` into a valid JSON array. Evidence: ran `m.main()` with an in-memory Tungsten Dings inventory and `Path.read_text` returning `[]`. It raised `AttributeError: 'list' object has no attribute 'get'` instead of returning the required controlled diagnostic.

## integration: needs-attention

3. **P1.** Gold's documented verification workflow still creates and consumes unrestricted private measurements. `families/gold/docs/README.md:180-186` directs users to `families/gold/source/msmetrics.py:4-15`, which opens the licensed font directly, writes arbitrary output paths and prints measurements. `families/gold/source/verify_gold.py:35-38` accepts that standalone JSON without snapshot verification. Path: A developer follows the published Gold rebuild instructions from the family directory. Evidence: traced the documented commands through both scripts. The builder requires `selected("gold")` at `families/gold/source/build_gold.py:220`, while the verifier retains a separate, unverified input path.

4. **P2.** A missing required reference can produce an incomplete snapshot. `tools/measure.py:325-327,346-348` accepts `null` for every style except Vanadium ExtraLight, including required direct references. Path: A catalogue maintainer accidentally marks Gold Regular as unmatched while retaining Gold Bold and Italic. Evidence: ran `m.inventory()` against an in-memory copy of the catalogue with `Gold-Regular` set to `None`. It accepted the record. Collection skips it, and `families/gold/source/build_gold.py:220` subsequently raises `KeyError`.

## source-defect: needs-attention

5. **P2.** Gold's published specimen retains numerical reference-width comparisons despite the counts-only migration contract. `families/gold/source/make_specimen.py:63` and `families/platinum/source/make_specimen.py:63` retain three measured percentage differences against Garamond. Path: Regenerating the Gold specimen publishes those comparisons again. Evidence: traced both generators to the Gold specimen and site copies. The section requires tracked reports to give counts only, and the governing licence reference directs reports to state matching outcomes without metric numbers.

## consistency: approve

## quality: needs-attention

6. **P3.** The Gold regeneration test can pass when the second generator produces nothing. `tests/test_private.py:377-381` runs both generators against the same destination without removing the first output. Reproduce by making the Platinum generator return successfully without writing a page. The assertion reads the existing Gold output and passes.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: fixes for the new round

- Finding 1. Ink Free and Lucida Sans Unicode passed all three modes before the fix. Both now fail in every mode. I compared the guard against all 141 family headings and every listed face in the [Windows 11 font list](https://learn.microsoft.com/en-us/typography/fonts/windows_11_font_list). All matched. The guard also retains the Office and collection aliases.
- Findings 2 and 4. The array and nested-array tests originally raised AttributeError and Gold-Regular accepted null. The reader now validates the slot map structure and independently requires the appropriate reference roster for each family. The command reports an inventory error for malformed overrides.
- Finding 3. The legacy Gold route failed the new verification test. I removed its standalone exporter, changed the verifier to use the same selected snapshot as the builder and updated the family instructions. The verifier refuses an unset selection before comparison.
- Findings 5 and 6. The regenerated Gold page failed the percentage disclosure test. Both generators now give a qualitative outcome and write to separate test directories. Both outputs must independently match the tracked specimen. The same comparison text is published on the site.

## Done-when check:

- Candidate: 790dddba7fcbb17b4baa7a57b9715f25e92378a3
1. [PASS] List the 28 families and style references under measured_from in pack/families.json -> tools/measure.py and test_reference_assignments with test_read_known_faces -> 146 mapped styles resolved with specified filenames and faces, missing input refused by name.
2. [PASS] Document paths.metrics in .conclave/local.example.toml and configure .conclave/local.toml -> two tools/measure.py runs with cmp and test_publish -> identical private readback for 28 families outside Git, safe retries and path refusals passed.
3. [PASS] Use the font builder's read_metrics.py from tools/measure.py -> test_access, test_read_known_faces, test_math_constants, test_variable_metrics and test_required_coverage_and_faces -> restricted SFNT access, numeric values, collection face and public slot coverage verified.
4. [PASS] Migrate measured constants and records in families/ and site/ -> run the seven affected builds in scratch and regenerate specimens -> 871 symbol slots covered per builder, four styles each verified in Argon Narrow and Nickel Mono, four specimens reproduced and no installed tree change.
5. [PASS] Check staged, single-commit and commit-range content from scripts/hooks/pre-commit -> test_modes and test_guard_formats -> renamed open fixture with reference name and measurement records refused, clean staged open font accepted.
6. [PASS] Verify the command refusal and retry contract in tests/test_private.py against tools/measure.py -> compare baseline 9268e9f with the focused suite and full run -> all 33 baseline assertions covered, named operations, clean diagnostics and repeat publication verified.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:11:14Z
- Candidate: 790dddba7fcbb17b4baa7a57b9715f25e92378a3
- Effort: low
- Lenses: plan-delivery, record
- Lines: 47
- Digest: 82d2d688114b0114

## Part 1. Completeness

1. `present` Reference inventory, face identities, variable locations and borrowed styles. `tools/measure.py:38-58,344-387` and `tests/test_private.py:21-139`. The live inventory resolves 28 families.
2. `present` Private directory configuration and ownership checks. `.conclave/local.example.toml:13-14`, `tools/measure.py:180-207` and `test_refuse_paths`.
3. `present` Restricted measurement reader and known-answer fixtures. `tools/measure.py:87-177` and `tests/test_private.py:151-207,260-304`.
4. `missing-in-scope` Complete public symbol coverage. A truncated Sulfur slot map produces an accepted partial measurement. The existing test checks the repository fixture's count without enforcing that count during measurement.
5. `present` Atomic publication, locking, readback, preservation and retry. `tools/measure.py:210-241` and `tests/test_private.py:458-495,512-546,573-598`.
6. `present` Explicit snapshot selection, freshness and damaged-input refusal. `tools/measure.py:390-407` and `test_consumer`.
7. `present` Private input migration, consumer integration and specimen regeneration. `tests/test_private.py:331-421` and `docs/reviews/01-pack/D01-T02-s2.md:64-67,115-118`.
8. `present` Staged, single-commit and range protection. `scripts/hooks/pre-commit:95,528,565`, `scripts/private_fonts.py:31-115` and `test_modes`.
9. `missing-in-scope` Controlled refusal of malformed CSV input. An oversized field raises an uncaught `csv.Error`.
10. `present` Cancellation and recovery before and after publication. `test_interrupted`, `test_before_link` and `test_directory_sync`. Snapshot retirement is explicitly assigned to §7.
11. `present` Historical baseline and individual command failure evidence. `docs/reviews/01-pack/D01-T02-s2.md:51-65`. Commit `9268e9f` retains the 34-test baseline without production changes.
12. `missing-in-scope` Candidate-specific checkpoint evidence. The completion record claims a full run but does not record its result or the required pack check result against `790dddb`. The installed tree has no Git diff against `f7f8fda`.

The section has no graphical surface. Menus, shortcuts, dialogs and visual accessibility controls do not apply. I did not rerun the writing test suite or licensed measurement workflow under the read-only review constraint.

## Part 2. Excellence

The strongest directly comparable alternative is the existing `font-family-builder` skill's standalone `read_metrics.py`, combined with independently maintained public symbol mappings and explicit verification.

1. `in-scope` The delivered workflow cannot substantiate complete symbol coverage when a public map loses rows. Target rejection of every incomplete required map before publication, including a one-row Sulfur fixture.
2. `in-scope` Malformed CSV input can escape the promised command diagnostic. Target exit 1, one operation-specific diagnostic, no traceback, no publication and successful retry after correction.

Other competitive dimensions fall outside the two scheduled review lenses.

## Gap list

1. **P1.** Incomplete public symbol maps produce accepted partial measurements. `missing-in-scope`, `in-scope`  
   Class: incomplete-symbol-coverage  
   Path: A maintainer accidentally truncates `symbol-slots.csv` during an edit or interrupted save.  
   Evidence: ran `python3 -B` with an in-memory copy retaining the header and first data row. `slots_for()` returned one slot instead of 188, and `read()` accepted one width from the open Sulfur fixture. `tools/measure.py:145-153,287-291` checks only the surviving requested slots.

2. **P2.** Malformed CSV fields escape the command refusal contract. `missing-in-scope`, `in-scope`  
   Class: csv-error-handling  
   Path: A maintainer supplies a damaged or incorrectly exported public symbol CSV containing an oversized field.  
   Evidence: ran `python3 -B` against `main()` with an in-memory CSV containing a 140,000-character field. It raised `_csv.Error: field larger than field limit (131072)`. `tools/measure.py:434` does not catch that exception.

3. **P2.** The final checkpoint lacks candidate-specific verification results. `missing-in-scope`  
   Class: checkpoint-evidence  
   Path: The section proceeds to stamping after the final production and regression changes in `790dddb`.  
   Evidence: traced `todo/01-pack/TODO-02-family-builds.md:118` and `docs/reviews/01-pack/D01-T02-s2.md:113-128`. The record names a full run without its outcome and omits the required pack check outcome. The six-item done-when record is also an uncommitted addition. Record the actual candidate-bound command results before stamping.

LENS plan-delivery: findings
LENS record: findings
HIGHEST: P1
COMPLETION: gaps

## Writer note: checkpoint on 790dddba7fcbb17b4baa7a57b9715f25e92378a3

The six-item done-when check above covers this completion candidate. Its implementation commit records the following local results, with uv run --no-project --with-requirements tools/requirements.txt python for the Python checks.

- tools/measure.py and cmp on the two success records returned 0. Both measured 28 families with 146 reference styles and the same content-addressed snapshot. The command verified the complete bytes on disk.
- tools/pack.py check returned 0 with 35 families, 262 files, 308 faces, 166.1 MB and 79 substitutes, current. git diff --exit-code c4a99e8 -- system returned 0. The system tree is e066586fed4d058f599910bc0263b8f2cc20f06b.
- python -m unittest discover -s tests returned 0. Ran 104 tests in 170.281s, OK. The focused suite ran 39 tests in 5.355s, OK. The baseline tests are in 9268e9f. Before the round fixes the additional cases produced nine failures and two errors covering the guard, malformed overrides, missing direct references, Gold measurements and its verifier.
- The Gold verifier reported matching line spacing. The site check passed 443 references across 54 pages and stylesheets. Graph validation reported 37 sections, the plan was current and design lint exited 0.

## Writer note: symbol recovery regressions

On 790dddb, test_public_slot_coverage failed for a truncated map, a duplicate and a truncated final row. An oversized field raised csv.Error outside the command. test_truncated_symbol_maps failed independently for each of the four public Dings and Web maps. All eight cases now pass. The reader validates the complete Adobe Symbol source range before omitting the Euro from the Windows lookup. It checks the other four ranges after including the documented custom drawing. Only then does it request private advances.

## Writer note: reconciliation results

- Implemented: gap 1, require complete independent public symbol ranges including overrides, in 4bfe878422fca7f5cae9eb1c529eb730f228bf71 at tools/measure.py:287; test_public_slot_coverage and test_truncated_symbol_maps -> all eight damaged map cases passed
- Implemented: gap 2, handle malformed CSV fields at the command boundary, in 4bfe878422fca7f5cae9eb1c529eb730f228bf71 at tests/test_private.py:507; test_public_slot_coverage -> all four command cases passed
- Implemented: gap 3, commit the six-item done-when record and full checkpoint results for the completion candidate, in 4bfe878422fca7f5cae9eb1c529eb730f228bf71 at docs/reviews/01-pack/D01-T02-s2.md:189; tools/pack.py check and unittest discover on 790dddb -> 104 tests passed and pack current

The reconciliation candidate 4bfe878422fca7f5cae9eb1c529eb730f228bf71 passed the following checks.

- 28 families, 146 reference styles, same private snapshot
- 35 families, 262 files, 308 faces, 166.1 MB, 79 substitutes; current
- Ran 106 tests in 157.456s
- OK
- valid: 37 sections
- plan current
- pages and stylesheets: 54, references checked: 443
- RESULT: PASS
- git diff --exit-code c4a99e8 -- system returned 0.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:17:03Z
- Candidate: 4bfe878422fca7f5cae9eb1c529eb730f228bf71
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 24
- Digest: 43f827a698a797cc

1. **closed.** Incomplete public symbol coverage.
   Class: incomplete-symbol-coverage
   `tools/measure.py:287` enforces exact membership and cardinality for all five maps. `tests/test_private.py:507` and `tests/test_private.py:522` cover truncation and recovery. The implementation record is at `docs/reviews/01-pack/D01-T02-s2.md:204`.

2. **closed.** CSV parser exceptions escape the command.
   Class: csv-error-handling
   `tools/measure.py:457` catches `csv.Error` and returns the controlled diagnostic. `tests/test_private.py:514` exercises oversized fields. The implementation record is at `docs/reviews/01-pack/D01-T02-s2.md:205`.

3. **closed.** Candidate-specific checkpoint evidence.
   Class: checkpoint-evidence
   `docs/reviews/01-pack/D01-T02-s2.md:120` records all six obligations. `docs/reviews/01-pack/D01-T02-s2.md:189` records the completion candidate's results. The implementation record is at `docs/reviews/01-pack/D01-T02-s2.md:206`. I verified identical system tree IDs across both candidates and the baseline. The section contract is unchanged.

4. **P1.** Truncated CSV records with an empty final field still pass validation.
   Class: symbol-field-validation
   Path: An interrupted save truncates `families/sulfur-symbol/source/symbol-slots.csv:190` immediately after the final comma, leaving the required Adobe width empty.
   Evidence: ran `python3 -B` with the candidate's parser and an in-memory copy truncated at that comma. Both the intact and damaged maps returned 188 slots. `tools/measure.py:301` discards four fields without validating them, while `families/sulfur-symbol/source/build_sulfur.py:93` requires an integer width. The measurement command therefore accepts malformed input contrary to `todo/01-pack/TODO-02-family-builds.md:94`. The regression at `tests/test_private.py:514` covers a shorter row only.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P1
RECURRING: none
RECONCILIATION: gaps

## Writer note: symbol field evidence

Nine additional negative assertions failed at 4bfe878 before the parser repair. The existing symbol PUA check already rejected the tenth altered field. The shared parser now validates all six columns before either consumer uses the records. The scratch Sulfur rebuild produced the same 190 glyphs and every OpenType table matched the pre-change build. The full suite ran 106 tests in 155.470s, OK. The snapshot repeated for all 28 families, pack check was current and the installed tree remained unchanged. Graph validation, plan check, design lint and all 443 site references passed.

## Writer note: complete symbol records

- Implemented: gap 4, share full Adobe Symbol record validation between measurement and the builder, in 72ef111ebdaad9db6794f368ad1703ecbb7a3480 at tools/measure.py:293; test_public_slot_coverage and the Sulfur Symbol rebuild -> all fourteen negative cases passed and the valid map built 190 glyphs

The reconciliation candidate 72ef111ebdaad9db6794f368ad1703ecbb7a3480 passed the following checks.

- 28 families, 146 reference styles, same private snapshot
- 35 families, 262 files, 308 faces, 166.1 MB, 79 substitutes; current
- Ran 106 tests in 155.470s
- OK
- valid: 37 sections
- plan current
- pages and stylesheets: 54, references checked: 443
- RESULT: PASS
- git diff --exit-code c4a99e8 -- system returned 0.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:22:02Z
- Candidate: 72ef111ebdaad9db6794f368ad1703ecbb7a3480
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 30
- Digest: 682a2d78ebacf022

1. **closed.** Incomplete public symbol coverage.
   Class: incomplete-symbol-coverage
   `tools/measure.py:287` enforces exact slot membership and cardinality. `tests/test_private.py:507` and `tests/test_private.py:529` exercise damaged maps. The resolving commit and passing checks are recorded at `docs/reviews/01-pack/D01-T02-s2.md:204`.

2. **closed.** CSV parser exceptions escape the command.
   Class: csv-error-handling
   `tools/measure.py:472` catches `csv.Error`. The oversized-field regression is at `tests/test_private.py:514`. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:205` resolves to the cited commit and test.

3. **closed.** Candidate-specific checkpoint evidence.
   Class: checkpoint-evidence
   `docs/reviews/01-pack/D01-T02-s2.md:120` records all six obligations. `docs/reviews/01-pack/D01-T02-s2.md:189` records the completion candidate's checkpoint results. The implementation record is at `docs/reviews/01-pack/D01-T02-s2.md:206`. I verified identical installed tree IDs across the baseline and both completion and repaired candidates.

4. **closed.** Truncated Adobe Symbol records with an empty final field.
   Class: symbol-field-validation
   `tools/measure.py:293` validates all six fields through the shared parser consumed by `families/sulfur-symbol/source/build_sulfur.py:89`. I reproduced acceptance of 189 intact records and rejection of the empty final width with `ValueError`. The regression and implementation record are at `tests/test_private.py:518` and `docs/reviews/01-pack/D01-T02-s2.md:262`.

5. **P1.** Truncated Webdings Unicode mappings still pass measurement validation.
   Class: dings-point-validation
   Path: An interrupted save truncates the final mapping in `families/tungsten-dings/source/data/webdings.txt:14` from `FF 1F54A` to `FF 1`, leaving every slot number intact.
   Evidence: ran `python3 -B` with the candidate's parser and an in-memory truncation of the real map. It returned `FF 1 223`, accepting all 223 slots despite replacing the final symbol with U+0001. `tools/measure.py:335` checks only whether Python can construct the character. The builder uses that damaged value for drawing selection at `families/tungsten-dings/source/build_dings.py:134`. The malformed-input obligation at `todo/01-pack/TODO-02-family-builds.md:94` remains unmet. The regression at `tests/test_private.py:529` exercises missing rows without exercising partial Unicode fields.

The section contract is unchanged. No existing test was weakened. The new finding concerns the separate Dings and Web mapping parser, so it does not repeat the earlier Adobe CSV finding.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P1
RECURRING: none
RECONCILIATION: gaps

## Writer note: map identity checks

On 72ef111 the new tests showed 33 silent substitutions. A one-digit point, a truncated supplementary point, a different valid point and a surrogate passed in every map in each source directory. An altered but plausible Adobe width passed too. Pinning the public source text addresses the entire class, including altered drawing overrides and both copies. The two Dings builders now use the same map reader as measurement. Both built 871 slots with zero gaps and Sulfur built 190 glyphs. All 106 tests passed in 164.498s. Private readback repeated, pack check was current, the system tree was unchanged and the graph, plan, lint and site checks passed.

## Writer note: public symbol assignments

- Implemented: gap 5, verify the exact public assignments in both copies and reuse the reader in both builders, in 3b348763ca3b898b7abdc20d8f3054cf2a277f03 at tools/measure.py:289; test_truncated_symbol_maps and test_public_slot_coverage -> 33 new mutation cases passed with both symbol builds complete

The reconciliation candidate 3b348763ca3b898b7abdc20d8f3054cf2a277f03 passed the following checks.

- 28 families, 146 reference styles, same private snapshot
- 35 families, 262 files, 308 faces, 166.1 MB, 79 substitutes; current
- Ran 106 tests in 164.498s
- OK
- valid: 37 sections
- plan current
- pages and stylesheets: 54, references checked: 443
- RESULT: PASS
- git diff --exit-code c4a99e8 -- system returned 0.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:27:25Z
- Candidate: 3b348763ca3b898b7abdc20d8f3054cf2a277f03
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 37
- Digest: 6a6e49c27d4f99dc

1. **closed.** Incomplete public symbol coverage.
   Class: incomplete-symbol-coverage
   Exact slot membership and cardinality are enforced at `tools/measure.py:319` and `tools/measure.py:369`. I reproduced the expected counts of 188, 223, 223, 217 and 208. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:204` resolves to `4bfe8784`.

2. **closed.** CSV parser exceptions escape the command.
   Class: csv-error-handling
   `tools/measure.py:499` catches `csv.Error`, and `tests/test_private.py:514` exercises oversized input. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:205` resolves to `4bfe8784`.

3. **closed.** Candidate-specific checkpoint evidence.
   Class: checkpoint-evidence
   `docs/reviews/01-pack/D01-T02-s2.md:120` records all six obligations, `docs/reviews/01-pack/D01-T02-s2.md:189` records the completion checkpoint, and `docs/reviews/01-pack/D01-T02-s2.md:206` supplies the resolving commit and passing results. The section contract and installed tree have identical Git object IDs across all four candidates.

4. **closed.** Truncated Adobe Symbol records with an empty final field.
   Class: symbol-field-validation
   The shared reader at `tools/measure.py:325` validates the pinned source and all six fields. `families/sulfur-symbol/source/build_sulfur.py:89` consumes that reader. The regression at `tests/test_private.py:518` and implementation record at `docs/reviews/01-pack/D01-T02-s2.md:262` establish the repair in `72ef111e`.

5. **closed.** Truncated Webdings Unicode mappings.
   Class: dings-point-validation
   `tools/measure.py:299` verifies exact public assignments before parsing, and `tools/measure.py:359` checks both copies. I reproduced rejection of the truncated final Unicode assignment and acceptance of the intact 223-slot map. The regression at `tests/test_private.py:545` and implementation record at `docs/reviews/01-pack/D01-T02-s2.md:324` resolve to `3b348763`.

6. **P2.** The shared public map reader follows links and can block on special files.
   Class: public-map-file-type
   Path: A maintainer links the duplicate public maps to avoid maintaining two copies, or supplies a linked map through a builder's data directory. The accepted threat model requires link and special-object refusal.
   Evidence: ran `python3 -B` with an open Webdings map exposed through its `/proc/self/fd` symlink. The result was `True 223`. `tools/measure.py:300` reads the path without checking its type or ancestors. The digest validates the resulting content only. A FIFO can also block before validation. The newly checked mirror at `tools/measure.py:359` and both builders at `families/tungsten-dings/source/build_dings.py:106` and `families/rhodium-web/source/build_dings.py:106` inherit this behavior.

7. **P2.** The malformed override regression no longer reaches the overrides.
   Class: override-test-short-circuit
   Path: CI runs the existing command regression after a maintainer changes override validation. Every malformed override case passes even if override validation is removed.
   Evidence: traced `tests/test_private.py:500`, which writes the incomplete map `20 0020` for all three override cases. I reproduced its immediate digest rejection at `tools/measure.py:301`. The call at `tools/measure.py:361` consequently fails before `tools/measure.py:362` reads any override. The test needs intact prerequisite maps in both directories and mutations confined to the override being tested.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P2
RECURRING: none
RECONCILIATION: gaps

## Writer note: file type and override coverage

At 3b34876 four assertions reproduced a linked file, linked map directory, linked reference directory and an attempted FIFO read. Three more showed that the old malformed override fixture failed on the map first. The reader now checks parent directories and the final file with lstat. Both complete fixture trees exercise the three malformed overrides independently, observing the actual final path and recovery. All 42 focused tests passed, both Dings builds filled all 871 slots, Sulfur built 190 glyphs and the snapshot repeated. All 107 tests passed in 156.990s. The pack is current, system unchanged, 37 sections valid, plan current, design lint successful and 443 site references checked.

## Writer note: regular inputs and override tests

- Implemented: gap 6, validate file and parent types before reading any public map or reference, in d1d245556f9e136a42923718a9766269e04e52d0 at tools/measure.py:131; test_safe_public_inputs -> file and parent symlink checks and FIFO regression passed
- Implemented: gap 7, isolate malformed overrides in complete map fixtures for both source directories, in d1d245556f9e136a42923718a9766269e04e52d0 at tests/test_private.py:517; test_bad_slot_map -> six targeted cases and both restored controls passed

The reconciliation candidate d1d245556f9e136a42923718a9766269e04e52d0 passed the following checks.

- 28 families, 146 reference styles, same private snapshot
- 35 families, 262 files, 308 faces, 166.1 MB, 79 substitutes; current
- Ran 107 tests in 156.990s
- OK
- valid: 37 sections
- plan current
- pages and stylesheets: 54, references checked: 443
- RESULT: PASS
- git diff --exit-code c4a99e8 -- system returned 0.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:32:56Z
- Candidate: d1d245556f9e136a42923718a9766269e04e52d0
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 38
- Digest: d32e414a1c2eaf2f

1. **closed.** Incomplete public symbol coverage.
   Class: incomplete-symbol-coverage
   `tools/measure.py:331` enforces exact cardinality and membership. I reproduced all five expected counts. The resolving commit and passing regressions are recorded at `docs/reviews/01-pack/D01-T02-s2.md:204`.

2. **closed.** CSV exceptions escape the command.
   Class: csv-error-handling
   `tools/measure.py:511` catches `csv.Error`. `tests/test_private.py:544` exercises oversized input. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:205` resolves to `4bfe8784`.

3. **closed.** Candidate-specific checkpoint evidence.
   Class: checkpoint-evidence
   `docs/reviews/01-pack/D01-T02-s2.md:120` and `docs/reviews/01-pack/D01-T02-s2.md:189` establish the six obligations and checkpoint results. The implementation record is at `docs/reviews/01-pack/D01-T02-s2.md:206`. I verified identical installed tree IDs across the baseline and reviewed candidates.

4. **closed.** Truncated Adobe Symbol records.
   Class: symbol-field-validation
   `tools/measure.py:337` validates the complete records consumed by `families/sulfur-symbol/source/build_sulfur.py:89`. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:262` resolves to `72ef111e`.

5. **closed.** Truncated Dings and Web Unicode assignments.
   Class: dings-point-validation
   `tools/measure.py:311` verifies the reviewed assignments before parsing. `tools/measure.py:371` checks both copies. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:324` resolves to `3b348763`.

6. **open, P2.** Public input validation still accepts hard links. (recurring: reconciliation 3, reconciliation 4)
   Class: dings-point-validation
   Path: A maintainer uses hard links to share identical public maps between the Tungsten and Rhodium source directories on local Linux storage. Editing either copy then changes both. The accepted contract at `todo/01-pack/TODO-02-family-builds.md:94` requires link refusal.
   Evidence: ran `python3 -B` against `regular_input()` using an existing Linux file with two hard links. It returned `2 True`, confirming acceptance. `tools/measure.py:139` checks regular-file type without checking `st_nlink`. The shared reader at `tools/measure.py:312` consequently accepts such a map when its content matches. I independently confirmed symlink rejection. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:393` and regression at `tests/test_private.py:497` cover symlinks and FIFOs but omit hard links. Require a single link on the final regular file and exercise that refusal.

7. **closed.** Malformed override regression short-circuits.
   Class: dings-point-validation
   `tests/test_private.py:517` creates complete fixtures in both directories, mutates each override independently, verifies the actual failing reader call and restores valid controls. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:394` resolves to `d1d24555`.

The section contract is unchanged. Both latest implementation records are present in the working findings file, and their cited candidate locations resolve. I found no additional regression or weakened test. The read-only review used the supplied full-suite results.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P2
RECURRING: 2
RECONCILIATION: gaps

## Writer note: hard links

At d1d2455 nine assertions reproduced shared public inputs and a linked local reference fixture. The shared check now requires one link for each public file, including both names of a linked pair. Unlinking the alias restores access. The only multi-link reference case is a licensed font directly in the installed Windows directory, read without writing. On this host 66 of the 94 distinct licensed inputs have two links. That directory is outside the repository. The snapshot check continues to require one link. The 43 focused tests passed and the real measurement repeated. Both Dings builds filled 871 slots and Sulfur built 190 glyphs. All 108 tests passed in 186.171s, pack check was current, system unchanged, 37 sections valid, plan current and all 443 site references checked.

## Writer note: public input ownership

- Implemented: gap 6, reject hard links across public inputs and all local fixtures, in 84dc43b38978cabc01c5a9b3252c22184f96fefa at tools/measure.py:132; test_public_hard_links and the real measurement repeat -> nine negative cases passed and all 28 families verified

The reconciliation candidate 84dc43b38978cabc01c5a9b3252c22184f96fefa passed the following checks.

- 28 families, 146 reference styles, same private snapshot
- 35 families, 262 files, 308 faces, 166.1 MB, 79 substitutes; current
- Ran 108 tests in 186.171s
- OK
- valid: 37 sections
- plan current
- pages and stylesheets: 54, references checked: 443
- RESULT: PASS
- git diff --exit-code c4a99e8 -- system returned 0.

## Redesign: dings-point-validation

Mechanism: Replaced separate slot-count and code-point parsing in the builders with one reader shared by both builders and measurement. The reader now establishes ownership of the file before opening it, then verifies the entire reviewed public input before interpreting any assignment. Every parent must be a real directory and the final input a single-link regular file. Both copies and their drawing overrides are checked against the same public digests. This covers damaged but parseable assignments as well as shared or redirected sources. The separate read-only route for installed Windows references never applies to public files.

Regression: tests/test_private.py exercises changed Unicode payloads in every map and mirror in test_truncated_symbol_maps, observes the actual malformed override reads in test_bad_slot_map, rejects linked parents, symlinks and a FIFO in test_safe_public_inputs, and checks both names of hard-linked files as well as recovery in test_public_hard_links. Both full builders and 108 tests passed on 84dc43b.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T00:38:52Z
- Candidate: 84dc43b38978cabc01c5a9b3252c22184f96fefa
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 40
- Digest: c47c73e78608c446

1. **closed.** Incomplete public symbol coverage.  
   Class: incomplete-symbol-coverage  
   `tools/measure.py:337` enforces exact coverage. I reproduced all five expected slot counts. The passing implementation record at `docs/reviews/01-pack/D01-T02-s2.md:204` resolves to `4bfe8784`.

2. **closed.** Malformed CSV error handling.  
   Class: csv-error-handling  
   `tools/measure.py:517` catches CSV parsing errors. `tests/test_private.py:560` exercises damaged inputs. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:205` resolves to `4bfe8784`.

3. **closed.** Candidate-specific checkpoint evidence.  
   Class: checkpoint-evidence  
   `docs/reviews/01-pack/D01-T02-s2.md:120` and `docs/reviews/01-pack/D01-T02-s2.md:189` establish the six obligations and checkpoint results. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:206` resolves to `4bfe8784`. I verified identical TODO and installed-tree Git object IDs across all three specified candidates.

4. **closed.** Truncated Adobe Symbol records.  
   Class: symbol-field-validation  
   `tools/measure.py:343` validates complete records through the shared parser consumed at `families/sulfur-symbol/source/build_sulfur.py:89`. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:262` resolves to `72ef111e`.

5. **closed.** Truncated Webdings Unicode assignments.  
   Class: dings-point-validation  
   `tools/measure.py:317` verifies exact public assignments before parsing. `tests/test_private.py:581` exercises mutations in both copies. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:324` resolves to `3b348763`.

6. **closed.** Shared public inputs and special files.  
   Class: dings-point-validation  
   `tools/measure.py:132` rejects linked public inputs, unsafe parents and special objects. `tests/test_private.py:497` and `tests/test_private.py:518` cover these cases. The implementation records at `docs/reviews/01-pack/D01-T02-s2.md:393` and `docs/reviews/01-pack/D01-T02-s2.md:464` resolve to `d1d24555` and `84dc43b3`.

7. **closed.** Malformed override regression short-circuit.  
   Class: dings-point-validation  
   `tests/test_private.py:538` supplies complete fixtures and `tests/test_private.py:556` verifies the actual failing input. The implementation record at `docs/reviews/01-pack/D01-T02-s2.md:394` resolves to `d1d24555`.

8. **P1.** Installed Windows references receive an unauthorized link-refusal exception.  
   Class: installed-reference-link-exemption  
   Path: The normal licensed WSL measurement workflow reads installed Windows fonts with multiple hard links.  
   Evidence: ran `python3 -B` against the actual inventory and `regular_input(path, reference=True)`. Of 94 distinct references, 66 had two links and all 66 were accepted. `tools/measure.py:145` explicitly exempts that directory, and `tools/measure.py:152` enables the exemption. `docs/private-metrics.md:11` documents this narrower behaviour. The fixed contract at `todo/01-pack/TODO-02-family-builds.md:94` requires link refusal without granting this exception. The real checkpoint consequently depends on behaviour the accepted contract prohibits. Resolving that conflict requires an explicit contract decision or compliant reference inputs.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: clean
HIGHEST: P1
RECURRING: none
RECONCILIATION: gaps
