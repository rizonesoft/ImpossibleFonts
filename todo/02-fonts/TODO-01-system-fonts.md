---
schema_version: 1
id: system-fonts
domain: 02-fonts
status: active
title: "TODO-01 -- System Fonts"
---

# TODO-01 -- System Fonts

> **Goal:** The fonts Impossible OS draws itself with look right at every size and speak every language the OS does.

> **Current state:** Measured 2026-12-15. Selenium UI has 408 characters, Latin only, with slanted italics. Iodine has 1,017 of the icons it stands in for, all from Fluent UI System Icons, while Impossible SDK has drawn 203 of its own. Bismuth has never been installed on Windows. Molybdenum was drawn without a Marlett to compare with.

## Inputs

- `families/selenium-ui/`, `families/iodine/`, `families/bismuth/`, `families/molybdenum/` and their `docs/README.md`.
- The `font-family-builder` skill.
- `docs/specs/2026-12-15-font-system-design.md`.

## Outcome

- The interface needs no other font for Greek and Cyrillic.
- Small text is judged on the rasterizer the OS will use, not on a browser.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Selenium UI at interface sizes | D01 T02 §3 | [ ] |
| 2 | §2 | Greek in Selenium UI | §1 | [ ] |
| 3 | §3 | Iodine built from the SDK's symbols | D01 T02 §1 | [ ] |
| 4 | §4 | Bismuth on a real Windows console | D01 T02 §1 | [ ] |
| 5 | §5 | Cyrillic in Selenium UI | §2 | [ ] |
| 6 | §6 | Drawn italic for Selenium UI | §5 | [ ] |
| 7 | §7 | Molybdenum measured against Marlett | D01 T02 §2 | [ ] |

## 1. Selenium UI at interface sizes

The OS will draw with FreeType, and its type ramp runs from 12 to 68 pixels. Nobody has looked at Selenium UI there yet.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Write `tools/ramp.py`, which draws the ramp with FreeType. Done when: it writes one picture per style.
2. Fix what is wrong in the build source. Done when: the pictures are clean.

- [ ] Draw the eight sizes of the OS type ramp and 9 to 16 px in Regular, Semibold and Bold with `tools/ramp.py`. Done when: the pictures are in the review and every uneven stem is listed. Cheaper substitute: a browser screenshot.
- [ ] Draw the same sizes beside Selawik with the interface words of the OS. Done when: each label that grows wider or taller is listed for the OS. Cheaper substitute: one sentence.
- [ ] Correct the listed stems, heights and spacing in `families/selenium-ui/source/`. Done when: a second set of pictures has none of them and `tools/widths.py` passes. Cheaper substitute: a larger size.
- [ ] Publish the line metrics the OS should use in `families/selenium-ui/docs/README.md`. Done when: ascent, descent and line gap are given in em and at each ramp size. Cheaper substitute: the raw table.
- [ ] Commit: `selenium-ui: interface sizes`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and the new check fails on the font as it was before this section.

## 2. Greek in Selenium UI

**Groomed 2026-12-15:** Cyrillic moved to section 5. Segoe UI has both, and without them a Greek interface falls back to another design.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Choose an open source for the shapes. Done when: its licence and name rules are recorded.
2. Draw and space the letters. Done when: the specimen shows them.

- [ ] Record the source, its licence and any reserved name in `families/selenium-ui/docs/README.md`. Done when: the licence allows it and no reserved name is used. Cheaper substitute: asking later.
- [ ] Add the monotonic Greek alphabet with its accents in all 10 static styles and both variable fonts. Done when: a test finds every letter of the alphabet in each. Cheaper substitute: Regular only.
- [ ] Match the widths Segoe UI has, with the private measurements. Done when: `tools/widths.py` counts the Greek letters as equal. Cheaper substitute: the widths of the source.
- [ ] Space and kern them and look at them at interface sizes with `tools/ramp.py`. Done when: the pictures are in the review. Cheaper substitute: default spacing.
- [ ] Commit: `selenium-ui: Greek`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and the new check fails on the font as it was before this section.

## 3. Iodine built from the SDK's symbols

Iodine and Impossible Symbols put different drawings on the same code points: 199 of the SDK's 203 on 2026-12-15. The owner decided that day that Impossible SDK draws every symbol and Iodine carries them to programs that ask for Segoe Fluent Icons. Fluent UI System Icons only fill what the SDK has not drawn yet. No icon is drawn in this repository.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Read the SDK's drawings at a pinned commit. Done when: the pin is in `families/iodine/source/symbols.json`.
2. Build Iodine from them. Done when: every code point the SDK has shows the SDK's drawing.

