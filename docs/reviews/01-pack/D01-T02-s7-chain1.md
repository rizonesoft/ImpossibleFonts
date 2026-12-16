# D01 T02 §7 Width claims proved against the originals

## Plan self-check:

1. Compare every direct style, then change one Argon advance and demand exit 1. Include partial and unchanged-count cases.
2. Refuse invalid or missing data and test lock contention, deletion failure and clean retries.
3. Keep all dependent checks ahead of retirement and require explicit selection for deletion.
4. Exercise both command entry points and the publication check with open fixtures.
5. Verified inventory, symbol slot reader, selection and compare_family against the working tree.
6. Preserve public recipe independence, existing references and the installed pack.
7. Reject bad coverage, malformed inventory and stale claims. Distinguish borrowed and null references.
8. Use the private directory lock throughout selection and retirement and retain the rebuild lock.
9. Check both caller versions and keep the private evaluation on licensed WSL.
10. Reuse restrictive installed-file, private storage and public file checks.
11. The checklist covers measurement, line metrics, report, corrected claims, builds and retirement.
12. No automatic report overwrite. Check generated output and verify storage failure and recovery with fixtures.
13. Model trusted local operation, external inputs, special files, concurrent lock users and private data.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T15:22:22Z
- Candidate: be431cc873c2d8e9de8a16476e761774e38d329a
- Effort: medium
- Lenses: plan
- Lines: 16
- Digest: 3de449e05872ebe4

1. **P1.** Website fonts can escape the width audit. §7 lines 355, 359, 368 and 372. Path: a generator changes a WOFF2 advance while its desktop counterpart remains correct, and both staged and published web files contain the change. Evidence: traced `tools/measure.py:480-481` inventories only TTFs, `tools/rebuild.py:430-446` compares staged files against publication, and `tools/site.py:220-224` copies published WOFF2s into both specimens. Require independent desktop-to-web layout verification for every measured style, including variable defaults and filename aliases. Test a web-only mutation shared by staging and publication.

2. **P1.** Retirement can precede successful dependent verification. §7 lines 357, 359 and 373. Path: an operator invokes retirement after a failed or interrupted rebuild, or another rebuild starts between verification and deletion. Evidence: traced `tools/rebuild.py:769-785` holds the rebuild lock across the batch, while `tools/measure.py:546-564` releases the private lock after each selection. The retirement acceptance criterion checks ownership and digest without establishing successful verification of that selection. Specify the retirement command, how it establishes successful dependent checks against the same selection, and coordination with both locks. Prove failed, interrupted and competing runs preserve the snapshot.

3. **P1.** Published substitution instructions can retain false width promises. §7 lines 361, 366 and 371. Path: users download or install the substitution files after the catalogue and specimens are corrected. Evidence: traced `substitution/impossible-os-font-substitutes.reg:7-10` promises identical line breaks, `substitution/45-impossible-os-fonts.conf:18-42` carries independent claims, and `tools/pack.py:341-344` includes the registry file in the generated pack. Require correction and regression checks for both substitution sources, their embedded website copies and the regenerated pack. Account for the resulting `system/` tree identity change while verifying unchanged substitution mappings.

4. **P2.** The publication test can pass with contradictory visible claims. §7 lines 359, 361 and 371. Path: a later specimen regeneration or index edit restores an unsupported exactness, line-spacing or wrapping claim while the structured catalogue remains correct. Evidence: traced `site/index.html:106,122,435,633` contains independent claims, `README.md:23` promises preserved line breaks, and `tools/site.py:169-176` validates version labels. Require stale-claim mutations in the README, family guides, generator output, index and both specimen destinations. Verify the advertised family total and direct-style qualifications against the ledger.

5. **P2.** Retirement recovery lacks a defined post-deletion state. §7 lines 357, 359 and 373. Path: deletion succeeds but directory synchronization fails or the process is interrupted before reporting success. Evidence: traced `tools/measure.py:253-265` supplies the directory descriptor and lock, while `tools/measure.py:557-559` treats an absent selection as an error. Specify durable deletion, the response to an already absent selection, and retry behavior after unlink but before confirmed synchronization. Exercise both sides of deletion and verify unrelated snapshots survive.

