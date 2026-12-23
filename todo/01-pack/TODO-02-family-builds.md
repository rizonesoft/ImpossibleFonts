---
schema_version: 1
id: family-builds
domain: 01-pack
status: done
title: "TODO-02 -- Family Builds"
---

# TODO-02 -- Family Builds

> **Goal:** Every family can be changed and built again on this machine, and its promise about widths can be proved.

> **Current state:** Measured 2026-12-16. Molybdenum rebuilt in T01 §1. The seven families below use open inputs. The private measurement inventory for sections 3 to 5 now covers 28 families including three originally assigned to section 1. The Windows references for those three are present. Argon Narrow and Bismuth have their own tooling work in section 6.

## Inputs

- `families/*/source/` and `families/*/docs/README.md`.
- `.claude/skills/font-family-builder/reference/metric-matching.md` and `licences.md`: proprietary fonts are read for numbers only.
- The licensed fonts in `C:\Windows\Fonts`, read only.

## Outcome

- A font is never edited as a binary: its source is.
- The claim "same widths" on the website is a test, not a memory.
- No number or file taken from a proprietary font is in this repository.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Families that need no measurements | T01 §1 | [x] |
| 2 | §2 | Private measurements of the replaced fonts | T01 §1 | [x] |
| 3 | §3 | Sans families that match a replaced font | §1, §2 | [x] |
| 4 | §4 | Serif and handwriting families that match a replaced font | §1, §2 | [x] |
| 5 | §5 | Remaining families that match a replaced font | §1, §2 | [x] |
| 6 | §6 | Argon Narrow and the bitmap containers | §2 | [x] |
| 7 | §7 | Width claims proved against the originals | §2 | [x] |
| 8 | §8 | Speed and size limits of every family | §7 | [x] |

## 1. Families that need no measurements

> **Started:** 2026-12-15T22:05:12Z

**Corrected 2026-12-16:** The original ten included three families that require private measurements. Sulfur Symbol's source README reads its own released output for Symbol line spacing. Manganese Math's build script and Nickel Mono's tools contain values read from Cambria Math and Consolas. Sections 2 and 5 now own those inputs and all three rebuilds. Reversing this split requires independent open sources for those measurements. The original claim that no family had been rebuilt was superseded by T01 §1.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with CPython 3.13 and 3.14 callers and pinned 3.13 builds. One source writer, concurrent runners excluded by the existing rebuild lock. Trusted reviewed scripts in ordinary directories without hostile local writers. Reject links, special files and escapes in staged trees. Treat downloads and archives as untrusted until verified against the pinned hashes.

**Corrected 2026-12-16:** The operator confirmed the Iodine overlap and authorized reference corrections under the revised runner brief. The old common scale depended on private measurements and let 298 mapped icons exceed the cell. Use only open Fluent drawing bounds, transform each icon uniformly to fit the advance and em, and preserve the mapping and advance. Remove proprietary measurement claims. Replace prohibited names in the affected generators. Compare against v2.003, documenting each intentional change, bump affected versions, regenerate fonts, web copies, both specimens, docs and the installed pack, then require equality against the corrected references. Keep unrelated tables unchanged.

Build only from verified inputs. In a clean scratch run with released fonts and unrelated families unavailable to recipes, retain references separately and compare after building. Exercise each documented invocation, Carbon without Calcium, checking every output including web and variable fonts and every collection face. Only the existing two head exceptions apply. On bad inputs, timeout, unsafe trees, failed recipe or mismatch require exit 1 naming family and cause. Preserve outside targets and retry from clean staging under the existing lock after correcting inputs and removing only the offending scratch entry.

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Compare every output with `tools/rebuild.py`. Done when: all seven families are equal.

- [x] Fit `families/iodine/source/build_iodine.py` drawings to their cells from Fluent alone, per the operator and plan finding 1. Done when: all 1019 mappings retain advances, none exceeds cell bounds and repeated icons have no colliding ink at small sizes in regression tests. Cheaper substitute: one measured scale.
- [x] Correct name records in the family generators under `families/` per the font builder licence rules and finding 2. Done when: tests inspect all name records for replaced names and corrected references, versions, documentation and specimens agree with the generated pack. Cheaper substitute: patching binaries.
- [x] Validate the entire staged tree after each recipe and qualify malformed input diagnostics in `tools/rebuild.py` per findings 4 and 7. Done when: `tests/test_rebuild.py` proves link and special file refusal, outside preservation, clean retry and family-qualified invalid catalogue failures. Cheaper substitute: checking only fonts.
- [x] Replace fixed folders with arguments in the build sources of `iodine`, `neon`, `neodymium`, `cobalt-mono`, `tellurium-mono`, `carbon`, `titanium`. Done when: all inputs and outputs resolve from the staged work directory and none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [x] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all seven, including WOFF2 generation and Carbon independent of Calcium. Cheaper substitute: a note in the README.
- [x] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: each documented command runs from clean inputs and produces the full matching inventory per findings 3 and 8. Cheaper substitute: the script as its own explanation.
- [x] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal` and the negative checkpoint below proves the cause per findings 5 and 6. Cheaper substitute: accepting a difference unread.
- [x] Commit: `fonts: families that need no measurements`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine neon neodymium cobalt-mono tellurium-mono carbon titanium` exits 0. Move a TrueType drawing point in scratch source with references unchanged, require exit 1 naming family, file and glyph, then reverse and require equality for all seven. For CFF and CFF2 expect the collection face index and table. Run pack check and the unit suite.

> **Verified:** 2026-12-16 | §1 | 31d931bde8215b0be2d65d65b6e7971d328d8448
> **Review:** `docs/reviews/d01-t02-s1.json`

## 2. Private measurements of the replaced fonts

> **Started:** 2026-12-16T00:39Z

**Corrected 2026-12-16:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-15T23:50Z; its review chain is kept as `docs/reviews/01-pack/D01-T02-s2-chain2.md`.

**Corrected 2026-12-16:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-15T23:10:59Z; its review chain is kept as `docs/reviews/01-pack/D01-T02-s2-chain1.md`.

**Corrected 2026-12-16:** Include the three families from section 1 in the former 22. Move the measured constants from Nickel Mono and Manganese Math out of tracked scripts and documentation into the private measurement workflow. Record only the necessary individual layout measurements, never a font table. Sulfur Symbol needs Symbol line spacing without using the released output.

The widths and line heights of the replaced fonts are facts read from licensed copies on this PC. They are kept outside the repository, as the licence rules of the skill ask.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Corrected 2026-12-16:** The earlier 25 counted Indium, which has no Windows counterpart. The 24 remaining families in sections 3 to 5 plus Argon Narrow, Cobalt Mono, Carbon and Titanium give 28. The latter three need measurements for the claims in section 7 only. Bismuth uses bitmap containers in section 6. Never read bitmap data. Record only actual reference styles, including the relevant Cambria collection face and variable reference files, and explicitly identify synthetic or unmatched styles. The live Windows probe passed. The ignored local settings now select an owned private directory.

**Threat model:** CPython 3.13 and 3.14 on WSL with local Linux storage and read-only licensed Windows inputs. Linux CI uses open fixtures. One trusted checkout writer, concurrent measurement processes using an exclusive nonblocking directory lock, no malicious concurrent filesystem mutation. Reject symbolic links, linked parents, special objects and traversal on every input and output. Require single-link regular files for public inputs, local fixtures and snapshots. Only the licensed read-only reference reader may accept an installed regular font with multiple hard links, directly in /mnt/c/Windows/Fonts, for a filename and face selected by the approved inventory. Reject repository output locations and unsafe output ownership. Treat malformed or missing inputs as errors. Protect against accidental commits of the measurement formats or Windows font files, including renamed files, not deliberate smuggling or arbitrary encodings.

Use the existing local settings reader. Publish a single complete private numeric snapshot outside the repository. Use an anonymous temporary inode on Linux, sync it and link it once under a content-derived name, then sync the directory and read back. The link is the durable commit record. No partial name survives interruption and no existing file is replaced or removed. Reuse identical owned snapshots only. Return 1 naming the affected input or operation without measurements on failure. Retry under the same lock after correction. Prove contention, interrupted publication, full disk, conflicting targets and preservation of earlier snapshots. Keep measurements private until the dependent builds finish.

**Corrected 2026-12-16 after plan review:** The migration includes the specimen generators, both specimen destinations, captured reports and failure messages. Use known-answer width, vertical, strikeout, cell, math, collection face and symbol-only fixtures. Supply the skill reader with a restricted font loader for the specified face and only the additional layout fields consumed by the builders. Use public symbol maps to query advances and center open drawings inside the resulting cells, never reading private ink boxes. Compare the inventory against independently expected styles, require nonempty coverage and test malformed and absent records. Identify variable defaults explicitly and measure other required locations through metric variations, without instantiating outlines.

Consumers select a snapshot by its explicit digest and verify its schema, inventory and measurements against a fresh restricted read. Test missing, damaged, stale and mismatched inputs through the consumer. Exercise the migrated consumers without the old files. Check both successful and failing diagnostics and regenerated pages for disclosures. Document `paths.metrics` in `.conclave/local.example.toml`. Check staged files, single commits and every commit in ranges, including a private file deleted before the tip. Section 7 owns retirement after the last dependent verification, using the directory lock, private ownership, schema and digest checks, with unrelated-file preservation and deletion-failure retry tests.

**Corrected 2026-12-16:** Chain 1 cannot prove that each original refusal test ran before implementation because its first run stopped at import. The prior review and that limitation remain on record. Use f7f8fdaf79fc8eb26226ca316a4969ccec88c4df as the existing implementation for this pass. Keep every original acceptance test, verify all five obligations again, and prove each new refusal before its fix. Replace generic exception printing in the command with operation-specific, non-disclosing diagnostics. Test the real command entry point with open fixtures. Report configuration, directory, contention, input, publication and readback failures with actionable operation names. Include the affected input filename for a missing font. Do not expose the output path, digest, measurements or arbitrary exception text. Handle a user interrupt separately with exit 130. Prove recovery before and after the atomic link, including a complete snapshot retained after a directory sync error. Record the individual red results against the unchanged baseline and the green results on the repair. Record already passing baseline controls separately and keep them green. Never substitute retrospective mutations for the original sequence.

**Corrected 2026-12-16 after the new plan review:** Verify the actual full name for each reference family, style and collection face against independent expected identities and verify the named variable location. Mark Vanadium ExtraLight as borrowing Regular and expose that distinction to consumers. Test substituted open faces. Check Windows families including Candara, Corbel and Constantia, later collection faces and clean open controls. Require nonzero exit codes for each planted fixture in each hook mode with a later removal in each range. Exercise failed and short writes, flush, link and both synchronization failures independently.

**Corrected 2026-12-16 after reconciliation:** The blanket link refusal conflicts with the required measurement on this host. At 84dc43b, 66 of the 94 distinct installed files had two links. Use the explicit input boundaries in the revised threat model. Do not copy, modify or remove any Windows font or link. Require read-only access, verified identity, face and location, with the same restricted tables and allowed fields. Test installed and local paths independently with open fixtures. Do not infer trust from a filename supplied by a caller. Preserve all prior regression and recovery checks. Chain 2 holds the command baseline and its repairs. Record any new red assertion before its repair on the new baseline, and retest all accepted obligations on the final candidate.

**Corrected 2026-12-16 after input review:** Prove the approved set of family slugs before directory enumeration. Require independent filename, face and location validation before reading installed files. Check rejection, preservation and retry for a hard-linked private snapshot at publication and selection. Protect migrated command diagnostics against disclosure of snapshot paths and digests with missing, damaged and unreadable input tests. Test renamed Windows bitmap containers through metadata alone, plus interrupted numeric snapshots before the widths field, in every hook mode. Use only open fixtures. Preserve the open Bismuth container.

**Build order:**

1. Inventory sources in `pack/families.json` and implement `tools/measure.py`. Done when: the restricted reader publishes all 28 families privately.
2. Move existing private inputs out of tracked files and protect the index with `scripts/hooks/pre-commit`. Done when: private inputs are refused and clean files pass.

