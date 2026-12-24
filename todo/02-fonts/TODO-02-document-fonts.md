---
schema_version: 1
id: document-fonts
domain: 02-fonts
status: done
title: "TODO-02 -- Document Fonts"
---

# TODO-02 -- Document Fonts

> **Goal:** A document made on Windows opens here with the same lines, the same characters and no gaps.

> **Current state:** Measured 2026-12-15. Ten text families lack Greek, Cyrillic or both. Francium has no Book style, and Franklin Gothic Book is on this PC to measure. Terbium and Lutetium Mono were never read by fontbakery. No family has been used in a real Windows program.

## Inputs

- `docs/collection/README.md`, Open points, and the rough edges in each `families/*/docs/README.md`.
- The `font-family-builder` skill.
- `docs/reviews/`.

## Outcome

- No family is unchecked.
- Every gap is closed, or stated where a user looks.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | One checker run over all 35 families | D01 T02 §7 | [x] |
| 2 | §2 | Greek and Cyrillic in Calcium | §1, D01 T02 §4 | [x] |
| 3 | §3 | Symbols and equations in Word | D01 T02 §1, D01 T02 §5 | [x] |
| 4 | §4 | Names checked before the first stable release | -- | [-] |
| 5 | §5 | Variable fonts with names of their own | D01 T02 §3, D01 T02 §4 | [x] |
| 6 | §6 | Francium Book | §1, D01 T02 §3 | [x] |
| 7 | §7 | The whole pack in real Windows programs | §6, D01 T01 §3 | [x] |
| 8 | §8 | Greek and Cyrillic in Germanium | §1, D01 T02 §4 | [x] |
| 9 | §9 | Cyrillic in Nickel Mono | §1, D01 T02 §1 | [x] |
| 10 | §10 | Cyrillic in the serif families | §1, D01 T02 §4 | [x] |
| 11 | §11 | Greek and Cyrillic in the display families | §1, §6, D01 T02 §3, D01 T02 §4 | [x] |
| 12 | §12 | Every remaining open point answered | §1, §3, §5, §6, §7 | [x] |
| 13 | §13 | Germanium line breaks at the eight width exceptions | §8 | [x] |
| 14 | §14 | Cesium features reach Cyrillic text | §10 | [x] |
| 15 | §15 | Germanium Greek letters of one design | §2, §8 | [x] |

## 1. One checker run over all 35 families

> **Started:** 2026-12-18T12:53Z

The families were checked one by one, with different tools and versions.

**Corrected 2026-12-18:** The manifest has 258 TTF files, 40 faces in three TTCs and ten strikes in Bismuth.fon. Thallium also lacked FontBakery evidence. Keep the historical reports and point current readers to this new run. The sources are the system manifest, the family validation reference and the public reporting rules in docs/rebuild.md.

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Run pinned Python 3.13 checkers on WSL and Linux CI over stable public pack inputs only. Reject missing, extra, linked, duplicate, special or changing files and unsafe paths. Bound execution, output and process trees. Disable network checks and keep raw diagnostics in private scratch. Only publish check IDs, outcomes, counts and reviewed public explanations. Keep check mode read-only. Lock competing publication, stage reports, verify writes and test interrupted recovery. A measured source repair uses the documented licensed Windows workflow without publishing private data.

**Corrected 2026-12-18 after plan review:** The following acceptance checks apply.

1. Require every applicable OTS run to pass. A FontBakery ERROR, fatal event, incomplete result, timeout or crash always fails. Explain only demonstrated FontBakery FAILs. Verify the profile against the real input formats, including symbol maps and bitmap-only faces.
2. Group related styles for family checks as well as individual results. Retain the family outcomes. Exercise a planted sibling mismatch.
3. Bind the private diagnostic comparison to the exact finding including all affected glyphs. Publish only identifiers, outcomes and opaque comparison digests. Test substitutions and additions within an existing failing check.
4. Plant faults in consistent scratch packs that pass pack validation. Prove the intended checker and identifier are reached and recover after restoration. Include OTS, FontBakery, a later TTC member and a damaged FON strike.
5. Test unsafe and changing files, malformed results, bounds on time and output, child cleanup, network denial, diagnostic confidentiality and no writes to inputs or reports under --check.
6. Publish with tools/quality.py --write. Lock and exchange the complete report directory. Test competing writes, interruption, disk exhaustion, denied replacement, preservation of intervening edits, recovery of the prior tree and retry.
7. Preserve historical evidence. Link and check the current family results from the family guides and update the collection list. Identify the cause of every remaining FAIL in the linked family report.
8. The pinned checker environment and runner come first. Unsupported FON input receives explicit format status and independent verification of each cell of all ten strikes.

**Build order:**

1. Pin and implement the runner. Done when: representative real files exercise both checkers.
2. Run the applicable checks over `system/`. Done when: every file and face has verified evidence.
3. Fix or explain. Done when: no failure is unexplained.

- [x] Run the applicable checks over all 262 files through `tools/quality.py`. Done when: a table per family is in `docs/quality/`. Cheaper substitute: the previously unchecked families only.
- [x] Pin FontBakery universal and OTS in `tools/requirements-quality.txt` and isolate them from the pack environment. Done when: both run on every supported face, TTC members are independently checked and the ten unsupported FON strikes are verified against Bismuth bitmap sources. Cheaper substitute: treating unsupported inputs as passes.
- [x] Bind `docs/quality/` to the real file, face, checker, check ID and outcome, including ERROR and FAIL. Done when: a new failure cannot hide behind an existing failure or a missing check. Verify a real modified font with its pack hash refreshed. Cheaper substitute: comparing totals.
- [x] Fix what is wrong in the build source. Done when: the second run no longer reports it. Cheaper substitute: editing the font file.
- [x] Explain in `docs/quality/` what comes from the base or from the copied line metrics. Done when: no failure is without a fix or a sentence. Cheaper substitute: a waiver for all.
- [x] Refuse a new failure in `.github/workflows/pack.yml`. Done when: a planted fault turns the run red. Cheaper substitute: running it by hand.
- [x] Commit: `fonts: one quality run over the whole pack`

**Test checkpoint:** `uv run --no-project --python 3.13 --with-requirements tools/requirements-quality.txt python tools/quality.py --check` exits 0, and exits 1 for a font with a planted fault.

> **Verified:** 2026-12-19 | §1 | 2ff1222f86847a0e469ef79b1089fc7e0d373794
> **Review:** `docs/reviews/d02-t02-s1.json`

## 2. Greek and Cyrillic in Calcium

> **Started:** 2026-12-24T06:23Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-23T19:10Z; its review chain is kept as `docs/reviews/02-fonts/D02-T02-s2-chain2.md`.

**Corrected 2026-12-24, why it is planned again:** the plan review of the second chain asked for a wider threat model, which was written without a new plan review. The threat model below is that wider one. Since then the letters were spaced anew under rules 13 to 16, and Calcium 1.102 and Germanium 1.104 stand on main since 3c5a3df, from a stage whose Pack was green. What is left is rule 11 on the commit that is reviewed, the round and the completion review.

**Corrected 2026-12-23:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-19T04:39Z; its review chain is kept as `docs/reviews/02-fonts/D02-T02-s2-chain1.md`.

**Groomed 2026-12-15:** this section held ten families. The others are in sections 8 to 11. Calcium stands in for Cambria, the heading font of many Word documents.

**Phase:** 2
**Needs:** windows-host

**Read 2026-12-23 on commit aa0d453:** the first chain ended complete on ee6f929, whose Pack was red because a fixture replaced a line of source that had changed. 9644eeb repaired the fixture alone and passed all 14 jobs, and the kit has no pass for a commit after a complete one. The kept chain therefore cannot settle, and this section is reviewed anew as it stands today. Calcium 1.101 is out since v2.018, and its fonts have not changed since 40d2f3a. What did change is `tools/calcium.py`, `tests/test_calcium.py`, the guides, the records and the site, through the sections after this one.
**Surface:** no

**Threat model:** WSL and Linux CI with pinned Python 3.13 recipes. Only the licensed Windows reader handles original measurements. Never publish private inputs, identifiers, widths or outlines. Reject missing, malformed, linked, duplicate, oversized, special or changing inputs. Verify pinned open fonts, paths and licences. Isolate builds offline with bounded child lifetimes. Stage the complete publication, guard competing writers, preserve edits, read back writes and recover after full disks, interruptions and partial promotion. The original font files are opened by `tools/measure.py` alone, on the licensed Windows machine. The audit and the isolated recipes read only the numbers of its private snapshot, on WSL, under the private lock. Windows keeps its installed fonts as hard links, so that reader accepts a file with several links directly in `/mnt/c/Windows/Fonts` and nowhere else.

**Corrected 2026-12-19:** The old pack-only checkpoint could pass without the alphabets. Caladea supplies none of the required Greek and Cyrillic. Use the existing OFL Source Serif 4 upright and italic pins under families/silicon/source/base with credit and licence. Public script tags and code pages define the documented scope. Keep Armenian and the wider code pages distinct from the letters added here. Require the Windows host for licensed measurements.

**Corrected 2026-12-19 after plan review:** The following acceptance cases apply.

1. Register both existing Source Serif 4 variable fonts in Calcium's pack/bases.json list. Exercise missing and damaged inputs through the real staging path.
2. Shape the final desktop and web fonts with HarfBuzz. Toggle locl for Bulgarian, Serbian and Macedonian in all four styles. Verify the expected localized shapes, ink, advances equal to their defaults and actual kern adjustments.
3. Verify OS/2 Unicode and Windows code-page flags for Greek and Cyrillic from the final coverage. Preserve prior support and avoid claiming unsupported scripts.
4. Use tools/molybdenum.py publication and recovery for the Calcium font, specimen, site, catalogue, reports and generated pack together. Exercise a competing edit, disk exhaustion and interruption across layers, preserve intervening edits, verify rollback and retry with complete read-back.
5. Include Belarusian explicitly in the six Cyrillic alphabets. Check each code point independently, including U+040E and U+045E, U+037E, U+0384, U+0385, U+0387 and U+02BC.
6. Update the specimen generator and collection open points. Check actual counts, rendered samples, attribution and removal of obsolete fallback claims from both copies.
7. Retain the four OFL 1.100 desktop fonts and licence from v2.017 under tests/fixtures/calcium, identified by digest. Require four specific coverage failures with the same assertions used for the new fonts. Missing fixtures and zero cases fail.
8. Prove failed verification retains the selection for retry. After the last private consumer run `command -p python3 -I tools/rebuild.py --all --retire` and confirm retirement.
9. Pack verification means generated bytes. Windows installation proof belongs to section 7. The first release that holds these fonts is v2.018. A further release needs three things: `tools/os_sync.py status` says `behind`, no tag holds the tree of `system/` on main yet, and main is checked. When a tag already holds that tree, the pack is published and the OS has yet to take it, so nothing is tagged again. After a release its tag, commit, tree and message are read back. Only a matching OS pin proves adoption, which is D01 T01 section 2.

**Corrected 2026-12-23 with the new plan:**

10. The gates are run on the commit that is reviewed, on GitHub, and not taken from the kept chain: the whole suite, the isolated rebuild of all families, the quality reports, the site in three browsers and the remaining rebuild tests.
11. The licensed audit and the complete rebuild are run again on the reviewed commit: `tools/measure.py` makes a fresh private snapshot, `tools/widths.py` ends without a difference, and `tools/rebuild.py --all --retire` prints 35 equal families and `verified selection retired`. The line `selection already absent, synced directory, no rebuild` is no proof: then measure again and repeat. A later commit that changes more than `docs/` and `todo/` asks for a new run. No measured value is written down.
12. The sheets of the four styles are looked at again at 9 to 16 px and large, with what is seen written in the findings file.

