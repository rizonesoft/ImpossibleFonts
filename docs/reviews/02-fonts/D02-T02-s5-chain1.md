# D02 T02 §5 Variable fonts with names of their own

## Plan self-check:

1. Scan actual variable and static identities across fonts, with reverted samples required to fail. Inspect family and PostScript naming in every locale, full names, unique IDs, version, variation prefix and explicit instance names.
2. Fail nonzero on missing, malformed, stale or conflicting resources. Use clean disposable builds and retry after failure. Keep the pack intact through checked publication.
3. Silicon has distinct optical families. Shared style labels alone are expected. The four affected families have upright and italic variables, eight binaries before any web copies.
4. Check fontTools fvar and name records, isolated family entry points, manifest, specimens, site, archive and CI. Review any new family allowlist entries in a prior green push per docs/private-metrics.md.
5. tests/test_names.py is new. Local font inventory confirmed the four conflicts and distinct Francium, Indium, Nickel Mono and Selenium UI identities.
6. Preserve file URLs unless repository contracts force migration. Keep static names, glyphs, metrics, features and axis ranges stable and publish the explicit new family names.
7. Validate optional instance PostScript IDs, names in non-English records, TTC faces and compressed copies, including static aliases. Include cross-family checks.
8. Build in private isolated outputs, publish with existing pack and site locking and recovery. Verify real checkout status before delivery.
9. Use Linux CI and WSL with pinned family environments and licensed Windows host for required measurements. Never install originals or commit private data.
10. Trusted reviewed source recipes only. Refuse symlink, special, incomplete or substituted outputs and keep private snapshots out of git.
11. Correct scope, evidence and rebuild checklist before building. Cite family recipes, source licences and the project pack and site requirements.
12. Retain existing publication, rollback and rerun gates. Compare all unrelated bytes or tables, exercise refusal, verify reproducibility and check public release.
13. The corrected section includes input provenance, links, host differences, versioned historical inputs, concurrency and existing atomic publication boundaries.

Inventory correction from local binary inspection. The Neodymium variable TTC has ten faces. Its JP, KR, SC, TC and HK family names coincide with installed statics, with additional collection members requiring inspection. The plan includes the collection and its WOFF2s. Keep filenames and explicit CSS aliases intact while lifting family versions, all static versions, manifest, width audit, quality reports, specimens and pack together. Regress with in-memory old naming and real pre-change failures. Follow the prior-push label registration rule for newly minted names.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-20T02:00:40Z
- Candidate: b6bfe49a1dc6d886286eb675cc1ff9fef7b7e0df
- Effort: medium
- Lenses: plan
- Lines: 22
- Digest: d2930b272857c8a5

1. **P1.** The isolation requirement excludes two affected families in practice. §5 lines 202, 209 and 221 must extend the isolated recipe execution to Tellurium Mono and Neodymium and prove both use it. Path: A normal rebuild processes downloaded Cascadia and Noto CJK inputs. Evidence: traced `tools/rebuild.py:102-111,738-741` and `pack/families.json:92-96,511-520`. Both families take the ordinary command execution path outside the isolated runner.

2. **P1.** The publication contract has no implementation step covering the complete change. §5 lines 202, 209 and 218 must define the affected output inventory, shared writer lock, prior-state verification, transactional publication, recovery and retry tests, including an intervening edit and disk failure. Path: A developer publishes five rebuilt families, specimens, reports and the pack when a write fails or another writer saves a file. Evidence: traced `tools/calcium.py:13-35,49-70` and `tools/pack.py:396-424,594-622`. The existing Calcium transaction has a family-specific inventory, and pack recovery covers the generated pack. Neither automatically protects this combined publication. The proposed threat model requires these protections but the checkpoint never exercises them.

3. **P1.** Renaming Neodymium breaks its specimen generator. §5 lines 213 and 217 must update the collection-member lookup independently of the preserved CSS aliases and test all ten generated subsets against their intended members. Path: The prescribed specimen refresh runs after the variable family names change. Evidence: traced `families/neodymium/source/make_specimen.py:213-222`. The generator uses `names.index()` with the old family names. The renamed collection will raise `ValueError` before producing the refreshed specimens.

