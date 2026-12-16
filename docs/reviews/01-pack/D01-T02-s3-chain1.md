# D01 T02 §3 Sans families that match a replaced font

## Plan self-check:

1. Compare full inventories after isolated rebuilds and deliberately move a glyph. Require exit 1 and the affected face, path and table.
2. Specify missing metrics, dependency cycles, pin failures, timeouts and clean retry without changing source or released files.
3. A reason in documentation cannot excuse a failed comparison. Fix the source or deliberately version and publish a justified change.
4. tools/rebuild.py currently accepts --all or explicit family names. Its run function lacks dependency ordering.
5. docs/rebuild.md does not exist. Three family README files exist, six are missing. Catalogue build fields must be added.
6. Preserve the seven existing builds and historical private snapshot boundaries. Keep original attribution, licensing, glyph orders and metrics.
7. Require unknown, malformed, repeated and cyclic predecessor tests plus a positive propagation example that cannot use old copies.
8. Retain the rebuild lock. Consume private metrics without concurrent measurement or public reports.
9. Build on WSL with pinned Python requirements and verify Linux open-fixture CI without private data.
10. Validate plain files and staging paths. Do not follow symlinks or introduce hard-linked copies.
11. The checklist names nine families, build commands, readmes, dependency and difference checks. Link to pack/bases.json and docs/private-metrics.md.
12. Recover a failed build with a clean rebuild of the same dependency closure, preserving all published files.
13. Add an explicit threat model covering interpreter versions, WSL, Linux tests, local input trust and filesystem safety.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T02:53:16Z
- Candidate: 3ce03ae2d8fa3453292e0926f1241cab09dd0a48
- Effort: medium
- Lenses: plan
- Lines: 20
- Digest: c15516370f2953d4

1. **P1.** Equality can pass without rebuilding from source (lines 145, 153-162). Path: A migrated recipe reads existing released fonts or intermediate binaries instead of regenerating them from pinned inputs. Evidence: traced `tools/rebuild.py:378-415`, which stages sources but leaves released fonts accessible, and `families/argon/source/build_argon_1100.py:1-7`, which requires earlier Argon binaries. Require clean isolated builds with released references unavailable to recipes, regenerate every intermediate from verified bases, and compare against separately retained references. Apply the existing §1 isolation requirement at line 57 to all nine families.

2. **P1.** Private measurement disclosure has no effective regression checkpoint (lines 145, 147, 157, 165). Path: Normal Argon and Selenium UI builds emit private-derived measurements through existing logging. Evidence: traced `families/argon/source/build_argon_1100.py:79-85,144-145`, `families/selenium-ui/source/build.py:163` and `tools/rebuild.py:297`, which inherits command output. Require open fixtures with identifiable measurements and assertions covering successful and failed command output, staged logs, generated documentation and specimens. Verify that neither measurement values nor private snapshot identifiers escape.

3. **P1.** The glyph-mutation checkpoint accepts unrelated failures (line 165). Path: A changed Argon reference or staged font causes a pin, dependency, measurement or command failure before glyph comparison. Evidence: traced `tools/rebuild.py:398-417,438-450`, where all these failures return 1. Require an isolated mutation after successful generation, assert the expected family, file, `glyf` table and glyph diagnostic, then restore the fixture and prove a successful retry. Independently exercise desktop, variable and WOFF2 comparisons.

4. **P2.** Dependency refusal and recovery lack negative tests (lines 143, 145, 161). Path: A maintainer edits `after` incorrectly, or a predecessor fails while an earlier donor remains available. Evidence: traced `tools/rebuild.py:145-164,421-442`, which currently discards `after` and executes selected recipes sequentially, and `pack/bases.json:1017-1069,1163-1185`, which points to stored Argon copies. Require tests for every specified invalid graph, missing required donor edges, stale donor records and failed predecessors. Assert zero commands for invalid graphs, no dependent execution after predecessor failure, no cached fallback, and successful clean retry.

5. **P2.** The supported interpreter contract is inconsistent with the executable checkpoint (lines 141, 165). Path: A developer invokes the documented rebuild on WSL using CPython 3.14. Evidence: traced `tools/rebuild.py:454-478`, which replaces the caller with pinned Python 3.13, and `.github/workflows/pack.yml:23-30`, which tests only 3.13. Correct the threat model to distinguish supported callers from the pinned build interpreter, as §1 does at line 53, or explicitly implement and verify actual 3.14 builds. Exercise the supported interpreter combinations.

6. **P2.** Release completion has no executable acceptance criterion (lines 149, 158, 162-165). Path: The nine rebuilds pass locally while the corrected pack remains unpublished or the OS lane never receives its new pin. Evidence: traced `tools/os_sync.py:88-113`, which requires a clean pushed commit, publishes a tag and separately sends the release notification. Add a post-commit release step that verifies the published tag, commit and `system/` tree identity, confirms notification success and covers retry after partial publication without moving an existing tag.

7. **P3.** The fixed-path check can pass without proving relocatability (line 156). Checking four literal prefixes misses other absolute checkout paths. Exercise the documented recipes from a differently located scratch checkout and verify that all inputs and outputs resolve through supplied arguments.

8. **P3.** The difference ledger needs explicit creation (lines 145, 162). `docs/rebuild.md` does not exist at the candidate commit. Require its creation with the baseline release, affected outputs, reasons and final comparison results.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention
