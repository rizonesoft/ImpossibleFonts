# D02 T02 §2 Greek and Cyrillic in Calcium

## Plan self-check:

1. Independently enumerate the six requested alphabets, check each style in desktop, web and pack, and demonstrate rejection of the previous four fonts. Inspect original public documentation separately from private measurements.
2. Refuse missing measurements or invalid donors. Keep private values and selection out of logs and publication. Isolate build, test failure and recovery.
3. Establish exact supported letters including diaeresis, tonos, final sigma, Ukrainian apostrophe, Macedonian accents and Bulgarian I grave. Distinguish public code pages from actual tested widths.
4. Confirm the tools/widths.py audit, tools/sans.py entry point and four Cambria direct pairings. Check metrics and mandatory publication fields.
5. Reuse pinned OFL upright and italic Source Serif 4 under families/silicon/source/base. Verify donor coverage, attribution, licence and regional forms. Match size, weight, contrast and slant with Calcium.
6. Preserve 624 existing mappings, all old widths, line metrics, figures, legacy layout features and substitution names. Recheck both old and new texts.
7. Shape NFC and NFD, representative kerning and locl pairs in each language. Refuse missing glyphs, clipped accents, paint collisions, lost marks and mutated widths.
8. Stage complete outputs before promotion. Use transactional publication, competing writer checks and interrupted recovery tests for changed paths.
9. Use licensed measurements on WSL and public fixtures in Linux CI. Inspect at 9 through 16 px and large in each style. Keep evidence under docs/reviews.
10. Verify input pins and path safety. Exclude proprietary outlines and private data from every output including comparison proof.
11. Clarify the five checklist items against actual paths, public sources, scoped typography and negative tests. Include the native reader limitation in docs and specimen.
12. Refresh WOFF2, catalogue, licences, both specimens, quality reports, site and system. Run isolated build, width, pack, site, tests, OTS and visual gates, then release after green stamp.
13. Add the missing threat model with host, runtime, trusted data, files, concurrency and recovery before building.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-19T04:37:39Z
- Candidate: 22da7bdba2ca00c4c11c3ee1113f45bcc00a9fe3
- Effort: medium
- Lenses: plan
- Lines: 22
- Digest: 6dc89c1b15e41bc1

1. **P1.** The isolated recipe cannot access the donor. Section lines 101, 106 and 110 must register both Source Serif 4 inputs for Calcium, stage their verified bytes and test refusal of missing or altered donors. **Path:** A clean Calcium rebuild on WSL or Linux CI. **Evidence:** traced `pack/bases.json:108-133`, `tools/rebuild.py:679-717` and `tools/sans.py:94-106`. Calcium receives four Caladea inputs. Silicon's separate pins never enter its isolated workspace.

2. **P1.** Regional forms can change document widths unnoticed. Section lines 110-112 must verify the finished Calcium fonts with HarfBuzz, with `locl` enabled and disabled for Bulgarian, Serbian and Macedonian, including italic forms, expected substitutions, ink, advances and kerning. Require localized forms to preserve their default advances. **Path:** Word shapes a Bulgarian or Serbian paragraph using localized glyphs. **Evidence:** traced `tools/widths.py:213-227` and `todo/02-fonts/TODO-01-system-fonts.md:246-248`. The scalar width comparison cannot establish the advances of substituted glyphs. Checking the donor alone cannot prove the finished fonts retain them.

3. **P1.** Windows character-set metadata can remain Latin-only. Section lines 106 and 110 must update and verify the OS/2 Unicode ranges and applicable Greek and Cyrillic code-page flags in every output without advertising unsupported coverage. **Path:** A Windows application selects a font by character set. **Evidence:** ran `python3` with `fontTools.ttLib.TTFont` over all four Calcium desktop faces. Every face reports `ulCodePageRange1=0x20000093`, with Greek and Cyrillic bits clear. `families/calcium/source/build_calcium_1100.py:392-404` recalculates average width but does not update those flags.

4. **P1.** Publication recovery lacks an enforceable acceptance test. Section lines 99, 107 and 113 must specify the publication owner and exercise interruption, disk exhaustion and competing edits between promotions of family fonts, specimens, catalogue, reports and generated pack. Verify complete read-back, preservation of edits and successful retry from each failure. **Path:** A disk fills after publishing the family but before replacing the site or pack. **Evidence:** traced `AGENTS.md:12-14`, `families/calcium/source/README.md:7-9` and `tools/pack.py:396-412`. The existing pack recovery covers its own exchange. A single failed-publication test could pass while leaving the other outputs inconsistent.

