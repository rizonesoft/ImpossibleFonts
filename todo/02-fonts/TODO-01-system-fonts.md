---
schema_version: 1
id: system-fonts
domain: 02-fonts
status: active
title: "TODO-01 -- System Fonts"
---

# TODO-01 -- System Fonts

> **Goal:** The fonts Impossible OS draws itself with look right at every size and speak every language the OS does.

> **Current state:** Measured 2026-12-15. Selenium UI has 408 characters, Latin only. Iodine has 1,017 of the icons it stands in for, all drawn by Fluent UI System Icons, while Impossible SDK has drawn 203 of its own. Bismuth has never been installed on Windows.

## Inputs

- `families/selenium-ui/`, `families/iodine/`, `families/bismuth/` and their `docs/README.md`.
- The `font-family-builder` skill.
- `docs/specs/2026-12-15-font-system-design.md`.

## Outcome

- The interface needs no other font for Greek and Cyrillic.
- Small text is judged on the rasterizer the OS uses, not on a browser.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Selenium UI at interface sizes | -- | [ ] |
| 2 | §2 | Greek and Cyrillic in Selenium UI | §1 | [ ] |
| 3 | §3 | Iodine built from the SDK's symbols | -- | [ ] |
| 4 | §4 | Bismuth on a real Windows console | -- | [ ] |

## 1. Selenium UI at interface sizes

The OS will draw with FreeType, and its type ramp runs from 12 to 68 pixels. Nobody has looked at Selenium UI there yet.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Write `tools/ramp.py`, which draws the ramp with FreeType. Done when: it writes one picture per style.
2. Fix what is wrong in the build source. Done when: the pictures are clean.

- [ ] Draw the eight sizes of the OS type ramp and 9 to 16 px in Regular, Semibold and Bold with `tools/ramp.py`. Done when: the pictures are in the review and every uneven stem is listed. Cheaper substitute: a browser screenshot.
- [ ] Correct the listed stems, heights and spacing in `families/selenium-ui/source/`. Done when: a second set of pictures has none of them and no advance width changed. Cheaper substitute: a larger size.
- [ ] Publish the line metrics the OS should use in `families/selenium-ui/docs/README.md`. Done when: ascent, descent and line gap are given in em and at each ramp size. Cheaper substitute: the raw table.
- [ ] Commit: `selenium-ui: interface sizes`

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

## 2. Greek and Cyrillic in Selenium UI

Segoe UI has both. Without them a Greek or Russian interface falls back to another design.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Choose an open source for the shapes. Done when: its licence and name rules are recorded.
2. Draw and space them. Done when: the specimen shows both.

- [ ] Record the source, its licence and any reserved name in `families/selenium-ui/docs/README.md`. Done when: the licence allows it and no reserved name is used. Cheaper substitute: asking later.
- [ ] Add monotonic Greek and the Russian, Ukrainian, Bulgarian, Serbian and Macedonian alphabets in every style. Done when: a test finds every letter of each alphabet in all 10 static fonts. Cheaper substitute: Regular only.
- [ ] Space and kern them, and look at them at interface sizes. Done when: the ramp pictures are in the review. Cheaper substitute: default spacing.
- [ ] Commit: `selenium-ui: Greek and Cyrillic`

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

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

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

## 4. Bismuth on a real Windows console

`Bismuth.fon` was built without Windows ever reading it.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** no

**Build order:**

1. Install it for one user. Done when: Windows lists it.
2. Use it. Done when: the console shows it.

- [ ] Install `Bismuth.fon` and read the ten sizes back through GDI. Done when: the names and cells equal the design. Cheaper substitute: opening the file.
- [ ] Draw all 256 characters of code page 437 in the classic console and compare them with the BDF source. Done when: no pixel differs at any size. Cheaper substitute: a photo of one size.
- [ ] Point `Terminal` at Bismuth in `substitution/impossible-os-font-substitutes.reg` and retire the optional file. Done when: the manifest maps it and the collection page says so. Cheaper substitute: leaving two answers.
- [ ] Remove it again and leave Windows as it was. Done when: the font list equals the one from before. Cheaper substitute: leaving it.
- [ ] Commit: `bismuth: proved on Windows`

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

## Verification

- Every section has its pictures in its review.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
