---
schema_version: 1
id: family-builds
domain: 01-pack
status: active
title: "TODO-02 -- Family Builds"
---

# TODO-02 -- Family Builds

> **Goal:** Every family can be changed and built again on this machine, and its promise about widths can be proved.

> **Current state:** Measured 2026-12-15. No family has been rebuilt here. 13 families build without measurements of the font they replace; 22 need them, and those numbers were left out on purpose. The fonts they were read from are installed on this PC under `C:\Windows\Fonts`. FontForge is not installed and only Argon Narrow and the OTB files of Bismuth need it.

## Inputs

- `families/*/source/` and `families/*/docs/README.md`.
- `.claude/skills/font-family-builder/reference/metric-matching.md` and `licences.md`: proprietary fonts are read for numbers only.
- The licensed fonts in `C:\Windows\Fonts`, read only.

## Outcome

- A font is never edited as a binary: its source is.
- The claim "same widths" on the website is a test, not a memory.
- No number or file taken from a proprietary font is in this repository.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Families that need no measurements | T01 §1 | [ ] |
| 2 | §2 | Private measurements of the replaced fonts | T01 §1 | [ ] |
| 3 | §3 | Sans families that match a replaced font | §1, §2 | [ ] |
| 4 | §4 | Serif and handwriting families that match a replaced font | §1, §2 | [ ] |
| 5 | §5 | Remaining families that match a replaced font | §1, §2 | [ ] |
| 6 | §6 | Argon Narrow and the bitmap containers | §2 | [ ] |
| 7 | §7 | Width claims proved against the originals | §2 | [ ] |

## 1. Families that need no measurements

These are built from an open base and published facts alone. Molybdenum is the trial family of T01 section 1, and Argon Narrow and Bismuth have section 6.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Explain or remove each difference. Done when: the list is empty or every line has a reason.

- [ ] Replace fixed folders with arguments in the build sources of `iodine`, `neon`, `neodymium`, `manganese-math`, `sulfur-symbol`, `cobalt-mono`, `tellurium-mono`, `nickel-mono`, `carbon`, `titanium`. Done when: none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [ ] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all 10. Cheaper substitute: a note in the README.
- [ ] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [ ] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal`, or `docs/rebuild.md` gives the table and the reason. Cheaper substitute: accepting a difference unread.
- [ ] Commit: `fonts: families that need no measurements`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine neon neodymium manganese-math sulfur-symbol cobalt-mono tellurium-mono nickel-mono carbon titanium` exits 0, and exits 1 when one glyph of one of them is moved.

## 2. Private measurements of the replaced fonts

The widths and line heights of the replaced fonts are facts read from licensed copies on this PC. They are kept outside the repository, as the licence rules of the skill ask.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Build order:**

1. Write `tools/measure.py`. Done when: it reads one font into the private folder.
2. Read them all. Done when: every family that claims a match has its numbers.