- [ ] Pin `icons/manifest.json`, `icons/legacy-aliases.json` and `icons/regular/` of Impossible SDK by commit in `families/iodine/source/symbols.json`, read from its main and never from a working tree. Done when: a build without the checkout fetches the same bytes. Cheaper substitute: a copy without a source.
- [ ] Convert the 20 px drawings to outlines on Iodine's grid in `families/iodine/source/`, keeping each advance width. Done when: all 203 symbols and 13 older aliases are in the font and each is looked at from 16 to 48 px. Cheaper substitute: the 16 px drawing scaled.
- [ ] Write which source every code point has to `families/iodine/docs/sources.csv`. Done when: a test fails if a symbol the pinned SDK commit has still comes from Fluent. Cheaper substitute: a count.
- [ ] Say in `families/iodine/docs/README.md` and `LICENSES.md` what comes from where. Done when: both MIT notices are there. Cheaper substitute: one notice.
- [ ] Commit: `iodine: drawn by Impossible SDK`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and the new check fails on the font as it was before this section.

## 4. Bismuth on a real Windows console

`Bismuth.fon` was built without Windows ever reading it.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Build order:**

1. Install it for one user. Done when: Windows lists it.
2. Use it. Done when: the console shows it.

- [ ] Install `Bismuth.fon` for this user and read the ten sizes back through GDI in `tools/windows_fonts.py`. Done when: the names and cells equal `system/manifest.json`. Cheaper substitute: opening the file.
- [ ] Draw all 256 characters of code page 437 in the classic console and compare them with the BDF source. Done when: no pixel differs at any size. Cheaper substitute: a photo of one size.
- [ ] Point `Terminal` at Bismuth in `substitution/impossible-os-font-substitutes.reg` and retire the optional file. Done when: the manifest maps it and the collection page says so. Cheaper substitute: leaving two answers.
- [ ] Remove it again in the same tool, also after a failure. Done when: the list of installed fonts equals the one from before. Cheaper substitute: leaving it.
- [ ] Commit: `bismuth: proved on Windows`

**Test checkpoint:** `python3 tools/windows_fonts.py bismuth` exits 0 on this PC, and exits 1 when one bitmap is changed.

## 5. Cyrillic in Selenium UI

The same as section 2, for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Draw the shared letters. Done when: Russian is whole.
2. Add the others. Done when: each alphabet is whole.

- [ ] Add the Russian, Ukrainian, Belarusian, Serbian and Macedonian alphabets in all 10 static styles and both variable fonts. Done when: a test finds every letter of each alphabet in each. Cheaper substitute: Russian only.
- [ ] Add the Bulgarian, Serbian and Macedonian local forms through the `locl` feature. Done when: a shaped sample in each language uses its own forms. Cheaper substitute: one form for all.
- [ ] Match the widths Segoe UI has, with the private measurements. Done when: `tools/widths.py` counts the Cyrillic letters as equal. Cheaper substitute: the widths of the source.
- [ ] Space and kern them and look at them at interface sizes with `tools/ramp.py`. Done when: the pictures are in the review. Cheaper substitute: default spacing.
- [ ] Commit: `selenium-ui: Cyrillic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and the new check fails on the font as it was before this section.

## 6. Drawn italic for Selenium UI

The owner asked for it on 2026-12-15, after the interface and language work. The italics are slanted uprights apart from the family of a and the letter ae.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Draw the letters that differ in a true italic. Done when: the proof shows them.
2. Build every style from them. Done when: all six italics have them.

- [ ] Draw e, f, k, v, w, x, y and z in their italic forms in the masters of `families/selenium-ui/source/`. Done when: the old and the new are side by side in the review. Cheaper substitute: slanting further.
- [ ] Draw the cursive Cyrillic forms that readers expect, such as those of de, te and pe. Done when: each is compared with two open italics in the review. Cheaper substitute: the upright forms.
- [ ] Keep every advance width. Done when: `tools/widths.py` gives the same counts as before. Cheaper substitute: re-spacing the style.
- [ ] Join ae in Light Italic and centre the line under the ordinals, the two faults its docs name. Done when: both are gone at 200 px. Cheaper substitute: leaving them listed.
- [ ] Kern the new letters and look at them at interface sizes with `tools/ramp.py`. Done when: no pair touches and the pictures are in the review. Cheaper substitute: the old kerning.
- [ ] Commit: `selenium-ui: a drawn italic`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and the new check fails on the font as it was before this section.

## 7. Molybdenum measured against Marlett

Old programs place window buttons by the size of Marlett's glyphs. Molybdenum was drawn without one to measure, and one is on this PC.

**Phase:** 2
**Needs:** windows-host
**Surface:** no

**Build order:**

1. Measure the positions. Done when: each slot has its box.
2. Move ours. Done when: they agree.

- [ ] Read the advance width and the bounding box of each used slot of Marlett with `tools/measure.py`. Done when: numbers only are stored, outside the repository. Cheaper substitute: looking at it.
- [ ] Place and scale the drawings in `families/molybdenum/source/` to those boxes. Done when: each is within one pixel at 13 and 16 px. Cheaper substitute: the centre of the cell.
- [ ] Settle slots x and y from what Windows draws for a right-to-left window. Done when: the docs say which is which and how it was seen. Cheaper substitute: the public list.
- [ ] Draw a caption bar through `DrawFrameControl` with both fonts in `tools/windows_fonts.py`. Done when: the two pictures are in the review. Cheaper substitute: a web page.
- [ ] Commit: `molybdenum: where Marlett draws`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0, and the new check fails on the font as it was before this section.

## Verification

- Every section has its pictures in its review.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
