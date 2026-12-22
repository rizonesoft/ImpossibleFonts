# D02 T02 §10 Cyrillic in the serif families

## Plan self-check:

1. The checkpoint fails on the released 1.001 fonts for absent letters, and each item names a planted fault that must be refused.
2. A failed build leaves `build/` only. The publisher restores the prior set after a failed copy. `tools/rebuild.py` exits nonzero and names the family on any difference.
3. The licence choice is explicit and its source is pinned. No name of ours uses a URW name.
4. `tools/sans.py` runs the three recipes. `tools/widths.py` and `tools/rebuild.py --all --retire` are the current commands of `docs/private-metrics.md`.
5. The 12 donors map all 96 letters, checked in the files. H and x have equal boxes in donor and font at 1000 units, checked in six styles. The originals' coverage was read from their character maps.
6. Existing characters, advances, kerning and features stay, by digests of the released files.
7. A missing or changed donor, an absent fixture, zero cases, a missing measurement and a one-unit change are each refused.
8. One writer holds the tree. The rebuild lock and the measurement lock guard the build and the private selection.
9. The recipes run in the isolated Linux build. Windows is used for the measurements and the clipping record only.
10. The existing staging refuses linked and special inputs. The new module opens only the staged donors.
11. Every item names one outcome, a path, a Done when and a cheaper substitute.
12. Retirement after a failure keeps the selection for a retry. A refused publication starts again from the committed files.
13. The threat model names platforms, writers, special files and input origin.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-21T23:48:08Z
- Candidate: bedeef0142bdc6ad05a010234d5426df185ffd17
- Effort: medium
- Lenses: plan
- Lines: 12
- Digest: 7b1e19818f0cb3ae

1. **P1.** The Linux rebuild fixtures cannot exercise the required licensed measurement contract. Section lines 427, 436, 447 and 454 must extend the isolated fixture generator and its read-back assertions for all three families. Path: Linux CI rebuilds Platinum with no Cyrillic measurements and supplies Boron and Cerium with measurements for characters their Windows originals lack. Evidence: traced `.github/workflows/pack.yml:108` through `tests/rebuild_serif.py:36-41,84-96,167`. Generate the correct independent inventory, vary the new advances, verify every resulting advance and exercise the missing-measurement refusal in the isolated recipes.

2. **P1.** Matching individual advances does not establish document line compatibility. Section lines 429-430 and 448-449 require donor kerning without checking its effect on wrapping against the Windows originals. Path: a document containing kerned Cyrillic words near a line boundary can reflow despite every shared advance matching. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:11,429-430` and `tools/widths.py:60-70,286-303`. The existing line-break comparison covers Germanium alone. Add licensed comparisons of shaped text and line boundaries across the 12 styles, with a failing changed-kerning control and an explicit disposition for differences.

3. **P2.** The Ukrainian apostrophe can have the wrong advance without failing the width proof. Section lines 427, 436 and 448 must independently assert that U+02BC uses U+2019's advance in every desktop and web face, including a one-unit negative control. Path: Ukrainian text uses a character absent from all three Windows reference inventories. Evidence: traced `tools/widths.py:160-179,239-254`. The Cyrillic counter checks the alphabet and optional grave exceptions, while the shared-width comparison excludes the apostrophe.

4. **P2.** The specimen checkpoint can pass with stale or inaccessible character grids. Section lines 434, 444 and 450 check prose and counts without requiring the displayed characters, small-cap membership or interactive preview to match the rebuilt fonts. Path: users open either specimen copy, switch tabs or navigate to a new Cyrillic character. Evidence: traced `families/platinum/source/make_specimen.py:12-22,211` and `families/platinum/specimen/index.html:109,138-169`. Require rendered checks of both copies for all three families, including keyboard selection, preview and actual font loading, and reject stale Cyrillic fallback advice retained in `families/platinum/source/make_specimen.py:42` and `families/boron/source/specimen_config.py:41,62`.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1 in d18d781ab7a6e47d586cae83f5ca6e0000edfbd5
- Planned: gap 2 in d18d781ab7a6e47d586cae83f5ca6e0000edfbd5
- Planned: gap 3 in d18d781ab7a6e47d586cae83f5ca6e0000edfbd5
- Planned: gap 4 in d18d781ab7a6e47d586cae83f5ca6e0000edfbd5