- [x] List the 28 families and style references under `measured_from` in `pack/families.json` for sections 3 to 7. Done when: every reference resolves to its specified Windows filename and face and a missing file is reported by name. Cheaper substitute: guessing from a family name.
- [x] Document `paths.metrics` in `.conclave/local.example.toml`, configure it in ignored `.conclave/local.toml` and use the local settings loader in `tools/measure.py` per the licence rules. Done when: the real run publishes all 28 outside the repository, refuses unsafe paths and passes the publication and recovery tests above. Cheaper substitute: a folder in build/.
- [x] Use the font builder's `read_metrics.py` from `tools/measure.py` for the licensed measurements. Done when: a table access test forbids outline, hint, kerning and bitmap reads, public symbol slot lists drive symbol measurements, Cambria Math uses the correct face and the output contains only numeric measurements and code points under schema keys. Cheaper substitute: inspecting output alone.
- [x] Migrate measured constants and records in `families/` and `site/` per the Outcome and the correction above, including Nickel Mono, Manganese Math, Sulfur Symbol, Argon Narrow and both copies of slot_metrics.json. Done when: the private inputs have local replacements, tracked reports give counts only and affected consumers read private measurements or use independent open design inputs. Preserve the rebuild obligations in sections 3 to 6. Cheaper substitute: hiding tracked files.
- [x] Check staged, single-commit and commit-range content from `scripts/hooks/pre-commit` with regressions in `tests/test_private.py` per the licence rules. Done when: a planted measurement file and a Windows font are both refused by the staged check even after renaming, clean open files pass and tests never copy a Windows font into Git. Cheaper substitute: a line in .gitignore.
- [x] Verify the command refusal and retry contract in `tests/test_private.py` against `tools/measure.py` as specified in the correction above. Done when: each command case has a recorded baseline, each new refusal has an individual pre-fix failure and passing regression, private details stay out of diagnostics and a retry returns the complete expected snapshot. Cheaper substitute: testing exceptions only in internal functions.
- [x] Enforce the revised input boundary in `tools/measure.py` and `tests/test_private.py` per the threat model. Done when: the real run includes the installed multi-link inputs, open fixtures prove the boundary for public inputs and licensed references, and earlier snapshots remain intact. Cheaper substitute: treating every file under the installed directory as a reference.
- [x] Commit: `tools: measure the replaced fonts privately`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` on WSL processes all 28 families. Verify private readback and a clean repeat. Run `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests`, require exit 0, and prove each new refusal with a negative test before the fix. Run pack check and confirm the installed tree is unchanged.

> **Verified:** 2026-12-16 | §2 | 70d70794ef3747cd511c748800299cf2d88f50c3
> **Review:** `docs/reviews/d01-t02-s2.json`

## 3. Sans families that match a replaced font

> **Started:** 2026-12-16T02:55Z

**Corrected 2026-12-16:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-16T02:53Z; its review chain is kept as `docs/reviews/01-pack/D01-T02-s3-chain2.md`.

**Corrected 2026-12-16:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-16T02:51:46Z; its review chain is kept as `docs/reviews/01-pack/D01-T02-s3-chain1.md`.

Argon comes first, because Argon Rounded is built from it and Barium, Francium and Iridium borrow its symbols.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Threat model:** CPython 3.13 and 3.14 callers on WSL, pinned 3.13 recipe interpreter, Linux CI on 3.13 for open tests. One trusted checkout and trusted pinned recipes, one writer using the rebuild lock. Reject malformed catalogue and dependency records, external links, hard links and special files in recipe paths. No hostile concurrent path swaps. Include disk exhaustion, I/O errors, truncated files, crashes, signals, timeout and cancellation during staging, donor transfer, output generation and comparison. Do not trust prior work directories or inherited environment variables. Fail closed if isolation or a prerequisite is unavailable. Treat downloaded bases and private inputs as untrusted. Preserve pin verification, private snapshot restrictions and timeouts with full process group teardown.

**Corrected 2026-12-16:** Four families import generated Argon faces according to pack/bases.json. Argon Rounded uses them as bases. Barium, Francium and Iridium use them as donors. The old claim that five other families here borrow Argon symbols confuses the three other independent copies of geometric symbol code with generated input dependencies. Validate the closure of after, topologically order the requested subset and rebuild every predecessor once. Reject unknown, cyclic, repeated, malformed and self dependencies by name before running commands. Test reverse order, a standalone dependent and shared predecessors. Pass verified current predecessor outputs directly to the consumers. Never fall back to cached donor copies. Prove propagation with an actual transferred outline in each family in isolation.

**Verification:** Use the selected private measurements as documented in docs/private-metrics.md and the pinned source files in pack/bases.json. Pin all additional builder dependencies. Build into the isolated rebuild area without changing released fonts, snapshots or tracked files. Diagnose missing or stale measurements, missing bases and failed commands by family with exit 1, omit private values and allow a clean retry. Compare all 166 desktop, variable and WOFF2 outputs for the nine families. Record build times and reproducible commands. Document any real differences in docs/rebuild.md and settle them at source. A documented explanation never makes a failing comparison pass. A deliberate change to a published family requires the version, all formats, specimens, site, pack, visual checks and release. Keep the seven existing builds passing with private inputs unavailable.

**Input contract:** Run tools/measure.py under the licensed Windows host before building, select the verified digest via IMPOSSIBLE_METRICS and have tools/rebuild.py supply the trusted tools path and family selector to staged consumers. Remove legacy per-face metric directory assumptions and hardcoded private measurements including Selenium UI. Reject stale donor records and preserve dependency pinning through the underlying open source. Check source scripts and documentation for /root as well as the three original prefixes. Use stable source creation dates, preserve the existing comparison rules and test graph handling without private data.

**Name repairs:** Inspect every name and vendor ID including feature names and descriptions against the licence rules before adopting references. Remove prohibited names in source, including Argon and Vanadium descriptions, retain all required credits and test every format across all nine. Update versions, licences and catalogue as needed. Check advance, style, shaping, OTS, rendered specimens and both web copies against the release, isolating each approved difference. Regenerate the site and pack and release the new tree.

**Corrected 2026-12-16:** The first plan called both Python versions builders. Exercise the same rebuild from both callers, checking that the recipe interpreter is 3.13. Address all eight findings from the first review. Build all nine in a relocated clean scratch area with the released tree and any prior intermediates inaccessible to recipes. Regenerate intermediates including Argon 1.000 from verified bases. Supply verified numeric inputs in memory. Retain references outside the recipe view, then compare. The private directory, reference fonts and selected snapshot identifiers must remain inaccessible to isolated recipes.

**Refusal evidence:** In open fixtures use distinctive measurements and a snapshot identifier. Check successful and failing stdout, stderr, staged logs, generated documentation and specimen files for disclosure. Verify zero commands on unknown, cyclic, duplicate, malformed, self and missing required edges and stale donor records. A failed predecessor stops its dependents even with stale files available. Verify clean retry and no cached fallback. Mutate isolated generated copies only after success. For desktop, variable and WOFF2 separately require exit 1 from comparison with the family, path, glyf table and moved glyph named. Restore each scratch fixture and prove equality again.

**Release after green stamp:** Run `tools/os_sync.py release` on the clean pushed stamp with the next available version. Verify remote annotated tag, peeled commit, system tree and successful OS notification. Exercise retry after a failed notification using an isolated remote and test lane. Never move an existing tag. Record the real release in the lane announcement.

**Corrected 2026-12-16:** The previous contract left positive measurement proof, filesystem recovery and open CI setup implicit. At each new stage inject interrupted and failed writes, including donor transfer and final font generation. Exit 1 naming the family and step on detected failure, terminate the recipe process group, leave the lock reusable, preserve reference and snapshot bytes and never admit partial results. A killed run must not leave a child or a reusable donor. Recreate the complete dependency closure on retry. Treat a short or incomplete result as failure even after exit 0. Never print private data in a diagnostic.

**Positive evidence:** Use paired verified open fixture snapshots with distinctive widths and line metrics through the same in-memory consumer path. Independently assert generated advances and vertical metrics for the corresponding mapped styles of each family, including borrowed Vanadium, interpolated and unmatched styles and unchanged controls. Do not compare only the input records. Probe access to the identifier, snapshot directory and file, licensed fonts, released references, old intermediates, network and unrelated families from an open recipe through the real isolated launcher. Require failed access while the intended numeric input works. Keep the launcher environment minimal and close unrelated descriptors. The same isolation applies to ordinary measured rebuilds.

**Executable proof:** Add `tools/rebuild.py --compare-only <slug>` to compare existing staged fonts under the rebuild lock, without recreating or mutating them. Reject unknown families, missing or unsafe staging trees, mismatched inventories and damaged fonts. After the successful nine-family build, move a glyph in each format in turn and run this command for that family. Require the named diagnostics, restore the isolated output and require exit 0. Provision pinned uv and bubblewrap on disposable Linux CI in `.github/workflows/pack.yml`. Run the real uv entry point with the pinned build requirements on open inputs there, with no private snapshot or Windows dependency. Check both supported callers locally. A missing isolation tool is a named failure, never a skipped test or an unisolated run.

**Corrected 2026-12-16:** The launcher previously inherited uv and Python settings. Resolve the installed uv from trusted user and system locations and isolate its configuration, dependency set, working directory and Python 3.13 selection before launching the recipe process. Test hostile overrides using the documented entry point. Exercise comparison-only success and named failures from the CLI, including missing, truncated, extra, unsafe and unreadable outputs and a busy lock. Compare the complete tree before and after each refusal and prove clean recovery.

**Privacy and dependencies:** Retire the nine obsolete metric exporters and per-style file routes. Check all surviving files after success, failure and cancellation for distinctive open fixture measurements and snapshot identifiers, alongside output streams and generated pages. Regenerate Argon and Vanadium specimens separately with the other family inaccessible. Independently update the expected Argon fixture when testing an intentional donor change. Confirm every dependent consumes the new symbol through the real dependency route. An unapproved mismatch must still stop the batch.

**Separate adoption:** Store the complete original family trees in scratch before replacing any file. Use v2.004 as the baseline. Verify every intended reference path and table difference, rendering and names. Replace only reviewed complete outputs from a separate staging area, by atomic file replacement. Recover interrupted adoption by restoring only changed paths from the verified original inventory and compare every path and byte before retry. Exercise the interruption on scratch copies. After adoption require all nine distinct equal lines, exactly the baseline inventory of 166 outputs, per-format mutation diagnostics and successful restored comparisons. Rebuild the site and installed pack from adopted inputs and run the full gates before release.

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: the catalogue reader validates and discovers all nine recipes.
2. Integrate inputs and isolated staging, repair the sources, run each recipe unattended and compare every output. Done when: all nine are equal.

- [x] Replace fixed folders with arguments in the build sources of `argon`, `argon-rounded`, `vanadium`, `thallium`, `terbium`, `barium`, `francium`, `iridium`, `selenium-ui`. Done when: none of their files names `/home/user`, `/mnt/project-files`, `/tmp` or `/root`. Cheaper substitute: editing paths by hand.
- [x] Connect each staged generator to `tools/measure.py` per `docs/private-metrics.md`. Done when: each uses its verified records without persisting private measurements and a stale selection fails by name. Cheaper substitute: reuse an old export.
- [x] Repair names at source per the font builder licence rules. Done when: tests inspect every name in all nine families, including feature names, and versions, specimens, index and installed pack agree. Cheaper substitute: checking the family name only.
- [x] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all 9. Cheaper substitute: a note in the README.
- [x] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [x] Build Argon before the families that take glyphs from it, through `after` in `pack/families.json`. Done when: a changed Argon symbol reaches Argon Rounded, Barium, Francium and Iridium. Cheaper substitute: building in alphabetical order.
- [x] Create `docs/rebuild.md` from v2.004 and the isolated comparison. Done when: every affected output, difference, reason and final comparison result is accounted for. Cheaper substitute: recording final hashes alone.
- [x] Provision the open integration job in `.github/workflows/pack.yml` and exercise real isolated launches. Done when: paired fixture measurements affect the intended generated outputs and access probes and interrupted stages meet the contract. Cheaper substitute: testing a mocked launch.
- [x] Exercise the privacy, graph, interpreter and mutation cases above through `tools/rebuild.py` and open fixtures in `tests/test_rebuild.py`. Done when: each named failure and successful retry has recorded evidence. Cheaper substitute: any exit 1.
- [x] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: all nine are `equal` and `docs/rebuild.md` records each resolved difference and reason. Cheaper substitute: accepting a difference unread.
- [x] Commit: `fonts: sans families that match a replaced font`

**Test checkpoint:** With the private snapshot selected, `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py argon argon-rounded vanadium thallium terbium barium francium iridium selenium-ui` reports all nine distinct families equal with the exact 166 files and exits 0. The comparison-only command above exits 1 with the family, file, glyf table and glyph for each mutation and exits 0 after restoration.

> **Verified:** 2026-12-16 | §3 | dad08cf523b6c9957f2e08f131f1068fa983854d
> **Review:** `docs/reviews/d01-t02-s3.json`

## 4. Serif and handwriting families that match a replaced font

> **Started:** 2026-12-16T06:07Z

Silicon and Gold keep the widths of their base and match only the line height, which is stated on the website.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Threat model:** Licensed Windows reference fonts read on WSL, local Linux storage, CPython 3.13 and 3.14 callers with pinned Python 3.13 generators, open Linux CI. One trusted checkout writer. Serialize rebuilds with build/rebuild.lock and retain private snapshot locking. Trust reviewed recipes, validate catalogue inputs and hashes before use, reject links, special files and path escapes. Exclude hostile simultaneous path swaps. Include interruption, failed downloads, full disks, incomplete transfers and I/O errors.

**Corrected 2026-12-16:** The old plan claimed no host need, checked three fixed paths and allowed documented mismatches. All nine require measured input. Supply one verified family record from the selected private snapshot through the isolated launcher of §3. Use docs/private-metrics.md, pack/bases.json and docs/rebuild.md. Resolve no installed originals inside a recipe. Remove old folder loaders and hardcoded private values, including Silicon spacing and specimen output. Use line metrics alone for Silicon and Gold and preserve their open advances. Never record private numbers, source files or selection digests in build outputs or diagnostics.

**Reference:** Compare the 80 static fonts, six variable fonts and 86 web fonts against v2.005 using the existing table rules. Pin released creation times and preserve Silicon's two published variable web names. Correct prohibited replaced-font names at source under the font-family-builder licence rules. Retain original attribution and licences. For each changed family increment the version, explain each difference by file and table and verify all other content against the preceding release. Adopt only verified isolated results, regenerate both specimens, docs and system pack, check shaping and rendered glyphs and release the pack after green CI. Preserve the prior publication until verification. Restore interrupted adoption from a verified backup before retry.

**Recovery:** Preserve the §3 launcher, comparison and privacy contract. Refuse missing, malformed or stale selection, invalid pins, busy lock, interrupted generation, failed transfers and unsafe paths with exit 1 and a cause, naming the family and failing stage where known. Preserve released files, inputs and snapshots, stop process groups, discard disposable work on retry and prove a clean rerun. Test the existing recipes and run each new recipe alone and as a relocated batch. Use two sets of open fixture measurements in Linux CI to check the intended per-style width and spacing response, including unchanged advances in both line-only families.

**Corrected 2026-12-16 after plan review:** The earlier privacy check only covered new output. Remove historical reference numbers from current reports, source, documentation, both specimen copies and generated assets. Include Germanium width logs, Platinum specimens and Silicon documentation. Test all nine trees and public site copies. Keep licence credits intact.

**Style policy:** Copper Light and Light Italic inherit Regular and Italic. Germanium variables use matching upright or italic Regular and Bold endpoints, interpolated Medium and SemiBold widths, and default-master vertical fields for variable and derived instances. Gold upright styles inherit Regular except the directly mapped Bold. All italic styles use Italic. Gold variable defaults use Regular and Italic respectively. Silicon uses the mapped records for each size, weight and slope and its two variable defaults. Use direct records elsewhere. Check all null mappings and all mapped styles independently.

**Open proof:** Separate static and variable fixture inputs. Exercise all nine new families twice with distinguishable open records. Verify scaled hhea, typographic and Windows ascents, descents, both gaps and USE_TYPO_METRICS against the applicable policy. Preserve Gold's Windows clipping accommodation. Compare inherited and interpolated widths and vertical metrics, including variable instances at the supported static coordinates, both Silicon optical and weight axes and both slopes. For Gold and Silicon compare advances with instantiated pinned bases, independent of the adopted files.

**Publication:** Derive the exact font manifest from git ls-tree of v2.005 and require equality of paths in staged and adopted outputs. Test missing, extra and renamed files. Before adoption, back up the entire affected family trees, catalogue, docs, site and system including paths absent before the change. Verify bytes, publish by atomic replacement, simulate interruption and disk failure, recover every affected path and verify the original bytes and absence of new paths before retry. Preserve unrelated work.

**Release proof:** Run the full batch from isolated 3.13 and 3.14 callers with inherited overrides and verify pinned 3.13 execution. Exercise the same bootstrap as the documented shell command. Test failed notification and idempotent retry without moving a tag in an isolated release fixture. Once the stamp is clean, pushed and green, use tools/os_sync.py release with the next available annotated tag. Verify its remote peeled commit and system tree against the checked commit and verify delivery to impossible/main. Retry a failed notification at that same commit and tag.

**Build order:**

1. Verify pins and inspect release metadata. Implement the measured recipes and compare every file before adopting any repair. Done when: every discrepancy against v2.005 has a file, table, cause and verified resolution.
2. Regenerate affected outputs and verify the full batch against the adopted releases. Done when: each of the nine families is equal with its full inventory.

- [x] Replace fixed folders in the build sources of `calcium`, `germanium`, `platinum`, `boron`, `cerium`, `cesium`, `copper`, `gold`, `silicon` with staged inputs under §3. Done when: all nine build in isolation and no family file names `/home/user`, `/mnt/project-files`, `/tmp` or `/root`. Cheaper substitute: editing paths by hand.
- [x] Extend `tools/rebuild.py` and `tools/sans.py` under docs/private-metrics.md. Done when: the nine consume verified measurements with no legacy or embedded private input and preserve all published paths. Cheaper substitute: loading saved metric files.
- [x] Record the one build command of each in `pack/families.json` from pack/bases.json. Done when: the launcher runs each alone and in the group. Cheaper substitute: a note in the README.
- [x] Verify the measured responses and failure recovery in `tests/test_rebuild.py` and `tests/rebuild_sans.py` under the recovery contract above. Done when: both open batches pass on Linux and the named refusals preserve the reference and permit retry. Cheaper substitute: comparing only final files.
- [x] Repair and version affected fonts from `families/<slug>/source` under the reference contract above. Done when: desktop and web names pass, every table difference is justified, both specimens and the pack match, and rendered glyphs pass inspection. Cheaper substitute: changing metadata in the binary.
- [x] Write or correct `source/README.md` of each under docs/rebuild.md. Done when: each lists its verified bases, measured runtime and standalone command that reproduces the release. Cheaper substitute: the script as its own explanation.
- [x] Record the comparison against v2.005 in `docs/rebuild.md`. Done when: all 172 outputs are accounted for and all nine families report equal after repairs. Cheaper substitute: accepting a documented difference.
- [x] Commit: `fonts: serif and handwriting families that match a replaced font`

**Test checkpoint:** With the private selection, `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py calcium germanium platinum boron cerium cesium copper gold silicon` exits 0 with nine equal results and 172 paths. Move a glyph separately in one staged static TTF, variable TTF and WOFF2. For each, `command -p python3 -I tools/rebuild.py --compare-only <slug>` exits 1 naming the family, file, glyf table and glyph, leaves the staged tree unchanged and exits 0 after restoration.

> **Verified:** 2026-12-16 | §4 | a7dcb60a9b33da1508c1199b6b16c767504ca09f
> **Review:** `docs/reviews/d01-t02-s4.json`

## 5. Remaining families that match a replaced font

> **Started:** 2026-12-16T09:08Z

**Corrected 2026-12-16:** Retain all build, documentation and equality obligations from section 1 for Manganese Math, Sulfur Symbol and Nickel Mono here, after section 2. Each must rebuild equal from verified bases and private measurements, without released outputs as inputs. Tungsten Dings and Rhodium Web share one source, kept in both folders today.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Corrected 2026-12-16 after input inspection:** The old plan omitted the host, slot input staging, mirror consumers and changed placement. A documented mismatch cannot satisfy the launcher. A fresh build discards mutations, so use compare-only on each changed output.

**Threat model:** One trusted writer in WSL on a licensed Windows host, pinned Python 3.13 workers, Python 3.13 and 3.14 callers and public Linux CI. Preserve the private and build locks, isolated input and publication rules of sections 3 and 4. Reject unsafe links, special files and path escapes, corrupt or stale measurements, unverified downloads, malformed or altered slot maps and short transfers. Handle interruption, full disks and I/O errors with verified recovery. Exclude hostile simultaneous path swaps. No private numbers, reference paths, selection digests or proprietary data in public records, diagnostics or fixtures.

**Inputs:** Manganese Math, Sulfur Symbol, Nickel Mono, Lutetium Mono, Tungsten Dings and Rhodium Web need the private selection under docs/private-metrics.md. Supply only the requested family record. Indium builds from the flat pinned Inter 4.1 inputs without measurements. Use only verified pack/bases.json files, staged sources, pinned public maps and the isolated runtime. No installed font or released output in a generator. Remove obsolete loaders and unpinned downloads. Preserve hand drawing, hinting, licensing, style inheritance, mappings and layout obligations. Compare MATH, variable axes, monospacing, symbol placement and shaping independently.

**Shared symbols:** Keep the one public mapping, overrides, parser and recipe under the Tungsten source or shared public tools as appropriate. Use the same verified maps in measurement and generation. Rhodium keeps a guide, references the exact shared source and builds on its own with its four approved inputs. Tungsten has the extra Noto Sans input. Update all mirror assumptions in tests/test_private.py, tools/measure.py and docs/private-metrics.md. Check the historical placement changes against both approved releases and actual drawings. Check for clipped ink, wrong mapping or unexpected blank slots at representative sizes. Exercise each family without the other measurement record.

**Comparison:** Account for 62 static TTFs, four variable TTFs and 66 WOFF2 files at v2.006. Repair prohibited name records or rendering defects at source, preserve attribution, bump versions and verify every table difference before adoption. Follow section 4 for the rollback drill, both specimen copies, site, system, documentation, independent rendered inspection and annotated release after a green stamp. Require equality after adoption. Keep all 132 paths. Verify standalone builds, relocated batch and both open measurement sets, including desktop and web response, refusal, preservation and retry. Use compare-only for the three staged glyph mutations.

**Plan review corrections:** These acceptance checks apply to both open fixture batches, all desktop and corresponding web outputs and the v2.006 inventory. Change independent style and slot records within each batch and between batches. Compute expectations separately from the generators. Do not publish advances, scale factors, bounds derived from measurements or private line values in reports, diagrams, mapping tables or specimens. Regenerate and test all four symbol mapping CSVs, including existing publications. Run each shared document, sample and specimen generator without the other family's files or layout records.

**Symbol and math checks:** For Manganese scale selected MATH dimensions, hhea and typo fields to the open em, preserve percentage constants and the STIX widths and Windows box. For Sulfur verify public Adobe widths including the Euro and derive the line box from scaled Windows ascent and descent. For each Dings and Web slot verify its own advance, selected line box, open drawing identity and centered fit with a four percent margin, allowing rounding. Account for intentionally empty slots. Compare ink and layout to the previous release and document any justified differences.

**Mono checks:** For all Nickel styles use Regular's cell, line box and average, Italic's slant for the italic slope and Regular to Bold interpolation of underline and strike with the documented thickness floor. Keep the terminal grid upright. Check all 16 static faces and instance both variable fonts at all supported static weights. Lutetium's four styles inherit the Regular modal cell and line policy. Check grid joins, zero-width combining marks and clipping against documented exceptions at terminal sizes for both families. Check distinguishable mapped records and every inherited style.

**Indium checks:** Compare HarfBuzz shaping with pinned Inter for the changed defaults, reverse switches cv05, cv08, ss01, cv02, cv03, cv04 and cv09, fraction construction and kerning, with static faces and instances from both variable fonts. Fail unexpected differences and verify no selection is required.

**Recovery checks:** Pin the v2.006 path list independently and compare both staged and adopted trees. Test missing, extra and renamed paths. Exercise malformed or altered staged maps, unsafe shared source entries, incomplete transfers, missing or stale selections, lock contention, interrupted generation and storage failure. Require exit 1 and a safe cause, unchanged inputs and publications, then successful retry through the real launcher.

**Build order:**

1. Verify the public pins and the prior release. Remove duplicate inputs and integrate the isolated recipes. Done when: each family builds alone from its approved inputs.
2. Resolve each discrepancy and adopt verified repairs. Done when: a fresh batch matches all published files.

- [x] Replace fixed folders with arguments in the build sources of `manganese-math`, `sulfur-symbol`, `nickel-mono`, `lutetium-mono`, `indium`, `tungsten-dings`, `rhodium-web`. Done when: each builds in isolation and none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [x] Record the one `build` command of each in `pack/families.json`. Done when: tools/rebuild.py uses the correct inputs and one command for each of the seven, including flat Inter files. Cheaper substitute: a note in the README.
- [x] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [x] Keep the shared symbol source once, in `families/tungsten-dings/source/`, and name it from `families/rhodium-web/`. Done when: measurement, both isolated builds and the private tests use the single verified source under the shared symbols contract. Cheaper substitute: two copies that drift.
- [x] Exercise paired open measurements and failure recovery in tests and Linux CI under the input and comparison contracts. Done when: all six measured families respond as specified, Indium stays independent, and refusal and retry preserve inputs and publications. Cheaper substitute: testing only a successful run.
- [x] Repair names and glyph placement at source under the comparison contract. Done when: every difference is accounted for in docs/rebuild.md, affected releases and specimens are regenerated, and rendered glyphs and the system pack pass inspection. Cheaper substitute: correcting only desktop binaries.
- [x] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: all seven are equal with the complete v2.006 inventory. Cheaper substitute: accepting a difference unread.
- [x] Commit: `fonts: remaining families that match a replaced font`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py manganese-math sulfur-symbol nickel-mono lutetium-mono indium tungsten-dings rhodium-web` exits 0 with seven equal results and all 132 paths. Move one glyph separately in staged static TTF, variable TTF and WOFF2. For each run `command -p python3 -I tools/rebuild.py --compare-only <slug>` and require exit 1 with the family, path, glyf table and glyph, unchanged staged files and exit 0 after restoration.