- [ ] List in `pack/families.json` under `measured_from` which Windows file each style is compared with. Done when: each of the 22 families names its files, and a missing file is reported by name. Cheaper substitute: guessing from the family name.
- [ ] Read advance widths, line metrics and code points with the skill's `read_metrics.py` from `tools/measure.py` into the folder `paths.metrics` of `.conclave/local.toml`. Done when: the folder is outside the repository and the tool refuses one inside it. Cheaper substitute: a folder in `build/`.
- [ ] Refuse to read outlines, hinting, kerning or bitmaps in `tools/measure.py`. Done when: a test shows that its output holds numbers and code points only. Cheaper substitute: trusting the caller.
- [ ] Refuse a commit that holds such a file, in `tests/test_private.py`. Done when: a planted measurement file and a planted Windows font are both refused. Cheaper substitute: a line in `.gitignore`.
- [ ] Commit: `tools: measure the replaced fonts privately`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` exits 0, and the new test fails when its production change is reverted.

## 3. Sans families that match a replaced font

Argon comes first, because Argon Rounded is built from it and five others borrow its symbols.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Explain or remove each difference. Done when: the list is empty or every line has a reason.

- [ ] Replace fixed folders with arguments in the build sources of `argon`, `argon-rounded`, `vanadium`, `thallium`, `terbium`, `barium`, `francium`, `iridium`, `selenium-ui`. Done when: none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [ ] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all 9. Cheaper substitute: a note in the README.
- [ ] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [ ] Build Argon before the families that take glyphs from it, through `after` in `pack/families.json`. Done when: a changed Argon symbol reaches Argon Rounded, Barium, Francium and Iridium. Cheaper substitute: building in alphabetical order.
- [ ] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal`, or `docs/rebuild.md` gives the table and the reason. Cheaper substitute: accepting a difference unread.
- [ ] Commit: `fonts: sans families that match a replaced font`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py argon argon-rounded vanadium thallium terbium barium francium iridium selenium-ui` exits 0, and exits 1 when one glyph of one of them is moved.

## 4. Serif and handwriting families that match a replaced font

Silicon and Gold keep the widths of their base and match only the line height, which is stated on the website.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Explain or remove each difference. Done when: the list is empty or every line has a reason.

- [ ] Replace fixed folders with arguments in the build sources of `calcium`, `germanium`, `platinum`, `boron`, `cerium`, `cesium`, `copper`, `gold`, `silicon`. Done when: none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [ ] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all 9. Cheaper substitute: a note in the README.
- [ ] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [ ] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal`, or `docs/rebuild.md` gives the table and the reason. Cheaper substitute: accepting a difference unread.
- [ ] Commit: `fonts: serif and handwriting families that match a replaced font`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py calcium germanium platinum boron cerium cesium copper gold silicon` exits 0, and exits 1 when one glyph of one of them is moved.

## 5. Remaining families that match a replaced font

The two symbol families share one source, kept in both folders today.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Explain or remove each difference. Done when: the list is empty or every line has a reason.

- [ ] Replace fixed folders with arguments in the build sources of `lutetium-mono`, `indium`, `tungsten-dings`, `rhodium-web`. Done when: none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [ ] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all 4. Cheaper substitute: a note in the README.
- [ ] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [ ] Keep the shared symbol source once, in `families/tungsten-dings/source/`, and name it from `families/rhodium-web/`. Done when: `tools/rebuild.py` builds both from it. Cheaper substitute: two copies that drift.
- [ ] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal`, or `docs/rebuild.md` gives the table and the reason. Cheaper substitute: accepting a difference unread.
- [ ] Commit: `fonts: remaining families that match a replaced font`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py lutetium-mono indium tungsten-dings rhodium-web` exits 0, and exits 1 when one glyph of one of them is moved.

## 6. Argon Narrow and the bitmap containers

**Corrected 2026-12-15:** Bismuth moves here from §1 because its first complete rebuild requires the FontForge OTB step. Check `bdftopcf -version` and provision it from xfonts-utils if absent before building the PCF files.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Explain or remove each difference. Done when: the list is empty or every line has a reason.

- [ ] Replace fixed folders with arguments in the build sources of `argon-narrow` and `bismuth`. Done when: none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [ ] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for both. Cheaper substitute: a note in the README.
- [ ] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [ ] Fetch a pinned FontForge AppImage into `build/tools/` from `tools/rebuild.py`. Done when: it runs without an administrator and a changed byte is refused. Cheaper substitute: asking for a system package.
- [ ] Build the OTB files of Bismuth with it. Done when: all ten equal the committed ones. Cheaper substitute: leaving them out.
- [ ] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal`, or `docs/rebuild.md` gives the table and the reason. Cheaper substitute: accepting a difference unread.
- [ ] Commit: `fonts: argon Narrow and the bitmap containers`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py argon-narrow bismuth` exits 0, and exits 1 when one glyph of one of them is moved.

## 7. Width claims proved against the originals

The website and the README say that 20 families keep the exact widths of the font they replace. That was measured elsewhere and never here, and a change to a font could break it unseen.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Build order:**

1. Write `tools/widths.py`. Done when: it prints one line per style.
2. Correct the words. Done when: no page claims more than was measured.

- [ ] Compare every shared character of every style with the private measurements in `tools/widths.py`. Done when: it prints how many are equal, how many differ and the largest difference, and no number of the original. Cheaper substitute: a sample of letters.
- [ ] Compare ascent, descent and line gap the same way. Done when: a family whose lines would move is named. Cheaper substitute: widths alone.
- [ ] Write the counts into `docs/widths.md` and the date and version they were measured with. Done when: every family that claims a match has a row. Cheaper substitute: the old report.
- [ ] Correct each claim that is not true in `README.md`, `pack/families.json`, `site/index.html` and the family docs. Done when: a test compares the claim in `pack/families.json` with the row. Cheaper substitute: rounding up.
- [ ] Run it from `tools/rebuild.py` after a family is built. Done when: a changed width in a matched family fails the rebuild. Cheaper substitute: remembering to.
- [ ] Commit: `fonts: the width claims are measured`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` exits 0, and exits 1 when one advance width of Argon is changed by one unit.

## Verification

- `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py --all` and `uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py` exit 0.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