6. **P2.** The standalone checkpoint can pass for the wrong failure. §7 lines 365, 368-370 and 376. Path: the Argon mutation triggers an unrelated font-reading, selection or ledger error and returns the expected exit code without detecting the advance discrepancy. Evidence: traced `tools/measure.py:534-561` has independent selection and validation failures, and §7 line 376 checks only exit status. Require a known-good baseline, a valid isolated mutation, the affected style and expected aggregate discrepancy, unchanged control rows, and successful restoration. Include known-answer assertions for the maximum em difference and each vertical equality indicator.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## Writer note: plan corrections

- Planned: gap 1, bind both formats including default instances and alternate filenames.
- Planned: gap 2, couple retirement to full verification of the same selection under the rebuild lock.
- Planned: gap 3, include substitution files, embedded instructions and a release with equivalent mappings.
- Planned: gap 4, test visible claim drift on all publication surfaces.
- Planned: gap 5, make uncertain deletion recoverable and verify idempotence.
- Planned: gap 6, prove known deltas and unchanged controls through a reversible checkpoint.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T16:02:36Z
- Candidate: e4f6c305f1843d2a489cb1f15ad22c89c97482d7
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 28
- Digest: 218d381c2c2755ef

## adversarial: needs-attention

1. **P1.** FontTools warnings expose raw reference advances. `tools/measure.py:216`, `tools/widths.py:206-213`. The exception handler redacts failures, but FontTools writes diagnostics directly to stderr before the handler runs. Path: A malformed external reference font contains an unusually large advance. Evidence: ran `python3 -B` with an in-memory Argon reference fixture, changed its first hmtx advance to 40001 and invoked `widths.main([])` through the real reference reader. Stderr contained `Glyph '.notdef' has a huge advance width (40001)` before the generic failure message. The retirement command uses the same reader.

## integration: needs-attention

2. **P1.** Equal-width glyph substitutions escape desktop and web comparison. `tools/widths.py:29-44`, `tools/widths.py:89-95`. The layout representation discards glyph assignments and retains only advances indexed by character. Path: A web conversion or font rebuild assigns two equal-width characters to the wrong glyphs, and the staged and published copies share that defect. Evidence: ran `python3 -B` with an in-memory swap of the A and B Unicode mappings in Cobalt Mono Regular WOFF2. `check_public()` passed despite the reversed glyphs. The standalone audit and retirement audit use the same representation.

## source-defect: needs-attention

3. **P2.** Copper still promises reflow-free switching between weights. `families/copper/docs/README.md:23-25`. The guide also supplies comparison counts for Light and Light Italic at lines 58-59, although `docs/widths.md:210-211` classifies both as unpaired. Path: A reader follows the published guidance and switches an existing document between Regular and Light. Evidence: ran `python3 -B` using `widths.layout()` and `widths.compare()` on the shipped Copper desktop fonts. Regular and Light differ on nine shared advances. Italic and Light Italic differ on seventeen. The claimed layout guarantee contradicts both the font data and the section contract.

## consistency: approve

## quality: needs-attention

4. **P2.** The specimen mutation test misses incorrect measured counts. `tests/test_widths.py:249-281`. The test appends the same forbidden sentence to each input. It never establishes that the actual numeric claim agrees with the ledger. Path: An editor or specimen generator publishes a stale count consistently across the source and both specimen copies. Evidence: ran `python3 -B` with `Path.read_text` patched in memory to replace Argon's `2,571` with `9,999` in all three HTML files. `Claims.test_visible_claims` returned `OK`. The catalogue test at lines 197-247 does not inspect those specimen counts.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: Round 1 repairs

1. The restricted reader now prevents FontTools logs and Python warnings from forwarding private values. The malformed open font regression previously exposed the test advance through the logger. It now passes.
2. Public fingerprints now include the character to glyph assignments. Swapping Cobalt Mono A and B preserves their widths and now changes the digest. All 28 desktop and web sets agreed. Only digest lines changed in the ledger.
3. Copper now reports comparisons for four styles, removes two unpaired claims and explains the differences between its own weights. Both specimen copies and the generator agree. Chromium checked both at 360 and 1280 pixels.
4. Numeric tests derive the comparison counts from ledger rows, check the generators and both specimen destinations and exercise changed counts in each. Argon checks the introductory statement and the fact panel independently.

The final licensed batch rebuilt all 35 families, reproduced the ledger byte for byte and reported `verified selection retired`. The retry reported `selection already absent, synced directory, no rebuild`. The 206 tests, site, pack, design lint and 443 references passed. Two existing open Fluent post table padding diagnostics remain.

## Done-when check:

- Candidate: fd3f8a315dd481a72db44aae7a6b14e3d3bd7b5d
1. [PASS] Compare every shared character of every style -> tools/widths.py exited 0 with the exact ledger covering 145 direct, one borrowed and 67 unpaired styles. Separate desktop and web mutations failed, restoration passed.
2. [PASS] Compare ascent, descent and line gap -> nine independent indicators per compared row, with open known answers for each field. Thallium differs in both Windows fields.
3. [PASS] Write the counts -> docs/widths.md records the date and all 28 family versions. The standalone report matched byte for byte.
4. [PASS] Correct each claim -> tests/test_widths.py verified the 11 direct matches, 17 partial results, 7 exclusions and public wording. Site and pack checks passed. Chromium verified both specimen copies and the index at both sizes.
5. [PASS] Run the public checks -> all 35 builds and 35 individual comparisons passed. Matching mutations in the staged and published copies failed for Argon and Carbon.
6. [PASS] Retire owned private measurements -> open fixture tests exercise selection, lock contention, interrupted operations, failed build and audit, removal failure, uncertain sync and retry while preserving unrelated files. The full licensed batch matched all 35 families and retired the verified selection. Retry confirmed absence without rebuilding.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T16:27:55Z
- Candidate: fd3f8a315dd481a72db44aae7a6b14e3d3bd7b5d
- Effort: low
- Lenses: plan-delivery, record
- Lines: 24
- Digest: 96ca2708c9ad8249

## Part 1. Completeness

1. **present** Direct desktop and web width comparisons, including variable defaults, aliases and symbol slots. `tools/widths.py:28-98`, `tests/test_widths.py:26-91`.
2. **present** Nine independent line equality indicators and exact fractional advance comparisons. `tools/widths.py:47-57`, `tests/test_widths.py:45-54`.
3. **present** Dated, versioned ledger. Independent recount confirmed 145 direct, one borrowed and 67 unpaired styles. `docs/widths.md`, `tests/test_widths.py:225-275`.
4. **present** Catalogue classifications, corrected claims, specimen generators and both published copies. `tests/test_widths.py:225-359`, `docs/reviews/01-pack/D01-T02-s7.md:96-103`.
5. **present** Public rebuild enforcement, including identical mutations in staged and published files. `tools/rebuild.py:640-649`, `tests/test_widths.py:180-221`.
6. **present** Verified retirement, lock contention, interruption, storage failure and retry coverage. `tools/measure.py:559-632`, `tests/test_widths.py:122-178,363-399`.
7. **present** Argon mutation checkpoint, unchanged controls and restoration evidence. `docs/rebuild.md:228`, commit `e4f6c30`.
8. **present** Substitution preservation and generated pack identity. The comparison against `v2.008` changes registry comments alone. Release remains a post-stamp operation under the established workflow.
9. **present** Licensed rebuild, audit and retirement evidence. `docs/reviews/01-pack/D01-T02-s7.md:103`. I reviewed the recorded results without rerunning the licensed operation.

## Part 2. Excellence

The comparison baseline is the previous `v2.008` pack and its existing measurement workflow. No additional shortfall was established under the scheduled plan-delivery and record lenses. Competitive performance and accessibility were outside this pass.

## Gap list

None.

LENS plan-delivery: clean  
LENS record: clean  
HIGHEST: none  
COMPLETION: complete