> **Verified:** 2026-12-16 | §5 | 7178181509c23a875bb6eb3f5b73658bdc29b083
> **Review:** `docs/reviews/d01-t02-s5.json`

## 6. Argon Narrow and the bitmap containers

> **Started:** 2026-12-16T13:12Z

**Corrected 2026-12-16:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-16T12:45Z; its review chain is kept as `docs/reviews/01-pack/D01-T02-s6-chain1.md`.

**Corrected 2026-12-16:** The first plan review required the explicit Python 3.13 and 3.14 caller matrix. Reopen review on the wider threat model and retain all nine obligations and the implementation at bcd6242 for review against v2.007.

**Corrected 2026-12-15:** Bismuth moves here from §1 because its first complete rebuild requires the FontForge OTB step. Check `bdftopcf -version` and provision it from xfonts-utils if absent before building the PCF files.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Corrected 2026-12-16:** Argon Narrow needs a private selection and an isolated FontForge worker. Bismuth uses open inputs alone. Both retain the full equality requirement after any justified change has been reviewed and adopted. The first checkpoint compares a fresh build. A negative checkpoint must preserve its deliberately altered file and use compare-only.

**Threat model:** One trusted writer on a licensed WSL host, public Linux CI for open fixtures and Python 3.13 and 3.14 callers and local non-administrator Python 3.13 workers. Preserve the private selection, isolation, locking, comparison, publication and recovery boundaries of sections 3 through 5. Reject damaged downloads, changed cache bytes, unsafe links and path escapes, incomplete transfers, failed child processes and missing inputs. Exclude hostile concurrent path substitution. Never expose private values, paths or selection digests. Preserve existing publications on failure. Explain recovery and test a successful retry.