5. **P2.** The alphabet inventory is ambiguous. Section lines 105 and 110 must include Belarusian explicitly, enumerate the required punctuation and apostrophe scalars, and compare independent expected sets against every output. **Path:** A builder derives the inventory from the five named Cyrillic languages and omits Belarusian Ў and ў or substitutes other letters to reach 96. **Evidence:** traced `tools/widths.py:147-155`, which requires Ў and its lowercase counterpart, and `todo/02-fonts/TODO-01-system-fonts.md:104`, which specifies the four Greek punctuation and accent characters.

6. **P2.** The specimen and collection can retain obsolete claims. Section lines 109 and 113 must update the specimen generator, collection open points and donor attribution, then verify the rendered character count, actual alphabet samples and absence of obsolete fallback claims in both copies. **Path:** A reader opens the regenerated specimen or collection guide after upgrading. **Evidence:** traced `families/calcium/source/gen.py:10-21` and `docs/collection/README.md:24,97`. The generator hardcodes 624 characters and the collection explicitly says Calcium lacks both scripts.

7. **P2.** The checkpoint does not define a reproducible negative control. Section lines 105 and 116 must identify an immutable source for the four previous fonts, require the same coverage assertions against old and new outputs, and fail on missing fixtures or zero executed cases. **Path:** CI runs after the tracked 1.100 fonts have been replaced. **Evidence:** ran `python3 -m unittest discover -s tests -p test_calcium.py` at the candidate and observed `Ran 0 tests` and `NO TESTS RAN`. The section names no retained baseline or retrieval mechanism.

8. **P2.** Private measurement retirement is missing. Section lines 107 and 116 must require the final all-family verification and retirement after the last private consumer, including confirmation that failed verification retains the selection for retry. **Path:** The licensed Windows operator completes the Calcium audit and isolated rebuild. **Evidence:** traced `docs/private-metrics.md:17,23-32`. Both prescribed standalone checks retain the private snapshot. The governing retirement command is `command -p python3 -I tools/rebuild.py --all --retire`.

9. **P2.** Installed-pack acceptance has no executable boundary. Section lines 107 and 116 must distinguish generated-pack verification from actual Windows installation, explicitly assign Windows proof to §7, and require the released pack identity and adoption evidence if release is part of §2. **Path:** A maintainer completes §2 with a locally valid pack that has never been installed or imported. **Evidence:** traced `todo/02-fonts/TODO-02-document-fonts.md:201-221`, `AGENTS.md:16-17` and `docs/specs/2026-12-15-font-system-design.md:84-90`. The Windows installation checker is created later, and `pack.py check` cannot prove adoption.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 2 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 3 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 4 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 5 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 6 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 7 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 8 in f14c585069e67542721f22059c9c1d93423517ec
- Planned: gap 9 in f14c585069e67542721f22059c9c1d93423517ec

## Implementation evidence

- Four digest-checked 1.100 fonts fail the missing-script assertion. All four desktop and web pairs pass with 794 mappings, 624 retained advances, 69 monotonic Greek letters, 96 Cyrillic letters and five punctuation and spacing characters. Direct comparison found 781 matches in Regular and 771 in each remaining style. Tests perturb every new letter by one unit.
- Inspected all glyphs and [Regular](calcium/Regular.png), [Bold](calcium/Bold.png), [Italic](calcium/Italic.png) and [Bold Italic](calcium/BoldItalic.png) at 9 through 16 and 40 px. Regional alternates appear with the expected language tags. At small sizes accents lose fine detail. Chromium rendered both specimens with seven language samples and the native-reader limitation. Native readers, Windows application layout, Core Text and printing remain untested.
- Staged the family, guide, licence, specimen, site, reports, catalogue and generated pack. Published 42 files through tools/molybdenum.py with the root locked and compared every byte after publication. The recovery test exercises disk exhaustion across eight layers, interruption, preservation of a competing edit, rollback and retry.
- The initial comparison against the old release rejected the changed fonts and left the measurement selection usable. The final isolated rebuild matched all 35 families and confirmed selection retirement. The public serif fixture passed with an independent change of 11 units plus each style index.
- All six quality shards passed on the same inputs, covering 66 groups and containers. The host memory monitor terminated earlier Neodymium workers. Running the last two shards sequentially succeeded. Calcium passes OTS in every style and retains only the documented nested-component and line-metric findings.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-19T12:13:42Z
- Candidate: c1d2eda0df26d450b3877f297fbde068d5aaefc3
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: b24fd6202f6df8d0