4. **P1.** Compatibility checks can accept changed variable-font behaviour. §5 lines 204, 215 and 221 must compare all affected static and variable outputs with the pinned previous binaries, permitting only the intended identity and version changes. Cover outlines, character mappings, shaping, metrics, variation axes, master data and named-instance coordinates. Include a negative test changing actual variable behaviour. Path: A recipe changes interpolation or glyph positioning while producing reproducible files with valid new names. Evidence: traced `tools/rebuild.py:656-664` and `pack/families.json:92-94,511-513`. Rebuild comparison uses the adopted family files, and Tellurium Mono and Neodymium have no width claim. The explicit previous-pack comparison covers statics only.

5. **P1.** No test proves that static and variable faces actually coexist and resolve correctly. §5 lines 210, 213-214 and 221 must require a private Windows font collection or equivalent non-installing reader test that selects both families together, verifies their face identities, weights and italic linking, and detects incorrect selection. Path: A Windows application selects Bold or Italic after loading both editions. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:257-259` and `tools/pack.py:37,165-170`. §7 exercises the installed static pack only. Name-record reversions cannot establish that Windows selects the intended variable face.

6. **P2.** The collision checker lacks a precise definition of legitimate identity reuse. §5 lines 204 and 214 must distinguish equivalent desktop and web representations, a variable default instance and its owning face, shared style families, and genuinely conflicting independently selectable faces. Require positive fixtures for legitimate reuse alongside the negative reversions. Path: The checker reads the existing multi-format catalogue and named instances. Evidence: ran a read-only `python3` FontTools inventory over `families/*/fonts/variable/*`. Argon Regular and its default instance both use `Argon-Regular`, and Gold has the same pattern. `docs/collection/README.md:103` also records Neon's intentional shared family. An unrestricted uniqueness assertion rejects valid outputs, while broad exclusions can conceal real collisions.

7. **P2.** Browser proof can pass with the wrong font rendering. §5 lines 217 and 221 must verify the actual rendered custom face for both specimen copies, including upright, italic, weight changes and every Neodymium region and UI selection. Add a failing substitution or fallback case. Path: A refreshed specimen retains a working CSS alias but references the wrong subset. Evidence: traced `tools/site/audit.mjs:82-84` and `tools/site/controls.mjs:208-227`. The audit accepts any loaded font and checks the Neodymium region through a CSS family string. Neither establishes which font supplied the glyphs.

8. **P2.** Collection installation guidance remains contradictory. §5 lines 216-218 must update the collection catalogue, its open-point warning and the pack's stated reason for excluding variables. Verify that the published guidance distinguishes optional coexistence from the static-only system pack. Path: A user follows the collection's installation advice after downloading the renamed fonts. Evidence: traced `docs/collection/README.md:19,22,25,32,103`, `tools/pack.py:9` and `docs/specs/2026-12-15-font-system-design.md:98`. The required changelog and family documentation edits leave these separate claims intact.

9. **P2.** The threat model's blanket refusal of linked inputs conflicts with supported Windows measurements. §5 line 202 must explicitly retain the licensed reader's narrowly verified Windows-managed hard-link exception and test that unrelated linked inputs remain refused. Path: The width audit reads installed Windows reference fonts. Evidence: traced `docs/private-metrics.md:7,15` and `docs/phase-runs/2026-12-16-fonts.md:5`. The documented host has 66 of 94 required installed inputs with two links. Applying the proposed refusal literally prevents the required live audit.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1 in 8c3df83
- Planned: gap 2 in 8c3df83
- Planned: gap 3 in 8c3df83
- Planned: gap 4 in 8c3df83
- Planned: gap 5 in 8c3df83
- Planned: gap 6 in 8c3df83
- Planned: gap 7 in 8c3df83
- Planned: gap 8 in 8c3df83
- Planned: gap 9 in 64baf05
