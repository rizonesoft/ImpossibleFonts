---
schema_version: 1
id: site-and-releases
domain: 01-pack
status: active
title: "TODO-03 -- Site and Releases"
---

# TODO-03 -- Site and Releases

> **Goal:** Anyone can see, trust and download a family without reading the repository.

> **Current state:** Measured 2026-12-15. `site/` holds the index and 35 specimens, copied by hand from `families/*/specimen/`: every copy already differs from its original in two or three files, partly by design. There is no GitHub release page and no guide for contributors. Impossible SDK has both.

## Inputs

- `site/`, `families/*/specimen/` and `.claude/skills/font-family-builder/scripts/make_specimen.py`.
- Impossible SDK `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` and `tools/site/a11y/`.

## Outcome

- A changed font is on the website in the same commit.
- A person who wants one family gets one file.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | One source for the specimens | -- | [ ] |
| 2 | §2 | Website for every reader and screen | §1 | [ ] |
| 3 | §3 | Downloads on the release page | T02 §7 | [ ] |
| 4 | §4 | Guide for people who want to help | -- | [ ] |

## 1. One source for the specimens

A font that changes has to be copied into `site/` by hand today, in three places.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. List the differences between the two copies. Done when: each is wanted or a fault.
2. Write `tools/site.py`. Done when: it makes `site/` from its sources.

- [ ] Record what differs between `families/<slug>/specimen/` and `site/<slug>/` for all 35. Done when: each difference is named as wanted or a fault. Cheaper substitute: assuming they are equal.
- [ ] Build `site/<slug>/` from the family's specimen in `tools/site.py`, adding the link to the index. Done when: a second run changes nothing. Cheaper substitute: copying by hand.
- [ ] Take the fonts of `site/assets/fonts/` from `families/` in the same tool. Done when: a changed Argon is in the index page after one command. Cheaper substitute: a separate step.
- [ ] Refuse a stale `site/` with `tools/site.py check` in `.github/workflows/pack.yml`. Done when: a font changed only in `families/` turns the run red. Cheaper substitute: a note in `AGENTS.md`.
- [ ] Commit: `site: built from the families`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check` exits 0, and exits 1 when one specimen font is replaced.

## 2. Website for every reader and screen

The pages were made quickly and never checked with a keyboard, a screen reader's rules or a phone.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Audit all 36 pages. Done when: each fault is listed.
2. Fix them in the specimen source. Done when: the audit is clean.

- [ ] Run axe over the index and all 35 specimens, light and dark, at 360 and 1280 px, from `tools/site/audit.mjs`. Done when: each fault has its page and element. Cheaper substitute: the index only.
- [ ] Correct contrast, headings, labels and focus in the specimen sources. Done when: the audit reports none. Cheaper substitute: hiding the element.
- [ ] Stop sideways scrolling and cut letters at 360 px. Done when: the page is as wide as the window on all 36. Cheaper substitute: a smaller font for everything.
- [ ] Give every page a title, a description, a canonical address and the social picture. Done when: a test finds the four on all 36. Cheaper substitute: the index only.
- [ ] Replace the Open points block of `site/index.html` with a link to the roadmap. Done when: no page repeats a list the plan owns. Cheaper substitute: keeping both.
- [ ] Commit: `site: readable for everyone`

**Test checkpoint:** `node tools/site/audit.mjs site` exits 0, and exits 1 when one label is removed.

## 3. Downloads on the release page

`docs/collection/README.md` promises a zip for each family, and v2.001 has a tag but no release.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Write `tools/release_assets.py`. Done when: it packs one family.
2. Publish them with a tag. Done when: the release page has them all.

- [ ] Pack one zip per family, with its fonts, licence, docs and substitution files, in `tools/release_assets.py`. Done when: the same commit gives the same bytes twice. Cheaper substitute: zipping the folder.
- [ ] Pack the whole collection once, as `system/` is. Done when: its content equals `system/` file for file. Cheaper substitute: a second layout.
- [ ] Write `SHA256SUMS` beside them. Done when: each line matches its file. Cheaper substitute: no sums.
- [ ] Publish the files for a pushed tag from `.github/workflows/release.yml`. Done when: the release of a test tag has 37 files, and the test tag is removed again. Cheaper substitute: uploading by hand.
- [ ] Link the zip from each family's page and from `README.md`. Done when: each link answers 200 after the release. Cheaper substitute: the release page only.
- [ ] Commit: `releases: one download per family`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/release_assets.py --check` exits 0, and exits 1 when a licence is missing from a zip.

## 4. Guide for people who want to help

The repository is public, and a reader cannot tell how to report a wrong letter or which licence a drawing must have.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Read what Impossible SDK has. Done when: the differences are listed.
2. Write them for fonts. Done when: GitHub finds all three.

- [ ] Write `CONTRIBUTING.md`: how to report a glyph, how to change a font in its source, and which licences a contribution may have. Done when: it names the commands of `tools/rebuild.py` and `tools/pack.py`. Cheaper substitute: a link to the SDK.
- [ ] Write `SECURITY.md`: how to report a font file that crashes a program. Done when: it names a private way to report. Cheaper substitute: the issue list.
- [ ] Take `CODE_OF_CONDUCT.md` from Impossible SDK. Done when: the contact is right. Cheaper substitute: leaving it out.
- [ ] Add an issue form `.github/ISSUE_TEMPLATE/glyph.yml` that asks for family, style, character, size and a picture. Done when: GitHub shows it. Cheaper substitute: a blank issue.
- [ ] Commit: `docs: how to help`

**Test checkpoint:** `gh api repos/rizonesoft/ImpossibleFonts/community/profile --jq .health_percentage` prints 100 after the push.

## Verification

- `https://fonts.impossibleos.co/` shows every family in the version of `system/manifest.json`.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
