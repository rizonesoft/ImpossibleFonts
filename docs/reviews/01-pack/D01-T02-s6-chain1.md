# D01 T02 §6 Argon Narrow and the bitmap containers

## Plan self-check:

1. Compare the two family inventories with v2.007 and require equality after reviewed repairs.
2. Rebuild individually and together, exercise corrupt tool refusal and mutate TTF, WOFF2 and OTB after the build.
3. Require unchanged output paths, independent pixel checks and visible specimens.
4. Use the existing catalogue, verified fetcher, isolated worker and private selection.
5. Verified four SFDs, BDF inputs, the FontForge script, the copyright file and bdftopcf 1.1.
6. Check every consumer, including the site, pack and Windows import layout.
7. Cover extraction, metadata stability, public fixtures and changed glyphs.
8. Preserve both locks and verify publication recovery before adoption.
9. Use the licensed WSL host and public Linux workers.
10. Keep private data out of records and isolated tool logs.
11. The equality contract now matches the launcher and the negative check uses staged copies.
12. Compare original bytes after failures and verify successful retries before release.
13. The model covers downloads, paths, unsupported tools, isolation, measurement privacy, transfer errors and interruption.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T12:47:59Z
- Candidate: 0da7fc1e38b4f27daa329be0a2245f835c5fe0d4
- Effort: medium
- Lenses: plan
- Lines: 14
- Digest: 696068c2f1c665d8

1. **P1.** Argon Narrow can pass with incorrect measurements. §6 lines 309 and 321 require a response to measurements without defining the expected results. Path: A recipe uses Regular measurements for Italic, or updates desktop advances while leaving web metrics unchanged. Evidence: traced `families/argon-narrow/source/tools/build_argon_narrow.py:49-51,109-120,225-230,312` and `verify_argon_narrow.py:12-25`. The verifier prints discrepancies without failing. Require paired, independently calculated open fixtures covering all four styles in both formats, shared advances, vertical metrics, decoration metrics, unchanged controls and failure on disagreement.
2. **P1.** The new executable and extraction stages lack failure and recovery proof. §6 lines 303-305 and 319-321 require corrupt-tool refusal and a successful retry, but leave partial extraction, interrupted conversion, failed children, storage exhaustion and stale extracted files untested. Path: A full disk or interrupted FontForge run leaves an incomplete runtime or output for the next invocation. Evidence: traced `todo/01-pack/TODO-02-family-builds.md:145,161` and `tools/rebuild.py:356-381,585-588`. Require injected failures at download, extraction, execution and output transfer, including incomplete output after exit 0. Verify safe diagnostics, process-tree teardown, reusable locks, unchanged publications and successful fresh retry.
3. **P1.** The bitmap verification can accept broken character mappings. §6 lines 309 and 321 require cell agreement without complete independent read-back of the mappings and every container. Path: A PSF writer drops its Unicode table, or a web conversion changes a glyph while retaining the expected file inventory. Evidence: traced `families/bismuth/source/verify_bismuth.py:53-69,70-100`. The PSF check skips empty entries, the BDF is inferred from PCF and WOFF2 is never opened. Require complete CP437 and Unicode mapping checks, direct decoding of every format, dimensions, advances and pixel agreement, with negative fixtures for missing mappings and changed cells.
4. **P1.** Isolation and confidentiality have no acceptance test for either new worker. §6 lines 303-307 and 321 allow successful builds to stand in for proof of restricted access. Path: FontForge or its embedded Python inherits access to the snapshot, unrelated records, installed fonts, old outputs or network, or exposes selected data through diagnostics. Evidence: traced `tools/rebuild.py:480-482,509-539`, `families/argon-narrow/source/tools/build_argon_narrow.py:47-59` and `todo/01-pack/TODO-02-family-builds.md:157,163`. Require real launcher probes for both workers, distinctive open disclosure markers, successful and failing output inspection, and refusal of missing, stale or corrupt Argon selections while Bismuth remains independently runnable.
5. **P2.** The bitmap verification prerequisite is missing. §6 lines 295, 305, 318 and 321 provision only `bdftopcf`. Path: A clean WSL or CI installation has the PCF generator but lacks the decoder used for verification. Evidence: ran `bdftopcf -version` and `command -v pcf2bdf`, which returned `bdftopcf 1.1` and no decoder respectively. `families/bismuth/source/verify_bismuth.py:63-67` invokes `pcf2bdf` unconditionally. Provision and document the decoder or implement independent PCF decoding, then exercise missing-tool refusal and recovery.
6. **P2.** The stated build order depends on later work. §6 lines 313-320 require unattended isolated builds before integrating FontForge and OTB generation. Path: The implementer registers the catalogue commands and runs the first acceptance check. Evidence: traced `tools/rebuild.py:103-109,593-608,624-637` and `families/bismuth/source/make_otb.py:3-12`. Neither family currently enters isolated dispatch, and the isolated staging allowlist omits `small_figures.pe` and `COPYRIGHT.txt`. Put tool provisioning, explicit staging, family dispatch and the in-memory measurement adapter before the first successful build requirement.
7. **P2.** The equality checkpoint cannot establish complete inventory enforcement. §6 lines 309, 323 and 326 mutate only SFNT glyphs. Path: A recipe and its adopted publication both omit or rename the same bitmap output, or comparison stops checking compressed containers. Evidence: traced `tools/rebuild.py:429-460,557-561`. The comparator derives both inventories from the current trees. Require an independently pinned v2.007 path list against both trees, missing, extra and renamed path tests, and byte mutations of BDF, PCF, PSF and FON through compare-only with preservation and restoration checks.
8. **P2.** Argon Narrow adoption lacks functional typography regression checks. §6 lines 309 and 322 permit documented table changes and visual inspection without proving that shaping and positioning survive. Path: FontForge regeneration or source repairs alter composite placement, fractions, superior figures, localized substitutions or style linking. Evidence: traced `families/argon-narrow/source/tools/build_argon_narrow.py:114-120,260-287` and `.codex/skills/font-family-builder/reference/metric-matching.md:41-46`. Require independent shaping, composite and positioning comparisons, style linking, hinting and rendered checks across desktop and web faces against the approved release.
9. **P2.** The supported caller matrix is missing from the threat model and checkpoint. §6 lines 303 and 326 specify only Python 3.13 workers and one unspecified caller. Path: A licensed WSL host launches the rebuild with supported Python 3.14. Evidence: traced `docs/rebuild.md:11` and `todo/01-pack/TODO-02-family-builds.md:145,155,165`. Explicitly retain both Python 3.13 and 3.14 callers, run both locally and assert that each selects the pinned 3.13 worker.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## Writer note: contract corrections

1. Planned: paired measurements for every style, both containers, controls and failing verification.
2. Planned: exercise tool lifecycle, storage failure, process cleanup and fresh retry.
3. Planned: independent mapping and drawing checks through all seven bitmap formats.
4. Planned: verify launcher isolation and diagnostics with distinctive open fixtures.
5. Planned: decode PCF directly with FreeType and test missing generator recovery.
6. Planned: stage tool and recipe dependencies before the first acceptance build.
7. Planned: pin both output inventories and exercise byte-level compare-only mutations.
8. Planned: check positioning, composites, hints, shaping and style linking against v2.007.
9. Planned: exercise both caller versions with the pinned worker.
