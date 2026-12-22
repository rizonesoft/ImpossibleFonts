# D02 T02 §11 Greek and Cyrillic in the display families

## Plan self-check:

1. The checkpoint fails on the released fonts of all four families for absent letters, and each item names a planted fault that must be refused.
2. A failed build leaves `build/` only. The publisher moves the retained originals back after a failed copy. `tools/rebuild.py` exits nonzero and names the family on any difference.
3. The donors are OFL 1.1 without a reserved name, pinned by one `google/fonts` commit. No name of ours uses a donor's name.
4. `tools/rebuild.py` runs the four recipes. `tools/widths.py` and `tools/rebuild.py --all --retire` are the current commands of `docs/private-metrics.md`.
5. The donors map every letter of the inventory, checked in the files, except where the contract says so. The originals' coverage was read from their character maps and from Microsoft's pages.
6. Existing characters, advances, kerning and features stay, by digests of the released files.
7. A missing or changed donor, an absent fixture, zero cases, a missing measurement and a one-unit change are each refused.
8. One writer holds the tree. The rebuild lock and the measurement lock guard the build and the private selection.
9. The recipes run in the isolated Linux build. Windows is used for the measurements and the clipping record only.
10. The existing staging refuses linked and special inputs. The new module opens only the staged donors.
11. Every item names one outcome, a path, a Done when and a cheaper substitute.
12. Retirement after a failure keeps the selection for a retry. A refused publication changes nothing and can be repeated.
13. The threat model names platforms, writers, special files and input origin.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T03:09:44Z
- Candidate: 60bfb68cfbb7448998c8ef55330f9613b576f5ab
- Effort: medium
- Lenses: plan
- Lines: 20
- Digest: d4512cb6efd5a337

1. **P1.** The character inventory is inconsistent. Section lines 478, 499 and 502 require 74 Greek characters, 96 Cyrillic letters and U+02BC. Path: The builder and coverage tests consume the referenced Calcium inventory. Evidence: ran `python3 -B` against the definitions in `tests/test_calcium.py:18-21`, obtaining 69 Greek letters, 96 Cyrillic letters and 170 total characters including four Greek punctuation marks and U+02BC. Specify the exact 170-code-point inventory, its Francium subset and independent expected counts for each family.

2. **P1.** Existing Greek glyphs have contradictory acceptance requirements. Section lines 479, 485 and 499 require every letter to match its donor while preserving every existing outline. Path: Normal builds encounter previously mapped Greek letters. Evidence: ran `python3 -B` with FontTools on the released TTF files and found `ΔΩμπ` in Barium and Francium, `ΔΣΩπ` in Iridium, and U+037E and U+0387 in Copper. Define which existing glyphs remain authoritative, how they participate in the new kerning and shaping, and test the preserved and imported inventories separately.

3. **P1.** The rebuild cannot consume the proposed shared fitting module as written. Section lines 479, 495 and 499 omit its integration into isolated recipes. Path: The licensed rebuild executes each family in an isolated working directory. Evidence: traced `tools/rebuild.py:700-724`, which stages each family's own source and explicitly stages shared modules only for named exceptions, then `tools/rebuild.py:745-751`, which executes the isolated recipe. Specify the shared module's location, stage it for all four families and prove a clean isolated build consumes that exact source.

4. **P1.** Persistent disk exhaustion is inadequately covered by the threat model and rollback test. Section lines 472 and 503 assume moving originals requires no free space. Path: A full filesystem can refuse a rename that needs directory metadata allocation during rollback. Evidence: traced `tools/molybdenum.py:59-68,158-176`, where recovery performs additional `renameat2` operations, and `tests/test_francium.py:177-191`, which injects exhaustion only into data replacement and directory creation. Add a recovery case that refuses the rollback rename itself, preserves both versions and the journal, and proves recovery after space becomes available. Correct the unconditional rollback guarantee.

5. **P2.** The plan has no acceptance rule for unpaired styles or variable interpolation. Section lines 479-480, 488 and 500 specify original advances and fitted donor weights without defining how those values are established for styles without a counterpart. Path: Users select Copper Light, Light Italic or arbitrary Francium variable weights. Evidence: traced `docs/widths.md:299-300,409-410`, which identifies those four resources as unpaired, and `tools/widths.py:185-195`, which skips unpaired measurements. Define the advance and fitting rules for these resources and test both Francium variable axes' weight endpoints, intermediate instances, outlines, advances, kerning and clipping, including italic.

6. **P2.** Localized shaping can change document line breaks without failing the proposed checks. Section lines 481-483 and 501 require language-specific forms and normalization equivalence but omit advance preservation when `locl` substitutes a glyph. Path: Bulgarian, Serbian or Macedonian text selects a localized drawing with a different advance. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:11,351,481-483`, where the document goal requires matching lines and the earlier Germanium contract explicitly requires equal localized advances. Require language-specific shaping with `locl` enabled and disabled, expected substitutions, equal advances and a negative control changing only a localized advance.

7. **P2.** Existing Francium regression tests reject the intended release. Section lines 485, 489 and 494-496 omit migration of the earlier release assertions. Path: The required full suite runs after adding Greek and incrementing Francium's version. Evidence: traced `tests/test_francium.py:215-232,245-248,261-266`, which pins version 1.002, prior fingerprints and a 1,016-character map. Add a step that preserves the historical baseline and Book regression guarantees while independently verifying the expanded coverage, updated metadata and unchanged prior glyphs.

8. **P2.** Successful retirement can be mistaken for a complete rebuild. Section lines 490 and 506 omit a positive rebuild-evidence requirement from the checkpoint. Path: A retry after selection removal returns successfully without rebuilding any family. Evidence: traced `tools/measure.py:610-616` and `tools/rebuild.py:845-853`, which explicitly permit the successful outcome `selection already absent, synced directory, no rebuild`. Require evidence that all 35 comparisons and the width audit succeeded for the published candidate before accepting retirement, with a separate recovery rule for an already-absent selection.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention
