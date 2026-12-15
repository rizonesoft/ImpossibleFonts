---
schema_version: 1
id: family-builds
domain: 01-pack
status: active
title: "TODO-02 -- Family Builds"
---

# TODO-02 -- Family Builds

> **Goal:** Every family can be changed and built again on this machine, and its promise about widths can be proved.

> **Current state:** Measured 2026-12-16. Molybdenum rebuilt in T01 §1. The seven families below use open inputs. The private measurement inventory for sections 3 to 5 now covers 25 families including three originally assigned to section 1. The Windows references for those three are present. Argon Narrow and Bismuth have their own tooling work in section 6.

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
| 1 | §1 | Families that need no measurements | T01 §1 | [x] |
| 2 | §2 | Private measurements of the replaced fonts | T01 §1 | [ ] |
| 3 | §3 | Sans families that match a replaced font | §1, §2 | [ ] |
| 4 | §4 | Serif and handwriting families that match a replaced font | §1, §2 | [ ] |
| 5 | §5 | Remaining families that match a replaced font | §1, §2 | [ ] |
| 6 | §6 | Argon Narrow and the bitmap containers | §2 | [ ] |
| 7 | §7 | Width claims proved against the originals | §2 | [ ] |

## 1. Families that need no measurements

> **Started:** 2026-12-15T22:05:12Z

**Corrected 2026-12-16:** The original ten included three families that require private measurements. Sulfur Symbol's source README reads its own released output for Symbol line spacing. Manganese Math's build script and Nickel Mono's tools contain values read from Cambria Math and Consolas. Sections 2 and 5 now own those inputs and all three rebuilds. Reversing this split requires independent open sources for those measurements. The original claim that no family had been rebuilt was superseded by T01 §1.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with CPython 3.13 and 3.14 callers and pinned 3.13 builds. One source writer, concurrent runners excluded by the existing rebuild lock. Trusted reviewed scripts in ordinary directories without hostile local writers. Reject links, special files and escapes in staged trees. Treat downloads and archives as untrusted until verified against the pinned hashes.

**Corrected 2026-12-16:** The operator confirmed the Iodine overlap and authorized reference corrections under the revised runner brief. The old common scale depended on private measurements and let 298 mapped icons exceed the cell. Use only open Fluent drawing bounds, transform each icon uniformly to fit the advance and em, and preserve the mapping and advance. Remove proprietary measurement claims. Replace prohibited names in the affected generators. Compare against v2.003, documenting each intentional change, bump affected versions, regenerate fonts, web copies, both specimens, docs and the installed pack, then require equality against the corrected references. Keep unrelated tables unchanged.

Build only from verified inputs. In a clean scratch run with released fonts and unrelated families unavailable to recipes, retain references separately and compare after building. Exercise each documented invocation, Carbon without Calcium, checking every output including web and variable fonts and every collection face. Only the existing two head exceptions apply. On bad inputs, timeout, unsafe trees, failed recipe or mismatch require exit 1 naming family and cause. Preserve outside targets and retry from clean staging under the existing lock after correcting inputs and removing only the offending scratch entry.

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Compare every output with `tools/rebuild.py`. Done when: all seven families are equal.

