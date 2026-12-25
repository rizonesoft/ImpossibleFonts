---
schema_version: 1
id: pack-and-sync
domain: 01-pack
status: active
title: "TODO-01 -- Pack and Sync"
---

# TODO-01 -- Pack and Sync

> **Goal:** Impossible OS always holds exactly the pack this repository released.

> **Current state:** Measured 2026-12-15. `tools/pack.py` builds and checks `system/` (35 families, 262 files, 308 faces, 166 MB) and v2.001 is released. `tools/os_sync.py status` reports `not-registered`: Impossible OS has no `impossible-fonts` source yet. `https://fonts.impossibleos.co/` is live.

## Inputs

- `tools/pack.py`, `tools/os_sync.py`, `pack/families.json` and `docs/specs/2026-12-15-font-system-design.md`.
- Impossible OS `scripts/imports.py` and `todo/imports.json`, read only: the importer names a copy by its git tree id.

## Outcome

- A changed byte in the OS copy is noticed within a day and corrected by pulling the pin again.
- The OS catalog needs no fact that is not in `system/manifest.json`.

**Adjacency:** all=not-applicable (font files and the tools that build them: no user data, accounts or settings)

**Adjacency rationale:** Nothing is recorded about a user or a machine.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Rebuild command and pinned bases | -- | [x] |
| 2 | §2 | First release taken by Impossible OS | -- | [ ] |
| 3 | §3 | Registry facts in the manifest | -- | [x] |
| 4 | §4 | Links between the four sites | -- | [x] |
| 5 | §5 | Coverage and fallback order in the manifest | §3 | [x] |

## 1. Rebuild command and pinned bases

> **Started:** 2026-12-15T20:24Z

**Corrected 2026-12-15:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-15T20:11:59Z; its review chain is kept as `docs/reviews/01-pack/D01-T01-s1-chain1.md`.

**Groomed 2026-12-15:** this section held the rebuild of all 35 families. The families are now in `TODO-02-family-builds.md`, and this section makes the command they share. The build scripts in `families/*/source/` were written for another machine: 11 families name its folders, and 18 have no base font beside them.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with CPython 3.13 or 3.14, trusted reviewed scripts and catalogue, concurrent rebuilds in a user-owned checkout, no hostile local writer. Reject special files, links and escaping paths in work and input trees. Treat network responses and cached fonts as untrusted until verified.

**Corrected 2026-12-15:** The catalogue has no build commands yet. This section owns Molybdenum's command from `families/molybdenum/source/README.md` and the shared runner. T02 owns the remaining commands. Use the pinned build environment inside the runner so the checkpoint still works with only fontTools in the caller. Check executable tools by running their version command.

**Corrected 2026-12-15:** The original start predates the committed Codex review route. The family READMEs identify inputs but do not supply all hashes. Hash the actual files. Distinguish checked-in paths (including other families) from versioned or commit-pinned HTTPS downloads. For archives identify the member, verify the archive before reading it and hash the member too. Never extract arbitrary paths.

Support one or more slugs or `--all` as used by `TODO-02-family-builds.md`. Stage source files and verified inputs in a fresh work tree, create the output parents and run the recipe with the pinned Python interpreter. Compare the complete set of font outputs under `fonts/`, including WOFF2 inside the pinned environment. Compare collections face by face and non-SFNT formats byte for byte.

Hold an exclusive nonblocking lock under `build/` through verification and comparison. Refuse contention, invalid or duplicate records, missing commands, unsafe paths, download failures, bad hashes, write errors, failed or timed-out builds and missing outputs with exit 1 and the affected input and reason. Validate before publishing a cache entry by atomic rename. Discard incomplete work on retry, preserve existing inputs and test failure followed by retry in `tests/test_rebuild.py`.

**Corrected 2026-12-15:** The plan review requires the following proof in `tests/test_rebuild.py` and the real checkpoint.

- Check an independent inventory of every expected input. Only Molybdenum may have none. Reject omitted inputs, wrong members and wrong member digests.
- Reject extra outputs, added or missing tables, non-outline changes, later-face and face-count differences and changed bitmap bytes. Prove both ignored head fields and a significant head change.
- In a scratch copy change one drawing point with reference fonts unchanged, require exit 1 naming the glyph, then undo the drawing change and require equality.
- Exercise lock contention during verification and comparison, interrupted publication, write and rename failures, intact valid inputs and retry. Test linked parents and leaves, special objects and escapes across source, cache, work and output trees. Require named failures and unchanged outside targets.
- Bound each download to 300 seconds and 512 MiB and each expanded member to 512 MiB. Test stalls, oversized and truncated streams and retry offline.
- Verify multiple recipes, later failure, unknown and duplicate selections. `--all` must name missing commands and fail while the catalogue is incomplete. Time out a bounded parent and child, verify both stop and rebuild again.
- Use uv with CPython 3.13 for the build, report setup failures with the dependency and remedy, and prove the recipe with both 3.13 and 3.14 callers. T02 §6 checks and provisions `bdftopcf` and FontForge before the first Bismuth rebuild.

**Build order:**

1. Write `pack/bases.json`. Done when: every family has its base, or says it has none.
2. Write `tools/rebuild.py` and prove it on `families/molybdenum/`, which has no base. Done when: the rebuilt font equals the committed one.

- [x] Pin the build tools (`fonttools`, `skia-pathops`, `ttfautohint-py`, `fontmake`, `uharfbuzz`, `freetype-py`, `opentype-sanitizer`, `shapely`, `numpy`, `Pillow`, `brotli`, `pyclipper`, `emoji`) in `tools/requirements-build.txt`. Done when: `uv run` imports the libraries and runs the executables in a clean environment. Cheaper substitute: the newest versions.
- [x] Record the name, version, address and sha256 of every base font in `pack/bases.json`, using each family’s docs, source README where present and build scripts, resolving missing provenance against the upstream release. Done when: a test covers all 35, accepts an explicit empty list for original drawings and refuses any base without a hash. Cheaper substitute: a link in the docs.
- [x] Download a base into the ignored folder `build/bases/` in `tools/rebuild.py`, and refuse one whose hash differs. Done when: a changed byte in a stored base is refused by name. Cheaper substitute: trusting the address.
- [x] Record the Molybdenum drawing, hinting and finishing steps in `pack/families.json` as argument lists from `families/molybdenum/source/README.md`. Done when: an empty work directory yields both TTF and WOFF2. Cheaper substitute: copying released files.
- [x] Run the command that `pack/families.json` names under `build`, in `build/rebuild/<slug>/`, and stop its whole process group at a time limit. Done when: a build that hangs is ended and leaves `families/` untouched. Cheaper substitute: building in place.
- [x] Compare the result with the committed font table by table, leaving out `head.modified` and `head.checkSumAdjustment`, and print each table that differs. Done when: one moved point in one glyph is reported with its font and glyph name. Cheaper substitute: comparing file sizes.
- [x] Exercise the cache and comparison in `tests/test_rebuild.py` using offline fixtures and the dependencies installed by `.github/workflows/pack.yml`. Done when: a failed download publishes nothing, a retry verifies and caches the file, a corrupt cache fails by name and a missing or altered second output fails. Cheaper substitute: only testing the base-free family.
- [x] Commit: `tools: rebuild a family from its pinned base`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py molybdenum` prints `equal` and exits 0, and exits 1 after one point of one glyph is moved.

> **Verified:** 2026-12-15 | §1 | df9e9ffbbd6f64fdffed920d114941eb2fa5e48b
> **Review:** `docs/reviews/d01-t01-s1.json`

## 2. First release taken by Impossible OS

The first pin proves the whole path: a release here, an import there, and equal tree ids. The need is met by itself once the OS has imported the pack (`python3 tools/os_sync.py imported`).

**Phase:** 1
**Needs:** impossible-os-import
**Surface:** no

**Build order:**

1. Read the import back. Done when: `status` says `current`.
2. Rehearse drift. Done when: the three states are seen in order.

- [ ] Check with `git tag --points-at` that the commit the OS pinned is a released tag of this repository. Done when: it names a tag. Cheaper substitute: any commit of main.
- [ ] Confirm the import with `tools/os_sync.py status`. Done when: it prints `current` against the OS main branch. Cheaper substitute: reading the OS files by eye.
- [ ] Rehearse drift on a scratch clone of the OS with `compare()` of `tools/os_sync.py`: change one font, then pull the pin again. Done when: `current`, `drift` and `current` are recorded in the review. Cheaper substitute: trusting the unit test.
- [ ] Compare what the OS wired with the design document: defaults, substitutes, the protected families and all 35 families in `C:\Impossible\Fonts`, and send the gaps to `impossible/main`. Done when: each row of the ownership table has an OS section that names it, or a message. Cheaper substitute: assuming the request was followed.
- [ ] Commit: `pack: the first release is in Impossible OS`

**Test checkpoint:** `python3 tools/os_sync.py status` prints `current` and exits 0.

## 3. Registry facts in the manifest

> **Started:** 2026-12-15T20:44:45Z

**Groomed 2026-12-15:** coverage and fallback moved to section 5. The OS fills its registry from `system/manifest.json`, so it must never have to open 262 files to do it.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** CPython 3.13 and 3.14 on Linux and WSL, one writer under the existing pack lock, trusted reviewed catalogue and local fonts, no hostile local writer. Preserve the pack's rejection of links and non-regular files. Verify Windows on an isolated GitHub-hosted Windows runner with one job per disposable profile, no shared state and no external font input.

**Corrected 2026-12-15:** The design document requires a value per face and the checklist requires a name per file. Supply both. The file name for the registry joins distinct full names in collection order with ` & ` and the format suffix. For bitmap resources identify each size by its cell dimensions. Use zero-based face indices, signed hhea ascent, descent and line gap, and head units per em. FNT resources instead use ascent, signed descent from cell height, external leading and units per em equal to the pixel cell height, documented as normalized pixel metrics. Keep schema 1 for additive fields.

Test independently against every face in `tests/test_manifest.py`, including all bitmap sizes against the Bismuth source. Refuse case-insensitive duplicate value names, absent metrics and invalid protection flags before publishing. In `.github/workflows/pack.yml` verify ten TTFs on a disposable Windows worker through the per-user shell Install verb. Read HKCU before and after, reject pre-existing entries and mismatched file bytes or names, and fail on timeout. Never install into the operator profile. A retry gets a new disposable worker. The job must pass for the candidate.

**Corrected 2026-12-15:** The Windows job replaces local host detection. On main pushes only, after pack validation, verify the checked-out commit, the selected pack hashes and the source bytes before shell installation. Include all three CFF collections and the bitmap library alongside ten TTFs. Validate the registry conventions against the actual Windows results. Record any Windows format limitation explicitly. Do not install pull request inputs.

Each file gets a unique registry value. Each face gets an independently unique value in the OS face namespace, resolving to its enclosing file and zero-based index. Use the full name with ` (TrueType)` for TrueType, ` (OpenType)` for CFF, and family plus cell size and ` (Raster)` for bitmap faces. Bitmap file values identify the library. Test the serialized Boolean flag on every family, the exact protected set, and independent failures for collisions, missing metrics and invalid flags, preserving the previous pack on every refusal.

**Build order:**

1. Extend `plan()` in `tools/pack.py`. Done when: the fields are in `system/manifest.json`.
2. Describe them in `docs/manifest.md`. Done when: every field of the manifest has a row.

- [x] Write the registry value name of every file, such as `Argon Bold (TrueType)`, in `tools/pack.py`. Done when: the names are unique, and ten of them equal what Windows writes when those fonts are installed for one user. Cheaper substitute: the file name.
- [x] Write the index of each face in a collection, for `Neodymium-Regular.ttc` and its siblings. Done when: a test opens each face by its index and finds its name. Cheaper substitute: the order of the list.
- [x] Write the line metrics of each face: ascent, descent, line gap and units per em. Done when: they equal what `TTFont` reads. Cheaper substitute: leaving them to the OS.
- [x] Mark Selenium UI, Tellurium Mono, Neon, Iodine, Neodymium and Bismuth as `protected` in `pack/families.json`. Done when: a test names the six of the design document. Cheaper substitute: a list in the OS.
- [x] Describe every field in `docs/manifest.md` and raise `schema` when an existing one changes its meaning. Done when: a test fails for a field without a row. Cheaper substitute: comments in the code.
- [x] Commit: `pack: the manifest answers what the OS registry asks`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` exits 0, and the new test fails when its production change is reverted.

> **Verified:** 2026-12-15 | §3 | 096aaa6f16a7ccc6f048fd4b90339c2075dcfac0
> **Review:** `docs/reviews/d01-t01-s3.json`

## 4. Links between the four sites

> **Started:** 2026-12-24T23:41Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-15T21:04:36Z; its review chain is kept as `docs/reviews/01-pack/D01-T01-s4-chain1.md`.

`https://fonts.impossibleos.co/` is live since 2026-12-15. What remains is the links from the sibling sites: three on that day, which were asked by message, and ten today.

**Phase:** 1
**Needs:** impossible-os-links
**Surface:** no

**Threat model:** CPython 3.13 and 3.14 on Linux and WSL. The checker reads public GitHub HTTPS responses as untrusted data without executing templates, checking out files, writing state or following arbitrary page links. Concurrent readers are independent. Local paths, links and special files are never opened from responses.

**Note 2026-12-22:** Impossible Brand moved to `https://brand.impossibleos.co/`, and its old address redirects. The links that this repository owes the family, and the automatic repair that the operator asked for on 2026-12-22, are in T03 §6. This section keeps the links that the siblings owe.

**What the checker proves (corrected 2026-12-25, in place of the paragraphs of 2026-12-15):** `tools/links.py` asks ten sibling repositories for twenty links: one in the README and one on the start page of each. The siblings come from `pack/family-rows.json` and their addresses from `site/family.json`.

- **Where it reads:** the README as GitHub renders it, at the newest commit of `main`, and the start page at its public address, where a visitor sees it (T03 §8, decision 23). A start page that sends the reader on is followed once, to a page beside it, and that page may not send on again. A start page with a refresh and a `base` address counts as sent elsewhere.
- **Which siblings:** every member that this site links must have its row, once. A member without a row, two rows for one member and no rows at all give exit 2.
- **What counts as a link:** an HTML anchor with text or a picture (`img` with `src` or `srcset`, or `svg`) whose address is `https://fonts.impossibleos.co`, with or without the last slash and in any letter case. A link to the GitHub repository, to another page or over HTTP does not count.
- **What the HTML hides does not count:** a comment, `hidden`, `inert`, a closed dialog, a template, and what stands in `script`, `style`, `textarea`, `title`, `noscript` or `iframe`.
- **What is not judged:** the checker runs no page and reads no style. A link that only a style or a script hides counts as a link, and a refresh that only a script makes is not seen. The pages are our own family's, and only a browser could tell. A link that stands loose in a hidden table, outside its cells, reads as missing, although a browser shows it. Accepted limits.
- **Bounds:** those of `tools/siblings.py`: 5 MiB and 10 seconds for a request, 50 seconds for a run. A page with more than 512 elements in each other or 100,000 tags is unreadable. Browsers nest no deeper, and no sibling has a tenth of these tags.
- **What is refused:** the public sites under `impossibleos.co` are read as untrusted as GitHub is. An answer that is broken off, too long, too slow or no text is unreadable and gives exit 2, and no redirect of a server is followed. A family file of this checkout that is unreadable or malformed gives exit 2 too, by name.
- **Answers:** exit 0 when all links are there, 1 when one is missing, 2 when a page could not be read. What is missing is named also when another page is silent. The last lines say what to do: whom to ask and for which line, or to run it again and how to lift the limit of GitHub.
- **The need `impossible-os-links`** is met by itself when the checker exits 0. The probe of the plan has 10 seconds, so six siblings are asked side by side, and the login of `gh` on this PC is used where `GH_TOKEN` is not set. It goes to the API of GitHub alone. On a slow day the probe can end first. Then the need reads as not met, which is the safe answer, and the next query asks again.

**Build order:**

1. Read the README and the start page of each sibling. Done when: the state of all twenty places is recorded in the findings file.
2. Close or ask again. Done when: no link is missing without a message, and the check exits 0 before the section closes.

- [x] Set the custom domain and enforce HTTPS on GitHub Pages. Done when: `https://fonts.impossibleos.co/` answers 200 and the old address redirects. Cheaper substitute: a link from the old address. Already shipped: 7f543cd.
- [x] Change the address in `README.md`, `site/index.html` and the repository page. Done when: no published file names `rizonesoft.github.io/ImpossibleFonts`. Cheaper substitute: leaving both. Already shipped: 7f543cd.
- [x] Write `tools/links.py`, which reads the README and the start page of each sibling as the paragraph above says. Done when: `tests/test_links.py` takes out each of the twenty links in turn, and each time the page is named with exit 1. Cheaper substitute: looking once.
- [x] Ask again by `helio` for each link that is missing a week after the first message. Done when: the message names the file and the line the link belongs in. Cheaper substitute: editing the sibling.
- [x] Publish the links to the four new sites (request 1798058744445470-56369e), `site.json` with the commit (1798057112047573-504533) and the wallpaper pin (1798054539746370-5e8879) with `tools/site_live.py`. Done when: main is pushed, `tools/site_live.py` finds no differences, and each request is answered with the commit, the key `["wallpapers", "commit"]` and the owner `ImpossibleWallpapers`. Cheaper substitute: an answer before the site is live.
- [x] Commit: `site: the four sites link to each other`

**Test checkpoint:** `python -m unittest discover -s tests -p test_links.py` passes on Python 3.13 and 3.14, `python3 tools/links.py` exits 0, and `python3 scripts/todo-graph.py detect` names `impossible-os-links`.

> **Verified:** 2026-12-25 | §4 | 3dc756d5f825aaf9d59e5e053e8a02033785f452
> **Review:** `docs/reviews/d01-t01-s4.json`

## 5. Coverage and fallback order in the manifest

> **Started:** 2026-12-15T21:38:52Z

The OS chooses a font for a character the first one lacks. It can only do that well if the pack says what each family covers.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** CPython 3.13 and 3.14 on Linux and WSL with pinned dependencies. One source writer, concurrent builders serialized for publication by the existing pack lock. Trusted checkout, directories and reviewed local fonts. Reject linked or special fallback files and malformed policy data. No network input, hostile local writers or changes outside the pack.

**Corrected 2026-12-15:** The original checklist left bitmap coverage, script selection and publication unspecified. Keep schema 1 additive. Pin Unicode categories and shaping in `tools/requirements.txt` to the build versions. Use fontTools block and script data. Treat a script with a mapped letter as a candidate even when only partially covered. Exclude Common, Inherited and Unknown from word testing. Distinguish partial coverage from language support.

**Corrected 2026-12-15:** Six Windows symbol faces have no Unicode cmap. Publish empty letter coverage and identify symbol encoding. Use platform 3 encoding 0 for explicit symbol slots (prefer U+F000 plus byte), never infer Latin from low aliases. Test all six. Acquire the build lock before planning and keep it through comparison and publication. Prove a queued builder reads the corrected source.

Exercise the installed order from the beginning against independent script inventory and expected first winners including collection indices, default script, unknown locale and missing glyph. Change a valid preference in a scratch pack, require drift, rebuild, resolve the changed winner, then restore and rebuild. Provide matching fixture defaults, families and policy. Test missing files, symlinks, hard links, FIFOs and wrong container and member types with bounded refusal, preserved installation and retry.

**Build order:**

1. Derive coverage in `tools/pack.py`. Done when: each face has block counts and code page data.
2. Publish `pack/fallback.json` in the manifest. Done when: every script sample resolves through the installed order.

- [x] Compute block records in `tools/pack.py` from distinct mapped letters (Unicode category L) in the best cmap or Bismuth FNT byte range with the graphic mapping from `families/bismuth/source/cp437.py`. Done when: blocks with nonzero letter totals and at least half mapped carry their names, mapped and assigned counts. Cheaper substitute: OS/2 block flags.
- [x] Export the OS/2 code page bit indices in `tools/pack.py`. Done when: both words round-trip for every outline face and FNT's OEM 437 exception is documented and tested. Cheaper substitute: guessing from script names.
- [x] Publish `pack/fallback.json` through `tools/pack.py` per the font system design step 5. Done when: each script has an ordered list starting with Selenium UI, then script choices, Neon and finally symbol families, with separate Neodymium orders for all five default locales and a default route for unknown scripts. Cheaper substitute: one global order.
- [x] Validate policy before publication in `tools/pack.py`. Done when: invalid UTF-8, malformed JSON, duplicate keys or families, missing routes, bad order and absent families produce exit 1 naming the policy and reason, leave the installed pack intact and permit corrected retry in `tests/test_pack.py`. Cheaper substitute: trusting the JSON.
- [x] Verify coverage and resolution in `tests/test_fallback.py` against the installed faces. Done when: independent counts, exact half and below, zero letters, both OS/2 words, bitmap resources, every script sample shaped with HarfBuzz in one ordered face without glyph zero, all five CJK preferences, emoji, symbols and final missing character are checked. Cheaper substitute: Latin cmap lookup alone.
- [x] Document the schema and unavailable scripts in `docs/manifest.md` from the installed inventory. Done when: every new field is described and Arabic, Hebrew, Thai and Indic scripts have named families or none. Cheaper substitute: omitting gaps.
- [x] Commit: `pack: what every family covers, and what comes next`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` exits 0, and the new test fails when its production change is reverted.

> **Verified:** 2026-12-15 | §5 | ab02741dadaca37bec1966bccd1d1f73966467a7
> **Review:** `docs/reviews/d01-t01-s5.json`

## Verification

- `python3 tools/os_sync.py status` prints `current`.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