**Toolchain:** Pin the upstream Linux x86-64 FontForge AppImage by release, HTTPS address and SHA-256. Reuse verified fetching. Prove warm and cold operation and refusal of changed bytes before execution. Use fresh extraction from verified bytes outside the staged source tree without FUSE, system installation or administrator access. Isolate runtime inputs and execute only the verified tool for both builds. Check bdftopcf and pass it explicitly for Bismuth. Keep network access out of the workers.

**Inputs:** Argon Narrow takes four verified Liberation Sans Narrow SFDs, its small_figures.pe script and only its selected measurement record. Bismuth uses verified BDF inputs, the project cell and mapping sources and COPYRIGHT.txt. The ten OTBs come from the ten freshly built BDFs. Never use published fonts or installed substitutes as generator inputs.

**Comparison and adoption:** Pin the previous inventory at v2.007. Expect eight Argon Narrow files and 61 Bismuth files, including ten each of BDF, compressed PCF, compressed PSF, OTB, TTF and WOFF2 and one Windows FON. Require table equality for every SFNT and exact comparison for other containers. Set deterministic metadata in the recipes. Do not extend the comparison exclusions to hide tool drift. Verify bitmap cells against their drawings, including OTB, and inspect the rendered results. Test the private response with open measurements, the absence of a selection for Bismuth, and relocated builds. Retain the existing licensing notices. Repair prohibited replacement names in both families at source, bump affected versions, account for every table or container difference against the tag and follow section 5 for the publication drill, guides, specimens, site, system pack and release.

