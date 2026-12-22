# D02 T02 §14 Cesium features reach Cyrillic text

## Plan self-check:

1. The checkpoint fails on the released Cesium, whose kerned and unkerned Cyrillic runs are equal, and each item names a planted fault that must be refused.
2. A failed build leaves `build/` only. The publisher restores the prior set after a failed copy. `tools/rebuild.py` exits nonzero and names the family on any difference.
3. The change adds no input file and no name.
4. `tools/rebuild.py` runs the recipe. `tools/widths.py` and `tools/rebuild.py --all --retire` are the current commands of `docs/private-metrics.md`.
5. The scripts, features and pairs were read from the four released fonts. Л and љ were measured for the space between their inks.
6. Outlines, advances and Latin and Greek shaping stay, by digests of the released files.
7. A missing fixture, zero cases, a removed lookup and a tag that stands twice are each refused.
8. One writer holds the tree. The rebuild lock and the measurement lock guard the build and the private selection.
9. The recipe runs in the isolated Linux build. Windows is used for the measurements and the clipping record only.
10. The existing staging refuses linked and special inputs.
11. Every item names one outcome, a path, a Done when and a cheaper substitute.
12. Retirement after a failure keeps the selection for a retry. A refused publication changes nothing and can be repeated.
13. The threat model names platforms, writers and input origin.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T06:30:46Z
- Candidate: 6a0a2678ceba9e7e4a1b5c853f7ac4e220a5482d
- Effort: medium
- Lenses: plan
- Lines: 12
- Digest: 3ac7eb356d5522d1

1. **P1.** The publication transaction has no Cesium inventory (§14 lines 587, 599). Path: The maintainer publishes the rebuilt family through `tools/variable.py`. Evidence: traced `tools/variable.py:16-40,42-51,101-113`. Its CLI selects the variable migration inventory and proof. It has no Cesium publication entry point. Add a Cesium inventory, reviewed before-and-after hashes, recovery journal and publish/recover commands, following `tools/nickel.py:6-38`. Include all distributed copies, generated pack outputs and reports. Verify their hashes after publication and recovery.
2. **P1.** The refusal contract risks overwriting intervening edits (§14 lines 587, 599). Path: A maintainer edits a published file before installation or while recovering an interrupted copy. Evidence: traced `tools/variable.py:67-73` and `tools/molybdenum.py:149-160,198-210`. The transaction refuses changed bytes and preserves intervening edits. The section instead requires edited files to be restored. Correct the threat model and acceptance criteria to distinguish rollback of transaction-owned changes from preservation of independent edits. Test interrupted installation, disk-full failure, pending recovery and refusal with the edited bytes intact.
3. **P1.** The kerning test can lose intended pairs without failing (§14 lines 591-596). Path: The recipe changes its side models or drops pair generation while correcting л and љ. Evidence: traced `families/cesium/source/cyrillic_post.py:23-30,72-89`. Deriving the expected pairs from the changed recipe permits missing pairs to disappear from both implementation and test. Freeze the released per-style pair inventory and expected adjustments independently, specify the permitted corrections, and verify every remaining adjustment in both formats. Include a mutation that removes a model before generation.
4. **P1.** Figure-style checks can pass through the wrong script (§14 lines 596, 602). Path: A test shapes isolated digits using HarfBuzz script inference. Evidence: ran `python3` with `uharfbuzz`, shaping `0123` and `Т0123` from released `Cesium-Regular.ttf` with `zero`, `onum` and `pnum` individually disabled and enabled. All three changed isolated digits, while none changed the Cyrillic run. Require explicit Cyrillic shaping, expected glyph substitutions and negative controls for each feature in all eight files. Require equivalent positioning assertions for stress marks and capital spacing.
5. **P2.** Duplicate feature tags conceal different lookup lists (§14 lines 592, 596). Path: The developer deduplicates existing Cyrillic and default GSUB records by tag. Evidence: ran `python3` with `fontTools.ttLib.TTFont` against released Regular. Default `ccmp` references `[24,27,28,42]`, while Cyrillic references `[42]`. Default `dlig` references `[9,10,14]`, while Cyrillic references `[10]`. A unique-tag check passes when the shorter records survive. Specify lookup-level reconciliation and test complete default lookup coverage alongside preservation of existing Cyrillic behaviour.
6. **P2.** The regression baseline is undefined (§14 lines 595-597, 602). Path: The developer rebuilds before capturing the released files or chooses a shaping sample that omits affected combinations. Evidence: ran `ls tests/fixtures/cesium` and `ls tests/*cesium*`. Both paths are absent at the candidate. Require the first step to capture the pinned Regular fixture and independent digests for all eight released files before rebuilding. Define the Latin and Greek shaping corpus, feature combinations and compared glyph IDs, advances and offsets. Include a changed-advance and Greek-shaping negative control.
7. **P2.** Retirement can report success without exercising the private rebuild (§14 lines 599, 602). Path: The operator runs the retirement command with an absent or previously retired selection. Evidence: traced `tools/rebuild.py:846-861`. The command can return successfully with `selection already absent, synced directory, no rebuild`. Require evidence of a fresh selection, completed full rebuild and width audit, the `verified selection retired` result, and subsequent absence read-back.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention
