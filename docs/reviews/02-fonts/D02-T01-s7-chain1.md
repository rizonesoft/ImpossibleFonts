# D02 T01 §7 Molybdenum measured against Marlett

## Plan self-check:

1. Measure all existing slots independently and reject a misplaced drawing at both sizes on the previous font.
2. Refuse wrong faces, absent slots and partial writes. Retry from a verified snapshot after interruption or a full disk.
3. DrawFrameControl accepts no font argument. Prove the actual drawing source with a distinctive control and record separately any direct GDI comparison. Do not change system registration or claim selected DC fonts prove substitution.
4. Inspect Windows control behavior in a disposable process and verify identity and pixels. Check mirrored output against both candidates for x and y.
5. Use tools/measure.py and tools/windows_fonts.py, families/molybdenum/source/build_molybdenum.py and its existing docs and specimen generators.
6. Keep the prior public mapping, names, licence and fallback contracts. Do not invalidate existing private snapshots. Version and release the changed pack.
7. Check symbol encodings, aliases, blanks, invalid geometry and every advance and box edge at 13 and 16 pixels.
8. Lock the private selection and the build. Stage the verified outputs and check the prior files before replacement. Test competing access.
9. Use WSL for publication and native Windows GDI for proof. Bound the Windows child lifetime and remove private registrations on exit.
10. Reject links, special objects and inappropriate paths. Never store reference drawings or private measurement records in the repository.
11. Correct the checklist to name evidence, the native rendering limitation and sources before implementation. Check both specimen copies and system.
12. Exercise missing inputs, interrupted measurement, failed native rendering, cleanup and a clean retry.
13. Add the missing threat model covering the Windows host, WSL, untrusted paths, licensed reference, isolated recipe and concurrent publication.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6
- Run: 2026-12-17T23:56:44Z
- Candidate: e4ac949fc25b03a592fed9ed28312a7b3045574f
- Effort: medium
- Lenses: plan
- Lines: 10
- Digest: 6d639951c452aad3

1. **P1.** Installed Marlett can be refused on a supported Windows installation. Lines 311 and 320 require single-link files without distinguishing Windows-managed reference hard links. Path: Windows supplies an installed reference with additional component-store links. Evidence: traced `docs/private-metrics.md:7,15`, which explicitly accommodates this case. Preserve the single-link requirement for the open face, allow independently verified Windows-managed reference links, and test both acceptance and refusal.
2. **P1.** The comparison can certify the wrong font revision. Lines 311, 320 and 327 require face verification but omit proof that GDI selected the exact candidate bytes. Path: a tester already has Molybdenum 1.000 installed when measuring 1.001. Evidence: traced `families/molybdenum/docs/README.md:99-106` and `families/molybdenum/source/build_molybdenum.py:169-176`. Verify the selected GDI font against the supplied candidate and installed reference using identifying font-table data. Test a competing same-name face and refuse a mismatch.
3. **P2.** Matching bounding boxes can conceal broken controls. Lines 321-323 and 327 lack a pass criterion for gaps, overlaps, incorrect layer order or reversed light and shadow assignments. Path: adjusting individual drawings preserves their outer bounds while breaking an assembled checkbox, radio button or grip. Evidence: traced `families/molybdenum/docs/README.md:36-38,72-74` and `families/molybdenum/source/build_molybdenum.py:136-151`. Require assembled-control inspection at the documented sizes and negative fixtures whose edges still pass but whose composition fails.
4. **P2.** The web-face acceptance criterion lacks a corresponding rendering test. Lines 318, 324 and 327 require the web face to pass without specifying how its actual glyphs are verified. Path: the published specimen loads a WOFF2 with incorrect symbol assignments or renders fallback glyphs. Evidence: traced `families/molybdenum/source/finish.py:6-8`, `families/molybdenum/specimen/index.html:7,111` and `tools/site/controls.mjs:297-312`. Verify the published WOFF2's decoded glyph mappings, geometry and metrics against the passing TTF, and exercise actual specimen rendering with a failing wrong-face fixture.
5. **P2.** Publication recovery omits sharing violations and interrupted rollback. Lines 311 and 327 require restoration but leave recovery undefined when restoration itself fails. Path: a locked destination prevents replacement after earlier files have been promoted, or a second interruption stops recovery. Evidence: traced `todo/02-fonts/TODO-01-system-fonts.md:324,327` and `AGENTS.md:12-14`. Require recoverable prior-state records, refusal to publish or release a mixed set, and a fresh-process retry that verifies restoration without overwriting intervening edits. Exercise replacement and restoration failures separately.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

## Writer note: native comparison and publication

- The reference is the Windows-managed Marlett in the system Fonts directory. It had two hard links and no mapped space. The candidate has a blank one-em space. A relocated path and a simulated reparse attribute were refused. A linked candidate failed the portable check.
- Molybdenum 1.000 failed AddFontMemResourceEx. Restoring symbol names alone in a private test copy exposed 12 misplaced symbols at 13 px and 19 at 16 px. The autohinter removes symbol names when Unicode names are present, so finish.py now supplies both after hinting. GDI rejected the earlier same-name revision when asked to verify the new data. Neither face was installed globally.
- GDI compared GetFontData bytes with each selected file. All 36 symbols passed the advance and four-edge tolerance at both sizes in 1.001. A two-pixel edge error, a different byte with unchanged length and a forced worker timeout failed. A normal invocation passed after each. The private registration ends with the child.
- On this Windows host, DrawFrameControl produced identical captions with each face selected. Explicit TextOutW in the same five rectangles produced distinct bars. The two size grip directions differed under DrawFrameControl. In each font x and y are exact reflections of o and p respectively at both sizes. The grip layers carry light and shadow in that order. No Windows reference images or raw measurements were saved.
- I inspected the open controls at both native sizes and the regenerated sheets. The first hinted layers separated. Common edges and disabled dropout filling on those layers removed gaps and overlaps in the check box and radio. Deliberate holes and overlaps with unchanged outer bounds failed the composition test. Both specimens loaded Molybdenum across the 36 symbol tiles and three caption buttons. The menu check and arrow originally overlapped below the menu. They now sit within the rows, including at the 64 px slider maximum on a 360 px screen.
- OTS accepted both formats. The universal FontBakery profile exited 1 with 18 errors and a failed Unicode raster test. The family check summary records why. Direct FreeType rendering with the symbol map passed 2016 slot and size combinations.
- The staged publication verified 877 files before and after replacing 16. Injected interruption and disk exhaustion restored the prior set. Simulated sharing denial followed by interrupted rollback left a mixed scratch tree. Recovery in a fresh process rejected an intervening edit. After removing only that test edit, recovery restored the prior inventory and a clean retry reproduced the candidate. No mixed tree was released.
- The isolated Molybdenum rebuild reproduced the TTF and WOFF2. The pack and site checks passed with 35 families and 443 references. The full suite passed 311 tests, the browser suite passed seven tests including the wrong-face control, and the audit passed 144 combinations.
- Planned: gap 1 installed hard links in 54046a7f6e3f8df810ed46dc76910bd017e80910
- Planned: gap 2 selected font identity in 54046a7f6e3f8df810ed46dc76910bd017e80910
- Planned: gap 3 layer composition in 54046a7f6e3f8df810ed46dc76910bd017e80910
- Planned: gap 4 web rendering in 54046a7f6e3f8df810ed46dc76910bd017e80910
- Planned: gap 5 publication recovery in 54046a7f6e3f8df810ed46dc76910bd017e80910