## adversarial: needs-attention

1. **P1.** Specimen regeneration follows linked inputs and overwrites linked destinations. **Path:** A maintainer runs the documented regeneration command with a linked specimen font or `index.html` in the checkout. **Evidence:** traced `families/calcium/source/README.md:9` through `families/calcium/source/gen.py:45-46,62,73`. The generator opens fonts directly and calls `write_text()` on the destination without checking its identity. Replacing `specimen/index.html` with a symlink to another writable file causes regeneration to overwrite that file. A full disk can also leave the existing specimen truncated.

2. **P2.** Donor verification and staging reopen a mutable pathname. **Path:** Another process replaces a Silicon donor while Calcium is rebuilding from the shared checkout. **Evidence:** traced `tools/rebuild.py:229-235,318-321,652-663,704-711`. Verification checks the pathname and subsequently opens it. Staging then opens it again through `shutil.copyfile`. Replacing the verified donor with a symlink to identical bytes before copying passes the destination digest check despite the explicit requirement to reject linked and changing inputs.

## integration: needs-attention

3. **P1.** Cyrillic shaping disables existing figure and punctuation features. **Path:** A document contains Cyrillic text followed by figures, fractions or parentheses in the same shaping run. **Evidence:** ran `PYTHONPATH=tests python3 -B` using `test_calcium.shape` and `shaper` against all eight published fonts. Shaping `А123/45()` in Russian and `Б123/45()` in Bulgarian produced identical results with each of `frac`, `pnum`, `case` and `sups` enabled or disabled. All four features changed the equivalent Greek run. The previous Regular fixture also applied them to the Cyrillic-prefixed run. `families/calcium/source/alphabets.py:49-68,154` creates a Cyrillic GSUB script without a default language system and gives its regional language systems only `locl`. This displaces the existing `DFLT` features. The English-only preservation assertion at `tests/test_calcium.py:86-88` misses the regression.

## source-defect: needs-attention

4. **P2.** The recipe silently substitutes donor advances when required measurements are missing. **Path:** A licensed measurement selection lacks a required Greek or Cyrillic character, or a public rebuild fixture omits it. **Evidence:** traced `families/calcium/source/alphabets.py:113-114`. Removing a required entry from `ref["widths"]` selects a scaled donor advance instead of rejecting the incomplete input. The separate audit at `tools/widths.py:140-158` can detect missing letters later, but the recipe itself can produce unverified advances. This conflicts with the direct-measurement requirement in `todo/02-fonts/TODO-02-document-fonts.md:125`.

## consistency: needs-attention

5. **P2.** Calcium has no reproducible publication and recovery entry point. **Path:** A maintainer needs to recover an interrupted Calcium publication or repeat the documented release procedure. **Evidence:** traced `families/calcium/source/README.md:7-9`, `tools/molybdenum.py:17-28,117,157` and `tests/test_calcium.py:158-172`. The documented rebuild compares outputs, and specimen regeneration writes separately. The shared publisher defaults to Molybdenum's journal and inventory. Searching the Python sources for `calcium-recovery` finds only the eight-path test fixture. The claimed 42-file publication has no checked-in equivalent inventory or recovery invocation. The generic recovery function requires that information to recover the correct files safely.

## quality: needs-attention

6. **P2.** Regional shaping assertions accept the wrong localized letters. **Path:** A donor mapping or recipe change assigns the wrong regional outline while retaining the expected advance. **Evidence:** ran `PYTHONPATH=tests python3 -B`, loaded Calcium Regular, exchanged the Bulgarian localized outlines for И and Л in memory, then called `Calcium.coverage()` and `Calcium.shaping()`. Both passed, printing `swapped Bulgarian outlines passed`. `tests/test_calcium.py:93-105` checks that an alternate differs from its default and contains ink. It never establishes that the alternate represents the correct donor letter. The required expected-shape verification at `todo/02-fonts/TODO-02-document-fonts.md:108` remains unfulfilled.