- [x] Fit `families/iodine/source/build_iodine.py` drawings to their cells from Fluent alone, per the operator and plan finding 1. Done when: all 1019 mappings retain advances, none exceeds cell bounds and repeated icons have no colliding ink at small sizes in regression tests. Cheaper substitute: one measured scale.
- [x] Correct name records in the family generators under `families/` per the font builder licence rules and finding 2. Done when: tests inspect all name records for replaced names and corrected references, versions, documentation and specimens agree with the generated pack. Cheaper substitute: patching binaries.
- [x] Validate the entire staged tree after each recipe and qualify malformed input diagnostics in `tools/rebuild.py` per findings 4 and 7. Done when: `tests/test_rebuild.py` proves link and special file refusal, outside preservation, clean retry and family-qualified invalid catalogue failures. Cheaper substitute: checking only fonts.
- [x] Replace fixed folders with arguments in the build sources of `iodine`, `neon`, `neodymium`, `cobalt-mono`, `tellurium-mono`, `carbon`, `titanium`. Done when: all inputs and outputs resolve from the staged work directory and none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [x] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all seven, including WOFF2 generation and Carbon independent of Calcium. Cheaper substitute: a note in the README.
- [x] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: each documented command runs from clean inputs and produces the full matching inventory per findings 3 and 8. Cheaper substitute: the script as its own explanation.
- [x] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal` and the negative checkpoint below proves the cause per findings 5 and 6. Cheaper substitute: accepting a difference unread.
- [x] Commit: `fonts: families that need no measurements`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine neon neodymium cobalt-mono tellurium-mono carbon titanium` exits 0. Move a TrueType drawing point in scratch source with references unchanged, require exit 1 naming family, file and glyph, then reverse and require equality for all seven. For CFF and CFF2 expect the collection face index and table. Run pack check and the unit suite.

> **Verified:** 2026-12-16 | §1 | 31d931bde8215b0be2d65d65b6e7971d328d8448
> **Review:** `docs/reviews/d01-t02-s1.json`

## 2. Private measurements of the replaced fonts

**Corrected 2026-12-16:** Include the three families from section 1 in the former 22. Move the measured constants from Nickel Mono and Manganese Math out of tracked scripts and documentation into the private measurement workflow. Record only the necessary individual layout measurements, never a font table. Sulfur Symbol needs Symbol line spacing without using the released output.

The widths and line heights of the replaced fonts are facts read from licensed copies on this PC. They are kept outside the repository, as the licence rules of the skill ask.

**Phase:** 1
**Needs:** windows-host
**Surface:** no

**Build order:**

1. Write `tools/measure.py`. Done when: it reads one font into the private folder.
2. Read them all. Done when: every family that claims a match has its numbers.

- [ ] List in `pack/families.json` under `measured_from` which Windows file each style is compared with. Done when: each of the 25 families names its files, and a missing file is reported by name. Cheaper substitute: guessing from the family name.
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

**Corrected 2026-12-16:** Retain all build, documentation and equality obligations from section 1 for Manganese Math, Sulfur Symbol and Nickel Mono here, after section 2. Each must rebuild equal from verified bases and private measurements, without released outputs as inputs. Tungsten Dings and Rhodium Web share one source, kept in both folders today.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Give each family its `build` command in `pack/families.json`. Done when: `tools/rebuild.py` runs it without a hand.
2. Explain or remove each difference. Done when: the list is empty or every line has a reason.

- [ ] Replace fixed folders with arguments in the build sources of `manganese-math`, `sulfur-symbol`, `nickel-mono`, `lutetium-mono`, `indium`, `tungsten-dings`, `rhodium-web`. Done when: none of their files names `/home/user`, `/mnt/project-files` or `/tmp`. Cheaper substitute: editing paths by hand.
- [ ] Record the one `build` command of each in `pack/families.json`. Done when: `tools/rebuild.py` finds one for all seven. Cheaper substitute: a note in the README.
- [ ] Write or correct `source/README.md` of each, with the bases, the command and the time it takes. Done when: someone who follows only that file gets the same fonts. Cheaper substitute: the script as its own explanation.
- [ ] Keep the shared symbol source once, in `families/tungsten-dings/source/`, and name it from `families/rhodium-web/`. Done when: `tools/rebuild.py` builds both from it. Cheaper substitute: two copies that drift.
- [ ] Rebuild them all with `tools/rebuild.py` and settle every difference. Done when: each is `equal`, or `docs/rebuild.md` gives the table and the reason. Cheaper substitute: accepting a difference unread.
- [ ] Commit: `fonts: remaining families that match a replaced font`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py manganese-math sulfur-symbol nickel-mono lutetium-mono indium tungsten-dings rhodium-web` exits 0, and exits 1 when one glyph of one of them is moved.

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