**Corrected 2026-12-16:** The renewed review requires independent v2.007 coverage for Argon Narrow, independent CP437 order and aliases for Bismuth, distinct changes to every consumed measurement field and the isolated positive checkpoint. Reject a lost mapping in either Narrow format and a change to the mapping source even after regenerating the bitmap files. Reference-only characters absent from the approved Narrow repertoire do not represent a loss.

**Verification after plan review:**

1. Use two open fixture sets with distinct style records for Argon Narrow. Check every shared advance, hhea, typo, Windows box, underline, strike, angle, useTypo and average in TTF and WOFF2, including unchanged controls. Make the verifier fail discrepancies. Compare glyphs, components, positioning, hinting and style links with v2.007. Shape fractions, superiors, local forms and alternates in both formats.
2. Exercise download failure, bad cache, partial extraction, stale runtime, interrupted or failed conversion, missing output after successful exit, failed transfer and storage failure. Verify safe diagnostics, terminated process trees, lock reuse, preserved publications and fresh retry.
3. Decode each BDF, PCF, PSF, FON, TTF, OTB and WOFF2 directly. Use FreeType for PCF so no pcf2bdf is required. Check all CP437 and Unicode mappings, dimensions, advances and pixels at each cell size. Break a mapping and a drawing in tests.
4. Probe both workers through the launcher for access to unrelated records, private files, installed fonts, network and prior outputs. Check success and error streams for disclosure markers. Refuse missing, stale and damaged Argon selections. Verify standalone Bismuth and refusal and retry for a missing PCF tool.
5. Check both inventories against an independent v2.007 path digest. Reject missing, extra and renamed paths. Run both relocated callers and verify the pinned worker.

**Build order:**

1. Provision and verify the tools, stage non-Python inputs, wire both isolated workers and pass the selected record in memory. Done when: each family has a single callable command.
2. Exercise the first builds, repair the sources and adopt verified changes. Done when: both families rebuild equal.

