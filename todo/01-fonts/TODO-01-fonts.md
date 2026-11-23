---
schema_version: 1
id: fonts
domain: 01-fonts
status: active
title: "TODO-01 -- Fonts"
---

# TODO-01 -- Fonts

> **Goal:** See what fonts look like, compare them, and know what they cover and allow.

> **Current state:** Measured 2026-11-23. The repository holds only the template program. Nothing here waits for Impossible OS.

## Inputs

- Impossible SDK `docs/specs/2026-11-23-interface-and-apps-design.md`: where a feature belongs.
- `sdk.json`: the SDK commit. Windows use Impossible UI as its controls arrive, and the window sample's drawing until then.


## Outcome

- Every font's facts agree with its file.
- A damaged or hostile font file can do nothing but be refused.


**Adjacency:** all=not-applicable (opens and saves only the files the user names, and keeps its own settings)

**Adjacency rationale:** Nothing else is recorded.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Font file reader | -- | [ ] |
| 2 | §2 | Coverage | §1 | [ ] |
| 3 | §3 | Collections and search | §1 | [ ] |
| 4 | §4 | Preview and compare | §2, §3 | [ ] |
| 5 | §5 | Install and remove | §4 | [ ] |
| 6 | §6 | Every item of the OS roadmap | §5 | [ ] |

## 1. Font file reader

TrueType, OpenType and collections read with every offset checked. Outlines and text belong to Impossible SDK's text engine.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `engine/sfnt.c`. Done when: facts agree with a reference
2. Cover it in `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [ ] Read the table directory and collections in `engine/sfnt.c`. Done when: every prefix of every sample is refused or whole, and a 120 second native fuzz run finds nothing. Cheaper substitute: trusting offsets.
- [ ] Read names, weight, width, style, metrics and embedding permission. Done when: every Windows font agrees with fontTools, run as a development check. Cheaper substitute: the file name.
- [ ] Read variable axes and named styles. Done when: the same comparison passes. Cheaper substitute: the default.
- [ ] Commit: `engine: font reader`

**Test checkpoint:** `python3 ../ImpossibleSDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 2. Coverage

Which characters, scripts and languages a font covers.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `engine/coverage.c`. Done when: coverage agrees with a reference
2. Cover it in `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [ ] Read character maps in `engine/cmap.c`. Done when: every Windows font agrees with fontTools. Cheaper substitute: one format.
- [ ] Report blocks, scripts and languages with the count that is missing. Done when: the table passes. Cheaper substitute: bits of the header.
- [ ] Compare two fonts' coverage. Done when: differences match a set model. Cheaper substitute: counts.
- [ ] Commit: `engine: coverage`

**Test checkpoint:** `python3 ../ImpossibleSDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 3. Collections and search

Families, styles, favourites and filters over many fonts.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `engine/library.c`. Done when: random scripts match a plain model
2. Cover it in `tests/engine_tests.c`. Done when: the checks fail on a planted fault.

- [ ] Group faces into families in `engine/library.c`. Done when: every Windows family is grouped as fontTools names it. Cheaper substitute: by file.
- [ ] Filter by script, weight, width, fixed pitch and kind. Done when: the table passes. Cheaper substitute: names only.
- [ ] Find doubles and damaged files. Done when: planted ones are named with their reason. Cheaper substitute: skipping them.
- [ ] Commit: `engine: library`

**Test checkpoint:** `python3 ../ImpossibleSDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## 4. Preview and compare

Any text at many sizes, side by side, with a waterfall and a character grid.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** WinUI's controls and spacing through Impossible UI; own drawing only where the program is its own picture.
**Job:** choose a font by seeing it.
**Treatment:** WinUI's controls through Impossible UI where there are controls; its own drawing elsewhere.
**Chrome:** title bar, list, preview and one facts pane.

**Build order:**

1. Write `src/main.c`. Done when: reference frames match
2. Walk it by keyboard alone. Done when: the walk in `tests/` passes.

- [ ] Draw previews through the SDK's text engine in `src/preview.c`. Done when: reference frames match for three fonts. Cheaper substitute: a picture.
- [ ] Compare two to four fonts on the same baseline. Done when: baselines align to the pixel. Cheaper substitute: separate panes.
- [ ] Open a font file by argument and by drop. Done when: both show that file without installing it. Cheaper substitute: a list only.
- [ ] Commit: `fonts: preview`

**Test checkpoint:** `python3 ../ImpossibleSDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 5. Install and remove

Per-user installing and removing that can be undone, and never of a system font.

**Phase:** 2
**Needs:** windows-host, display-session
**Surface:** yes
**Fidelity:** WinUI's controls and spacing through Impossible UI; own drawing only where the program is its own picture.
**Job:** choose a font by seeing it.
**Treatment:** WinUI's controls through Impossible UI where there are controls; its own drawing elsewhere.
**Chrome:** title bar, list, preview and one facts pane.

**Build order:**

1. Write `src/install.c`. Done when: an installed font is used and removed
2. Walk it by keyboard alone. Done when: the walk in `tests/` passes.

- [ ] Install and remove for this user through the system's own interface. Done when: another program sees it and no longer sees it. Cheaper substitute: copying a file.
- [ ] Refuse system fonts and say why. Done when: the table passes. Cheaper substitute: a warning.
- [ ] Add the calls that needs to Impossible SDK's list, as a deliberate change there. Done when: the import check passes at its tier. Cheaper substitute: an unchecked call.
- [ ] Commit: `fonts: install`

**Test checkpoint:** `python3 ../ImpossibleSDK/tools/prove.py .` exits 0 after the commit and the new tests fail when their production change is reverted.

## 6. Every item of the OS roadmap

The work moved here from the Impossible OS roadmap. Each of its items is built, or left out for a stated reason, so that nothing was lost in the move.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. List every item of `docs/os-roadmap/` in `docs/os-roadmap-answers.md`. Done when: the counts are equal.
2. Build what is missing. Done when: no item is without an answer.

- [ ] Answer each item with the test that shows it, the OS need that was declared for it, or the reason it is left out, in `docs/os-roadmap-answers.md`. Done when: `tests/test_roadmap.py` finds an answer for every item and fails on a removed one. Cheaper substitute: a summary.
- [ ] Build the items that are missing and wanted. Done when: each has its own test. Cheaper substitute: noting them.
- [ ] Declare what only Impossible OS can do in `app.json` under `needs`. Done when: each has an id and one sentence and the OS's check names it. Cheaper substitute: a note.
- [ ] Commit: `fonts: every item of the OS roadmap is answered`

**Test checkpoint:** `python3 ../ImpossibleSDK/tools/app_build.py .` exits 0 and the new tests fail when their production change is reverted.

## Verification

- A test font is previewed, compared, installed, used and removed on Windows.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
