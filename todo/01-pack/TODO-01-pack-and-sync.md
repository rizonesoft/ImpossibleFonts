---
schema_version: 1
id: pack-and-sync
domain: 01-pack
status: active
title: "TODO-01 -- Pack and Sync"
---

# TODO-01 -- Pack and Sync

> **Goal:** Impossible OS always holds exactly the pack this repository released.

> **Current state:** Measured 2026-12-15. `tools/pack.py` builds `system/` (35 families, 262 files, 166 MB) and `tools/os_sync.py status` reports `not-registered`: Impossible OS has no `impossible-fonts` source yet.

## Inputs

- `tools/pack.py`, `tools/os_sync.py` and `pack/families.json`.
- Impossible OS `scripts/imports.py` and `todo/imports.json`, read only: the importer names a copy by its git tree id.

## Outcome

- A changed byte in the OS copy is noticed within a day and corrected by pulling the pin again.
- Any family can be rebuilt from its sources on this machine.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Family builds that run from this repository | -- | [ ] |
| 2 | §2 | First release taken by Impossible OS | -- | [ ] |
| 3 | §3 | Manifest the OS font catalog reads | -- | [ ] |
| 4 | §4 | Site at its own address, linked with its siblings | -- | [ ] |

## 1. Family builds that run from this repository

The build scripts in `families/*/source/` were written for another machine and name its folders, so no family can be rebuilt here yet.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Run one family end to end (`families/molybdenum/source/`). Done when: its fonts equal the committed ones table by table.
2. Bring the others over in order of size. Done when: the list in `pack/families.json` has no family without a build command.

- [ ] List the base font, its version, address and hash for each family in `pack/bases.json`. Done when: every base downloads to its recorded hash. Cheaper substitute: a link in the docs.
- [ ] Give each family one build command that takes its folders as arguments, recorded in `pack/families.json`. Done when: no file under `families/*/source/` names `/mnt/project-files` or `/home/user`. Cheaper substitute: editing paths by hand.
- [ ] Compare a rebuilt family with the committed one in `tools/rebuild.py`. Done when: all 35 families are equal, or the differing tables are listed with the reason. Cheaper substitute: comparing file sizes.
- [ ] Commit: `pack: every family rebuilds from its sources`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py --all` exits 0 and fails when one glyph of one family is moved.

## 2. First release taken by Impossible OS

The first pin proves the whole path: a release here, an import there, and equal tree ids.

**Phase:** 1
**Needs:** impossible-os-import
**Surface:** no

**Build order:**

1. Read the import back. Done when: `status` says `current`.
2. Rehearse drift. Done when: the three states are seen in order.

- [ ] Check that the commit the OS pinned is a released tag of this repository. Done when: `git tag --points-at` names it. Cheaper substitute: any commit of main.
- [ ] Confirm the import with `tools/os_sync.py status`. Done when: it prints `current` against the OS main branch. Cheaper substitute: reading the OS files by eye.
- [ ] Rehearse drift on a scratch clone of the OS: change one font, see `drift`, pull the pin, see `current`. Done when: the three states are recorded in the review. Cheaper substitute: trusting the unit test.
- [ ] Commit: `pack: the first release is in Impossible OS`

**Test checkpoint:** `python3 tools/os_sync.py status` prints `current` and exits 0.

## 3. Manifest the OS font catalog reads

The OS fills its registry and its fallback lists from `system/manifest.json` (docs/specs/2026-12-15-font-system-design.md), so it must never have to open 262 files to do it.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Extend `tools/pack.py`. Done when: the new fields are in `system/manifest.json`.
2. Describe them in `docs/manifest.md`. Done when: every field has a row.

- [ ] Write the Windows registry value name of every face, such as `Argon Bold (TrueType)`, in `tools/pack.py`. Done when: the names are unique and equal what Windows writes when ten sample fonts are installed there. Cheaper substitute: the file name.
- [ ] Write the Unicode ranges and code pages each face supports, from its OS/2 table and its real character map. Done when: a range is listed only when the font has characters in it. Cheaper substitute: copying the OS/2 bits.
- [ ] Write the fallback order per script, with Neodymium ordered by language. Done when: a test resolves one sample word in each script to a named family. Cheaper substitute: one list for all.
- [ ] Mark the families the system draws with as `protected`. Done when: the six of the design document are marked and a test names them. Cheaper substitute: a list in the OS.
- [ ] Commit: `pack: the manifest answers what the OS catalog asks`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/pack.py check` and `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` exit 0, and the new test fails when its production change is reverted.

## 4. Site at its own address, linked with its siblings

`https://fonts.impossibleos.co/` is live since 2026-12-15: the DNS record, the custom domain, enforced HTTPS and the redirects from the old address and from http are in place, and the links here name it. What remains is the links from the three sibling sites, which were asked for by message the same day.

**Phase:** 1
**Needs:** none
**Surface:** no

**Build order:**

1. Set the domain. Done when: the site answers there over HTTPS.
2. Check the links both ways. Done when: each of the four sites names the other three.

- [ ] Set the custom domain and enforce HTTPS on GitHub Pages. Done when: `https://fonts.impossibleos.co/` answers 200 and the old address redirects. Cheaper substitute: a link from the old address.
- [ ] Change the address in `README.md`, `site/index.html` and the repository page. Done when: no file names `rizonesoft.github.io/ImpossibleFonts`. Cheaper substitute: leaving both.
- [ ] Confirm that the Impossible OS, SDK and Brand sites link here. Done when: each page has the link on its main branch. Cheaper substitute: a message sent.
- [ ] Commit: `site: fonts.impossibleos.co`

**Test checkpoint:** `python3 .claude/skills/font-family-builder/scripts/check_site.py site` passes and `curl -sI https://fonts.impossibleos.co/` answers 200.

## Verification

- `python3 tools/os_sync.py status` prints `current`.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