- [x] Replace fixed folders with arguments in the build sources of `argon-narrow` and `bismuth`. Done when: both build in isolation from staged inputs and none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [x] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for both. Cheaper substitute: a note in the README.
- [x] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [x] Fetch a pinned FontForge AppImage into `build/tools/` from `tools/rebuild.py`. Done when: it runs without an administrator and a changed byte is refused. Cheaper substitute: asking for a system package.
- [x] Build the OTB files of Bismuth with it. Done when: all ten equal the committed ones. Cheaper substitute: leaving them out.
- [x] Exercise both isolated recipes in Linux CI with verified public inputs. Done when: the Argon Narrow measurements affect the intended fields, Bismuth runs without a selection, all ten OTB strikes agree with the fresh cells and a corrupt tool is refused. Cheaper substitute: counting files.
- [x] Repair replacement names and deterministic metadata at source. Done when: every table and container difference against v2.007 is accounted for in docs/rebuild.md, affected releases are versioned and regenerated, both specimen copies and the pack pass inspection, and failed adoption is recoverable. Cheaper substitute: accepting previous metadata.
- [x] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal` with all 69 paths under both relocated Python 3.13 and 3.14 callers using a Python 3.13 worker. Cheaper substitute: accepting a difference unread.
- [x] Commit: `fonts: argon Narrow and the bitmap containers`

**Test checkpoint:** `command -p python3 -I tools/rebuild.py argon-narrow bismuth` exits 0 with two equal results. Exercise both supported callers with conflicting Python and uv settings. Move one glyph separately in an Argon Narrow TTF and WOFF2 and one Bismuth OTB. Separately change a byte in each of BDF, PCF, PSF and FON. Run `command -p python3 -I tools/rebuild.py --compare-only <slug>` each time. Require exit 1 identifying the file and table or byte difference, unchanged staged files and exit 0 after restoration.

> **Verified:** 2026-12-16 | §6 | 26abf78c3f16bbb905bbfff7c5ec193fd2a8711f
> **Review:** `docs/reviews/d01-t02-s6.json`

## 7. Width claims proved against the originals

> **Started:** 2026-12-16T16:44Z

**Corrected 2026-12-16:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-16T15:20Z; its review chain is kept as `docs/reviews/01-pack/D01-T02-s7-chain1.md`.

The website and the README say that 20 families keep the exact widths of the font they replace. That was measured elsewhere and never here, and a change to a font could break it unseen.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Corrected 2026-12-16:** The advertised count is a hypothesis. Determine exactness for direct counterparts alone. Name every null variant and the borrowed Vanadium style separately. Cover the full reviewed inventory, including collections, selected reference locations, static fonts, default variable faces and public symbol slots through Windows symbol cmap 3,0 at F000 plus the slot. Compare all shared advances as exact fractions of em, with the largest absolute difference expressed as an aggregate in em. Reject empty intersections, absent required symbol slots and changes in coverage. Report only equality for each hhea and typo line field, the Windows pair and useTypo. Do not infer identical wrapping from equal advances.

**Threat model:** One trusted writer on licensed WSL, supported Python 3.13 and 3.14 callers and isolated 3.13 build workers, with public Linux CI using open fixtures. Treat external font files, inventory, maps, local configuration, command inputs, caches, Markdown and snapshots as untrusted. Preserve section 2 protections for installed read-only references and private files, including ownership, permissions, hard links, special entries, path escapes and symlinks. Preserve the rebuild lock, private lock, isolation and diagnostic redaction. Exclude hostile concurrent path replacement. Test competing lock users, interruption, I/O errors and retry. Never publish raw reference values, paths or snapshot identifiers. Permit only aggregate width results and equality indicators. Retire only the selected owned, validated snapshot after dependent verification. Never delete unrelated files.

**Proof:** Test one-unit changes in exact and partial families, equal counts with altered public widths, line movement, symbol coverage, different units per em, stale claims and versions, duplicate and malformed data, explicit non-direct variants and private failure paths. Compare regenerated reports exactly with a dated ledger and bind the public layout independently of the counts. Use public layout checks after a successful family build, including the three open width claimants. No new selection requirement for any open build. Keep table comparison and compare-only semantics intact. Verify that a staged change fails even when the publication shares it. Run the full group and standalone audit before retiring the live snapshot. Document remeasurement for future runs. Verify retirement and retry on open fixtures before the final live operation.

**Publication:** Use a structured catalogue classification tied to report rows. Correct claims at every source including specimen generators, both copies, family guides and the index. Preserve licensing and comparison attribution. Build and check the site, inspect rendered changes and verify pack identity.

**Corrected 2026-12-16 after plan review:**

1. Compare desktop and web advances, mappings and line fields independently for each style including defaults and Silicon and Nickel Mono filename aliases. Detect a web-only change even when staged and published bytes agree.
2. Use `command -p python3 -I tools/rebuild.py --all --retire` only as the final licensed operation. Hold the rebuild lock throughout, verify the same explicit selection under the private lock before and after the batch, require successful complete rebuild and width audit, then retire through tools/measure.py. Reject competing, failed and interrupted builds without deletion. Ordinary commands retain their selection.
3. Correct both shared substitution sources, affected family instructions, embedded copies and generated pack. Verify identical mappings and font files. Release the new system tree.
4. Check public wording against the measured classification and direct-style scope, including the total. Mutate the README, family guide, generator, index, both specimen destinations and substitution text. Run site and pack build and check and inspect rendered changes.
5. Synchronize the private directory after unlink. Distinguish failure before removal from uncertain completion. Retrying a verified absent selection synchronizes the directory and reports absence without claiming a new build. Test interruption and storage errors on either side of unlink and preserve unrelated snapshots.
6. Establish a good baseline, mutate a valid Argon advance by one unit in a disposable copy and require the affected style, changed equality count and maximum difference with unchanged control rows. Restore and recheck. Exercise every line field independently with open known answers.

**Corrected 2026-12-16:** [The first candidate](https://github.com/rizonesoft/ImpossibleFonts/actions/runs/49846086723) passed completion review but the hosted recovery fixture adopted both Rhodium Web files without their public fingerprint. Its clean review cannot certify the repair. Extend the public check to prove that the old fingerprint fails on the matching open pair, then adopt the fingerprint of that pair in the disposable catalogue alone and repeat every existing recovery check. Require the full open remaining suite before the repaired candidate goes to review. Keep the verified licensed build, audit and retirement evidence from chain 1 for unchanged production inputs and code. If these change, remeasure and repeat their dependent verification.

**Corrected 2026-12-16 after renewed plan review:** Check each numerical width claim in its own context, including separate metadata, prose and fact panel occurrences. Mutate the Germanium prose in all copies while retaining the correct metadata. Verify both internal revision and name version of each measured desktop and web file. Compare a single aggregate digest of shared public character membership across all paired styles, without reference-only codes, private identifiers or measured values. Test an exchange of shared characters that preserves every reported count and line result. Rebuild, audit and retire the freshly measured selection again.

**Build order:**

1. Write `tools/widths.py`. Done when: it prints one line per style.
2. Correct the words. Done when: no page claims more than was measured.

- [x] Compare every shared character of every style with the private measurements in `tools/widths.py`. Done when: it prints how many are equal, how many differ and the largest difference, and no number of the original. Cheaper substitute: a sample of letters.
- [x] Compare ascent, descent and line gap the same way. Done when: a family whose lines would move is named. Cheaper substitute: widths alone.
- [x] Write the counts into `docs/widths.md` with the date and family versions. Done when: every family that claims a match has a row. Cheaper substitute: the old report.
- [x] Correct each claim that is not true in `README.md`, `pack/families.json`, `site/index.html` and the family docs. Done when: a test compares the claim in `pack/families.json` with the row and both specimen copies are current. Cheaper substitute: rounding up.
- [x] Run the public checks from `tools/rebuild.py` after a family is built. Done when: a changed width in a matched family fails the rebuild and the Rhodium Web recovery fixture rejects a stale digest and recovers with the verified pair and its own digest. Cheaper substitute: remembering to.
- [x] Retire owned private measurements in `tools/measure.py` after the dependent checks per section 2. Done when: retirement under the same lock validates ownership, schema and digest, preserves unrelated files and recovers from deletion failure. Cheaper substitute: leaving the files behind.
- [x] Commit: `fonts: the width claims are measured`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` exits 0, and exits 1 when one advance width of Argon is changed by one unit.

> **Verified:** 2026-12-16 | §7 | 8f9138c7459684cf4eeac8efcdb404929934f8fe
> **Review:** `docs/reviews/d01-t02-s7.json`

## 8. Speed and size limits of every family

The operator decided on 2026-12-22 at 20:44: "Speed tests and low resource usage tests should be build into all Impossible repos." For this repository the watcher's report names limits on the file size, load time and layout time of each family, and on the time of the full build. Nothing fails today when a font grows, gets slower or takes longer to build. Reports of the font checkers cover correctness only.

