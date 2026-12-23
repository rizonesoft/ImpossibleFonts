---
schema_version: 1
id: system-fonts
domain: 02-fonts
status: done
title: "TODO-01 -- System Fonts"
---

# TODO-01 -- System Fonts

> **Goal:** The fonts Impossible OS draws itself with look right at every size and speak every language the OS does.

> **Current state:** Measured 2026-12-15. Selenium UI has 408 characters, Latin only, with slanted italics. Iodine has 1,017 of the icons it stands in for, all from Fluent UI System Icons, while Impossible SDK has drawn 203 of its own. Bismuth has never been installed on Windows. Molybdenum was drawn without a Marlett to compare with.

## Inputs

- `families/selenium-ui/`, `families/iodine/`, `families/bismuth/`, `families/molybdenum/` and their `docs/README.md`.
- The `font-family-builder` skill.
- Impossible SDK `icons/`, read from its main branch, and the drawing standard in Impossible Brand `docs/icons.md`.
- `docs/specs/2026-12-15-font-system-design.md`.

## Outcome

- The interface needs no other font for Greek and Cyrillic.
- Small text is judged on the rasterizer the OS will use, not on a browser.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Selenium UI at interface sizes | D01 T02 §3 | [x] |
| 2 | §2 | Greek in Selenium UI | §1 | [x] |
| 3 | §3 | SDK symbols judged one by one | D01 T02 §1 | [x] |
| 4 | §4 | Bismuth on a real Windows console | D01 T02 §1 | [x] |
| 5 | §5 | Cyrillic in Selenium UI | §2 | [x] |
| 6 | §6 | Drawn italic for Selenium UI | §5 | [x] |
| 7 | §7 | Molybdenum measured against Marlett | D01 T02 §2 | [x] |
| 8 | §8 | Iodine built from the approved symbols | §3 | [x] |
| 9 | §9 | Sync and drift detection with the SDK's symbols | §8 | [x] |
| 10 | §10 | Iodine from the complete set of Impossible Symbols | §9 | [x] |
| 11 | §11 | The next SDK drawings in Iodine | §10 | [x] |

## 1. Selenium UI at interface sizes

> **Started:** 2026-12-17T09:03Z

**Corrected 2026-12-17:** The original plan assumed eight sizes and no host requirement. Impossible OS at `44d8c16eb89953edea16d23c7c881e3314f305b2` has eight roles at seven sizes in `include/desktop/theme_tokens.h`. Body and Body Strong both use 14 px. The rebuild and ledger require the licensed host. FreeType is the target in `docs/graphics/text-fonts.md`. This is a render study, not a live desktop test.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** Linux or WSL with pinned Python dependencies, trusted regular static font files from this pack and pinned OS Git objects, licensed host inputs through the existing private workflow only. One tracked writer. Use a fresh runner-owned output directory, never write into OS or follow untrusted links. Untrusted font parsing, hostile concurrent replacement and Windows-native execution are outside scope.

**Corrected 2026-12-17 after plan review:** The previous checkpoint assumed a defect. Use these acceptance criteria for all findings.

1. Check all 429 combinations per stage independently in the test suite (3 styles, 13 distinct sizes, 11 labels). Verify shaped advance, raster ink bounds, increases and evidence completeness. Reject missing rows, swapped faces and incorrect deltas.
2. Center the hhea ascent and descent in each role's actual OS line box with nearest-pixel baseline placement. Report baseline and overflow for each label, including both 14 px roles. Test a clipped box.
3. Compare glyph identifiers, clusters, advances and offsets from HarfBuzz before and after. Reject changed positioning even with identical layout fingerprint. Prove with a kerning mutation.
4. Record all suspected defects and dispositions. Correct only confirmed faults. If none are found, retain 1.101 and the installed files, verify the same rendered evidence again and prove the regression with a deliberate broken font. No unchanged pack release.
5. Require the specified runtime versions and TrueType interpreter 40 before rendering, including an incompatible-settings failure test. Use integer origins rounded from cumulative shaped positions.
6. Publish only a complete checked set after all writes succeed. Simulate a failed write and interruption, verify prior evidence survives and retry successfully.
7. For a changed face, review first-build differences before adopting all staged binaries with recovery as in docs/rebuild.md. Regenerate the pack and verify a second isolated rebuild.
8. Keep byte-exact open Selawik fixtures with their licence and source revision for offline tests. Verify the original OS inputs separately. Use public baseline evidence and test without private data or a sibling checkout.

**Build order:**

1. Capture the 1.101 baseline before changing sources. Compare the three installed faces with OS resources/fonts/selawk.ttf, selawksb.ttf and selawkb.ttf by pinned contents. Use the two Start menu lists and search placeholder from OS src/desktop/desktop.c (11 labels). Include diagnostic straight stems and inspect all sheets visually. Done when: each baseline sheet contains all sizes and labels.
2. Render grayscale with FreeType 2.13.2, native hints, normal target, no embedded bitmaps and HarfBuzz 15.0.0 shaped advances. Record versions and pixel placement. Report wider shaped advances and taller ink separately from line metrics. Preserve measured layout as required by [the font design](../../docs/specs/2026-12-15-font-system-design.md). Done when: each increase is recorded with both measurements.
3. Reject missing or mismatched references and existing output destinations with a path diagnostic and nonzero exit. Exercise refusal and retry in a fresh directory. Discard only incomplete owned scratch output. Keep prior published evidence in Git. Done when: refusal and retry tests pass.

- [x] Draw Regular, Semibold and Bold with `tools/ramp.py` at 9 through 16 px plus all OS roles (12, 14, 14 strong, 18, 20, 28, 40, 68). Done when: the review links each baseline and final sheet and lists each uneven stem found with size, style and glyph. Cheaper substitute: a browser screenshot.
- [x] Compare Selenium UI beside Selawik with `tools/ramp.py`. Done when: both sets show the 11 OS labels at every size in each face and a reproducible report lists every width or ink height increase for the OS. Cheaper substitute: one sentence.
- [x] Add a rendered defect regression in `tests/test_ramp.py`. Done when: a confirmed defect fails with 1.101 and passes on the corrected face, or a deliberate fault fails when the baseline is clean. Cheaper substitute: testing pack consistency alone.
- [x] Resolve the listed findings and correct confirmed defects in outlines or hinting in `families/selenium-ui/source/`. Done when: final pictures and regression confirm every correction, layout_sha256 is unchanged and `tools/widths.py` passes against fresh measurements. Cheaper substitute: a larger size.
- [x] Publish the three installed faces' line metrics in `families/selenium-ui/docs/README.md`. Done when: ascent, descent and line gap in em and at each role are verified from the fonts, with rounding and source table named. Cheaper substitute: the raw table.
- [x] Verify the published family, rebuilding as 1.102 only for confirmed fixes per `docs/rebuild.md`. Done when: desktop, web, variable, catalogue, version references, documentation, both specimens, review evidence and installed pack agree, isolated rebuild is equal and site and pack checks pass. Release the changed pack after green stamp per the runner brief. Cheaper substitute: replacing a single binary.
- [x] Commit: `selenium-ui: interface sizes`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests -p test_ramp.py` passes after the rendered regression failed on the defective font as defined above. Run the full suite and the site, width and pack checks with the same dependencies.

> **Verified:** 2026-12-17 | §1 | d7915838b39a95c4961ef24b6fd15e4d84e57284
> **Review:** `docs/reviews/d02-t01-s1.json`

## 2. Greek in Selenium UI

> **Started:** 2026-12-17T13:23Z

**Groomed 2026-12-15:** Cyrillic moved to section 5. Segoe UI has both, and without them a Greek interface falls back to another design.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Corrected 2026-12-17:** Section 1 established the licensed host requirement. Test the released 1.101 before changing the sources. Extend the existing Selawik masters with the open Noto Sans 2.015 drawings already pinned for Tungsten Dings. Keep Selenium UI's Latin advances and reviewed interface ramp. Cyrillic is section 5 and drawn italics are section 6.

**Threat model:** Linux or WSL with recipe Python 3.13, pinned public source files and local private measurements on the licensed Windows host. Use the existing isolated rebuild, hash checks, exclusive lock and ordinary files. Reject missing, linked, special or corrupt inputs. No network in the recipe, no private inputs in public proofs and no hostile path replacement during a build. Only the runner publishes tracked files. Use fresh scratch destinations, preserve the last good outputs on failure and test recovery after invalid input.

**Proof:**

1. Pin the public Noto Sans variable font in `pack/bases.json`. Preserve both copyrights in name ID 0 and the shipped OFL notice, record the reserved name and update `LICENSES.md`. Verify the isolated build with both open inputs.
2. Cover U+0391 to U+03A9 except U+03A2, U+03B1 to U+03C9 including final sigma, ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ and U+037E, U+0384, U+0385, U+0387. Check cmap, ink, advances, NFC and decomposed shaping in all 12 TTF and 12 WOFF2 files, including named masters of both variables. Verify Selenium UI wins for κόσμος and Argon still covers an absent Greek letter.
3. Fit the forms to the Selenium masters, include Greek in kerning and collision checks, verify active pair adjustments with HarfBuzz and look at actual Greek labels at interface sizes. Count every Greek letter in each measured style in `tools/widths.py`. Refuse any discrepancy. Verify the ledger and keep the input measurements private.
4. Bump source and embedded versions together, rebuild, update the catalogue and layout hash, docs, both specimens, site and generated system. Check the previous Latin study, repeat the isolated build, run the site audit and pack tests and verify the published release after stamping.

**Corrected 2026-12-17 after plan review:** The following checks are part of the four proofs above.

1. Use a separate Greek ramp with HarfBuzz Grek and el, without a Selawik dependency. Check accent placement, spacing and ink against each OS role box and the recommended baseline. Force a bad baseline and a clipped accent.
2. Inspect every rendered character across all masters and verify accents and final sigma. Substitute a wrong nonempty drawing to prove detection.
3. Compare all retained advances with an independent pre-change 1.101 baseline across statics and named variable weights. Mutate an advance outside the menu labels.
4. Stage the entire publication including sources of published figures, fonts, specimens, catalogue and pack. Demonstrate restoration on interruption and disk failure, then retry and verify the inventory.
5. Test both pinned build inputs and pass the verified donor to both preparation paths. Reject a missing, linked, special or corrupt donor and demonstrate recovery.
6. Check the installed Greek route for κόσμος and the absent polytonic ἀ (U+1F00). Require Argon for the latter and test removal of that route.
7. Check the 69 Greek letters per measured style independently of the ledger. Test a wrong advance and a missing reference.
8. Verify the changed figures and publication digests against the new ledger. Run the full unittest suite in the pack environment before shipping.

**Build order:**

1. Choose an open source for the shapes. Done when: its licence and name rules are recorded.
2. Draw and space the letters. Done when: the specimen shows them.

- [x] Record the source, its licence and any reserved name in `families/selenium-ui/docs/README.md`. Done when: the licence allows it and no reserved name is used. Cheaper substitute: asking later.
- [x] Add the monotonic Greek alphabet with its accents in all 10 static styles and both variable fonts. Done when: a test finds every letter of the alphabet in each. Cheaper substitute: Regular only.
- [x] Match the widths Segoe UI has, with the private measurements. Done when: `tools/widths.py` counts the Greek letters as equal. Cheaper substitute: the widths of the source.
- [x] Space and kern them and look at them at interface sizes with `tools/ramp.py`. Done when: the pictures are in the review. Cheaper substitute: default spacing.
- [x] Publish Selenium UI 1.102 through `tools/pack.py`. Done when: an isolated rebuild matches, both specimens show Greek and the site and generated pack checks pass. Cheaper substitute: updating the desktop faces only. Source: AGENTS.md and the family build guide.
- [x] Commit: `selenium-ui: Greek`

**Test checkpoint:** Run `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests -p test_greek.py` and the same environment with `python tools/pack.py check`. Both must exit 0. The Greek coverage check must fail on 1.101. Check all ten measured styles with `tools/widths.py` and all named weights of the variables against the statics.

> **Verified:** 2026-12-17 | §2 | 6886d459b7e3094761092698432d3066d2393a2b
> **Review:** `docs/reviews/d02-t01-s2.json`

## 3. SDK symbols judged one by one

> **Started:** 2026-12-17T11:21Z

**Groomed 2026-12-15:** this section held the whole import. Building is now section 8 and the sync is section 9. Impossible SDK draws the symbols and Iodine carries them (owner, 2026-12-15). The SDK's checks prove that a drawing is clean, not that it is good, and the model that runs the SDK changes. So every symbol is looked at here before it enters the font, whoever drew it. A symbol that does not pass is not redrawn here: it goes back to the SDK with the reason, and Iodine keeps the Fluent drawing meanwhile. The owner chose Claude Opus to draw the rest of the set (2026-12-15), so the judge of a symbol is of another model family than the one that drew it: Codex for what Claude drew, Claude for anything else. The runner opens every card as well: it may refuse a symbol that the judge passed, and it may never pass one that the judge refused.

**Phase:** 2
**Needs:** none
**Surface:** no

**Corrected 2026-12-17:** The original count was 203. SDK main 55dea45c526cdeac8a91323e231ab57f182d2fc2 has 204, including CalculatorBackspace at E94F only. Use every entry at the pin, with artists from icons/review/artists.json. All are Claude Opus. Codex judges each. The installed source in section 8 is regular/Name.20.svg. Scale that exact drawing at every size. The separate 16 px drawing and Filled and Accent are not font candidates. Preserve the SDK's documented optical decisions in icons/README.md and distinguish UI symbols from the Brand colour icons.

**Threat model:** Linux and WSL with pinned dependencies, public SDK Git objects at an immutable commit and the current installed open Iodine face. Verify all names, regular files, sizes and hashes before use. No scripts, external resources or untrusted archive extraction. The runner alone changes the tracked pin and approvals. Publish into fresh owned build directories, reject linked paths, existing outputs and partial inputs. Hostile replacement during a read is excluded. Tests run without a sibling or private inputs.

**Proof:**

1. Bind the manifest, aliases, artist map, MIT licence, review rules and both SVG grids of every declared style by hash. Compare an independent network fetch against the original Git objects and prove offline validation. Reject missing, changed, duplicate and unrecognized inputs with diagnostics, nonzero exit and a clean retry.
2. Render the Regular 20 px source on both backgrounds beside the current Iodine glyph. Clearly mark the four empty slots (DashKey, PlaybackRate1x, SubtitlesAudio, StatusCircleOuter). For those, judge the gain over an empty slot. Verify labels, actual sizes, both themes and comparisons on Settings. Inspect unlabelled symbols first and then the full cards.
3. Record all five individual answers, a specific reason, judge, artist, date, decision and SVG hash per name. Test coverage, a changed drawing, dishonest artist, same-family judge, invalid verdict and missing refusal receipt. An approval requires all five answers and a final runner pass. Record any reversals after the meaning-sorted group inspection. No modification to Iodine or SDK here.
4. Reproduce all evidence from the pin. Refusals include one actionable Heliograph finding per symbol with a durable card and verified id. Reconcile an interruption against existing messages before retrying.

**Corrected 2026-12-17 after plan review:** The following checks are part of the verdict and card requirements.

1. Require five explicit affirmative answers, judge approval, runner approval and no group veto for any final pass. Reject attempted overrides including group reversals.
2. Bind each verdict to its complete reviewed manifest entry and source hash. Test changed name, code point and meaning with unchanged SVG.
3. Pin the comparison font at Fonts b5ed8bfd8c37f6c32cd62e39b572db10f0def258 by path and SHA-256. Render independently of later installed versions and verify reproduction after replacement.
4. Provide an unlabelled view without identity hints. Test that view, Settings and all four gaps against the real baseline cmap.
5. Stage complete output, test interruption and disk failure, preserve prior tracked records and retry in fresh space. Update tracked inputs by atomic replacement after validation.
6. Save verified refusal evidence for offline comparison of id, recipient, name, drawing hash, card and finding. Forbid reused or unrelated ids. Test interruption after send and reconciliation with the same delivery key.

**Build order:**

1. Make the card. Done when: one symbol can be judged from one picture.
2. Judge every pinned symbol. Done when: each has a verdict.

- [x] Pin `icons/manifest.json`, `icons/legacy-aliases.json` and the SVG files of Impossible SDK by commit in `families/iodine/source/symbols.json`, read from its main branch. Done when: a build without the checkout fetches the same bytes. Cheaper substitute: a copy without a source.
- [x] Draw one card per symbol in `tools/symbols.py card`: ours at 16, 20, 24, 32 and 48 px and large, light and dark, beside the Fluent drawing Iodine has now, with its name, code point and meaning. Done when: the card of `Settings` shows all of it. Cheaper substitute: one sheet of everything.
- [x] Open every card and judge five things: the meaning is clear without the name, the weight and size sit with its neighbours, it is sharp at 16 px, nothing is crooked or crowded, and it is better than or equal to the drawing it replaces. Done when: each of the 204 has five answers, never one for a group. Cheaper substitute: the verdict of the SDK's own review.
- [x] Record each verdict in `families/iodine/source/approvals.json` with the sha256 of the drawing, who drew it, the judge, the date and one sentence. Done when: a test refuses a verdict for a changed drawing and one whose judge and artist are of the same model family. Cheaper substitute: a list of names.
- [x] Look at all approved symbols together once, sorted by meaning, and reopen those that stand out. Done when: the sheet and the reopened names are in the review. Cheaper substitute: the single cards only.
- [x] Send each refused symbol to `impossible/apps` with `helio find`: its card, what is wrong and what would be right. Done when: every refusal has its message id in `approvals.json`. Cheaper substitute: a general complaint.
- [x] Commit: `iodine: every SDK symbol judged`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/symbols.py approvals` exits 0 when every pinned symbol has a verdict for its present drawing, and exits 1 after one drawing is changed.

> **Verified:** 2026-12-17 | §3 | 5002ff1224ab7caf48b18d0675b93476257fc3b4
> **Review:** `docs/reviews/d02-t01-s3.json`

## 4. Bismuth on a real Windows console

> **Started:** 2026-12-17T16:31Z

`Bismuth.fon` was built without Windows ever reading it.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Corrected 2026-12-17:** Windows responds and the desktop probe detects Explorer. Neither proves that a classic console can select this raster face. The design in docs/specs/2026-12-15-font-system-design.md keeps Terminal mapped to Tellurium Mono until real console selection and pixels are proved. No registry import on this machine.

**Threat model:** Linux or WSL Python orchestrates a temporary Windows worker on this user's interactive desktop. Use stable, regular single-link inputs from the verified pack and open BDF sources. Reject prior installation, another worker, unexpected files and an unavailable classic console. Use only an owned local temporary path and session registration. No admin rights, persistent console settings or system-wide registration. Preserve existing sessions. Bound worker and child lifetimes, guard cleanup on failure and compare font inventory, per-user registry and file state before and after.

**Proof:**

1. Check the manifest against the shipped FON and all ten independent BDF strikes. Verify Windows GDI enumeration, selected face, cell and real raster output for each byte. Repeat with a changed drawing and require a visible pixel mismatch, nonzero exit, cleanup and clean retry.
2. Use a fresh classic console. Read back selected family and cell before testing the actual rendered client pixels for all 256 slots per size. Reject substitution, invisible or unavailable capture, scaling, missing cells or control interpretation. Record separate GDI and console outcomes and diagnostics without user data.
3. Share the Windows boundary with the later installation row. Preserve its scope for the full pack. Check every cleanup path, including interrupted runs. Do not modify the active user's console configuration or any machine registry key to force a pass.
4. Only after full proof, synchronize the primary and optional mappings, family and collection guidance, site and generated manifest, test other substitutions unchanged and release the changed pack after the green stamp.

**Corrected 2026-12-17 after plan review:** These checks apply before promotion.

1. Remove the session resource and compare all prior state before changing any published mapping. Recheck after a clean retry. Test preservation of the pack and guidance on failure.
2. Use an independent Windows supervisor for the session registration. Keep the renderer separate. Hold exclusive ownership, preserve recovery evidence for abandoned work and exercise forced termination after registration, restoration and retry. Never unload an unrelated font.
3. Mutate expected BDF pixels independently for GDI and console runs. Name renderer, strike, byte and differing pixels. Treat manifest refusal, selection failure and pixel failure separately.
4. Prefill the destination with a contrasting pattern. Verify writes and read back console cells including NUL and graphical controls. Test an omitted blank and a mishandled control.
5. Exercise refusal for concurrency, prior installation, unsafe or changed inputs, unexpected temporary files, substitution, unavailable classic console or capture and scaling. Report nonzero status and verify cleanup with no promotion.
6. On promotion check registry files, both guides, collection and published pages for obsolete optional mapping instructions and contradictory defaults. D02 T02 section 7 retains its separate full pack installation scope.

**Build order:**

1. Install it for one user. Done when: Windows lists it.
2. Use it. Done when: the console shows it.

- [x] Install `Bismuth.fon` for this user and read the ten sizes back through GDI in `tools/windows_fonts.py`. Done when: the names and cells equal `system/manifest.json`. Cheaper substitute: opening the file.
- [x] Draw all 256 characters of code page 437 in the classic console and compare them with the BDF source. Done when: no pixel differs at any size. Cheaper substitute: a photo of one size.
- [x] Remove it again in the same tool, also after a failure. Done when: the list of installed fonts equals the one from before. Cheaper substitute: leaving it.
- [x] Point `Terminal` at Bismuth in `substitution/impossible-os-font-substitutes.reg` and retire the optional file. Done when: the manifest maps it and the collection page says so. Cheaper substitute: leaving two answers.
- [x] Commit: `bismuth: proved on Windows`

**Test checkpoint:** `python3 tools/windows_fonts.py bismuth` exits 0 on this PC, and exits 1 when one bitmap is changed.

> **Verified:** 2026-12-17 | §4 | 95192262c18863f8f7fd9bd15e83471c60d2542e
> **Review:** `docs/reviews/d02-t01-s4.json`

## 5. Cyrillic in Selenium UI

> **Started:** 2026-12-17T19:44Z

The same as section 2, for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Requested-by:** impossible/apps 1797517567684210-d2aec5

**Corrected 2026-12-17:** Include Bulgarian explicitly in the coverage test. The same release must serve Calculator request 1797517405780447-4259c6 (Calculator design/SPEC.md line 63 and D01 T02 section 11). The previous guide promised default tabular digits. Semibold zero and one have advances 1137 and 824, Light 1055 and 730, and the current tnum lookup only returns proportional alternates to those defaults. Preserve all default advances. Reply with the shipped revision for SDK and Calculator adoption.

**Threat model:** WSL is the sole publisher. Use pinned open drawing inputs and isolated recipes. Reject linked or unstable inputs and verify names, licences and hashes. Private reference metrics stay in the approved local selection. Never commit those files, original outlines or raw measurements. Compare all 35 rebuilds, retire the selection and prove a clean retry. Publish only the verified pack and both sets of specimens.

**Proof:** Preserve the 481 existing scalar advances across ten named styles in desktop and web, static and variable. Check actual shaping with and without locl per language, including italic variants, and verify usable ink and spacing at UI sizes. Keep default and pnum shaping separate from explicit tnum. Include a failing control for each new behavior. Recheck the English and Greek ramps. Bump the family version, rebuild specimens and system and release after green stamp.

**Advisory corrections:** Private measurements require the Windows host. Keep each localized form at its default advance. Register cyrl and BGR, SRB and MKD and verify resolved localized glyphs, ink and kerning with HarfBuzz. Include both slopes now. Preserve the original 408-character check independently of Greek and Cyrillic.

**Corrected 2026-12-17 after plan review:** All eight findings apply to the following acceptance checks.

1. Check installed fallback for the six languages in tests/test_fallback.py. Selenium UI must win before Argon for supported text. An unsupported Cyrillic letter must still reach the next supporting family.
2. Require both cases of А through Я, Ё, Ђ, Ѓ, Є, Ѕ, І, Ї, Ј, Љ, Њ, Ћ, Ќ, Ѝ, Ў, Џ and Ґ, plus U+02BC and the straight and curly apostrophes. Shape the inventory and canonical decompositions, including Ukrainian and Bulgarian text, across static and named variable instances in both formats.
3. Use the pinned open Source Sans 3 drawings for Cyrillic. Preserve its notice and reserved name restriction. Bulgarian has ДЛФвгджзийклптфцшщюѝ upright and ДЛФвджзклфю italic. Serbian and Macedonian use regional б upright and бгдпт italic, with Macedonian ѓ as well. Verify each intended drawing and advance against reviewed outlines. Test unaffected letters and Russian defaults. Reject a missing lookup and a swapped nonempty drawing.
4. Verify tnum digit identity, visible ink and spacing on repeated and mixed strings under normal shaping. Reject wrong-digit substitution even at the correct width.
5. Document equal defaults in Regular and Bold and proportional defaults in Light, Semilight and Semibold, both slopes. Test explicit pnum independently against the previous release.
6. Require the exact independent Cyrillic inventory in the Selenium UI branch of tools/widths.py. Reject missing public or reference letters and unequal advances per style. Verify the ledger entries.
7. Render Cyrl with explicit language tags and review every localized form at the OS role sizes and baselines. Check ink, accents, clipping, collisions and kerning. Keep the actual images with the review.
8. Run the named test module directly with PYTHONPATH=tests and unittest test_cyrillic, require nonzero test counts and run the full suite including Greek and fallback. Freeze the independent 1.102 baseline before rebuilding.

**Build order:**

1. Draw the shared letters. Done when: Russian is whole.
2. Add the others. Done when: each alphabet is whole.

- [x] Add the Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian alphabets in all 10 static styles and both variable fonts. Done when: a test finds every letter of each alphabet in each. Cheaper substitute: Russian only.
- [x] Add the Bulgarian, Serbian and Macedonian local forms through the `locl` feature. Done when: a shaped sample in each language uses its own forms. Cheaper substitute: one form for all.
- [x] Match the widths Segoe UI has, with the private measurements. Done when: `tools/widths.py` counts the Cyrillic letters as equal. Cheaper substitute: the widths of the source.
- [x] Space and kern them and look at them at interface sizes with `tools/ramp.py`. Done when: the pictures are in the review. Cheaper substitute: default spacing.
- [x] Implement explicit tabular digits in `families/selenium-ui/source/prep.py` for Calculator. Done when: HarfBuzz with tnum yields ten equal U+0030 through U+0039 advances per style including Semibold and Light in desktop, web and named variable positions without manual placement. Default proportional metrics remain unchanged and the guide describes them correctly. Cheaper substitute: testing digit zero alone.
- [x] Publish Selenium UI 1.103 through `tools/pack.py`. Done when: an isolated rebuild matches, both specimens show Cyrillic, the family documentation reflects the figures and coverage and the site and generated pack checks pass. Cheaper substitute: updating the desktop faces only. Source: AGENTS.md and the family build guide.
- [x] Commit: `selenium-ui: Cyrillic`

**Test checkpoint:** Run `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests -p test_cyrillic.py` and the same environment with `python tools/pack.py check`. Both must exit 0. The new coverage and tnum tests must fail on 1.102. Check all ten measured styles with `tools/widths.py` and all named weights of the variables against the statics.

> **Verified:** 2026-12-18 | §5 | 1bf5a1b517eb69a8c0de07b3080ac4a72abc669e
> **Review:** `docs/reviews/d02-t01-s5.json`

## 6. Drawn italic for Selenium UI

> **Started:** 2026-12-18T04:13Z

The owner asked for drawn italics on 2026-12-15 after the interface and language work.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** WSL Python builds from pinned open sources in the isolated recipe. The licensed Windows host supplies only the approved private numeric selection. Keep reference files, measurements and selection identity out of the checkout and logs. Reject links, special files, changed inputs and competing writers. Lock measurements, rebuild and pack publication. Stage outputs with verified prior and candidate copies, refuse intervening edits, restore after interrupted or failed replacement and verify a clean retry. Never publish mixed output. Leave OS installation and system settings to their owning lane.

**Corrected 2026-12-18:** Section 5 already supplied drawn Cyrillic and regional forms. Compare those shapes with two open italic families and keep the approved drawings unless the comparison demonstrates a defect. Use Source Sans 3 Italic, already pinned for Cyrillic, and Selawik geometry for the eight Latin letters. Fit to the existing x-height and slant in the generated UFO masters before building ligatures and accented forms. Preserve the Greek obliques from section 2, whose note set the order of the italic work. This section specifies Latin and Cyrillic. Keep the Greek limitation explicit.

**Corrected 2026-12-18 after plan review:**

1. Verify complete prior and candidate digests before retiring copies. Exercise `tools/pack.py` and staged family, catalogue and specimen promotion with concurrent edits, competing locks, denied writes, full disk, interrupted rollback, restart and retry.
2. Compare each letter visually for identity, slope, anchors and proportion, then bind approved geometry to its character. Reject double shear, swaps and stale accents.
3. Draw æ and œ. Retain unligated fi, fl, ff, ffi and ffl. Assert actual glyph sequences and measure their spacing.
4. Pin the open Source Sans 3 Italic and Silicon Text Italic references by digest and check their licences. Verify actual regional substitutions for дтп and render all six language tags without fallback.
5. Freeze all 578 mappings and advances in 1.103 before building. Reject a missing mapping and a changed advance even outside the private comparison.
6. Shape every pair involving efkvwxyz and an ASCII letter in either order plus affected punctuation and f sequences. Compare reviewed positioning, inspect tight pairs in OS roles and reject removed kerning, collisions and excessive gaps.
7. Check master compatibility and rendered geometry and shaping between each pair of named weights, including 500, in both variable formats. Compare outlines independently of hinting.
8. Run `python -m unittest discover -s tests -p test_italic.py` with the pack requirements on both versions. Require a nonempty pass on 1.104 alone. Read back versions, styles and rebuilt bytes across 24 binaries, both specimen resource sets and installed faces.

**Build order:**

1. Draw and compare. Done when: the prior release fails the new checks and the new forms pass.
2. Build every style. Done when: all five static italics and the variable italic agree in both formats.

- [x] Draw e, f, k, v, w, x, y and z in `families/selenium-ui/source/prep.py`. Done when: compare 1.103 and the candidate side by side, reject plain slants and check dependent accented letters, marks and ligatures at all named weights. Cheaper substitute: slanting further.
- [x] Check cursive Cyrillic д, т and п and the regional alternatives in `tools/ramp.py`. Done when: show each beside two open italics and verify shaping in all six languages. Cheaper substitute: the upright forms.
- [x] Keep every advance width in `tools/widths.py`. Done when: compare every mapped character directly with 1.103 in all desktop, web and named variable styles and reproduce the previous ledger counts. Cheaper substitute: re-spacing the style.
- [x] Join æ in Light Italic and centre the lines under ª and º in `families/selenium-ui/source/prep.py`. Done when: verify both at 200 px with rendered comparisons and failing controls. Cheaper substitute: leaving the faults listed.
- [x] Kern the changed letters and look at them at interface sizes with `tools/ramp.py`. Done when: the proof shows the affected pairs at UI sizes without touching, with negative controls for collisions. Cheaper substitute: the old kerning.
- [x] Publish Selenium UI 1.104 in `pack/families.json`. Done when: verify the 24 font files, docs, both specimens, pack and site, reproduce all 35 families and retire the selection with clean retry. Release after the green stamp. Cheaper substitute: replacing only the desktop italic.
- [x] Commit: `selenium-ui: a drawn italic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0. Test on released 1.103 first. Retain visual comparisons in the review and run the full suite, site audit and real build. On errors stop promotion, preserve unrelated changes, verify recovery from full disk, interrupted rollback and sharing denial, then retry from a clean verified set.

> **Verified:** 2026-12-18 | §6 | 75593f3a6121712b1d09a0e26a42274c45417efd
> **Review:** `docs/reviews/d02-t01-s6.json`

## 7. Molybdenum measured against Marlett

> **Started:** 2026-12-18T00:25Z

**Corrected 2026-12-18:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-17T23:55Z; its review chain is kept as `docs/reviews/02-fonts/D02-T01-s7-chain1.md`.

**Corrected 2026-12-18:** The first plan review required an exception only for the installed Windows reference. Recheck all five items under that revised threat model. The released 1.000 fails registration. A test copy with only the symbol names restored must fail on bounds. Marlett lacks a mapped space here, so verify the extra blank separately. Open drawings remain the sole source of geometry.

Old programs place window buttons by the size of Marlett's glyphs. Molybdenum was drawn without one to measure, and one is on this PC.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Threat model:** WSL Python owns publication. Use an isolated, bounded native Windows Python process for GDI. Require a stable regular single-link file for the open face. Allow managed hard links only for the installed Windows reference at its verified Fonts path. Reject links, special files and unexpected faces. Register the open font only in process memory. Leave system settings, font registration, other processes and user data unchanged. Keep private measurements and reference images in memory or protected scratch outside the checkout. Serialize publication and check for changed inputs before replacing anything.

**Corrected 2026-12-18:** The layout reader in tools/measure.py deliberately excludes Molybdenum and cannot measure hinted ink. Preserve that inventory and the independent build without reference inputs. Use the Windows probe for this comparison. Microsoft documents no font argument for [DrawFrameControl](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-drawframecontrol). Exercise it with each selection and report what it actually does. Use direct GDI text in matching caption rectangles to demonstrate each face separately. Keep the two reference comparisons private and commit only open drawings and aggregate outcomes.

**Build order:**

1. Measure the current slots on Windows. Done when: the old font fails the comparison.
2. Adjust the original geometry. Done when: the installed and web faces pass.

- [x] Measure every used slot with `tools/windows_fonts.py molybdenum`. Done when: native GDI supplies the advance and visible bounds at 13 and 16 px, including a blank-space check, against installed Marlett. Cheaper substitute: looking at it.
- [x] Place and scale the original drawings in `families/molybdenum/source/build_molybdenum.py`. Done when: every edge and advance agrees within one pixel at each size, with all layers checked together, without private build inputs. Cheaper substitute: the centre of the cell.
- [x] Resolve x and y in `families/molybdenum/docs/README.md`. Done when: individual slot renders, their relation to o and p and a right-to-left size grip control establish the assignment and document any Windows rendering limitation. Cheaper substitute: the public list.
- [x] Compare caption bars in `tools/windows_fonts.py`. Done when: the review records both DrawFrameControl selections, both explicit GDI renders and their interpretation. Cheaper substitute: a web page.
- [x] Publish Molybdenum 1.001 in `pack/families.json`. Done when: source, mapping, docs, samples, both specimens, catalogue and generated pack agree, the independent build reproduces the fonts and the verified stamp is followed by release. Cheaper substitute: only replacing the TTF.
- [x] Commit: `molybdenum: where Marlett draws`

**Corrected 2026-12-18 after plan review:** The following five checks govern the comparison and publication.

1. Test acceptance of the Windows-managed reference with component-store links and refusal of a linked open input, a relocated reference and reparse points.
2. Compare GDI font data with both the exact loaded open font and the verified installed reference. Reject a competitor with the same name and different data.
3. Inspect assembled check boxes, radios and both grip directions at both sizes. Check seams, overlaps, layer order and light versus shadow. Include a broken composition with unchanged edge bounds.
4. Compare decoded WOFF2 assignments, outlines and metrics with the passing TTF. Exercise both actual specimens in Chromium and reject a substituted face.
5. Retain verified prior and candidate copies and a change record. Refuse publication or release of mixed results. Exercise replacement denial and interrupted rollback separately. A fresh process must restore and verify the prior set without overwriting intervening edits before retrying.

**Corrected 2026-12-18 after the second plan review:** These five requirements supplement the acceptance checks.

1. Use internally consistent isolated packs to distinguish the original registration failure from the measured bounds failure with names alone repaired. Check the specific diagnostics.
2. Require per-size evidence for every symbol, blank, grip and caption in the WSL reader. Reject omitted results and never transmit private measurements or reference pixels.
3. Verify each of the five button rectangles independently at both sizes. Reject a missing button even when its neighbours pass.
4. Exercise both specimens with keyboard and pointer. Verify the size control, exclusive radio marks and check mark insertion and removal. Check actual font selection on all assembled layers and reject a replacement confined to one layer.
5. Release the unused pack version 2.014 with `tools/os_sync.py release` and a change description. Verify the remote tag, stamped commit and system tree. If notification fails, repeat the identical command from unchanged main, as covered by `tests/test_os_sync.py`. Never move the tag.

**Test checkpoint:** `python3 tools/windows_fonts.py molybdenum` exits 1 for the original font and a displaced edge and 0 for the candidate. Include portable open fixtures for boundary and control failures. Refuse wrong faces, missing glyphs, malformed results and timeouts with a diagnostic and exit 1. Bound the entire worker lifetime, release resources and retry cleanly. Stage changes in scratch, restore the verified prior set on failed promotion, exercise interruption and full disk recovery. Run the normal pack, site, suite and review checks.

> **Verified:** 2026-12-18 | §7 | 85230dbd6dff1cc920e5c57c70758e9beebf9912
> **Review:** `docs/reviews/d02-t01-s7.json`

## 8. Iodine built from the approved symbols

> **Started:** 2026-12-18T08:57Z

**Corrected 2026-12-18:** Iodine 1.001 maps 1,017 Fluent slots. Of the 204 reviewed SDK symbols, 200 already have a drawing here. The 199 approvals replace 195 drawings and fill four gaps. Five refusals keep Fluent. The 13 legacy aliases are additional slots.

**Phase:** 2
**Needs:** none
**Surface:** no

**Requested-by:** impossible/main 1797448269334050-3d5bd4

Impossible SDK owns the symbols, names, drawing code and controls. Iodine carries the approved symbols at their Segoe code points. Judge them beside Selenium UI. Impossible Brand owns program identities. Import the approved CalculatorBackspace only at E94F. Keep E750, E925, E926 and EB96 Fluent. Assign separate glyphs only to approved manifest entries and their explicit aliases. Mark those rows SDK in `families/iodine/docs/sources.csv`. Verify the other entries keep their existing source. Do not draw a replacement here.

**Threat model:** Build offline in isolation from the two pinned Fluent fonts and verified MIT SDK inputs vendored under the family source. Bind approvals to exact entries and SVG hashes. Reject unsafe paths, links, duplicates and missing or changed inputs. Parse only the required drawing primitives without external resources. Never write to SDK or OS. Stage the full publication separately, lock promotion, verify prior and new bytes, exercise contention, sharing denial, disk failure, interruption, recovery and retry without losing intervening edits. Publish only reviewed, licensed material.

Compute the optical scale from the full Fluent selection before substitutions. Compare all surviving outlines and advances with 1.001. Expand strokes and subtract masks at 20 px before quadratic conversion. Check scalable outlines separately from exact 20 px coverage using the pinned SDK renderer and FreeType. Verify desktop, web and pack files. Refresh coverage, gaps, catalogue, specimens, site, version and release together.

**Corrected 2026-12-18 after plan review:** Apply the following checks to the build and release.

1. Vendor verified 20 px regular inputs and metadata. Stage the explicit source data and two verified bases for the isolated iodine recipe in tools/sans.py. Run with no network, SDK checkout or download cache mounted.
2. Require matching manifest, approval, artist, alias and drawing evidence before writing. Plant valid refusals and preserve Fluent or empty. Abort on missing, malformed or changed evidence and test each input through the recipe.
3. FreeType rendered CalculatorBackspace and masked People exactly in the prototype. Embed resvg-py 0.5.0 alpha as 8-bit coverage at 20 ppem. Compare every byte under FT_LOAD_RENDER at x zero, baseline 20. Independently compare unhinted scalable ink against high resolution SVG masks and exercise deliberate outline corruption.
4. Check every point against the reviewed manifest, aliases and 1.001 fixture including glyph identities, all outlines and widths, both spaces, all gaps and the five Backspace assignments. Mutate siblings, aliases, gaps and swaps.
5. Use python tools/iodine.py publish under the repository lock with prior and candidate bytes journaled before replacement. Verify readback and rollback. Test contention, full disk, sharing denial, interruption, failed rollback, intervening edit refusal, python tools/iodine.py recover and retry. Refuse release during recovery.
6. Compare isolated output with desktop, decoded web, both specimens, site assets and installed pack including licence, version and glyph data. Plant the old font at each destination.
7. Generate and verify map, sources, gaps, coverage, specimen counts and provenance, keeping aliases separate. Check actual font and distributed notices.
8. Inspect finished sheets beside Selenium UI for alignment, weight, clipping, sharpness and masks. Record judgment. Fix conversion defects here and return failed drawings to SDK for review before import.
9. After verified commit, push and green stamp, release via tools/os_sync.py. Verify tag, commit, system tree and requesting lane delivery. Test rerunning the same release after a successful tag push and failed notification.

**Build order:**

1. Convert the drawings. Done when: one symbol in the font equals its SVG.
2. Build the font. Done when: every approved symbol is in it.

- [x] Convert the 20 px drawings to outlines on Iodine's grid in `families/iodine/source/`, keeping each advance width. Done when: a rendered glyph at 20 px equals the SDK's own rendering pixel for pixel, for all of them. Cheaper substitute: the 16 px drawing scaled.
- [x] Take only symbols with an approval for their present drawing. Done when: a test plants an unapproved one and the build keeps the Fluent drawing. Cheaper substitute: taking what the pin has.
- [x] Give the 13 older code points of `icons/legacy-aliases.json` the same glyphs. Done when: a test draws each pair alike. Cheaper substitute: leaving them empty.
- [x] Write the source of every code point to `families/iodine/docs/sources.csv`: SDK, Fluent or empty. Done when: the base inventory has 199 SDK, 822 Fluent and 557 empty slots. Count 13 more SDK aliases separately for 1,591 total, excluding spaces. Retain the Fluent baseline for comparison. Cheaper substitute: a count.
- [x] State both MIT notices in the font, `LICENSE.txt` and `LICENSES.md`. Done when: both are there. Cheaper substitute: one notice.
- [x] Look at the finished font at 16, 20 and 48 px, all SDK glyphs, in GDI or FreeType. Done when: the sheets are in the review. Cheaper substitute: the cards of section 3.
- [x] Commit: `iodine: drawn by Impossible SDK`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and `tests/test_symbols.py` fails when one approved symbol still shows its Fluent drawing.

> **Verified:** 2026-12-18 | §8 | 3654e4988c196b2e86a80cbf407b70a361b54fd4
> **Review:** `docs/reviews/d02-t01-s8.json`

## 9. Sync and drift detection with the SDK's symbols

> **Started:** 2026-12-19T01:41Z

The OS copy of the pack is compared with its pin every day. The symbols need the same in the other direction: the SDK will add more than a thousand, and correct old ones.

**Phase:** 2
**Needs:** none

**Resumed 2026-12-19:** Owner commit e41aebb added the between-row SDK status instruction and the link to the update procedure. The live check reported current with zero changes at c7f9531ac78154756152f010ffab958eb6515f92.

**Surface:** no

**Requested-by:** impossible/main 1797448269334050-3d5bd4

Watch for subsequent CalculatorBackspace changes through `behind`. Until the comparison exists, a shipment message from the SDK also triggers the section 8 approval and import checks. Route program requests for symbols to `impossible/apps` with the original message ID. Check the SDK manifest, roadmap and Heliograph log before requesting missing work. Include the meaning, program, control, sizes, styles, known Segoe code points and a picture. Record the request ID on the owning roadmap. Programs consume their pinned SDK through Impossible UI. A preview stand-in is removed when the SDK pin advances and the rendered result is checked.

**Threat model:** Python 3 on WSL and Linux CI. Treat remote Git objects, paths, metadata, SVGs, fonts, local records and concurrent changes as untrusted. Check file types, links, containment, size, duplicate keys, encodings, identities and stable snapshots before trusting content. Use a fixed public SDK origin and one main snapshot, no credentials, checkout, hooks or fetched code. Bound subprocess trees, time and bytes. Use private temporary storage with cleanup on refusal. Status never writes tracked files. Protect pin changes against unsafe objects, concurrent edits, partial writes and interrupted publication.

**Corrected 2026-12-19:** The original branch-name check proved spelling only. Verify full ancestry. Section 8 already compares ink in tests. Share the independent comparison with status. The SDK can advance without changing drawings. Compare by name across manifest entries, artists, aliases and all drawing variants. A removal counts as behind and requires an explicit disposition. Keep the prior approved pin and its complete vendored inputs if a revised drawing is still awaiting approval. A failed rebuild alone proves nothing. The owner controls the protected Codex brief (request 1797644306930477-7c0231).

**Corrected 2026-12-19 after plan review:** Apply these acceptance cases to the comparison, installation and checkpoint below.

1. Publish the pin, approvals, vendored inputs and evidence together with a lock, durable recovery record and read-back. Exercise termination between replacements, disk exhaustion and concurrent edits. Preserve edits, recover and rebuild successfully.
2. Derive all assignments from approvals and aliases independently. Compare both ways with the CSV and installed font. Plant missing, relabelled and unexpected rows, missing aliases and a simultaneous deletion in both outputs.
3. Reject pending and refused replacements of approved drawings at installation. Require explicit reviewed removal evidence bound to the old drawing and new commit before dropping an approved symbol. Exercise each disposition with a successful isolated build.
4. A valid artist-only change reports exactly one changed name and exit 0. Approval still requires the independent reviewer.
5. Advance a scratch SDK with a newly approved symbol. Persist the pin and evidence, rebuild outputs, derive the new population, verify current and retain historical counts at the original pin.
6. Verify both runner instructions cover behind, drift and operational failure. Record the owner dependency and park if the protected instruction is absent.
7. Refuse unsafe Git modes and paths, duplicate or malformed inputs, hostile SVGs and fonts and unstable snapshots. Test hook and credential isolation, time and output bounds, descendant cleanup, unchanged tracked files, temporary storage cleanup and retry.
8. Exercise the scheduled step separately with planted drift. Verify the actual workflow trigger, command, event condition and exit propagation independently of unit suite failures.

**Build order:**

1. Implement comparison and local verification. Done when: real Git history and damaged fonts exercise all outcomes.
2. Connect the scheduled job and document the complete update path. Done when: a checkout can repeat the comparison and rebuild the last approved pin.

- [x] Compare the pinned SDK with a single snapshot of main in `tools/symbols.py status` (design § Who draws the icons?). Done when: changes to names, entries, aliases, styles, artist or drawing bytes appear once per affected name, grouped and counted as new, changed or removed. Cheaper substitute: comparing commits.
- [x] Verify the SDK rows in `families/iodine/docs/sources.csv` against approved pinned drawings and installed Iodine (section 8). Done when: changed outline or bitmap, missing approval, altered mapping or source attribution produces drift and exit 1 even with newer SDK drawings. Cheaper substitute: trusting the build.
- [x] Verify `families/iodine/source/symbols.json` against SDK main history (section 3). Done when: branch names, unreachable full hashes, changed pinned files or false provenance produce drift and exit 1. Cheaper substitute: checking hash syntax.
- [x] Classify `tools/symbols.py status` outcomes (owner 1797448269334050-3d5bd4). Done when: current and behind return 0, unrelated commits stay current and malformed remote inputs, unavailable history or timeout give an actionable nonzero error with cleanup and successful retry. Cheaper substitute: always returning behind.
- [x] Run the command in `.github/workflows/pack.yml` beside OS status including daily runs (design § Who draws the icons?). Done when: the same CLI against a planted drift returns 1 and the workflow propagates failure. Cheaper substitute: relying on a separate test to fail.
- [x] Document the response to behind in `docs/unattended-prompt.md` and verify the owner instruction in `docs/codex-runner-prompt.md` (sections 3 and 8). Done when: runners can advance the SDK pin, vendor inputs, judge changes, record refusals, verify the build, release and route requests without further instructions. Cheaper substitute: a shipment message alone.
- [x] Preserve the approved drawing through `tools/symbols.py` and the Iodine recipe (section 8). Done when: changing a drawing without approval leaves the prior pin and drawing intact and a successful rebuild still renders the previous SDK glyph. Cheaper substitute: a failed build or a Fluent replacement.
- [x] Commit: `iodine: in step with the SDK`

**Test checkpoint:** `python3 tools/symbols.py status` exits 0 against SDK main. Exercise current, behind, drift and operational failure in `tests/test_symbols.py` using real history plus a damaged installed glyph. Verify recovery and the previous approved drawing after a successful isolated build.

> **Verified:** 2026-12-19 | §9 | 1ae132a6bde648986b11ed0c555b7161633b2aa4
> **Review:** `docs/reviews/d02-t01-s9.json`

## 10. Iodine from the complete set of Impossible Symbols

> **Started:** 2026-12-22T12:54Z

Impossible SDK has drawn every name of the Segoe Fluent Icons list: 1,573 symbols and 14 legacy aliases at 1,587 code points. `python3 tools/symbols.py status` reports 1,369 new and 18 changed drawings against the pinned set of section 8. The five symbols that section 3 sent back were redrawn in SDK `23e53583`. Adopt `fc0f3bd2`, or the newest later commit of its main branch whose Build is green, so the work is done once. Section 3 holds the rules for judging and section 8 those for building and publishing; both apply here unless a line below says otherwise.

**Read 2026-12-22 from SDK `3026b6c0`:** its `icons` tree equals that of `fc0f3bd2`. The manifest has 1,573 names, all with a Regular drawing and all by Claude Opus, so Codex is the judge. The tool chain of `tools/symbols.py` (`draft-pin`, `draft-cards`, `draft-sheets`, `install`, `status`, `recover`) and `tools/iodine.py publish` and `recover` stay the only writers.

**Rules added for this larger set:**

1. The comparison face stays Iodine at Fonts `b5ed8bfd`, by hash, as in section 3. The published 1.002 face is the baseline for every glyph that is not replaced.
2. Codex judges one card at a time inside a batch, with five answers and its own reason for each name. A batch that misses a name, repeats one or repeats a reason word for word is refused and sent again. The answers are stored per batch in `build/`, so an interrupted review continues where it stopped.
3. An unchanged drawing keeps its verdict only when its entry, artist and SVG hash are equal. The 18 changed ones are judged again.
4. If a changed drawing is refused and its older drawing was approved, the name returns to its Fluent glyph with a recorded removal decision. It never keeps an SDK drawing that the pin no longer has.
5. Each refusal goes to impossible/apps once, by its delivery key. A second run finds the message and sends nothing.
6. The counts in the tests, the guides, `sources.csv` and both specimens come from the manifest, the approvals and the font. No number of the old set stays in a test.
7. The five redrawn symbols (Color, HardDrive, Important, SkipBack10, SkipForward30) are judged like the others. An approval replaces the old refusal and its receipt.
8. Exact 20 px coverage, the outline tolerance of 2.5% at 200 px and the planted faults of section 8 apply to every approved glyph, in the desktop, web, specimen, site and pack copies.

**Requested-by:** impossible/apps 1797934345798507-23883a, which replaces 1797934333828052-0c9d71

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with pinned dependencies, and Linux CI offline. The only network input is the public SDK archive at one immutable commit, checked by hash. Reject missing, changed, duplicate, linked and unrecognized inputs with a nonzero exit, and leave the tracked records as they were. No script or external resource of the archive runs. One writer holds the tree and the lock of `tools/iodine.py`. A full disk, an interruption or an edited destination returns the prior set, and a retry succeeds. Nothing is written to the SDK or OS checkouts.

**Corrected 2026-12-22 after plan review:** Apply these points to the build and the release.

1. The two publication steps run in a separate worktree first. On `main` they run one after the other, and one commit holds both. Between them `python3 tools/symbols.py status` exits nonzero, because the old font does not match the new records, so no release can start. The way back to a whole set is forward: repeat `tools/iodine.py publish`. A test stops between the steps, sees the refusal, publishes and sees it pass.
2. An edit made after an interruption is never overwritten. `recover` refuses it with a nonzero exit and keeps the journal and the edited file. The runner moves the edit aside, runs `recover` again, and puts the edit back as its own change. A test follows that path.
3. Four inputs come from the network, all only while drafting: the SDK archive, the SDK history that proves the commit is on its main branch, the comparison font at Fonts `b5ed8bfd`, and the result of the Build run from `gh`. The first three are checked against hashes and against each other. A mismatch or a missing answer stops the draft. Building, testing and Linux CI read only files in this repository.
4. The outcome of a verdict follows this table, and a test covers each row.

| Before             | Verdict on the new drawing | Iodine shows                     |
| ------------------ | -------------------------- | -------------------------------- |
| Fluent glyph       | approved                   | SDK drawing                      |
| Fluent glyph       | refused                    | the same Fluent glyph            |
| Empty              | approved                   | SDK drawing                      |
| Empty              | refused                    | empty, listed as a gap           |
| Older SDK drawing  | approved                   | the new SDK drawing              |
| Older SDK drawing  | refused                    | Fluent, or empty where none was  |
| Any, with an alias | refused                    | the alias goes the same way      |

An older approved drawing that is refused now also needs a removal decision with the old hash, the SDK commit, the judge and a reason.

5. The two Windows lists have 1,578 points. The manifest covers 1,573 and the alias `U+F08A` covers a 1,574th, the second point that Windows documents for DefenderApp. Of the 557 gaps, 553 have a drawing. Four stay open because the SDK has no drawing: `U+F614` to `U+F617`. A test derives the expected set from the Windows lists, the manifest, the aliases and the verdicts, never from the generated tables.
6. The manifest now has own drawings for E750, E925, E926 and EB96. An approved one replaces the Fluent glyph there, which ends the hold of section 8 for these four. CalculatorBackspace still goes to E94F only, and a test compares all five drawings with their own names.
7. Draft and installed state are two checks. `draft-pin` proves the commit, the archive and the file hashes. The record of the Build run is the commit, the run number and its result in the findings file. `status` is read only after publication, where it compares the installed pin with the main branch of the SDK.
8. The worklist is computed from the pin: every name whose entry, artist, aliases or drawing hash differs from the installed record, once. At `3026b6c0` it has 1,387 names: 1,369 new and 18 changed. The five redrawn refusals are among the 18.
9. Each card compares with the historical face, as before. For the 13 changed drawings that Iodine 1.002 carries, a second sheet shows the released drawing beside the new one, from the released font by hash.
10. The judging tool becomes `tools/symbols.py judge`. Its answers are kept per batch with the hash of every card. Tests cover a missing name, a repeated name, a repeated reason, an interrupted write, a restart that asks nothing twice, and an answer that is dropped because its card changed.
11. The quality report is written by `tools/quality.py --write`, through `tools/quality_publish.py`, after the font is in place. `publication.json` is made from the finished stage and holds the hash of each output. A test refuses a stale report and a stale inventory.
12. `icons32.png` joins the three sheets of the finished font that `tools/symbols.py` never removes. A test installs twice and recovers with all four in place.
13. The artifact page carries the candidate font inside it, is private, and is checked in a browser first: the font loads, and the number of drawn cells equals the number of approved symbols. Its access setting is read back.
14. The test checkpoint also runs `tests/test_iodine_publication.py`. The negative run puts the released 1.002 font at each destination while the new records stay, and must fail on glyph or source differences.

**Corrected 2026-12-22 after the review of the drawings:** The reviewer refused 24 of the 1,573 drawings, 14 of them at a code point that had no icon. So 539 of the 557 gaps are filled and 18 stay open: these 14 and `U+F614` to `U+F617`. The other ten refused names keep their Fluent glyph. The SDK then drew these 24 again in `fc9dfce1`, and the reviewer approved all of them. The release therefore fills 553 of the 557 gaps, and only `U+F614` to `U+F617` stay open.

**Build order:**

1. Fetch and pin the green commit. Done when: its manifest, aliases, artists and drawings are bound by hash and its Build run is recorded.
2. Judge the 1,369 new and the 18 changed drawings, the five redrawn ones among them. Done when: every manifest entry has a recorded verdict.
3. Build, compare and publish Iodine. Done when: the isolated rebuild equals the published files and the whole test suite passes.

- [x] Pin the SDK commit in the record that `tools/symbols.py` reads. Done when: `gh run list` shows a green Build for that commit, `draft-pin` proves its archive and files, and a changed byte in the archive is refused. Cheaper substitute: a pin of a commit whose Build is still running.
- [x] Render the new and changed drawings with `tools/symbols.py` beside today's Iodine glyph, on both backgrounds at 16, 20 and 32 px. Done when: a card exists for each of them, and an empty slot is labelled as empty. Cheaper substitute: a sample.
- [x] Record a verdict for each drawing by the reviewer in `.conclave/reviewers.toml`, with the five answers and a reason, and a final look by the runner at groups of the same meaning. Done when: a test counts one verdict for each manifest entry and refuses a verdict whose drawing changed. Cheaper substitute: the verdicts of the SDK's own review.
- [x] Send each refused drawing back to impossible/apps as one finding with its name and reason. Done when: each refusal in the record holds a message id, and Iodine shows for that name what the table above says. Cheaper substitute: one message without names.
- [x] Build Iodine from the approved drawings in `families/iodine/source/`. Done when: every approved entry and alias maps to its own drawing, each remaining Fluent glyph keeps its outline and advance, and a swapped, shifted or missing drawing fails the test. Cheaper substitute: compare glyph counts.
- [x] Fill the documented gaps in `families/iodine/docs/`: each of the 553 code points with an approved drawing, of the 557 that had no icon. Done when: a test compares the gap list with the font, and the docs, the collection guide and both specimens state the measured counts. Cheaper substitute: edit the number by hand.
- [x] Look at every new symbol in the built font at 16, 20 and 32 px beside Selenium UI. Done when: the sheets and what they show are in `docs/reviews/02-fonts/iodine/`. Cheaper substitute: judge the SVG files alone.
- [x] Publish with `tools/iodine.py`, with version, change log, quality report and pack. Done when: an isolated rebuild equals the published files and `python3 tools/symbols.py status` reports no change. Cheaper substitute: copy the files by hand.
- [x] Show the new set on a private artifact page, as the owner asked on 2026-12-22 for new assets. Done when: the page is open in the owner's browser. Cheaper substitute: a list of names.
- [x] Commit: `iodine: the complete set of Impossible Symbols`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p "test_symbol*.py"` passes on the new font and rejects the released one, `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest tests.test_iodine_publication` passes, and `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

> **Verified:** 2026-12-22 | §10 | 7b08bdf9a3cd2dc47d86ff1002780ecc4ac3657a
> **Review:** `docs/reviews/d02-t01-s10.json`

## 11. The next SDK drawings in Iodine
> **Started:** 2026-12-22T23:50Z

Impossible SDK `9d471f88` and later commits changed 29 drawings since the pin `fc9dfce1` of section 10. And four code points of the Windows list still have no icon, because the SDK has not drawn them: `U+F614` DoublePortrait, `U+F615` DoubleLandscape, `U+F616` SinglePortrait and `U+F617` SingleLandscape. This section adopts the newest green SDK commit in one update. Section 3 holds the rules for judging, section 8 those for building and publishing, and section 10 the outcome table.

**Corrected 2026-12-23 after the plan review:**

4. `tools/symbols.py install` puts the judged draft into the source tree of the stage. Its pin, approvals and drawings equal the draft before the build starts.
5. The outcome table of section 10 decides what stands at a code point. A refused new drawing leaves its slot in `gaps.csv` with the refusal receipt, a refused replacement gives the point back to Fluent or leaves it empty, with a removal decision, and an approved one leaves the list. A test plants both refusals.
6. The four orientation points are each tested for code point, name, approval and drawing. The older test that wanted them missing is turned round.
7. The work list is computed from the prior pin. Each new verdict is bound to the entry, artist, aliases, drawing and card of this pin, and an old answer is refused.
8. The release is Iodine 1.004. The stage holds the font, the web font, both specimens, coverage tables, change log, quality report, catalogue, pack, site and the proof with old and new digests. It passes `tools/stage.py check` before `tools/iodine.py publish PRIOR CANDIDATE`.
9. The newest SDK commit with a green Build is taken. A later commit that is pending or red is noted and left for the next update. `symbols.py status` may then print `behind`, which is not a fault. Exit 1 is drift and exit 2 an unreadable source.
10. The released 1.003 is put in place of each copy by itself: desktop, web, specimen, site and pack. Each time a test must name a changed symbol, with version and coverage left as they are.
11. A house counts as good when a person sees a point and a full width at every size of rule 3, regular and filled, and when a test accepts the new outlines and refuses the released ones and the new ones pressed to 85 percent of their height.
12. The threat model in full: Linux and WSL with Python 3.13 and pinned dependencies, and Linux CI offline. The network input is the public SDK repository at one commit with a green Build, checked by the digests of its archive and files. Its drawings, names and paths are untrusted: a script, a link, a foreign element, a path outside the archive and a code point used twice are refused. One session drafts and installs under the lock of the pack. The publisher takes only a stage whose checks passed. An interrupted install or publication is recovered from its journal. A full disk, a partial write, a refused right, a failed rollback and an edit made in between are covered by the fault tests of both writers, which keep the edit, name the file and allow a clean second try.

**Read 2026-12-23:** the SDK drew the four icons, and at `6eefe868` it drew ten houses again, with one wide roof and a true point: Home, HomeSolid, HomeGroup, RoamingDomestic, HomeAdd, HomeCheckmark, HomeHeart, HomeMoney, HomeMore and HomePerson. The operator had asked at 01:24 why the squashed home icon still shows everywhere. All of it is in SDK `b0392d9d`. No name and no code point changed.

**Corrected 2026-12-23 while building:** the Build of `b0392d9d` was red in a tool that has nothing to do with the icons. The pin is `8a4589b7`, the newest commit whose Build was green, as rule 9 says, and its judged drawings are the same byte for byte.

**Phase:** 2
**Needs:** none
**Surface:** no
**Requested-by:** the completion review of section 10, gap 4, and impossible/apps for the operator (1797981970247470-9b65ac)

**Threat model:** Linux and WSL with Python 3.13 and pinned dependencies, and Linux CI offline. The network input is the public SDK repository at one commit with a green Build, checked by the digests of its archive and files. Its drawings, names and paths are untrusted: a script, a link, a foreign element, a path outside the archive and a code point used twice are refused. One session drafts and installs under the lock of the pack. The publisher takes only a stage whose checks passed. An interrupted install or publication is recovered from its journal.

**Rules:**

1. The four names and their drawings come from the SDK. Fonts draws none of them, so that every program shows the same icon.
2. When the SDK has no drawing for them yet, the changed drawings are adopted without them, and the four stay in `gaps.csv` with the message that asked for them.
3. The home icon is looked at by itself at 16, 20, 24, 32 and 48 px, regular and filled, beside the released one: the roof must end in a point and the house must not look squashed.

**Build order:**

1. Ask impossible/apps for the four drawings. Done when: the message id is in the findings file of this section.
2. Pin the newest green SDK commit and judge its new and changed drawings. Done when: every manifest entry has a recorded verdict, and `install` has put the draft into the stage.
3. Build, compare and publish Iodine. Done when: the isolated rebuild equals the published files and the whole test suite passes.

- [x] Ask impossible/apps for `U+F614` to `U+F617` with their Windows names. Done when: `helio show` prints the request and its id is in `docs/reviews/02-fonts/D02-T01-s11.md`. Cheaper substitute: a line in a guide.
- [x] Pin the commit in `families/iodine/source/symbols.json` with `draft-pin`. Done when: its Build run is green and recorded, and the archive and file hashes agree. Cheaper substitute: a commit whose Build is still running.
- [x] Judge each new and changed drawing with `tools/symbols.py judge` and look at groups of the same meaning. Done when: a test finds one verdict for each manifest entry, bound as rule 7 says, and refuses a verdict of the prior drawing. Cheaper substitute: keep the old verdicts.
- [x] Build the font and update `families/iodine/docs/gaps.csv`, the guides and both specimens. Done when: the tests derive the gap list from the Windows lists, the manifest and the verdicts, and it holds what rule 5 leaves there, which is nothing when all four are approved. Cheaper substitute: edit the number by hand.
- [x] Look at each changed symbol in the built font at 16, 20 and 32 px beside the released one. Done when: the sheet holds exactly the changed and new names, new ones beside an empty place, and it and what it shows are in `docs/reviews/02-fonts/iodine/`, where a later install keeps them. Cheaper substitute: judge the SVG files alone.
- [x] Look at the ten houses at the sizes of rule 3. Done when: `docs/reviews/02-fonts/iodine/` holds the picture, and the test of rule 11 passes for Home and HomeSolid. Cheaper substitute: the sheet of all changes.
- [x] Publish with `tools/iodine.py`. Done when: an isolated rebuild equals the published files, the fault tests of both writers pass, and `python3 tools/symbols.py status` reports the pin without drift. Cheaper substitute: copy the files by hand.
- [x] Commit: `iodine: the next SDK drawings and the orientation icons`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements-build.txt python -m unittest discover -s tests -p "test_symbol*.py"` passes on the new font and rejects the released one in each of the five copies.

> **Verified:** 2026-12-23 | §11 | 803ea0bdf386c579f9c5976a3c5394d35f5f079f
> **Review:** `docs/reviews/d02-t01-s11.json`

## Verification

- Every section has its pictures in its review.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
