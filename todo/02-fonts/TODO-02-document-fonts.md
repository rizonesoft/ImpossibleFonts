---
schema_version: 1
id: document-fonts
domain: 02-fonts
status: active
title: "TODO-02 -- Document Fonts"
---

# TODO-02 -- Document Fonts

> **Goal:** A document made on Windows opens here with the same lines, the same characters and no gaps.

> **Current state:** Measured 2026-12-15. The open points are listed in `docs/collection/README.md`: missing scripts in eleven families, no Franklin Gothic Book, and two families that no font checker has read.

## Inputs

- `docs/collection/README.md`, Open points.
- The `font-family-builder` skill.

## Outcome

- No family is unchecked.
- Every gap is closed or stated where a user looks.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | One checker run over all 35 families | -- | [ ] |
| 2 | §2 | Greek and Cyrillic where the original has them | §1 | [ ] |
| 3 | §3 | Symbols and equations in Word | -- | [ ] |
| 4 | §4 | Names checked before the first stable release | -- | [ ] |

## 1. One checker run over all 35 families

The families were checked one by one, with different tools. fontbakery never ran on Terbium and Lutetium Mono.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Run fontbakery and the OpenType Sanitizer over `system/`. Done when: every result is recorded.
2. Fix or explain. Done when: no failure is unexplained.

- [ ] Run both checkers over all 262 files through `tools/quality.py`. Done when: a table per family is in `docs/quality/`. Cheaper substitute: the two missing families only.
- [ ] Fix what is wrong in the build source and explain what comes from the base or from copied metrics. Done when: no failure is without a fix or a sentence. Cheaper substitute: a waiver for all.
- [ ] Commit: `fonts: one quality run over the whole pack`

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

## 2. Greek and Cyrillic where the original has them

Calcium, Germanium, Iridium, Barium, Copper, Platinum, Boron, Cerium, Nickel Mono and Francium lack a script that the font they replace has, so a document mixes designs.

**Phase:** 2
**Needs:** none
**Surface:** no

**Build order:**

1. Rank by use: Calcium first (Cambria). Done when: the order is in the section.
2. Extend one family at a time. Done when: the list is done.

- [ ] List, for each of the ten, the scripts the original has from its public documentation. Done when: every row has a source. Cheaper substitute: memory.
- [ ] Add the missing alphabets to Calcium, Nickel Mono and Germanium in every style. Done when: widths match the original where it has the letter, measured as the skill says. Cheaper substitute: borrowing another family at run time.
- [ ] Do the same for the other seven, or state in their docs why not. Done when: no family is without an answer. Cheaper substitute: silence.
- [ ] Commit: `fonts: the scripts documents need`

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

## 3. Symbols and equations in Word

Sulfur Symbol and Manganese Math were never opened in Word, which has its own way of reading both.

**Phase:** 2
**Needs:** office
**Surface:** no

**Build order:**

1. Make one document per font with the original names. Done when: both are in `tests/documents/`.
2. Open them with the replacements. Done when: pictures are in the review.

- [ ] Open a document that uses Symbol, Wingdings and Webdings. Done when: every character shows the meant symbol. Cheaper substitute: checking the character map.
- [ ] Open a document with fractions, roots, integrals and matrices in Manganese Math. Done when: none is clipped or misplaced against the same page in Cambria Math. Cheaper substitute: one fraction.
- [ ] Commit: `fonts: symbols and equations proved in Word`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tests/word_documents.py` opens both documents in Word, exits 0, and fails when one symbol is mapped to the wrong slot.

## 4. Names checked before the first stable release

Sixteen family names are also used by other fonts, such as Gold, Platinum, Tungsten and Neon. The repository is public, so this is the owner's to weigh.

**Phase:** 2
**Needs:** owner-decision
**Surface:** no

**Build order:**

1. Lay out the clashes. Done when: the owner has one table.
2. Apply the answer. Done when: every name is kept or changed.

- [ ] List each clash with the other font, its maker, and whether the name is a registered trademark, with sources, in `docs/names.md`. Done when: every row has a source and a recommendation. Cheaper substitute: the old list.
- [ ] Keep or rename each family as the owner decides, through the build source. Done when: the pack builds and no old name is left. Cheaper substitute: changing the file name.
- [ ] Commit: `fonts: family names settled`

**Test checkpoint:** The new check fails on the old font and passes on the new one; `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` exits 0.

## Verification

- Every open point of `docs/collection/README.md` is closed here or restated in the README.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