**Measured 2026-12-22 on commit 23ef66c, with the computer busy, as a first look:** the least processor time of seven runs. One file and 13 glyphs at 16 px load in 0.08 to 0.71 ms. A text of 1,940 characters is laid out in 0.05 to 0.52 ms, and in 2.25 ms for Neodymium. The fonts of one family take from 0.01 MB (Molybdenum) to 115.76 MB (Neodymium), and the 264 files of the pack take 172 MB. The seven families from Neon to Vanadium were not timed. The GitHub check of 94658fa took 44 minutes from start to end, and its longest job 42.

**Corrected 2026-12-22 after the plan review:** the first version gave every limit a tenth, refused a zero, asked seven runs of a build and held no limit for all builds together. These rules replace it.

**Rules:**

1. A family has one budget. Each value below is the most that any face of the family costs, or the sum over its files, so a slower face counts wherever it stands in a collection. A small file that grows inside the budget is no fault.
2. `tests/fixtures/speed.json` holds what was measured, as `measure` prints it. `check` computes the limits. A count or a size may grow by a tenth, rounded up to a whole number. A time may double. A measured zero stays zero: a family without layout lookups or instructions fails when it gets one. Raising a budget is a changed line in that file, with the reason in the commit.
3. Work is counted: bytes of the installed files in `system/`, bytes of the web fonts, glyphs, layout lookups, points of the largest glyph with its components, and bytes of instructions. Points of CFF and CFF2 glyphs are counted from their drawn outline, and their instructions are 0. A bitmap-only file has 0 points. These counts are the same on every computer and find gradual growth.
4. Load and layout are timed on each installed face. Load opens the face in FreeType and renders the first 13 mapped glyphs at 16 px, or at the only size of a bitmap font. Layout shapes one text for each script with 20 or more characters in the font, each with its own script and direction, made of 400 characters of that script in a fixed shuffled order. A symbol font is shaped as one text of the script `Zyyy`.
5. A time is processor time, the least of seven, divided by the least of seven of the same work on the reference font `tests/fixtures/symbols/Iodine-Regular.ttf`. A family over its time is measured again, and it fails only when three rounds in a row are over.
6. A build is one sample. `tools/rebuild.py` takes the processor time of each family's process tree from `resource.RUSAGE_CHILDREN` and divides it by a fixed hashing task that it times at the start. A build may take double its measured value, and the whole of `--all` one and a half times the measured sum. All families are built and compared first. Then an overrun ends the run with 1 and names each value. It never stops a comparison or a retirement, and it prints a family name and two numbers only.
7. `tools/speed.py` writes nothing. `check` exits 0 when all hold, 1 with one line for each value over its limit, and 2 when an input is missing, linked, damaged or doubled, or a value is absent, negative, not finite or not a number. It prints no traceback.
8. The unit tests run `check` on the published fonts, so each Pack run compares them.

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with pinned dependencies, and Linux CI. The inputs are the published fonts of this checkout and the fixture of limits. One reader, no network and no change to any font. A missing font, a linked or special file, an unreadable fixture, a doubled key, a limit of zero or a value that is not a number stops the check with a nonzero exit. A busy computer must not turn a good font red: the counts decide, and a time must be over its limit in three rounds before it fails. No private measurement and no Windows font is read.

**Corrected 2026-12-22 while it was built:** three numbers of the rules changed, each after a measurement.

1. A time may double and take half a unit more. On a busy computer Rhodium Web once took 0.75 against a budget of 0.26, with the same font.
2. Half of each text comes from the first 60 characters of its script. A text of rare letters alone never met a kerned pair in Vanadium and Thallium.
3. The planted glyph has 30,000 points, because FreeType refuses more than 32,767. In the time test 13 glyphs have 9,000 points each.

**Corrected 2026-12-22, the threat model of the build part:** the paragraph above describes `tools/speed.py`. The time limit of builds lives inside `tools/rebuild.py`, which reads private measurements and Windows references for some families and may fetch a pinned base. It keeps its own isolation and lock. The timing adds no input to a recipe and no path, digest or measured width to its output.

**Build order:**

1. Measure all 35 families and write the budget. Done when: the fixture holds every value for every family, and a second measurement stays below every limit.
2. Add the check and its planted faults. Done when: each fault fails its own limit and the published fonts pass.
3. Hold the time of each build, of all builds and of the workflow jobs. Done when: an overrun is reported after all fonts are compared.

- [x] Write `tools/speed.py` with `measure`, which prints the six counts and two times of each family. Done when: a test copies the output into a fixture and `check` accepts it. Cheaper substitute: one style of each family.
- [x] Shape each script by itself in `tools/speed.py`. Done when: a test shows that every script with 20 characters occurs, that all its characters are in the font, and that the text changes its width when kerning is off in each family that has kerning. Cheaper substitute: the same English sentence for all.
- [x] Record `tests/fixtures/speed.json`. Done when: three checks in a row pass on a busy computer. Cheaper substitute: one limit for all families.
- [x] Refuse a damaged input in `check`. Done when: a missing and an extra family, a missing value, a doubled key, a Boolean, a negative and an infinite number, a linked, a missing and a damaged font each give exit 2 and one line. Cheaper substitute: the family names alone.
- [x] Run `check` on the published fonts in `tests/test_speed.py`. Done when: the test calls the command, the Pack run is green with it, and it takes less than two minutes there. Cheaper substitute: a command that somebody runs by hand.
- [x] Plant a fault for each count in `tests/test_speed.py`: a padded table, an added glyph, a lookup, a glyph with 30,000 points and added instructions, one of them in the last face of a collection, and a first lookup in a font without any. Done when: each one fails its own value alone, and a value at exactly its limit passes. Cheaper substitute: a changed limit.
- [x] Plant a fault for load time and one for layout time in `tests/test_speed.py`, with the counts of the faulty font as the budget: 9,000 points in each of the first 13 glyphs, and 2,000 lookups on each letter. Done when: each fails on its time alone, one slow round passes, and three slow rounds fail. Cheaper substitute: a pause in the test.
- [x] Time each family's build in `tools/rebuild.py` and pass the module to the staged copies of the tests. Done when: a planted slow recipe is named, a sum over its limit fails while each family passes, and a wrong font after a slow family is still reported. Cheaper substitute: the time of the whole run alone.
- [x] Measure the build of all 35 families once and record it in `tests/fixtures/speed.json`. Done when: the file holds a value for each family and the sum. Cheaper substitute: the open families alone.
- [x] Set `timeout-minutes` of each job in `.github/workflows/pack.yml` from the longest time in its green runs, up to ten, as recorded in `tests/fixtures/speed.json`. Done when: a test refuses a job without a limit, a job without a record, and a limit over double the record rounded up to five minutes, the Windows job and every matrix part included. Cheaper substitute: keep 60 minutes for all.
- [x] Tell a contributor in `docs/rebuild.md` how to measure and when a budget may rise. Done when: the page names the two commands and where the reason goes. Cheaper substitute: a comment in the fixture.
- [x] Commit: `tests: speed and size limits of every family`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest tests.test_speed` passes on the published fonts and rejects each planted fault, and `uv run --no-project --with-requirements tools/requirements.txt python tools/speed.py check` exits 0.

> **Verified:** 2026-12-23 | §8 | 45c426b1857844c4579d4c4b1d7044a7de59306d
> **Review:** `docs/reviews/d01-t02-s8.json`

## Verification

- `command -p python3 -I tools/rebuild.py --all` and `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` exit 0.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