**Corrected 2026-12-23 after looking at the sheets:** the shipped letters are not good enough. `add` in `families/calcium/source/alphabets.py` pushes each letter, tails included, into its own advance. In Calcium Italic that moves б by 121 units and Т by 116 and narrows І to 0.71 of its height's width, where the donor's proportions ask for 0.88, so gaps open as in "Доб рое". The Bulgarian upright т shrinks to 0.55. The kerning floor compares boxes, not ink. Germanium takes the same module, so section 8's fonts have the same fault, and one change repairs both.

13. A letter keeps the donor's bearings in proportion to its advance. No letter is wider than its height asks, and none is narrowed to make its tail fit.
14. A regional form that must shrink below three quarters of its natural width is left out, and the plain letter stays. That is the upright Bulgarian т and nothing else.
15. The kerning floor compares ink on the rows where both letters have some, in both masters of Germanium.
16. Every advance, every kept drawing, the line metrics and the coverage stay as released.

**Corrected 2026-12-24 after the third plan review:** `tests/test_source_serif_fonts.py` holds the proof of rules 13 to 16.

17. Calcium 1.101 and Germanium 1.103 are read from their full commit id, and the donor check must refuse each of their files that holds a drawn weight.
18. The donor check reads each drawn weight in desktop, web and variable files, in Greek, Russian, Bulgarian, Serbian and Macedonian, with the upright Bulgarian т as the one exception. The web fonts have the drawings, advances and layout tables of the desktop fonts.
19. All 28 files are compared with those releases, with the way a variable font moves its points. Only the letters that come from the donor and their Bulgarian, Serbian and Macedonian forms may differ. One moved point in another drawing fails.

**Build order:**

1. Set an independent letter inventory and negative control. Done when: the four 1.100 fonts fail specifically on absent letters.
2. Fit Regular and then Bold, Italic and Bold Italic to Calcium. Done when: outlines, spacing, accent placement, regional forms and kerning pass in both formats.
3. Refresh and release the complete family. Done when: the width audit, isolated rebuild, quality checks, installed pack and both specimens agree.