7. **P2.** The regional kerning assertion never exercises a localized glyph. **Path:** Regional kerning generation breaks while default Cyrillic kerning continues to work. **Evidence:** traced `tests/test_calcium.py:90-107` and `families/calcium/source/alphabets.py:158-175`. Every Cyrillic language uses `ТА`, neither letter belonging to any of the asserted regional substitution sets. Removing the regional pair-generation passes leaves this assertion satisfied. Each language needs a pair containing an actual localized glyph with a known adjustment.

8. **P2.** Missing and damaged donor tests stop before staging. **Path:** CI validates Calcium after a change to the rebuild transfer or destination handling. **Evidence:** traced `tests/test_calcium.py:129-149` against `tools/rebuild.py:704-711`. All three test cases call `rebuild.base()` directly. None invokes `stage()` or the family rebuild. A broken transfer or omitted donor staging operation is therefore invisible to these cases, contrary to `todo/02-fonts/TODO-02-document-fonts.md:107`.

9. **P2.** The recovery test cannot establish complete Calcium publication. **Path:** A release updates the font, web copies, licences, reports and generated pack together. **Evidence:** traced `tests/test_calcium.py:158-202`. The test supplies eight synthetic paths containing identical placeholder bytes. It excludes the remaining styles, WOFF2 files, donor licences, shared site assets and other changed outputs. Omitting any of those files from the actual publication leaves this test green. It also never takes the production writer lock.

10. **P3.** The private-audit regression exercises only Regular. `tests/test_calcium.py:113-127` loads one face and perturbs a copy of its own layout. A style-specific audit regression in Bold, Italic or Bold Italic is outside this test's coverage.

## optimization: approve

No measured performance-target violation established.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: round 1

1. The specimen generator locks the checkout, reads regular single-link inputs, checks them again during publication and replaces the old specimen through the recovery journal. The regression links each input and the target in turn.
2. The rebuild tool records local input identity before verification and stages through an open descriptor with identity and change-time checks. The regression replaces a verified donor with a link to identical bytes.
3. New script and language systems inherit default features and combine existing positioning lookups with the new ones. All eight files now preserve mixed Greek and Cyrillic figure, fraction, superscript and punctuation shaping. The mixed tests failed on all eight before the fix.
4. Missing any of the 170 direct measurements now fails at recipe entry. The serif fixture supplies the Ukrainian apostrophe too.
5. tools/calcium.py publishes and recovers the 42 paths documented in the source guide. The reviewed inventory covers all files including shared reports. Used this command to promote the rebuilt family after the shaping correction.
6. The test compares the language and letter keyed coordinates, contour endpoints and point types of every alternate with a digest of the inspected regional outlines. Swapping Bulgarian И and Л now fails.
7. Bulgarian АИ and Serbian and Macedonian Аб exercise both localization and kerning in every style.
8. Both donors go through the real family rebuild up to comparison for missing, damaged, linked and intact inputs. Staged bytes must match.
9. The recovery test now uses the production writer lock, all 42 paths and real candidate bytes. It rejects an unreviewed web font, tests disk exhaustion at eight points and preserves an edit after interruption.
10. All four style audits now reject a one-unit error on every letter.

The nine Calcium tests, 375 repository tests, both public serif variations, 144 browser combinations, 35 isolated rebuilds and affected quality shard passed. All measurements were retired after verification.

## Done-when check:

- Candidate: 40d2f3a2f5713b5af90bcfddecff509b9d40fd72
1. [PASS] Public script inventory -> families/calcium/docs/README.md links Microsoft and both Unicode code pages and distinguishes the letter lists and limits. Removed the obsolete fallback advice.
2. [PASS] Greek and Cyrillic -> test_calcium rejects all four 1.100 controls. The eight TTF and WOFF2 files carry 69 Greek letters, 96 Cyrillic letters, four Greek punctuation and spacing marks and U+02BC. HarfBuzz selects reviewed regional outlines.
3. [PASS] Widths -> the direct audit for four styles reports 781 or 771 shared advances with zero differences. All 624 prior advances, nine line fields and mixed-run features survive. Each one-unit script perturbation fails.
4. [PASS] Accents and kerning -> NFC and NFD shape alike, glyphs fit the Windows box, localized pairs adjust and the four sheets cover 9 through 16 and 40 px.
5. [PASS] Publication -> both Chromium captures show the native-reader limitation and seven language samples. All 42 paths verified. Recovery, competing edits, disk exhaustion, interruption, licences, isolated rebuilds and 144 browser combinations passed.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-19T13:33:00Z
- Candidate: 40d2f3a2f5713b5af90bcfddecff509b9d40fd72
- Effort: low
- Lenses: plan-delivery, record
- Lines: 50
- Digest: 3c0867deff5e5416

## Part 1. Completeness

1. **present**. Public coverage scope, code-page references, Belarusian and documented exclusions. `families/calcium/docs/README.md:186-192`.
2. **present**. Four digest-checked historical fonts and specific negative coverage assertions. `tests/test_calcium.py:55-63`.
3. **present**. Independent inventory of 69 Greek letters, 96 Cyrillic letters and five additional characters across eight outputs. `tests/test_calcium.py:17-21,42-85`.
4. **present**. Preservation of existing mappings, advances, line metrics and mixed-script figure features. `tests/test_calcium.py:70-98`.
5. **present**. Regional shaping, localized outline digests, equal advances and actual kerning adjustments. `tests/test_calcium.py:99-130`.
6. **missing-in-scope**. Accent placement lacks an independent regression assertion. NFC/NFD equivalence and clipping checks can pass when an accent is misplaced within the line box. `tests/test_calcium.py:46-51,104-118`.
7. **missing-in-scope**. OS/2 tests establish the required positive flags but do not establish preservation of prior flags or rejection of unsupported script claims. `tests/test_calcium.py:52-53`.
8. **present**. Direct private comparisons, missing-measurement rejection and one-unit perturbations. `docs/widths.md:63-88`, `tests/test_calcium.py:132-158`.
9. **present**. Donor provenance, damaged and missing inputs, linked replacements and staged-byte verification. `tests/test_calcium.py:160-201`.
10. **present**. Specimen regeneration, attribution, native-reader disclosure and seven language samples. `tests/test_calcium.py:203-228,299-317`, `docs/reviews/02-fonts/D02-T02-s2.md:66`.
11. **missing-in-scope**. Publication permits unchanged shared files whose bytes disagree with the reviewed inventory. The recovery test generates a replacement proof and checks the committed digests only for Calcium-named paths. `tools/calcium.py:51-68`, `tests/test_calcium.py:238-251`.
12. **present**. Writer exclusion, disk exhaustion, interruption, competing edits, rollback and retry. `tests/test_calcium.py:260-297`.
13. **present**. Failed verification retaining the measurement selection and subsequent retirement are recorded in `docs/reviews/02-fonts/D02-T02-s2.md:68,138`.
14. **present**. Quality, browser and isolated rebuild results are recorded against the implementation and corrective commits. `docs/reviews/02-fonts/D02-T02-s2.md:65-69,125-138`.
15. **present**. Windows installation and adoption are explicitly assigned to §7 and the post-stamp release process. `todo/02-fonts/TODO-02-document-fonts.md:115`.

Application controls, shortcuts, settings and dialogs are outside this font-file section's declared surface.

## Part 2. Excellence

**Comparator:** Microsoft Cambria, the original document font, and Source Serif 4, the open donor for regional forms.

1. **in-scope**. Accent placement assurance falls short of demonstrating equivalent typographic quality. Target independent placement checks for every accented letter across all eight outputs, including a deliberately displaced accent that fails verification.
2. **in-scope**. Publication assurance falls short of a fully verified release inventory. Target zero accepted discrepancies across all 42 reviewed files, including unchanged shared files.

Native-reader assessment and actual Windows application layout remain explicitly disclosed limitations. The scheduled lenses provide no basis for claiming superiority on either.

## Gap list

1. **P2.** Accent placement can regress without failing the required tests. `missing-in-scope`, `in-scope`.  
   Class: accent-placement-oracle  
   Path: A subsequent donor fitting or spacing change shifts an accent horizontally while preserving its advance and vertical bounds.  
   Evidence: traced `tests/test_calcium.py:46-51,104-118`. Both normalization forms can resolve to the same incorrectly positioned glyph. The outline digest covers localized alternatives only.
2. **P2.** Coverage metadata tests omit preservation and unsupported-script checks. `missing-in-scope`.  
   Class: script-flag-validation  
   Path: A rebuild changes Unicode ranges or inherited code-page flags while retaining Greek and Cyrillic bits.  
   Evidence: traced `families/calcium/source/alphabets.py:184-185` and `tests/test_calcium.py:52-53`. The assertions accept additional unsupported bits and lost historical bits, contrary to acceptance case 3.
3. **P1.** Publication accepts stale shared outputs despite the reviewed inventory. `missing-in-scope`, `in-scope`.  
   Class: shared-publication-proof  
   Path: A maintainer stages new fonts while inadvertently retaining the prior shared catalogue, manifest or width report.  
   Evidence: traced `tools/calcium.py:55-68`. A digest mismatch passes when prior and staged bytes agree and the path lacks `calcium`. Read-back then compares against that same stale stage. `tests/test_calcium.py:248-251` substitutes a freshly calculated proof and excludes shared paths from committed-digest assertions. The current 42 files independently matched their recorded hashes, but the publisher does not enforce that invariant.

The review was read-only. I inspected the pinned diff and verified the publication hashes. I did not rerun the private Windows audit or full build. The working-tree review document contains an additional uncommitted done-when record, which I excluded from candidate evidence.

LENS plan-delivery: findings
LENS record: clean
HIGHEST: P1
COMPLETION: gaps

- Implemented: gap 1, compare all 34 accented letters with inspected contour bounds per style, in ee6f92966fd9efb7d7e215420b1340db945068f8 at tests/test_calcium.py:56; test_calcium -> 10 passed including shifted accent detection
- Implemented: gap 2, require exact inherited and new script flags, in ee6f92966fd9efb7d7e215420b1340db945068f8 at tests/test_calcium.py:72; test_calcium -> 10 passed including unsupported and missing flag detection
- Implemented: gap 3, require all shared file digests even when unchanged, in ee6f92966fd9efb7d7e215420b1340db945068f8 at tools/calcium.py:58; test_publication -> passed including 42 files and 3 stale shared file checks

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-19T13:47:04Z
- Candidate: ee6f92966fd9efb7d7e215420b1340db945068f8
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 21
- Digest: d1c5d7427ecc0261

1. **closed.** Accent placement now has an independent regression check.  
   Class: accent-placement-oracle  
   `tests/test_calcium.py:56` compares contour bounds for all 34 accented letters across eight outputs. The deliberate displacement at `tests/test_calcium.py:77` is detected. The focused tests passed. Writer evidence at `docs/reviews/02-fonts/D02-T02-s2.md:211`.

2. **closed.** Script flags now preserve historical support and reject unsupported additions.  
   Class: script-flag-validation  
   `tests/test_calcium.py:72` requires exact Unicode and code-page sets. Negative controls at `tests/test_calcium.py:91` exercise both failure directions. The focused tests passed. Writer evidence at `docs/reviews/02-fonts/D02-T02-s2.md:212`.

3. **closed.** Publication now rejects stale shared outputs.  
   Class: shared-publication-proof  
   `tools/calcium.py:58` enforces every reviewed digest unconditionally. `tests/test_calcium.py:293` uses the committed proof, and `tests/test_calcium.py:311` exercises three stale shared files. Independently verified all 42 current digests. Writer evidence at `docs/reviews/02-fonts/D02-T02-s2.md:213`.

The contract at `todo/02-fonts/TODO-02-document-fonts.md:91` is unchanged. No repair regression or weakened test found. The three implementation records are present in the working-tree findings file and reference the correct repaired commit.

LENS adversarial: clean  
LENS integration: clean  
LENS plan-delivery: clean  
LENS record: clean  
HIGHEST: none  
RECURRING: none  
RECONCILIATION: complete

## Writer note: CI reopened the candidate

Pack runs 50493432399 and 50494787141 rejected the remaining job at tests/rebuild_remaining.py:585. Its old literal source replacement missed the descriptor-based transfer, so no partial write occurred. The fixture now injects partial writes at the copy operation itself and proves refusal and a clean retry. The focused run reported "Ran 5 tests in 632.109s" and "OK". The repository run reported "Ran 376 tests in 611.970s", "OK", "valid: 38 sections", "plan current" and "RESULT: PASS". The prior reconciliation covers ee6f929 only.
