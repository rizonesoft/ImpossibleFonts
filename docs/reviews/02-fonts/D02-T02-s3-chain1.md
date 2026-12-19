# D02 T02 §3 Symbols and equations in Word

## Plan self-check:

1. Require swapped mappings and clipped constructs to fail against actual Word output, including fallback checks. Do not accept an open event alone.
2. Exit nonzero with stage and case on contention, I/O or automation failures. Use disposable copies, no writes to fixtures during tests, guaranteed cleanup and retry checks.
3. Test original and explicit replacement copies because Microsoft fonts are installed here. Test the additional Euro separately.
4. Verified tools/windows_host.py word and Windows Python pywin32 availability. Actual Word export is a separate checkpoint.
5. Both DOCX paths and tests/word_documents.py are new. Sulfur CSV and four Dings maps exist, and family notes record the 188 shared Symbol slots and separate Euro.
6. Do not change existing Word configuration, font substitution or old pack pins. No migration.
7. Validate exact generated packages and slot sets including spaces and holes, reject mismatches before Word and verify all five editable math constructs.
8. Serialize probes and use per-run scratch with exclusive creation. Test contention, private partial output and subsequent retry.
9. Linux tests cover deterministic structure. WSL drives isolated Windows Python with Windows paths and bounded owned tree cleanup.
10. Use only regular local verified inputs and generated files, refuse links and escapes. Keep private comparisons off git.
11. The checklist names both fixtures, actual renderer, repair paths and public evidence with sources and weaker alternatives.
12. Test partial failure, timeout and retry. Preserve unrelated processes, remove temporary resources and report failed stages.
13. The threat model names both hosts, trusted installed software, hostile inputs, filesystem hazards and concurrent probes.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-19T20:38:33Z
- Candidate: 3f784e5403c31a13ee8630782b1d3918e5b0bd17
- Effort: medium
- Lenses: plan
- Lines: 18
- Digest: da6db563b96b94f5

1. **P1.** The Word checkpoint lacks a runnable Windows execution path. Section lines 139, 148 and 159. Path: The runner starts the prescribed command in WSL on a licensed Windows machine with Word installed. Evidence: traced `todo/plan.json:34-47`, `tools/windows_host.py:13-15` and `tools/requirements.txt:1-13`. The declared prerequisites check Windows and Word registration only. The command neither selects Windows Python nor supplies pywin32. Specify the Windows execution bridge, dependency provisioning, interactive desktop requirement and tested refusal when any prerequisite is unavailable.

2. **P1.** Temporary font isolation lacks a cross-process implementation contract. Section lines 141, 148-149 and 152. Path: Python registers the replacement fonts and launches a separate Word process, or an older replacement face is already installed. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:143-152` and `docs/specs/2026-12-15-font-system-design.md:27`. Specify how Word receives the exact checked font bytes without exposing temporary registrations to unrelated applications. Require a same-name, different-version test and reject output from the wrong font binary.

3. **P1.** Word ownership and crash recovery are insufficiently specified. Section lines 141 and 148-149. Path: Word hangs during export, the controller dies after registration, or an existing Word session contains unsaved documents. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:148-149,159`. Require ownership verification before automation and termination, bounded recovery independent of a blocked COM call, and Windows failure tests proving that forced termination releases owned resources, preserves existing sessions and permits a clean retry. Linux failure tests and two successful Word runs cannot establish these properties.

4. **P2.** The equation fixture can omit the exact accent variants awaiting Word verification. Section lines 153-154. Path: A document uses typed circumflex, tilde or caron over several characters, while the fixture exercises only a combining accent. Evidence: traced `families/manganese-math/docs/README.md:55-60,132-137`. Require all five documented typed code points at multiple widths, with a negative test that detects failure to stretch. Include explicit stretched delimiters and limits to exercise the layout promises at lines 7-9 and 36-37 of the same document.

5. **P2.** Individual symbol checks cannot establish that assembled symbols work. Section lines 151-152. Path: A legacy document stacks bracket pieces or joins an arrow or radical to its extender. Evidence: traced `families/sulfur-symbol/docs/README.md:53-58,86-89`. Every individual slot can contain the intended drawing while the assembled result has gaps or overlaps. Add representative horizontal and vertical assemblies, verify their joins in Word and distinguish the documented vertical-arrow limitation from additional defects.

6. **P2.** The symbol fixture leaves ordinary letter encoding ambiguous. Section lines 151-152. Path: A legacy Word document stores an ordinary `a` or `p` in a Symbol-formatted text run. Evidence: traced `families/sulfur-symbol/docs/README.md:9-13,35-37`. The fixture can satisfy both `w:sym` and text-run requirements using only private-use values. Require ordinary letter runs and private-use runs separately where applicable, and verify that both produce the intended symbols.

7. **P2.** The swapped-slot negative test conflicts with the checked-input restriction. Section lines 141, 148, 152 and 159. Path: The test changes two mappings in a temporary font, invalidating its pack digest before Word opens it. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:148-152` and `docs/specs/2026-12-15-font-system-design.md:62`. A digest refusal can satisfy the stated rejection without exercising the rendering comparison. Define a separately validated, controlled mutation fixture and require proof that Word rendered it and the comparison rejected the specific swapped slots. Require equivalent stage-specific assertions for fallback and clipping.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1 in db8e184
- Planned: gap 2 in db8e184
- Planned: gap 3 in db8e184
- Planned: gap 4 in db8e184
- Planned: gap 5 in db8e184
- Planned: gap 6 in db8e184
- Planned: gap 7 in db8e184