- [x] Cite [Cambria](https://learn.microsoft.com/en-us/typography/font-list/cambria), [Greek](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1253.TXT) and [Cyrillic](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1251.TXT) in `families/calcium/docs/README.md`. Done when: public scripts, code pages and the new letter lists are distinguished and the obsolete fallback advice is corrected. Cheaper substitute: memory.
- [x] Add monotonic Greek and Russian, Ukrainian, Bulgarian, Serbian and Macedonian Cyrillic to `families/calcium/source/build_calcium_1100.py` (D02 T01 sections 2 and 5). Done when: independent tests verify all 69 Greek and 96 Cyrillic letters including final sigma, accented forms, I grave and both cases, plus Greek punctuation and the Ukrainian apostrophe in all four desktop and web styles. Check the donor's language-specific forms with HarfBuzz. Cheaper substitute: Regular only.
- [x] Audit every style in `tools/widths.py` (D01 T02 section 7). Done when: all new letters match Cambria by direct private comparison, all 624 existing mappings and advances, line metrics and figure features survive and a one-unit error fails. Cheaper substitute: shared totals only.
- [x] Place accents and kern new letters in the Calcium recipe (D02 T01 sections 2 and 5). Done when: NFC and NFD, accents, language variants, shaping pairs and clipping are tested and rendered sheets in `docs/reviews/02-fonts/calcium/` show each style at 9 to 16 px and large. Cheaper substitute: default spacing.
- [x] State the lack of native-reader review in `families/calcium/docs/README.md` and both specimens (collection open points). Done when: both rendered pages and guide show it, the donor licence ships, all versions, widths and reports agree and recovery tests cover failed publication. Cheaper substitute: silence.
- [x] Fit the letters with the donor's bearings in `families/calcium/source/alphabets.py`. Done when: `tests/test_calcium.py` and `tests/test_germanium.py` compare every new letter with the donor in every language, refuse Calcium 1.101 and Germanium 1.103 and pass the new ones. Cheaper substitute: extra kerning over the gaps.
- [x] Publish Calcium 1.103 and Germanium 1.105 together with `tools/source_serif.py`. Done when: a stage with a green Pack is installed in one transaction, a failed write restores the prior set, both families equal the isolated rebuild and the sheets are looked at again. Cheaper substitute: Calcium alone, which leaves Germanium unequal to its recipe.
- [x] Commit: `calcium: Greek and Cyrillic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests -p test_calcium.py` rejects the previous fonts on coverage and passes the new family. Verify the private width audit, isolated rebuild, OTS, quality reports, site, browser checks and full tests. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` on the rebuilt pack.

> **Verified:** 2026-12-24 | §2 | 36ecbfc6dbb3e40b81b66b3dffca42c9ee1eccd0
> **Review:** `docs/reviews/d02-t02-s2.json`

## 3. Symbols and equations in Word

> **Started:** 2026-12-19T20:47Z

**Corrected 2026-12-19:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-19T20:40Z; its review chain is kept as `docs/reviews/02-fonts/D02-T02-s3-chain1.md`.

Sulfur Symbol and Manganese Math were never opened in Word, which has its own way of reading both.

**Phase:** 2
**Needs:** windows-host, office
**Surface:** no
**Threat model:** Linux CI and WSL Python validate trusted repository recipes and pinned open font inputs. Only the licensed interactive Windows host runs Python with pywin32 and desktop Word. Use fresh private local scratch, generated macro-free packages only, no external relationships, user documents, registry edits or persistent installation. Trust the OS, Office installation and user profile, exclude malicious same-account code, refuse linked, special, escaping, stale or changed inputs before use. Serialize concurrent probes, embed only symbol fonts in disposable copies, allow one temporary session-visible Manganese Math registration and bound the owned process tree. Preserve other sessions and clean up even on failure. Keep original renderings, private metrics and temporary exports off git.

**Corrected 2026-12-19:** Five symbol faces share one document and two math faces use the other. Opening only the original names would exercise the installed Microsoft fonts. Keep those fixtures and explicitly select the replacements in separate copies. Include the Windows measurement host for any repairs.

**Corrected 2026-12-19:** Run from WSL through `wslpath` and `python.exe -I -B` (Windows Python 3.13 or later, provision with `python.exe -m pip install pywin32==312`). Require the display-session probe at execution. Test refusal without the interpreter, modules, signed-in desktop or Word. Embed verified open symbol fonts in private DOCX copies only. Reject installed name collisions, wrong embedded bytes and wrong output even at the same family name. Exercise a different version under that name. Start Word inside an owned Windows kill-on-close job, bind only by that process ID and supervise COM independently. Force a worker hang on Windows and prove cleanup, preservation of unrelated sessions and a successful retry.

**Corrected 2026-12-19:** Word exported 14 blank equations with embedded Manganese Math. A hidden GDI registration rendered ordinary text but selected Cambria Math for the equations. A temporary enumerable registration rendered all 14 correctly. Follow the Bismuth session pattern with the checked Manganese Math bytes only, no broadcast or registry changes. Reject collisions before registration. Other applications in this session can see that face briefly. Use an independent supervisor, locked private copy, recovery record and post-removal inventory comparison, including after killing a hung worker. Fail closed on incomplete recovery. Preserve evidence for manual recovery after host loss.

**Corrected 2026-12-19:** Publish a durable record before registration and reconcile any interrupted session before the next probe. Exercise interrupted writes, supervisor termination and failed removal on Windows, checking unrelated state and successful retry. Include vertical braces with middles and integrals at two heights, plus short and long labels over ⇄ ⇆ ⇉ ⇇ ⇌ ⇋. Inspect alignment, joins and extension. Compare mixed text at wrap boundaries for both documents by line and page, documenting any unavoidable math-width differences.

**Controls:** Derive separate negative fixtures in memory from validated originals, verify exactly the intended modification and never accept arbitrary input. Require successful export before diagnosing both swapped slots, a fallback face, clipped ink and an unstretched accent at their respective output checks. A package or startup refusal does not count.

**Build order:**

1. Generate deterministic original-name fixtures and matching temporary copies from one recipe. Done when: validate the exact packages before opening them.
2. Make only checked pack fonts available temporarily to a fresh hidden Word. Disable macros, prompts, links and saving changes. Done when: export fixed pages, verify actual font use and inspect both sets privately. Publish only pictures drawn with our fonts.
3. On any I/O, lock, timeout, Word or comparison failure, exit nonzero naming the stage and affected face, slot or construct where known. Done when: release temporary registrations, owned processes and scratch. Preserve fixtures and unrelated windows. Exercise contention, interruption and a clean retry.

- [x] Generate `tests/documents/symbols.docx` from the reviewed Symbol and Dings tables (family source data). Done when: Symbol, Wingdings, Wingdings 2, Wingdings 3 and Webdings cover 188, 223, 217, 208 and 223 shared slots respectively as explicit `w:sym` and private-use text runs with separate ordinary ASCII runs including a and p, plus Sulfur's separate Euro in the replacement. Cheaper substitute: ten characters.
- [x] Check actual Word output per slot in `tests/word_documents.py` against independent reviewed drawings and the originals (family review sheets and mapping notes). Done when: correct font and intended ink or space are verified, including documented variants, and swapping two mappings in a temporary font fails. Check horizontal radical and arrow joins and vertical bracket and arrow assemblies in Word, isolating the known vertical arrow gap. Cheaper substitute: inspecting cmap.
- [x] Generate `tests/documents/equations.docx` with editable fractions, roots, integrals, matrices and stretched accents (Manganese Math family notes). Done when: all five constructs including stretched delimiters, limits and U+005E, U+007E, U+02C6, U+02DC and U+02C7 at short and long widths are verified and both math settings and runs select the intended face in each copy. Cheaper substitute: one fraction.
- [x] Compare Cambria Math and Manganese Math in `tests/word_documents.py` (Manganese Math family notes). Done when: actual font and ink boundaries pass, planted clipping fails, and the review checks placement, joins and spacing for every construct. Cheaper substitute: one screenshot.
- [x] Repair any demonstrated defects in `families/` build sources per AGENTS.md. Done when: regressions fail before and pass after, changed fonts are versioned, rebuilt with both specimens, WOFF2, docs, measurements, quality reports and pack, and a repeat opening passes. Cheaper substitute: a note.
- [x] Record the evidence under `docs/reviews/02-fonts/` and update family and collection claims per docs/private-metrics.md. Done when: public sheets show only our faces and the scope distinguishes Word from Excel and OS substitution. Cheaper substitute: a claim without pictures.
- [x] Commit: `fonts: symbols and equations proved in Word`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tests/word_documents.py` must open both pairs in desktop Word, reject exported swapped slots, fallback, clipping, insufficient accent extension, a broken join and changed wrapping from an altered advance and exit 0 on two clean runs. Run Linux fixture and failure tests, full unittest discovery and pack check. For font repairs also run isolated rebuilds, widths, quality check and site gates.

> **Verified:** 2026-12-20 | §3 | f1279c7199e953240e29238822765c05d6de9d46
> **Review:** `docs/reviews/d02-t02-s3.json`

## 4. Names checked before the first stable release

Sixteen family names are also used by other fonts.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. List the clashes. Done when: the owner has one table.

- [ ] List each clash in `docs/names.md`. Done when: every row has a source. Cheaper substitute: the old list.
- [ ] Commit: `fonts: family names settled`

**Test checkpoint:** `test -s docs/names.md` exits 0.

> **Withdrawn:** 2026-12-15 | the operator, 2026-12-15: "Keep, you can't trademark common names."

## 5. Variable fonts with names of their own

> **Started:** 2026-12-20T02:05Z

**Corrected 2026-12-20:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-20T02:05Z; its review chain is kept as `docs/reviews/02-fonts/D02-T02-s5-chain1.md`.

Five variable families collide with static faces despite some distinct filenames. All four named TTF pairs and ten Neodymium collection members need distinct installed identities. Silicon's static optical families already differ from its variable family.

**Phase:** 2
**Needs:** windows-host
**Surface:** no
**Threat model:** Linux CI and WSL with pinned Python recipes, reviewed public downloads and the licensed Windows reader for private measurements. Use existing isolated build, publication and rollback controls. Refuse missing, duplicated, linked, special, escaping, malformed or changed inputs and outputs. Retain only the verified Windows-managed hard-link exception in the licensed measurement reader. Keep private data outside git. Serialize publication against other writers, avoid overwriting unrelated changes, test interrupted publication and clean retry. Never change installed fonts on this host.

**Corrected 2026-12-20:** Preserve the licensed host workflow in tools/measure.py and test refusal of unrelated hard links per docs/private-metrics.md.

**Corrected 2026-12-20:** The original four-family list missed the variable TTC and regional WOFF2s. A name clash concerns family, full, unique and PostScript identities including variation prefixes and instances. Style labels and licence strings may repeat. Keep filenames and CSS aliases stable for existing URLs. Document how installed and local font references change. Rebuild static files at the new versions and compare non-name behavior with the previous pack.

**Corrected 2026-12-20:** Distinguish equivalent desktop and web editions, the owning face and its default instance, and legitimate style families including Neon from collisions between independently selectable static and variable faces. Include positive reuse fixtures. Check against the previous binaries at 390e1d6cc880dd0383d09d7482c78c98cc4613f3 with a portable baseline that works in shallow checkouts. Permit intended version and identity differences only. Verify mappings, outlines, shaping, metrics, variation axes and masters and instance positions. Plant a change to interpolation to prove refusal.

**Corrected 2026-12-20:** Assert Thin at the default 100 and named Regular at 400 for every Neodymium variable face, including selection by family name alone in Windows and refusal of a wrong default. Run `python.exe tools/variable_windows.py` against the candidate and read back the results. Unavailable readers, skips, missing faces and incomplete results fail the host checkpoint.

**Corrected 2026-12-20:** DirectWrite returns Regular 400 on a family-only request. Test that separately from the Thin 100 default read with GetDefaultFontAxisValues. A family-only request is a matching operation and can choose a different instance from the underlying file default.

**Publication and recovery:** Document `python tools/variable.py publish PRIOR CANDIDATE` and `python tools/variable.py recover` in docs/rebuild.md. Retain both trees and the journal on failed rollback. Preserve intervening edits and verify the complete restored prior inventory before retry. Check independently reviewed output paths and hashes under lock before replacement. Mutate a staged font and a shared asset separately with prior bytes unchanged and require refusal. Use the root writer lock and existing publication machinery to validate the exact affected set, including shared assets and reports. Verify prior bytes, stage complete outputs before replacing them, reject intervening edits, and restore the prior set after injected disk failure. Require retry and recovery tests. External calls, timeouts and publication failures exit nonzero identifying the affected stage. Release locks and reap worker trees. Keep recoverable journals on failed rollback.

**Build order:**

1. Prove the pre-change collisions and register the new open family labels. Done when: the old fonts fail and a separate registration push passes CI before adding binaries.
2. Fix family sources, rebuild and publish the complete affected set. Done when: isolated rebuilds agree, web and installed files match the recipes, and previous URLs work.
3. Verify coverage, compatibility and actual specimens. Done when: the checks below pass, a reverted identity fails, and the release archive and installed pack are consistent.

- [x] Register the reviewed open labels in `scripts/private_fonts.py` per docs/private-metrics.md. Done when: the range check trusts them before the first font push and still rejects unrelated labels. Cheaper substitute: edit the check alongside the binaries.
- [x] Extend `tools/rebuild.py` isolation to Tellurium Mono and Neodymium per docs/rebuild.md. Done when: both use the checked no-network runner and reject an unisolated recipe. Cheaper substitute: run their commands in the checkout.
- [x] Give the variable fonts of `argon`, `germanium`, `gold`, `tellurium-mono` and `neodymium` the family suffix Variable in the respective build recipes (family docs). Done when: all face identities, explicit and derived PostScript names and localized records distinguish them from statics without breaking style linking. Cheaper substitute: a warning.
- [x] Refuse clashes in `tests/test_names.py` over every font in `families/*/fonts/` per the section goal. Done when: inventories cover TTC members and WOFF2, the old affected families fail and in-memory reversions of each identity class fail. Cheaper substitute: a list of exceptions.
- [x] Verify private simultaneous selection in `tests/test_names.py` and a Windows reader per the installation goal. Done when: both editions resolve to the intended faces, weights and italic links including each region and a deliberately wrong selection fails. Cheaper substitute: record inspection alone.
- [x] Raise all five family versions in `pack/families.json` and sources per AGENTS.md. Done when: name versions and head revisions agree, static identities and advances are preserved and all isolated outputs match. Cheaper substitute: change metadata alone.
- [x] Document the migration in `CHANGELOG.md`, family and collection docs, the pack description and design spec per AGENTS.md. Done when: a reader can find the new installed names, unchanged filenames and CSS aliases and understands optional coexistence versus static-only installation. Cheaper substitute: silent rename.
- [x] Fix collection lookup in `families/neodymium/source/make_specimen.py` per its regional selectors. Done when: all ten subsets match their intended named members with the existing CSS aliases. Cheaper substitute: reuse the stale files.
- [x] Refresh both specimen copies and `site/` from the sources per AGENTS.md. Done when: web files and labels are current, sample text and appearance are preserved and a real browser verifies the actual rendered face for each sample, both slants, weight changes and all ten regional and UI selections. Prove a wrong subset or fallback fails. Cheaper substitute: stale web copies.
- [x] Publish the complete inventory through `tools/variable.py` using the existing transaction primitives per the publication contract. Done when: changed prior bytes, contention, interrupted recovery and a failed write are tested with a successful retry. Cheaper substitute: copy outputs individually.
- [x] Regenerate `system/` and reports per AGENTS.md. Done when: width, quality, pack, archive and reproducibility gates prove the new versions. Cheaper substitute: ship just the variable files.
- [x] Commit: `fonts: variable fonts have their own names`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` exits 0. Run the name regressions against the old binaries and controlled reversions, isolated builds, width audit, OTS, quality, pack and site checks, and browser audit. Check all release assets and notify the OS on release.

> **Verified:** 2026-12-20 | §5 | 2aae8cd397a4312b7d7673fe7db8f4a0894e5f28
> **Review:** `docs/reviews/d02-t02-s5.json`

## 6. Francium Book

> **Started:** 2026-12-20T12:20Z

Franklin Gothic Book is a common Office font and nothing replaces it. The collection left it out because there was no copy to measure. This PC has both of its files.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** Use Linux CI and WSL with the pinned Python environments, open Libre Franklin and freshly generated Argon donors. Read the licensed fonts only with tools/measure.py on the Windows host. Retain its verified Windows-managed hard-link exception only, protect and retire private selections and never publish raw values or reference bytes. Reject links, special files, missing or changed inputs, stale selections and unreviewed outputs. Keep isolated builds offline, contain worker process trees and test interruption, concurrent publication, rollback and retry. No system installation or changes to host mappings.

**Corrected 2026-12-20:** The measurement inventory requires real desktop sources. Register the new legacy family in its own green push before introducing binaries. In a disposable candidate tree generate actual upright and italic design instances from verified Libre Franklin inputs before measuring. Never substitute Medium, weaken the assignment pin or add placeholder files. Add both assignments and verify the reference faces independently before updating the inventory pin. The normal isolated rebuild must reproduce the finished faces with a fresh selection.

**Corrected 2026-12-20:** Compare the l and H stems of upright and italic Libre Franklin at 400 against Francium Medium at its design weight of 560. Judge narrowing and spacing against advances only after measurement. Use no licensed outlines. Require all 1016 static character assignments by comparison to the corresponding earlier Medium map in TTF and WOFF2, rejecting omissions and swaps independently of new hashes. Exercise kerning, marks, clipping and line wraps with controlled failures and state the limits of application compatibility.

**Corrected 2026-12-20:** Both new faces use 3880569600 (20 December 2026 UTC) as creation and modification time. Keep prior creation dates and fix the same new modification time for existing faces. Verify complete binary reproducibility including compressed bytes. Require 35 distinct equal results, the final width audit and verified selection retirement. An absent selection alone requires fresh measurement and repetition.

**Corrected 2026-12-21:** Report writes reuse only complete checks for groups with identical named faces, indices, file hashes and all four checker inputs. Change one member and rescan that group. Change a checker input and rescan all groups. Keep existing checker timeouts and independent CI shard checks. Verify reuse and invalidation with tests/quality_checks.py.

**Build order:**

1. Register the open name, select and document a Book design from the pinned inputs. Done when: both real initial designs exist and the label registration has green CI.
2. Measure and fit. Done when: the private audit verifies each new direct comparison and the preceding ten faces retain their behavior.
3. Check the complete staged tree before publication and verify the promoted result. Done when: both substitutions, all versions, pack, reports, both specimens and archive inputs agree.

- [x] Register Francium Book in scripts/private_fonts.py per docs/private-metrics.md. Done when: the prior push passes and tests reject related unregistered labels. Cheaper substitute: allow all Francium prefixes.
- [x] Choose both Book designs in families/francium/source/build_francium.py per the Libre Franklin pins in pack/bases.json. Done when: document weight and initial scale from open design comparisons, then fit after private measurement, inspect a size sheet and prove both slants are lighter than Medium. Cheaper substitute: rename Medium.
- [x] Measure FRABK.TTF and FRABKIT.TTF with tools/measure.py per docs/private-metrics.md. Done when: verify the two reference identities and assignments, expand the reviewed inventory and tests/test_private.py, reject exchanged assignments and missing faces and retire the verified selection after a clean build. Cheaper substitute: reuse Medium widths.
- [x] Build Francium Book and Book Italic with corrected names, dates, style linking and version 1.002 in families/francium/source/ per family docs. Done when: tools/widths.py reports exact shared advances and line metrics for each new face, all ten existing faces retain outlines, mapping, shaping and spacing, and both formats rebuild exactly. Cheaper substitute: rely on a nominal weight.
- [x] Map Franklin Gothic Book to Francium Book in both Windows and fontconfig mappings under substitution/ and families/francium/substitution/ per docs/collection/README.md. Done when: tests/test_francium.py rejects missing, wrong or stale registrations and verifies isolated resolution for regular and italic with original and absent-original cases as appropriate to each platform. Cheaper substitute: check the registry text only.
- [x] Refresh both specimens, family, source and collection docs, published claims and changelog per AGENTS.md. Done when: tools/site.py uses Book for the regular catalogue preview, the page lists ten static styles, both Book faces actually render under browser controls in both copies, the preview renders Book and a fallback or wrong-face mutation fails, the coverage gap is removed and reviewed numbers agree with docs/widths.md. Cheaper substitute: update the catalogue alone.
- [x] Expand pack/families.json and update inventory checks per docs/rebuild.md. Done when: tests verify the exact added identities, versions and mappings, 170 sans outputs, 264 installed files and 310 faces. Update section 7 to consume the manifest count. Cheaper substitute: relax the exact counts.
- [x] Stage and verify system/, all shared outputs and reports per AGENTS.md. Done when: all 35 isolated builds, width, quality including OTS, site, pack and archive checks pass, all new findings are addressed and every output is in the reviewed transaction. Cheaper substitute: ship unverified files.
- [x] Publish the staged family and shared outputs together per the recovery contract in docs/rebuild.md. Done when: the root lock protects independently reviewed paths and hashes, tests reject changed prior and staged bytes, incomplete writes, storage failure, interrupted rollback with newly created paths and intervening edits, and a documented recovery restores the complete prior inventory before retry and installed results pass the same checks. Cheaper substitute: overwrite the output folders.
- [x] Commit: `francium: Book and Book Italic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0. Run the new tests/test_francium.py against the prior release and controlled reversions. Require refusal. Run the pinned environments for python tools/pack.py check, python tools/site.py check, python -m unittest discover -s tests, the browser audit, actual rendered selection, all six quality shards, isolated verification with retirement and archives. Record exact results and limitations against the candidate. Only after implementation, green CI and a green pushed stamp, release pack v2.019 from that commit. Compare all versioned and latest downloads with archives generated from the stamped commit.

> **Verified:** 2026-12-21 | §6 | 507fa0ae86cdadc54ba57cc0512d8c97d3b39c6d
> **Review:** `docs/reviews/d02-t02-s6.json`

## 7. The whole pack in real Windows programs

> **Started:** 2026-12-21T07:16Z

Test ordinary name selection in real desktop programs on the Windows host with the original families present. Verify the substitute targets separately.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Threat model:** Run Python on WSL and Windows in a signed-in desktop session. Trust the reviewed code and Git pack tree only. Reject missing, changed, duplicate, linked, junction, special or escaping inputs. Verify the bytes used, bound process lifetimes, isolate concurrent runs and test interruption and retry. Refuse collisions with existing installations and never remove another registration. No persistent writes to host fonts or registry, no imports, no capture of proprietary files or publication of host details. Keep temporary data private, compare before and after inventories, fail closed on drift and preserve unrelated changes.

**Corrected 2026-12-21:** Include §6 and use manifest counts. A single check owns temporary installation and removal even after failure. Use private GDI registration and a private DirectWrite collection with verified inputs, including full collections larger than the bitmap helper allows. Bismuth is a bitmap FON supported by GDI only. Compare actual clipping with reviewed exceptions.

**Corrected 2026-12-21 after review:** Cover all five findings in the Windows checkpoint.

1. Exercise an actual desktop text application using a native Windows edit control in its own process with private installation. Compare its rendered text with the selected face. Report this separately from renderer probes and from the prior Word proof. Make no claim about global discovery or other applications.
2. Establish the reviewed GDI exceptions independently from the face outlines and unclipped rendering, keyed by file, index, code point and fixed pixel size with explicit rendering conditions. Compare against line bounds and DirectWrite output. Inject unexpected cropping and missing ink.
3. Require the active registry file rows to equal the manifest mapping exactly and verify every selected file and collection index. Reject a lost mapping and swapped regional faces sharing bytes.
4. Confirm live registrations. Interrupt partial installation, rendering and cleanup, including crash, timeout and sharing failure. For each case verify bounded teardown, independent final inventory, owned temporary data removal, competing registration preservation and successful retry.
5. Check original names by enumeration only. Require Arial, Segoe UI, Courier New and Times New Roman for the coexistence test and fail on absence. Report aggregate coverage for all mapping sources and mark other unavailable originals as untested for coexistence. Test all targets regardless.

**Build order:**

1. Implement the full lifecycle inside `tools/windows_fonts.py check`. Done when: test missing family, collisions, substitution, changed bytes, failures, cleanup, concurrency and retry. Preserve the existing Bismuth and Molybdenum checks.
2. Verify both renderers on Windows. Done when: inspect samples and record results by family with the system tree identity and reproducible commands.

- [x] Temporarily install every file in `system/manifest.json` for this user's verifier and remove it even after failure. Done when: registry values, installed files and font inventory match before and after. Cheaper substitute: permanent registration. Source: §7.
- [x] Verify every face against `system/manifest.json`. Done when: GDI matches gdi_family, weight, italic and file identity including TTC index, DirectWrite matches typographic family, style, weight, width and file identity for outlines, and GDI matches every Bismuth cell. Cheaper substitute: counting files. Source: §7.
- [x] Select each four-style group by family through `tools/windows_fonts.py`. Done when: every regular, italic, bold and bold italic selection uses the expected real face without simulation. Cheaper substitute: opening files directly. Source: §7.
- [x] Draw lines in GDI and DirectWrite windows through `tools/windows_fonts.py` for each supported family. Done when: review covers every family and overhanging mapped characters per face, GDI clipping equals the reviewed character list and DirectWrite shows no clipping. Cheaper substitute: a browser. Source: §7.
- [x] Resolve each target in `substitution/impossible-os-font-substitutes.reg` by name. Done when: Windows selects the expected pack bytes for every row without importing the file. Cheaper substitute: comparing strings. Source: §6 and §7.
- [x] Commit: `fonts: the pack proved in Windows programs`

**Test checkpoint:** `python3 tools/windows_fonts.py check` exits 0 on this PC, and exits 1 when one family is missing.

> **Verified:** 2026-12-21 | §7 | 08e1c0d75a6025f46b30575dce15ceda7290e311
> **Review:** `docs/reviews/d02-t02-s7.json`

## 8. Greek and Cyrillic in Germanium

> **Started:** 2026-12-21T14:20Z

The font it replaces has these letters, so a document that uses them mixes two designs today.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** WSL and Linux CI rebuild pinned OFL sources offline. Only the licensed Windows reader handles Georgia. Keep private measurements, caches, identifiers and original drawings out of the repository and logs. Reject changed, missing, linked, special, malformed or oversized inputs. Bound the lifetime of build processes. Stage and verify the publication, protect concurrent edits and recover from interruptions and failed writes.

**Corrected 2026-12-21:** The original checkpoint accepted a rebuilt manifest with every required letter still absent. Gelasio lacks the full alphabets. Use the existing Source Serif 4 upright and italic variable pins from Silicon with attribution and licence. Extend both variable designs before cutting the eight static faces. Preserve existing small caps without promising small caps in the new scripts. The licensed Windows host supplies measurements for the four styles that correspond to Georgia.

**Corrected 2026-12-21 after licensed comparison:** All four reference styles lack U+040D and U+045D and the modifier letter apostrophe. Match the 94 shared Cyrillic and 69 Greek letters exactly. Give Ѝ and ѝ the advances of И and и respectively and preserve Germanium's U+02BC advance. Test these separately from the direct counts.

**Corrected 2026-12-21 after plan review:** These checks apply to the build and publication below.

1. Inventory every output across fonts, licence, docs, specimens, catalogue, substitution files, site, reports, fingerprints and system. Use the existing locked publication transaction with reviewed old and staged hashes, read-back and rollback. Test competing edits, interruptions, disk exhaustion and failed read-back followed by recovery and retry.
2. Register both Source Serif 4 variable pins under Germanium in pack/bases.json. Exercise missing, invalid and changed inputs through the isolated recipe and its staging code.
3. Run the licensed tools/widths.py audit. Independently derive expected advances using Gelasio's weight mapping at 400, 500, 600 and 700 on both slopes. Reject missing measurements and one-unit changes in the static and variable resources.
4. Rebuild from open fixtures in CI and prove failed verification retains the private selection. After the last licensed check, run command -p python3 -I tools/rebuild.py --all --retire, verify equality against the published resources and confirm retirement.
5. Derive the Small caps grid from real substitutions and both tab counts from the grids. Verify both tabs in both rendered specimens and preserve Latin smcp and c2sc at every weight.
6. Use the independent inventory in tests/test_calcium.py, including Belarusian U+040E and U+045E, Greek U+037E, U+0384, U+0385 and U+0387 and Ukrainian U+02BC. Retain existing OS/2 ranges and code pages, adding only supported claims.
7. Check NFC and NFD shaping, expected locl substitutions enabled and disabled with equal advances, real kern deltas and clipping across all weights and slopes.
8. Keep the twenty OFL Germanium 1.102 resources and licence from v2.020 with digests as fixtures. Require twenty coverage failures using the new fonts' assertions. Missing fixtures or zero cases must fail.
9. Update the version, measurement date and reviewed variable fingerprints. Run full test discovery, font validation, quality checks and browser checks for both specimen copies.
10. Check generated pack bytes separately from Windows selection using section 7's process-private proof. Record the release tag, commit, system tree and OS handoff after green CI. Only a matching OS pin proves adoption.

**Build order:**

1. Establish the letter lists, evidence and failing coverage tests. Done when: the tests reject the previous release.
2. Fit both masters, derive all weights, then publish and verify the complete family. Done when: pack, web and variable resources agree.

- [x] Document Georgia's public script and code page evidence separately from the exact alphabets added. Done when: the family docs cite the sources and credit both pinned OFL donors. Cheaper substitute: memory.
- [x] Add 69 monotonic Greek and 96 Cyrillic letters for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian and the supporting punctuation. Done when: independent tests find distinct encoded glyphs, visible ink and Windows support flags in all ten desktop and ten web resources, including variable instances at all four weights. Cheaper substitute: Regular only.
- [x] Match the new letter advances in Regular, Italic, Bold and Bold Italic to private measurements and verify interpolation separately. Done when: tools/widths.py rejects a missing or unequal new letter in each paired face, including when the overall verdict stays partial, and existing widths and line metrics are preserved. Cheaper substitute: the widths of the base.
- [x] Place accents, kern the scripts and include Bulgarian, Serbian and Macedonian localized forms. Done when: HarfBuzz verifies the actual substitutions, advances and pair adjustments on desktop and web, pictures at 9 to 16 px and large are reviewed for all eight styles and Windows clipping changes are individually checked. Cheaper substitute: default spacing.
- [x] Update specimens, family docs, catalogue, substitution files, Titanium comparisons, measured counts, quality and publication records. Done when: the family docs and specimen disclose the absence of native reader review and distinguish script coverage from small caps, proof tests still reject false counts and the generated pack and site agree. Cheaper substitute: silence.
- [x] Commit: `germanium: Greek and Cyrillic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p test_germanium.py` rejects the prior release and passes on the new fonts. `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

> **Verified:** 2026-12-21 | §8 | dbf252355303ba942ac305c5d92b6b85e195fec1
> **Review:** `docs/reviews/d02-t02-s8.json`

## 9. Cyrillic in Nickel Mono

> **Started:** 2026-12-22T02:04Z

**Corrected 2026-12-22:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-22T01:53Z; its review chain is kept as `docs/reviews/02-fonts/D02-T02-s9-chain1.md`. The threat model had changed after the plan review: a journaled publisher replaced recovery through Git, as gap 3 of that review asked.

The font it replaces has these letters, so a document that uses them mixes two designs today.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Threat model:** Python 3.13 recipes and Python 3.13 or 3.14 callers on WSL with licensed Windows, and Linux CI with open fixtures only. One writer: this run holds the tree, and `tools/rebuild.py` holds the rebuild lock while it builds in `build/`. The inputs are pinned open fonts. Reject a missing, changed, linked or special donor through the existing staging in `tools/rebuild.py`. Consolas, its measurements and the selection identifier never enter Git, logs or reports. `tools/nickel.py` publishes the complete reviewed inventory through the shared transaction in `tools/variable.py`: it checks every destination against the prior release before the first replacement, refuses any edited file, and journals both versions, so an interrupted copy or a full disk returns to the prior set and a retry succeeds.

**Corrected 2026-12-22:** The old checkpoint passed with every letter absent, the Needs left out the licensed host that the width match requires, and the items asked for kerning, which a one-cell font must not have. Inconsolata has no Cyrillic. The OFL Source Code Pro 1.026 roman has all 96 letters, the same 200 to 900 weight range and close proportions, so it is the donor, by the pinned Google Fonts commit that the other bases use. Its reserved name Source is not used in any name of ours. Its italic has no Cyrillic, and none is needed: the Nickel Mono italics are slanted from the upright masters. Inconsolata LGC, which the family docs suggested, has too few weights for eight.

The contract:

1. The inventory is the 96 letters of `tests/test_calcium.py` (Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian, both cases). Consolas maps all 96 in all four of its styles, so the direct comparison has no exception. U+02BC is already mapped.
2. `source/tools/cyrillic.py` extends the three upright masters before the italics are slanted and the variable fonts are built, so statics, variables and web fonts share one drawing. A letter shaped like a Latin one is a component of Inconsolata's letter. The others are fitted from the donor at weights 200, 400 and 800 for the masters 200, 400 and 900, where the stems and the ink agree. A test holds its own table of the 96 sources, Latin letter or donor letter, and compares every outline of the upright variable font with its source at the three masters. The italic variable must be that drawing sheared, every static must ink the area of its variable font at its weight, and every web font must equal its desktop file point for point, so a swapped, duplicated or bent letter fails on each path.
3. Every letter, and every regional form, advances one cell. Upright ink drawn from the donor stays at least 20 units inside the cell in every style, so no pair touches without kerning. No Cyrillic kerning may exist.
4. Serbian and Macedonian text each get the donor's own form of б (U+0431) through `locl` in all 36 files, and that form meets the same cell, margin, line box and drawing checks as a letter. The donor has no Bulgarian forms, and the docs say so.
5. NFC and NFD text give the same glyphs for all six languages in all 36 files. No letter crosses the Windows line box. The 1,295 existing characters keep their outlines and advances in all 36 files and at all eight weights of each variable font, by digests taken from the released files into `tests/fixtures/nickel-mono/released.json`. The features `ss01`, `ss02`, `ss03`, `zero`, `dlig` and `frac` give the released glyphs in Latin text in every file, recorded per file in the same fixture, and box drawing stays upright.
6. OS/2 adds Unicode range 9 and code page 1251 and claims nothing else new, compared as whole masks with the released masks of each of the 36 files. A lost bit fails as well as an extra one. The copyright, credit and description records of all 36 fonts, both specimen pages and every copy of `OFL.txt` name Source Code Pro. No family, file or PostScript name uses Source.
7. The negative control is the released 1.001 font set: `tests/fixtures/nickel-mono/` keeps the OFL 1.001 Regular and Italic desktop files, the upright variable font and the licence with their digests, and the coverage assertion that the new fonts pass must fail on each. A missing fixture or zero cases fails.
8. The width audit in `tools/widths.py` counts the 96 letters in the four directly compared styles, and a test changes one advance by one unit and removes one measurement, and expects a refusal each time.
9. Version 1.002 moves in the fonts, the catalogue, the docs, both specimens and the change log together, with the width report, quality report, Windows clipping record and publication numbers refreshed. The collection guide lists the new donor and no longer names Nickel Mono among the families without Cyrillic, and the design-limit sentence about Greek stays.
10. After the last licensed use, `tools/rebuild.py --all --retire` rebuilds all 35 families equal to the published files and retires the selection. The findings file records the 35 equal results and the line `verified selection retired`. The line `selection already absent, synced directory, no rebuild` is no proof, and then a fresh measurement and a full retirement run again. After the publication is committed, `python3 tools/windows_fonts.py check` proves the installation in Windows on that commit, on the interactive desktop. The release tag, tree id and message to the OS lane come after green CI, and only a matching pin in the OS proves adoption.

11. A failed copy returns every original by moving the retained file back, so the rollback writes no font data and works on a full disk. When the system refuses even the move, the journal and both versions stay, and `recover` restores the prior set once the cause is gone.
12. Commit 45028df published 1.002, so its files are now the live set. `test_publication_from_release` replays the reviewed inventory from the 1.001 release at 8551e2c in a temporary folder and compares the result with the reviewed digests. A later correction to a published file goes through `amend` in `tools/variable.py` against the live set.

**Build order:**

1. Write the tests, the released fixtures and digests. Done when: the test fails on 1.001 for the missing letters.
2. Extend the masters and rebuild. Done when: all 36 files pass the test.
3. Refresh docs, specimens, reports and pack. Done when: the whole test suite and the pack check pass.

- [x] State in `families/nickel-mono/docs/README.md` which scripts and code pages Consolas covers, from [Microsoft's Consolas page](https://learn.microsoft.com/en-us/typography/font-list/consolas), apart from the letters added here, and correct the sentence that names Inconsolata LGC. Done when: the docs cite the source and both donors, and `OFL.txt` carries both copyright lines. Cheaper substitute: memory.
- [x] Pin the donor in `pack/bases.json` and draw the 96 letters in `families/nickel-mono/source/tools/cyrillic.py`. Done when: `tests/test_nickel.py` finds every letter with its own source drawing, one cell wide, 20 units inside the cell where the donor drew it, and inside the line box in all 16 desktop, 2 variable (at all eight weights) and 18 web fonts, and the isolated rebuild equals the published files. Cheaper substitute: Regular only.
- [x] Count the letters against Consolas in `tools/widths.py`. Done when: `docs/widths.md` says that each of the four paired styles matches all 96, and the test's one-unit change and missing measurement are refused. Cheaper substitute: the widths of the base.
- [x] Check accents, the regional form and the preserved glyphs with HarfBuzz in `tests/test_nickel.py`, and look at every style at 9 to 16 px and large. Done when: the test fails on a swapped letter, a planted wrong form, a planted kern, a lost or extra OS/2 bit, a lost Latin feature, a bent letter in one italic, static or web font, and a moved existing point, and the sheets and what they show are in `docs/reviews/02-fonts/nickel-mono/`. Cheaper substitute: the font viewer.
- [x] Say in the docs and on both specimen pages that no native reader has reviewed the letters, and refresh the counts there. Done when: the test reads the sentence and the measured counts from all three. Cheaper substitute: silence.
- [x] Publish with `tools/nickel.py`. Done when: `tests/test_francium.py` runs its interrupted copy, full disk, disk that stays full through the rollback, failed read-back and edited file cases on this publisher too, and the reviewed inventory in `docs/reviews/02-fonts/nickel-mono/publication.json` covers every changed release file. Cheaper substitute: copy the files by hand.
- [x] Commit: `nickel-mono: Cyrillic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p test_nickel.py` passes on the new fonts and rejects the released 1.001 fixtures, and `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0. On the committed release, `python3 tools/windows_fonts.py check` exits 0 on the licensed host with its desktop.

> **Verified:** 2026-12-23 | §9 | 4730c509c6559ea857e6bbfcc275125df0f7458c
> **Review:** `docs/reviews/d02-t02-s9.json`

## 10. Cyrillic in the serif families

> **Started:** 2026-12-22T06:28Z

The font it replaces has these letters, so a document that uses them mixes two designs today.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Threat model:** Python 3.13 recipes and Python 3.13 or 3.14 callers on WSL with licensed Windows, and Linux CI with open fixtures only. One writer: this run holds the tree, and `tools/rebuild.py` holds the rebuild lock. The inputs are pinned open fonts, and the staging in `tools/rebuild.py` refuses a missing, changed, linked or special one. The Windows fonts, their measurements and the selection identifier never enter Git, logs or reports. `tools/serif.py` publishes the reviewed inventory of the three families through the shared transaction in `tools/variable.py`: it checks every destination against the prior release before the first replacement, refuses any edited file and journals both versions, so an interrupted copy or a full disk returns to the prior set and a retry succeeds.

**Corrected 2026-12-22:** The old checkpoint passed with every letter absent, the Needs left out the licensed host, and no donor was named. Platinum, Boron and Cerium are TeX Gyre Pagella, Bonum and Schola, which descend from URW Palladio, Bookman and Century Schoolbook. The later URW++ releases of those designs, P052, URW Bookman and C059, have all 96 letters, Cyrillic kerning and the same H and x boxes as our fonts at the same scale. They are offered under AGPL 3 with an exemption, LPPL 1.3c or OFL 1.1 at the user's choice, by the URW++ authorization that `docs/provenance.md` of `twardoch/urw-core35-fonts` documents at commit a082838f2d2fabd376db60a50708a73cb13c1995. Use the LPPL 1.3c choice, the licence of the three families, and take the files from that commit.

The contract:

1. The inventory is the 96 letters of `tests/test_calcium.py` and U+02BC, the Ukrainian apostrophe. Palatino Linotype maps all 96 in its four styles. Bookman Old Style and Century Schoolbook lack U+040D and U+045D, which take the advance of the letter without the grave. None of the originals maps U+02BC, which takes the advance of the right single quote. A test asserts that advance in every desktop and web file and fails when it moves by one unit.
2. One shared module fits the letters for all three recipes, after the existing respacing and before hinting, for each of the 12 styles from the donor of the same style. A test holds the donor pairs and compares every new outline with its donor letter, so a swapped, duplicated or wrong-style letter fails. The one exception is U+045D: P052 Roman and Bold draw it without the lower left serif of their own U+0438, so all 12 styles compose it from the donor's U+0438 and the donor's grave, and the test compares it with that composition.
3. Every letter has the advance of the original. A letter keeps the donor's proportions where they suit that advance. It is narrowed only where its ink does not fit, and it grows by at most 15 percent into a wider advance. Its upright strokes keep the donor's weight either way. Growth was added during the build, because Palatino Linotype gives many letters far more room than P052 draws, and words such as Съешь fell apart in the first sheets.
4. Kerning comes from the donor's own Cyrillic pairs, corrected for the changed side bearings, so a kerned pair keeps the donor's gap. No pair of letters in any of the six languages overlaps by more than the same pair does in the donor, and letters that the donor keeps apart keep 12/1000 of an em or the donor's own room, whichever is less. Kerning opens the pairs that would stand closer (corrected on 2026-12-22 after the first review found such pairs). The licensed comparison that `tools/widths.py` runs for Germanium runs for these 12 styles too, on shaped Cyrillic text of the six languages against the Windows originals. Its text holds the 94 letters that all three originals have, in one line of words for each language, shaped as Cyrillic with the language named and kerning switched off and on: 72 cases, and any other number fails. With kerning off, every line width and line break is equal. With kerning on, our line changes by exactly the kerning that HarfBuzz finds in the same line, which a committed record holds, while `tests/test_serif.py` calculates each pair by itself from the donor's gap and both fonts' side bearings. The docs state that a document that turns on kerning can wrap differently. A removed kern, a kern with another value and a changed advance each make the comparison fail. U+02BC, U+040D and U+045D stand outside this text. A line with each of them is as wide as the same line with the character whose advance it takes, in every file.
5. NFC and NFD text give the same glyphs for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian in all 24 files. The donors have no regional forms, and the docs and specimens say that Bulgarian, Serbian and Macedonian text shows the Russian shapes.
6. The letters fit the Windows line box without exception. Tails shorten to the box. An accent moves down into it, by at most three quarters of its distance from the letter, and then flattens. The first plan allowed an exception for accents, but the built fonts showed that none was needed.
7. All existing characters keep their outlines, advances, kerning and features in all 24 files, by digests taken from the released files. OS/2 adds Unicode range 9 and code page 1251, and the DOS Cyrillic pages 855 and 866 only if every character of those pages is mapped. Whole masks are compared with the released files.
8. The name records, `CHANGES-<Family>.txt`, the licence files and all their copies, both specimen pages, the docs and the collection guide name the donor. No family, file or PostScript name uses a URW name.
9. The negative control is the released 1.001 font of each family: the four desktop files and the licence with digests under `tests/fixtures/`. The coverage assertion that the new fonts pass must fail on each. A missing fixture or zero cases fails.
10. `tools/widths.py` counts the letters in the 12 directly compared styles, and a test changes one advance by one unit and removes one measurement, and expects a refusal each time. `tests/rebuild_serif.py` gives the open fixtures the true inventory of each original: all 96 letters for Platinum, and all but U+040D and U+045D for Boron and Cerium. It moves the Cyrillic advances, reads every one back from the rebuilt files, and proves that the isolated recipe refuses a missing letter.
11. Version 1.002 moves in the fonts, the catalogue, the docs, both specimens and the change log together. The character grids, samples and preview of both specimen copies are built from the new fonts, and the old advice to fall back to Titanium or Gold for Cyrillic goes. The width report, quality report, Windows clipping record and publication numbers are refreshed.
12. After the last licensed use, `tools/rebuild.py --all --retire` rebuilds all 35 families equal to the published files and retires the selection. The findings file records the 35 equal results and the line `verified selection retired`. A line that says no rebuild ran is no proof. After the publication is committed, `python3 tools/windows_fonts.py check` registers the fonts of that commit in Windows for the time of the check, draws them in GDI and DirectWrite, and restores the prior state. It installs nothing. The lasting installation belongs to Impossible OS, which takes the fonts through `tools/os_sync.py`.
13. The release is built and checked in a separate worktree, the stage: fonts, reports, pack, pages and the reviewed digests. The suite, the pack check and the inventory check run there. Then `tools/serif.py publish` takes a clean checkout of the prior release and the stage, and installs the set into the main checkout, which still holds the prior bytes.

**Build order:**

1. Write the tests, the released fixtures and digests. Done when: the tests fail on 1.001 for the missing letters.
2. Fit and kern the letters and rebuild. Done when: all 24 files pass.
3. Refresh docs, specimens, reports and pack. Done when: the whole test suite and the pack check pass.

- [x] State in the docs of `platinum`, `boron` and `cerium` which scripts and code pages the original covers, from Microsoft's page of each font, apart from the letters added here. Done when: each cites its source and its donor, and the licence files carry the donor's notice. Cheaper substitute: memory.
- [x] Pin the 12 donors in `pack/bases.json` and add the letters in all four styles of each family. Done when: `tests/test_serif.py` finds every letter with its own donor's drawing in all 24 files, and the isolated rebuild equals the published files. Cheaper substitute: Regular only.
- [x] Count the letters against the originals in `tools/widths.py`. Done when: `docs/widths.md` says for each of the 12 styles that all shared letters match, the line comparison of contract item 4 passes on the licensed host, the open rebuild fixtures check every new advance, and the one-unit change and the missing measurement are refused. Cheaper substitute: the widths of the base.
- [x] Kern the letters and check accents and the preserved glyphs with HarfBuzz, and look at every style at 9 to 16 px and large. Done when: the test fails on a swapped letter, a removed kern, a kern with another value, a wrong OS/2 bit and a moved existing point, and the sheets and what they show are in `docs/reviews/02-fonts/serif/`. Cheaper substitute: default spacing.
- [x] Say in the docs and on the specimen pages that no native reader has reviewed the letters, and refresh the counts there. Done when: the test reads the sentence and the measured counts from all nine, finds no fallback advice for Cyrillic, and in a browser both specimen copies of each family load the new font, show every new letter in the grid and preview one chosen with the keyboard. Cheaper substitute: silence.
- [x] Publish the stage of contract item 13 with `tools/serif.py`. Done when: `tests/test_francium.py` runs its interrupted copy, full disk, failed read-back and edited file cases on this publisher too, and the reviewed inventory covers every changed release file. Cheaper substitute: copy the files by hand.
- [x] Commit: `fonts: Cyrillic for three serif families`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p test_serif.py` passes on the new fonts and rejects the released 1.001 fixtures, and `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0. On the committed release, `python3 tools/windows_fonts.py check` exits 0 on the licensed host with its desktop.

> **Verified:** 2026-12-23 | §10 | 4770d19d057cdc641378af64187c80d4ef0ccf32
> **Review:** `docs/reviews/d02-t02-s10.json`

## 11. Greek and Cyrillic in the display families

> **Started:** 2026-12-22T06:28Z

The font it replaces has these letters, so a document that uses them mixes two designs today.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Threat model:** Python 3.13 recipes and Python 3.13 or 3.14 callers on WSL with licensed Windows, and Linux CI with open fixtures only. One writer: this run holds the tree, and `tools/rebuild.py` holds the rebuild lock. The inputs are pinned open fonts, and the staging in `tools/rebuild.py` refuses a missing, changed, linked or special one. The Windows fonts, their measurements and the selection identifier never enter Git, logs or reports. `tools/display.py` publishes the reviewed inventory of the four families through the shared transaction in `tools/variable.py`: it checks every destination against the prior release before the first replacement, refuses any edited file and journals both versions, so an interrupted copy or a full disk returns to the prior set and a retry succeeds. The rollback moves the retained originals back and writes no font data. When the system refuses even that move, the journal and both versions stay on the disk, and `recover` restores the prior set once the cause is gone.

**Corrected 2026-12-22:** The old checkpoint passed with every letter absent, the Needs left out the licensed host, and no donor was named. Microsoft's pages of Bahnschrift, Comic Sans MS, Impact and Franklin Gothic list code pages 1253 and 1251 for all four. The donors are fonts of `google/fonts` at commit ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9, all OFL 1.1 without a reserved font name, compared with our letters at equal x-height: Sofia Sans in its four widths for Barium, Sofia Sans Extra Condensed for Iridium, Playpen Sans for Copper and Commissioner for the Greek of Francium. Each has a weight axis that reaches our stems. Comic Relief was refused for Copper: its two weights are far heavier than ours and 88 of its 164 letters do not interpolate. The build corrected two points. Barium takes three of the four widths of Sofia Sans: Semi Condensed for its normal width, Condensed for Semi Condensed and Extra Condensed for Condensed, because those need the least change of width. And the letters now follow our own fonts below the baseline and inside the line box, which items 2 and 7 describe.

The contract:

1. The inventory is the 170 characters of `CHARS` in `tests/test_calcium.py`: 69 Greek letters, the Greek marks U+037E, U+0384, U+0385 and U+0387, 96 Cyrillic letters and U+02BC. Barium, Copper and Iridium get all of it, Francium the 73 Greek characters. Some are mapped today: Δ Ω μ π and U+02BC in Barium, Δ Ω μ π in Francium, Δ Σ Ω π and U+02BC in Iridium, U+037E and U+0387 in Copper. Those glyphs stay as released and are not drawn again. So Barium and Iridium gain 165 characters, Copper 168 and Francium 69, and a test holds these four numbers and the list of kept characters by itself. A letter that the original lacks takes the advance of the letter without its accent, and the docs name it.
2. One shared module, `families/barium/source/display_scripts.py`, which `tools/rebuild.py` stages for Copper, Iridium and Francium as it stages `alphabets.py` for Germanium, fits a donor's letters to a target style: the weight axis is set so that the stem equals ours after scaling, capitals are scaled to our cap height and small letters to our x-height, and the oblique styles of Copper and Francium are slanted by our own angle. A descender is as deep as that of our own p, because Iridium, Copper and Francium have shorter ones than their donors. An accent keeps the donor's shape. A test holds the donor of each style and compares every new outline with it, while a kept character is compared with its release: the desktop and variable fonts with the donor at the fitted weight, the slanted styles with their upright drawing sheared, and every web font with its desktop file point for point. A swapped, duplicated, bent or wrong-style letter fails on each path.
3. Every letter has the advance of the original, or keeps the donor's proportions where that advance would distort it or make it touch its neighbour. The docs name each exception. Styles without an original follow the rule of their Latin letters: Copper Light and Light Italic take the advances that Copper Regular and Italic take, and the two variable Francium files, which keep the widths of Libre Franklin, keep the proportions of Commissioner at the masters of their own weight axis. A letter is narrowed only where its ink does not fit, and grows by up to 15 percent into a wider cell. Upright strokes keep their weight either way. A letter narrower than two strokes, such as і, ј or ι, has one upright and does not grow.
4. The default Cyrillic shapes are the standard ones. Sofia Sans draws Bulgarian shapes by default and the standard ones in `locl` for RUS, so the module takes the standard shapes as default and offers the Bulgarian ones to `BGR`. Barium's original has forms for Bulgarian, Macedonian and Serbian. The Bulgarian and Serbian т with three stems is left out, because its stems close up in the cell of the standard letter, and the docs name it. Each language is shaped by itself in every file and must select its own form, and a form has exactly the advance of the letter that it replaces, so a language tag never moves a line break. It also takes the kerning of that letter. The test compares the positioned advances of every pair of Cyrillic letters in each language with the default text, with kerning on, and a pair that is kerned in one language alone fails. Forms a donor lacks are named in the docs.
5. Kerning comes from the donor's own pairs, corrected for the changed side bearings, also for pairs with a kept character, and reaches Greek and Cyrillic text through their own script records. No pair of letters in Greek or in any of the six languages overlaps by more than it does in the donor, and letters that the donor keeps apart keep 2/100 of an em or the donor's own room, whichever is less. Kerning opens the pairs that would stand closer, by one amount for all languages, so that the widest need among the language forms decides (corrected on 2026-12-22 after the review of the serif families). An accent beside a capital keeps the donor's distance from it.
6. NFC and NFD text give the same glyphs for Greek, Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian in every desktop, web and variable file. The variable Francium files are checked at weights 100, 250, 400, 650 and 900 for outlines, advances, kerning and the line box.
7. The letters fit the Windows line box without exception. An accent that would pass it moves down, by at most three quarters of its distance from the letter, and then flattens. The first plan allowed an exception for accents, but none was needed.
8. All existing characters keep their outlines, advances, kerning and features in every file, by digests taken from the released files. `tests/francium_baseline.json` keeps its 20 digests: `test_prior_faces` compares the characters of the release alone, and the Book tests keep the same map in both weights, now with 1,085 characters. OS/2 adds the Unicode ranges and code pages whose characters are all mapped. Whole masks, line metrics and the glyphs of every Latin feature are recorded per file from the release, so a lost bit or feature fails in any style.
9. The name records, the licence files and all their copies, both specimen pages, the docs and the collection guide name the donor. No family, file or PostScript name uses a donor's name.
10. The negative control is the released version of each family under `tests/fixtures/`. The coverage assertion that the new fonts pass must fail on each. A missing fixture or zero cases fails. A second test replays the reviewed inventory from the released commit in a temporary folder and compares the result with the reviewed digests.
11. `tools/widths.py` counts the letters per directly compared style. It holds two reviewed lists for each style, the letters whose advance differs from the original by intent and the letters that the original lacks, and refuses any other difference or absence, also a listed letter that matches or is present after all. The docs name the same letters. Tests change one advance by one unit, remove one measurement of a matching and of a listed letter, and expect a refusal each time. The open rebuild fixtures check every new advance and prove that the isolated recipe refuses a missing letter.
12. The versions move in the fonts, the catalogue, the docs, both specimens and the change log together. The width report, quality report, Windows clipping record and publication numbers are refreshed.
13. After the last licensed use, `tools/rebuild.py --all --retire` rebuilds all 35 families equal to the published files and retires the selection, and the findings file records the 35 equal results, the clean width audit and the line `verified selection retired` for the published commit. The line `selection already absent, synced directory, no rebuild` is no proof: then a fresh measurement and a full retirement run again. After the publication is committed, `python3 tools/windows_fonts.py check` registers the fonts of that commit in Windows for the time of the check and restores the prior state. The check gains a probe for this section: in every face of the pack that has them, GDI and DirectWrite each draw every Greek and Cyrillic letter and every language form, one by one, and each must leave ink. An empty glyph fails in both engines, and the existing line-box comparison keeps finding clipped ink.

**Build order:**

1. Write the tests, the released fixtures and digests. Done when: the tests fail on the released fonts for the missing letters.
2. Fit and kern the letters, one family after the other, and rebuild. Done when: every file passes.
3. Refresh docs, specimens, reports and pack. Done when: the whole test suite and the pack check pass.

- [x] State in the docs of `barium`, `copper`, `iridium` and `francium` which scripts and code pages the original covers, from Microsoft's page of each font, apart from the letters added here. Done when: each cites its source and its donor, and the licence files carry the donor's notice. Cheaper substitute: memory.
- [x] Pin the donors in `pack/bases.json` and add Greek and Cyrillic to `barium`, `copper` and `iridium`, and Greek to `francium`, in every style. Done when: `tests/test_display.py` finds every letter with its own donor's drawing in every file, and a clean isolated rebuild of each family with the staged shared module equals the published files, and stops when that module is missing. Cheaper substitute: Regular only.
- [x] Count the letters against the originals in `tools/widths.py`. Done when: `docs/widths.md` says for each directly compared style how many match, the open rebuild fixtures check every new advance, and the one-unit change and the missing measurement are refused. Cheaper substitute: the widths of the base.
- [x] Kern the letters and check accents, language forms and the preserved glyphs with HarfBuzz, and look at every style at 9 to 16 px and large. Done when: the test fails on a swapped letter, a removed kern, a wrong form in one language, a form with another advance, a lost or extra OS/2 bit, a lost Latin feature, a bent letter in one slanted, static or web font, and a moved existing point, and the sheets and what they show are in `docs/reviews/02-fonts/display/`. Cheaper substitute: default spacing.
- [x] Say in the docs and on the specimen pages that no native reader has reviewed the letters, and refresh the counts there. Done when: the test reads the sentence and the measured counts from all twelve, and in a browser both specimen copies of each family load their own font file, the grid shows every new letter, and each new letter is as wide on the page as in the released font. The released older font in that place fails. Cheaper substitute: silence.
- [x] Publish with `tools/display.py`. Done when: `tests/test_francium.py` runs its interrupted copy, full disk, disk that stays full through the rollback, refused rollback move, failed read-back and edited file cases on this publisher too, and an edited last destination is refused before any file is moved or written, with its bytes kept and no journal left, and the reviewed inventory covers every changed release file. Cheaper substitute: copy the files by hand.
- [x] Commit: `fonts: Greek and Cyrillic for the display families`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p test_display.py` passes on the new fonts and rejects the released fixtures, and `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0. On the committed release, `python3 tools/windows_fonts.py check` exits 0 on the licensed host with its desktop.

> **Verified:** 2026-12-22 | §11 | b294fa48f881ed054cebf695347bfce3a9b3ae5a
> **Review:** `docs/reviews/d02-t02-s11.json`

## 12. Every remaining open point answered

`docs/collection/README.md` and the rough edges in 35 family docs list what was left. What no section above closes is decided here, so that nothing stays open without a word.

> **Started:** 2026-12-22T14:20Z

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Python 3.13 tools on WSL, and Linux CI with open files only. One writer holds the tree. The inputs are the family guides, the catalogue and the release files of this repository. The one font that changes, Lutetium Mono, is built in the offline isolated recipe with the licensed width selection, which stays out of Git and logs. A full disk or a stopped build leaves the published files as they were, because the build writes to its own folder and the files are copied only after every check has passed there.

The contract:

1. `docs/limits.md` has one part for the whole collection and one for each of the 35 families. Each family part has as many rows as the rough edges in that family's guide, in the same order. A row says what a user notices and then **Kept** with its reason, or **Planned** with the section that removes it.
2. `tests/test_limits.py` compares the counts per family and the set of families, refuses a row without an answer or reason, and refuses a second list in the collection guide. The texts are compared by eye, because the guide and the list are worded for different readers.
3. Three limits are closed here. Lutetium Mono 1.003 places combining accents in Oblique and Bold Oblique as in the upright styles, from the upright `mark` anchors moved by the slant, and a combining accent on such a letter takes no cell of its own. Titanium becomes the default for `serif`. The version labels of the substitution files and the site are held to the change log by a test, because three were old. The findings file names the commit of each closure.
4. Lutetium Mono keeps the characters, advances and spacing of 1.002 in all four styles. No outline moves in the upright styles, and none by more than one unit of 2048 in the oblique ones. Its glyph lists are in glyph order, as the font sanitizer of browsers requires. `tests/test_lutetium.py` compares the four desktop files with the released ones, and checks the accents in the desktop and web files. The released 1.002 fails the accent check.
5. The three weights of Neodymium, the clipping of old Windows apps, the letters that no native reader has seen and the shared family names each have a row. Decisions of the owner carry their date.
6. `fc-match` runs with a configuration that knows our fonts and our rules only. It has to give Titanium for `serif`, Indium for `sans-serif`, Tellurium Mono for `monospace` and Neon for `emoji`. The test fails, and does not skip, when `fc-match` is missing.
7. Another serif that a system installs and prefers still wins there by its own rules. A document that names a font still gets that font.
8. The versions, the catalogue, the guides, both specimens, the site, the change log and the pack move together, and the quality report has no new finding.

**Corrected 2026-12-22 after plan review:** Apply these points to the build and the release.

1. `tools/limits.py` installs the finished tree with the transaction of `tools/variable.py`, as `tools/display.py` does: the fonts, the guides, both specimens, the site, the catalogue, the rules, the reports and the pack. `tests/test_francium.py` runs its interruption, full disk, edited file and recovery cases on it and replays the release.
2. `tests/fixtures/limits.json` pairs every source entry with its answer: each rough edge of each guide with its row, and each open point that the collection guide held at 61cf14b with a row or with the change that closed it. The test refuses a missing, repeated, moved or reworded entry on either side, and a planted case proves each refusal.
3. The rules for `serif` follow those for `sans-serif`. The test adds four cases with real files: a document that names another installed serif gets that font, a rule file that is read earlier keeps its own choice, a Chinese page still gets the Chinese face for `sans-serif`, and a missing font named by a document still gets its stand-in. A rule file that is read later comes second to ours for all four generic names, and `docs/limits.md` says so. This replaces point 7 above.
4. The accent test shapes letters that have no finished form, in Latin, Cyrillic and Greek, in both obliques and both formats. The place comes from the upright and the slant of the drawing, not from the recipe. Planted faults must be refused: an accent moved by 100 units, an accent with a cell of its own and a list out of glyph order. Every web file has to pass the sanitizer that browsers use, in the quality check.
5. Before publication: the licensed width audit, the isolated rebuild of Lutetium Mono equal to the staged files, the pack and site checks, the quality report without a new finding, and a look at the accents from 9 to 16 px and large. The retirement that proves sections 9 to 11 and 14 covers this release too.
6. A **Planned** row names a section that exists and is still open, which the test reads from `todo/`. The findings file names the commit of each closure and the document that holds each dated decision of the owner.

**Corrected 2026-12-22 after round 1:** Lutetium Mono 1.003 goes further than the third point above.

1. Every combining accent of Latin, Greek and Cyrillic has a place on every letter, digit and sign in all four styles, and takes no cell. DejaVu's own places stay. The rest follow its rule: the middle of the cell, at the top or the foot of the letter.
2. The letters i and j, Cyrillic ones too, lose their dot under an accent. Underlines join from cell to cell, and a tie spans two letters.
3. No outline moves by more than one unit of 2048 in any style.

**Build order:**

1. Collect them. Done when: `docs/limits.md` has one row for each.
2. Answer them. Done when: no row is empty.

- [x] Collect every rough edge and open point into `docs/limits.md`, with its family and what a user would notice. Done when: the count equals that of the docs, which a test compares. Cheaper substitute: a summary.
- [x] Close the cheap ones in the build source. Done when: each names its commit. Cheaper substitute: leaving them.
- [x] State the rest as limits with the reason, among them the three weights of Neodymium (owner, 2026-12-15), the GDI clipping and the letters no native reader has seen. Done when: each row has an answer. Cheaper substitute: the word later.
- [x] Name a default serif in `substitution/45-impossible-os-fonts.conf`, which sets a sans and a mono but no serif. Done when: `fc-match serif` gives Titanium where only our fonts are installed. Cheaper substitute: leaving it to the system.
- [x] Replace the Open points of `docs/collection/README.md` with a link to `docs/limits.md`. Done when: one list is left. Cheaper substitute: two lists.
- [x] Commit: `docs: every limit of the collection is stated`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` exits 0, and the new test fails when its production change is reverted.

> **Verified:** 2026-12-23 | §12 | 60cbaea24eeb43b93dbb4ac49a8f20abed2e3c61
> **Review:** `docs/reviews/d02-t02-s12.json`

## 13. Germanium line breaks at the eight width exceptions

> **Started:** 2026-12-21T20:59Z

The four direct Georgia comparisons still have eight unequal shared advances each. Section 8 preserved the original layout and proved the new letters. Document compatibility at the inherited differences needs a separate comparison.

**Spawned-by:** D02 T02 §8 completion gap 3
**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** Python 3.11+ on WSL with licensed Windows, and Linux CI with open fixtures only. Reject missing, malformed, linked, special or changed inputs and protect against concurrent publication and retirement. The licensed Windows host supplies the original for local comparisons only. Keep its files, private measurements and selection identifiers out of Git and logs. Use public test strings and publish only agreement counts, observed breaks and explanations. Bound child lifetimes, preserve edits and verify writes.

**Corrected 2026-12-21:** The original comparison left shaping and selection recovery unspecified. Section 8 completion gap 3 governs all four items. Keep Germanium 1.103 unchanged. Compare shaped lines, including the ordinary control, on the licensed host using the installed reference through Windows text APIs. The saved advances alone cannot prove wrapping. State the engine, settings, break opportunities and measures so the comparison can be repeated. Use open fixtures for CI.

Keep the private snapshot as the durable retry record. Use the existing `tools/rebuild.py` rebuild lock and `tools/measure.py` selection lock, recheck identity and content under lock and retire only after full read-back and a passing audit. Refuse contention, changed selections, failed checks and interrupted writes with a nonzero exit and private-safe diagnostic. Retry with the preserved selection, or confirm synced absence after unlink. Exercise failure and retry with fixtures. Protect documentation edits with same-directory atomic replacement and read-back.

**Corrected 2026-12-21 after plan review:** Apply the following checks to the four items below.

1. Load the exact open faces privately. Verify the actual selected files and style per run. Reject fallback, simulation, substitution and missing glyphs with negative controls.
2. Require exactly U+0300, U+0301, U+0302, U+0306, U+0308, U+030B, U+030C and U+0326 per pair. Reject a same-count swap.
3. Recompute and verify the published comparison inside the locked retirement audit. A stale report immediately before retirement must leave the selection intact.
4. Publish the changed documents and proof together using the shared lock, expected original bytes, journal and verified read-back. Exercise competing edits, failed writes, interrupted publication and recovery.
5. Update the README digest in `docs/reviews/02-fonts/germanium/publication.json` and replay the original publication. Preserve every font byte.
6. Capture `tools/measure.py` output privately as described in `docs/private-metrics.md`, passing only the digest through IMPOSSIBLE_METRICS in memory. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` for the licensed comparison, then `command -p python3 -I tools/rebuild.py --all --retire`. Confirm the fresh run, failure and retry without disclosing the identifier.
7. Check expected break positions at and on both sides of the fit threshold for each pair and control. Include shaping-neutral marks. Exercise the same comparison with deliberately differing open fixtures and reject missing, repeated, swapped and changed results.

**Build order:**

1. Identify the exceptions and design comparisons. Done when: every measured discrepancy has a public test case.
2. Check wrapping and publish evidence. Done when: all four styles have reproducible results and documented limits.

- [x] Verify the eight differences per paired face through `tools/widths.py` using the licensed selection. Done when: missing inputs and a changed difference count fail and preserve the selection for retry. Cheaper substitute: read the previous report.
- [x] Exercise representative lines at narrow, boundary and wide measures in `tests/test_germanium.py`. Done when: every exception has a shaped example in each paired style and an ordinary-text control, and a planted break change fails. Cheaper substitute: compare isolated advances.
- [x] Record the individual exceptions, rationale and measured line-break outcomes in `families/germanium/docs/README.md`. Done when: readers can distinguish exact matches from shaping-dependent limits and the published report agrees with the licensed comparison. Cheaper substitute: repeat the total.
- [x] Verify the published claims and retire the selection using `tools/rebuild.py --all --retire`. Done when: the release inventory reads back, a failed verification leaves inputs intact and a successful run confirms retirement. Cheaper substitute: delete the snapshot manually.
- [x] Commit: `germanium: document layout at the eight width exceptions`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests -p test_germanium.py` passes and rejects a changed break.

> **Verified:** 2026-12-22 | §13 | 39589c714a8f83c20e6b33bfd5d8c44eefea3479
> **Review:** `docs/reviews/d02-t02-s13.json`

## 14. Cesium features reach Cyrillic text

> **Started:** 2026-12-22T06:34Z

**Corrected 2026-12-22:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-22T06:28Z; its review chain is kept as `docs/reviews/02-fonts/D02-T02-s14-chain1.md`.

Cesium has Cyrillic kerning, accent anchors, capital spacing, small caps and figure styles, but its Cyrillic script lists only the size feature in GPOS and nine features in GSUB. TeX Gyre Adventor ships that short list, and `families/cesium/source/cyrillic_post.py` adds its lookups to the features without adding the features to the script. Found on 2026-12-22 while building §10: `ТА` shapes with no kerning in all four styles, although 66 to 69 letters have pairs. Those pairs were never seen in use, and one model is wrong: л is kerned like a Latin v, which slopes the other way, so `Ал` overlaps in every style once kerning acts. The plan review found a second fault: і and ї have no accent anchor, because the recipe takes theirs from a Latin letter that has none, so an acute stands beside them. The font has no small capitals for Cyrillic, so that feature changes nothing there.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Threat model:** Python 3.13 recipes on WSL with licensed Windows, and Linux CI with open fixtures only. One writer holds the tree and `tools/rebuild.py` holds the rebuild lock. The private measurements never enter Git, logs or reports. The change adds no input file. `tools/cesium.py` publishes the reviewed inventory of the family through the shared transaction in `tools/variable.py`. It checks every destination before the first replacement and refuses an edited file, whose bytes stay as they are. An interrupted copy or a full disk returns every replaced file to the prior set, `recover` finishes a rollback that was cut short, and a retry succeeds.

**Corrected 2026-12-22:** the first plan review found that no publisher was named, that the threat model promised to restore an edited file, that the expected pairs came from the recipe under test, and that the figure checks could pass through the Latin script. The threat model, the build order and the items now say otherwise.

**Build order:**

1. Before any rebuild, keep the released Regular, digests of all eight released files and the released kerning pairs of each style under `tests/fixtures/cesium/`, and write the test. Done when: it fails on the released Cesium because the kerned and the unkerned run are equal.
2. Correct the kerning model of л and љ, give the Cyrillic script the features of the default script, one record for each tag, and rebuild. Done when: the test passes in all eight files and nothing else moves.
3. Refresh the reports and publish. Done when: the whole test suite and the pack check pass.

- [x] Shape the pairs of `families/cesium/source/cyrillic_post.py` in `tests/test_cesium.py` with kerning on and off, against the released Regular kept under `tests/fixtures/cesium/`. The expected pairs and values are the frozen ones of the release for each style, less those with л or љ on the side that was modelled on v. Done when: every other released pair acts with its released value in all eight files, no pair is new, the released font fails with `no Cyrillic kerning`, and a font without that lookup and one without the pairs of a single letter each fail. Cheaper substitute: read the feature list.
- [x] Add every default feature to the Cyrillic script of GPOS and GSUB in `families/cesium/source/cyrillic_post.py`, take л and љ out of the pairs of v, and give і, ї and every other Cyrillic letter that lacks one an accent anchor of its own. Where both scripts have a feature, the record of the default script replaces the Cyrillic one, and it must hold every lookup of the record that it replaces. Done when: text shaped with the script set to Cyrillic gets kerning, stress marks, capital spacing, proportional and old-style figures and the slashed zero in all eight files, each figure becomes the glyph that the feature's own lookup names, each feature removed from the script fails, an acute over each of the vowels а е є и і ї о у ы э ю я and their capitals stands within 25 units of where it stands over Latin x and H, measured along the slope of the style, and clears the ink by 40 units (corrected during the build on 2026-12-22, because the first measure ignored the slope), which і and ї of the release fail, no tag stands twice in the script, every default lookup is reached, the glyphs of the released Cyrillic features stay, and no pair that kerning tightens leaves less than 60 of 2048 units between its inks, which the released pairs of `Ал` fail. Cheaper substitute: kerning only.
- [x] Compare every outline, advance and Latin and Greek shaping result with the released files by digest in `tests/test_cesium.py`. The text is every pair of 56 Latin letters and signs, the Greek alphabet, figures, fractions, ligatures and marks, each with five sets of features, and the digest holds glyph names, advances and offsets. Done when: a moved point, a changed Latin pair, a changed advance and a changed Greek pair each fail. Cheaper substitute: compare glyph counts.
- [x] Look at kerned Cyrillic words and at stressed words with every vowel in the four styles at 9 to 16 px and large, and keep the sheets in `docs/reviews/02-fonts/cesium/`. Done when: no pair touches or gapes, and the README there says what was seen. Cheaper substitute: numbers only.
- [x] Rebuild with the private measurements, refresh version, docs, specimens, change log, quality and width reports, and publish the stage with `tools/cesium.py`, whose inventory lists all desktop, web, system and page copies and every report with the digests before and after. Done when: `tests/test_francium.py` runs its interrupted copy, full disk, pending recovery, failed read-back and edited file cases on this publisher too, an edited last destination is refused with no replacement call, no journal and its bytes kept, a replay of the real inventory from the released commit installs the set in a temporary checkout with every destination read back, the inventory equals the release files that differ between that commit and the stage, and `command -p python3 -I tools/rebuild.py --all --retire` rebuilds 35 families equal from a fresh measurement with a clean width audit and prints `verified selection retired`. The line that says no rebuild ran is no proof. Cheaper substitute: copy the files by hand.
- [x] Commit: `cesium: kerning, marks and figure styles reach Cyrillic text`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p test_cesium.py` passes on the new fonts and rejects the released fixture, and `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

> **Verified:** 2026-12-23 | §14 | e4a147050bdbcde31a3d2a4bc2f334c3f5112b50
> **Review:** `docs/reviews/d02-t02-s14.json`

## 15. Germanium Greek letters of one design
> **Started:** 2026-12-24T16:32:57Z

Seen on 2026-12-24 on the sheets of section 2: in Germanium Regular the π is much heavier than its neighbours, and the μ has a dropped tail that no other letter has. Both are Gelasio's drawings of a mathematical sign and of the micro sign. Section 8 kept them when it drew the other Greek letters from Source Serif 4. No other family mixes two designs in this way: 97 faces with Greek were compared. Gelasio also has nineteen Greek capitals and signs. The capitals that look like Latin ones rightly keep the design of the family. Δ, Σ and Ω are drawings of their own and are judged here.

**Corrected 2026-12-24:** the eight styles were looked at beside the donor, and the strokes were measured at half height. The bar and feet of π are too heavy in Regular, and its stems are too light in Bold (at most 120 units, where η has 156). μ has the dropped tail in every style. Δ has a sharp tip 83 of 2048 units above the capitals in three styles and 34 in Bold Italic, while Λ and Α stand level with Η. These three are drawn anew. Σ and Ω have the strokes and the height of Ε and Ο and stay. In the variable fonts the micro sign U+00B5 is a composite of μ and the increment sign U+2206 is one of Δ, so both signs get outlines of their own first. The old kerning is zero between the nineteen letters, so it stays. The current release is 1.105, and this section makes 1.106. Calcium does not change.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** The one of section 8: pinned open fonts, isolated offline builds on WSL and Linux with Python 3.13, the licensed Windows reader for Georgia, and one locked publication that recovers after an interruption, a full disk or a competing edit. Nothing private is written into the repository or a log.

**Build order:**

1. Name every Greek letter that Gelasio already had, and write the test that says for each whose drawing it is. Done when: the released fonts fail on Δ, π and μ, and on no other letter.
2. Draw them from Source Serif 4 with the fit of the other letters. Done when: the same test passes for every weight, on desktop and web.
3. Publish Germanium with its guides, sheets and reports. Done when: Pack is green on the stage and the fonts equal the isolated rebuild.

- [x] List the monotonic Greek letters that Gelasio 1.008 maps in `tests/test_germanium.py`. Done when: the list is derived from the pinned base and a letter that is added to or missing from it fails. Cheaper substitute: a list typed by hand.
- [x] Draw Δ, π and μ from Source Serif 4 in `families/calcium/source/alphabets.py`, in place of the glyphs that both masters have, and carry their outlines, bearings and variation deltas into the variable font in `families/germanium/source/scripts_vf.py`. Done when: `tests/test_source_serif_fonts.py` compares them with the donor at 400 and 700 in both slopes, on desktop and web, `tests/test_germanium.py` reads the variable fonts at 400, 500, 600 and 700 beside the static ones, and both refuse the letters of 1.105. Cheaper substitute: thinning the old π by hand.
- [x] Keep Gelasio's drawing for the micro sign U+00B5 and the increment sign U+2206 in `families/germanium/source/scripts_vf.py`, where each is a composite of the letter that changes. Done when: a test finds for both signs the released outline at 400 and 700, and one within a rounding of 1 of 2048 units at 500 and 600, in all 20 files, and another one than that of μ and Δ. Cheaper substitute: leaving the composites, which changes µm, µs and ∆ in Latin text.
- [x] Compare all 28 files of both families with the ones of 1.103 and 1.105, commit 2321b57, in `tests/test_source_serif_fonts.py`, and let `test_preserved_drawings_and_windows_marks` in `tests/test_germanium.py` except these three letters alone. Done when: every other drawing with its variation, all advances, character maps, line metrics, mark anchors and every kerning pair without one of the three are equal, no file of Calcium's fonts changes, and one moved point is found. Cheaper substitute: the older fixtures, which lack the letters that came later.
- [x] Kern the new letters with the module's own rules in `families/calcium/source/alphabets.py`. Done when: at least 56 units stay between the ink of any two letters on every row, each pair with one of the three is moved by no more than the donor moves it or this room needs, and a pair that is 40 units too wide is refused. Cheaper substitute: the old pairs.
- [x] Keep combining marks as they are on Δ, π and μ, in `tests/test_source_serif_fonts.py`. No monotonic Greek word puts one there, and 1.105 has no anchor for them. Done when: each of them with U+0301, U+0304 and U+0308 has the advance of the letter alone, and the mark lookups are those of 1.105. Cheaper substitute: no word about it.
- [x] Make the eight sheets in `docs/reviews/02-fonts/germanium/` again from the new fonts and look at them at 9 to 16 px and large. Done when: the findings file says for each style that the bar and stems of π and the stems of μ have the colour of ν and η, that μ has the donor's tail, that Δ is as high as Λ, and that µm, µs and ∆ look as before. A style that fails is corrected and looked at again. Cheaper substitute: the Regular sheet.
- [x] Correct the coverage and the version history in `families/germanium/docs/README.md` and both specimens. Done when: `tools/guides.py check` and `tools/site.py check` pass. Cheaper substitute: a line in the change log.
- [x] Publish with `tools/source_serif.py`, which holds the shared module and all files of both families, `families/germanium/source/scripts_vf.py` among them from now on. Done when: a stage with a green Pack is installed in one transaction, a failed write restores the prior set and the isolated rebuild prints `germanium: equal`. Cheaper substitute: copying the files.
- [x] Commit: `germanium: the Greek letters have one design`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p test_germanium.py` rejects the letters of 1.105 and passes on the new ones. `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

> **Verified:** 2026-12-25 | §15 | ff998507a497ab95c94a908d09943ae8b5d8e6bd
> **Review:** `docs/reviews/d02-t02-s15.json`

## Verification

- `docs/limits.md` has no row without an answer.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
