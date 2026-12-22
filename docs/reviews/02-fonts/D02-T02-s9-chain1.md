# D02 T02 §9 Cyrillic in Nickel Mono

## Plan self-check:

1. The checkpoint fails on the released 1.001 fonts for absent letters, and each item names a planted fault that must be refused.
2. A failed build leaves `build/` only. A failed copy is recovered with `git restore` of the published paths and repeated. `tools/rebuild.py` exits nonzero and names the family and table on any difference.
3. The kerning demand of the old text contradicted a one-cell font and is removed. No name of ours uses the reserved name Source.
4. `tools/sans.py:96` runs prep, build_nickel and finish_nickel. `tools/rebuild.py --all --retire` and `tools/widths.py` are the current commands of `docs/private-metrics.md`.
5. The font has 1,295 mapped characters and no Cyrillic. The donor roman 1.026 has all 96 letters on one 600-unit advance and its italic has none, read from the files. Consolas maps all 96 in its four styles.
6. Existing characters, advances and features stay, which a test compares with the released fixtures. The variable fonts keep their family name.
7. A missing or changed donor, an absent fixture, zero cases, a missing measurement and a one-unit change are each refused.
8. One writer holds the tree. The rebuild lock and the measurement lock guard the build and the private selection.
9. The recipe runs in the isolated Linux build. Windows is used for the measurements and the clipping record only.
10. The existing staging refuses linked and special inputs. The new recipe opens only the staged donor.
11. Every item names one outcome, a path, a Done when and a cheaper substitute.
12. Retirement after a failure keeps the selection for a retry, as `docs/private-metrics.md` says. A refused publication starts again from the committed files.
13. The threat model names platforms, writers, special files and input origin.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-21T23:19:18Z
- Candidate: 8ff1a6f25cb6c8ba02edbe101093d4b79f40951c
- Effort: medium
- Lenses: plan
- Lines: 22
- Digest: 5d59b63dd8f1de02

1. **P1.** The coverage test can accept incorrect letters. Lines 386-389 and 404 require ink, cell width and bounds but never establish that each character maps to its intended drawing. Path: The master extension accidentally maps two distinct Cyrillic letters to the same component or donor glyph. Both pass the proposed geometry checks. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:387-389,404`. Require an independent expected mapping for all 96 characters, verify the intended outlines or components, and demonstrate rejection of a swapped or duplicated letter.

2. **P1.** Preservation of the existing character set has no complete baseline. Lines 390, 392 and 406 require unchanged outlines and advances for 1,295 characters, but retain only Regular, Italic and the upright variable font. Path: The revised slant or interpolation changes an existing Bold Italic glyph while the three retained fixtures and the planted Regular point test pass. Evidence: traced `families/nickel-mono/source/tools/build_nickel.py:156-213` and `todo/02-fonts/TODO-02-document-fonts.md:390-392,406`. Capture independent 1.001 outline and advance fingerprints for every existing character in every shipped style and variable instance, including italic, and compare the rebuilt outputs against them.

3. **P1.** Publication recovery can discard pre-existing edits. Line 380 relies on restoring published paths from Git after a failed copy without defining a complete pre-copy inventory or an exercised recovery procedure. Path: A later destination already contains an operator edit when an earlier copy fails because the disk fills. Restoring the entire publication set loses that edit if destination checks occur individually during copying. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:380,397-401` and `tools/rebuild.py:447-479`, which compares build outputs and supplies no such publication transaction. Require validation of every destination before the first replacement, refusal of staged and unstaged differences, and interrupted-copy and full-disk recovery tests that preserve unrelated edits and prove a successful retry.

4. **P2.** The Windows proof lacks its required desktop session and execution order. Lines 377, 395 and 408-410 omit `display-session` and a post-commit Windows checkpoint. Path: A licensed WSL host without an interactive desktop attempts the check, or the builder runs it before committing the refreshed manifest and clipping record. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:294,321`, `tools/windows_fonts.py:289-293,308-320,347-358` and `tools/windows_pack.py:267,305`. Add `display-session`, commit the reviewed publication first, then require `python3 tools/windows_fonts.py check` against that commit before release.

5. **P2.** The shaping and spacing acceptance criteria are incomplete. Lines 388-390 and 404-406 permit a test that checks ordinary cell containment without enforcing the 20-unit donor margin, or exercises only one language and one feature. Path: A donor outline approaches the cell edge, Serbian shaping works while Macedonian falls back, or the extended font loses a Latin feature. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:388-390,404-406` and the language-specific shaping precedent in `tests/test_calcium.py:147-150`. Require explicit margin assertions, both regional language selections and default-language controls, NFC/NFD comparisons for every decomposable letter, and positive before-and-after shaping assertions for all six named Latin features across the applicable outputs.

6. **P2.** Windows script metadata can remain incorrect while the checkpoint passes. Lines 391 and 410 specify the OS/2 range and code-page changes without a corresponding acceptance assertion. Path: The rebuilt fonts contain the Cyrillic outlines but retain the previous code-page flags, affecting applications that select fonts by advertised coverage. Evidence: traced `families/nickel-mono/source/tools/finish_nickel.py:32-47,78,167` and `todo/02-fonts/TODO-02-document-fonts.md:391,404-410`. Compare the complete OS/2 Unicode and code-page masks with the released baseline, require exactly the specified additions, and reject a missing or extra bit.

7. **P2.** Donor attribution can be lost in the distributed fonts and specimens. Line 403 checks the family licence file and documentation only. Path: The finishing recipe recreates the font name table with Inconsolata-only credits, and the specimen generator repeats those credits after Source Code Pro drawings are incorporated. Evidence: traced `families/nickel-mono/source/tools/finish_nickel.py:21-25,32-39` and `families/nickel-mono/source/tools/specimen.py:82`. Update both generators and verify the donor notices in the distributed fonts, specimens and accompanying licence copies while keeping reserved names out of family and file names.

8. **P2.** The collection guide can continue reporting the feature as absent. Lines 394 and 407 restrict the concrete documentation checks to the family README and two specimen pages. Path: A user consults the collection inventory after publication and still sees Nickel Mono listed without Cyrillic. Evidence: traced `docs/collection/README.md:29,99` and `todo/02-fonts/TODO-02-document-fonts.md:407`. Refresh the collection row and open-points entry and assert that the obsolete Cyrillic claim is gone while the remaining Greek limitation is accurate.

9. **P2.** The retirement checkpoint can succeed without rebuilding anything. Lines 395 and 410 omit an acceptance condition distinguishing a completed rebuild from an already absent selection. Path: An interrupted or repeated retirement invocation finds no selection and exits successfully without comparing the 35 families. Evidence: traced `tools/rebuild.py:833-853`, which explicitly reports `selection already absent, synced directory, no rebuild`. Require evidence of the successful full comparison before accepting retirement, retain that evidence across retries without recording private identifiers, and verify the selection is absent afterward.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gap 1 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 2 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 3 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 4 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 5 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 6 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 7 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 8 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
- Planned: gap 9 in af909a5412251cfbcbf83aa4591150ca5cb57ce6
