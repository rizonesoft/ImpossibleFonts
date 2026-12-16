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
13. The corrected threat model names WSL callers 3.13 and 3.14, pinned 3.13 recipes, Linux tests, local input trust and filesystem safety.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-16T02:55:39Z
- Candidate: 9927896022ae2a2bbf21e4038f712843320daeb4
- Effort: medium
- Lenses: plan
- Lines: 16
- Digest: 7b6d15ebbbc7f85f

1. **P1.** Private measurement consumption has no positive proof (lines 149, 153, 155, 165, 171). Path: A family generator validates the selected snapshot but ignores its measurements, retains previous constants or assigns another style's records. Equality against the existing release and stale-selection refusal can both pass. Evidence: traced `tools/measure.py:535-575`, `families/selenium-ui/source/build.py:148-163` and `families/argon-rounded/source/build_argon_rounded.py:44-53`. Require paired, independently verified open snapshots with deliberately different measurements. Assert the corresponding generated advances and vertical metrics change in each consumer, including borrowed and unmatched style handling.

2. **P1.** Recipe isolation is asserted without testing access (lines 143, 153, 155, 171). Path: A normal rebuild inherits `IMPOSSIBLE_METRICS` or retains filesystem access to the private directory and released fonts. A recipe can silently read them without emitting any distinctive value. Evidence: traced `tools/rebuild.py:297,378-415` and `tools/measure.py:535-558`. Require open probe recipes that attempt to read the identifier, snapshot, reference fonts and previous intermediates through the actual recipe launcher. Assert access fails while the intended numeric input remains usable. Scanning generated text alone cannot establish isolation.

3. **P1.** The threat model omits common filesystem failures during the new build stages (lines 143, 147, 153, 155). Path: Disk exhaustion, interruption or an I/O error leaves a partially staged predecessor, transferred donor or generated output during a real nine-family rebuild. Evidence: traced `tools/rebuild.py:378-415` and `tests/test_rebuild.py:602-625`. The existing interrupted-publication test covers the base cache. Extend the model and refusal evidence to cover interrupted staging, donor transfer and output generation, including preservation of references and snapshots, refusal of incomplete outputs and successful clean retry.

4. **P2.** The glyph-mutation checkpoint destroys its own test input (lines 155, 171, 175). Path: A developer moves a glyph in a successful isolated output and reruns the specified command. Evidence: traced `tools/rebuild.py:387-415`, which deletes the previous work directory and regenerates the fonts before comparison. Specify an executable comparison-only invocation or a controlled mutation between generation and comparison. Require the named glyph diagnostic and restored equality for each format through that same path.

5. **P2.** Open CI lacks the required launcher setup (lines 143, 153, 171). Path: A clean Linux CI runner executes the mandatory interpreter and rebuild integration fixtures. Evidence: traced `.github/workflows/pack.yml:20-30` and `tools/rebuild.py:454-478`. The workflow installs Python and the ordinary requirements, while the rebuild entry point explicitly requires `uv` and the separate build environment. Provision the launcher in CI and exercise the real entry point with open fixtures, without relying on an incidental runner installation or bypassing interpreter selection.

6. **P2.** The first build-order acceptance criterion depends on later work (lines 161-165, 167). Path: An implementer adds the nine catalogue commands and attempts to satisfy step 1 before repairing the generators and supplying their private inputs. Evidence: traced `families/argon-rounded/source/build_argon_rounded.py:3-8,44-53`, `families/selenium-ui/source/measure_targets.py:14-24` and `tools/rebuild.py:404-417`. Move runnable-command acceptance after source migration, dependency staging and private input integration. Limit the initial registration checkpoint to validated command discovery.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention
