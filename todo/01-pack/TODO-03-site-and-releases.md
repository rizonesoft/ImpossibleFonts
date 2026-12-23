---
schema_version: 1
id: site-and-releases
domain: 01-pack
status: done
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
| 1 | §1 | One source for the specimens | -- | [x] |
| 2 | §2 | Website for every reader and screen | §1 | [x] |
| 3 | §5 | Checked release publisher | T02 §7 | [x] |
| 4 | §3 | Downloads on the release page | §5 | [x] |
| 5 | §4 | Guide for people who want to help | -- | [x] |
| 6 | §6 | README, site and family links that repair themselves | §2 | [x] |
| 7 | §7 | Periodic table that shows every family and style | §6 | [x] |
| 8 | §8 | Family map rows and sources of the guides | §6 | [x] |

## 1. One source for the specimens

> **Started:** 2026-12-16T01:15:05Z

A font that changes has to be copied into `site/` by hand today, in three places.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** CPython 3.13 and 3.14 on WSL and Linux CI, a trusted local checkout and one writer. Use a nonblocking directory lock for competing site commands. No concurrent hostile path swaps. Treat all paths, catalogue slugs, markup and assets as fallible. Reject traversal, duplicate destinations, links and special files before reading or writing them. Do not touch unrelated files or follow links.

**Corrected 2026-12-16:** The 35 specimen directories have identical fonts but need index navigation and copies of their family licences. Account for all of them in docs/site.md. The index uses 39 WOFF2 assets and 40 licence files. Account for the four filename aliases and the intentional Neon emoji subset. Derive the subset from the family WOFF2 and the fixed index sample with pinned fontTools, preserving the joiner and checking coverage. Preserve the index itself, existing paths, public navigation and licence text. Treat the family specimen as the source for the published specimen, and the canonical family WOFF2 as the index source except for Neodymium's supplied web sample. Check a changed Argon source in both roles independently.

**Recovery:** tools/site.py check is read-only. Compare relative path sets and bytes in every managed directory. Exit 1 with the affected path on missing, extra, malformed, stale or unsafe data. The build command validates sources and destinations first. Refuse unexpected files without deleting them. Replace each changed output atomically using a uniquely named staging file under ignored build/ on the same filesystem. Clean up failed writes, preserve complete earlier outputs, report a busy lock or write error and support retry. Recheck before success. Cover missing outputs, stale copies, partial failure, repeat builds, licence propagation and the navigation link in tests/test_site.py. Run the existing site link checker after generating and add the read-only check to the Pack workflow.

**Source boundaries:** Use a separate module name in tests to avoid Python's built-in site module. The site builder also owns the explicitly mapped 142 local duplicate WOFF2 files alongside the 35 published specimen directories and site/assets/fonts. During generation leave site/index.html, .nojekyll, site/README.md, assets/icon.svg and assets/social-preview.png intact. Both licence destinations come from family root files. Distinguish the 136 same-name web fonts and six renamed variable copies in Argon, Germanium and Gold from the 119 specimen-only inputs. Derive both copies of a duplicated font from the family WOFF2. Check the local specimen copy too. Preserve Neodymium's language samples, Neon's outline comparison and independent interface and base fonts. Test real Argon variable and static propagation, stale local and web specimen copies and unrelated-file preservation.

**Corrected 2026-12-16 after plan review:** The previous plan assumed Pack protected Pages, the existing checker was safe on every path, temporary files could always be cleaned up and equal bytes were enough. Exercise the site command directly with an intact pack and stale output, then rebuild and check again. Prove both workflows run it before tests or upload on the exact checkout. Validate the entire site tree and decoded local references before the existing checker can access targets, including unmanaged pages. Decode every WOFF2 before writing, including independent assets. Exercise matching corrupt copies. Validate family versions and archive labels in the hand-maintained index against the catalogue. Remove promises of nonexistent zip files at source and document updating the index with each release.

**Retry and proof:** Under the lock, allocate fresh exclusive staging names. Remove only files created by the current call. Leave any killed writer's staging file isolated outside publication so retries never need to trust or delete abandoned files. Test interruption, retry and unchanged prior content, lock contention, unsafe slugs, duplicates, links, special files, traversal and unexpected files. Assert failure names the path, exits 1 and preserves files. Independently verify all asset names, aliases, Neodymium, Neon coverage and exclusion, variable and static Argon propagation and a visible index link on each page. Manganese Math has its link inside CSS, a fault to correct by inserting navigation after the opening body tag.

**Build order:**

1. List the differences between the two copies. Done when: each is wanted or a fault.
2. Write `tools/site.py`. Done when: it makes the published specimens and index assets from their sources.

- [x] Record in `docs/site.md` what differs between `families/<slug>/specimen/` and `site/<slug>/` for all 35. Done when: each difference is named as wanted or a fault. Cheaper substitute: assuming they are equal.
- [x] Build `site/<slug>/` from the family's specimen in `tools/site.py`, adding the link to the index. Done when: a second run changes nothing. Cheaper substitute: copying by hand.
- [x] Take the fonts of `site/assets/fonts/` from `families/` in the same tool. Done when: a changed Argon is in the index page after one command. Cheaper substitute: a separate step.
- [x] Refuse a stale `site/` with `tools/site.py check` in `.github/workflows/pack.yml`. Done when: a font changed only in `families/` turns the run red. Cheaper substitute: a note in `AGENTS.md`.
- [x] Commit: `site: built from the families`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check` exits 0, and exits 1 when one specimen font is replaced.

> **Verified:** 2026-12-16 | §1 | 68f8fa43fd2bfc122a8601290f12001618efe1fa
> **Review:** `docs/reviews/d01-t03-s1.json`

## 2. Website for every reader and screen

> **Started:** 2026-12-16T19:54Z

The pages were made quickly and never checked with a keyboard, a screen reader's rules or a phone.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** One trusted writer on WSL, Linux CI, Node 22, Python 3.13 and 3.14, offline headless Chromium. Use trusted repository scripts, pinned dependencies and an isolated browser context without credentials. Treat the site tree, CLI path, markup, metadata and resource references as untrusted. Reject missing or extra pages, escaping links, malformed input, symlinks, non-regular files and incomplete runs. No hostile concurrent path replacement. Preserve section 1 locking, recovery, licence, comparison and resource checks. The read-only audit must not load the network or expose files outside the site. Report page, viewport, theme, rule and element. Close browser resources on error, timeout or interruption, fail with a nonzero status and support retry.

**Corrected 2026-12-16:** Use the 35 slugs in `pack/site.json` plus the index and check all 144 rendered combinations. Run axe WCAG A and AA through 2.2 and best practices without exclusions. Inspect actual keyboard reachability and focus, page width, letter clipping and rendered states with fonts ready. Retain deliberate local scrolling for long samples and code and keep it keyboard accessible. Verify the visible theme, readable controls and working demos in both schemes. Preserve the existing font identities, drawings and spacing claims. Record the baseline faults by page and element in scratch, document the repairs and their limits in `docs/site.md`.

**Publication:** Correct the family sources, generators and shared templates, including hand-authored specimens. The index owns its own metadata. The builder owns the return link and shared publication metadata. Validate exact page-specific canonical URLs under https://fonts.impossibleos.co/ and the existing social image. Keep both resource checkers strict on actual loads, allowing only a genuine non-fetching canonical link. Remove the Open points navigation and section and point readers to the implementation plan. Update `site/README.md`. Review any changed numerical publication evidence against the ledger. Preserve independent site and pack checks.

**Verification:** Use a local locked npm installation in `tools/site/` and exercise the audit in CI with Chromium. Mutate a real label, contrast, focus indicator, viewport overflow, clipped text and metadata separately. Require exit 1 for the removed label and verify reported targets. Also exercise malformed and unsafe paths, missing pages and recovery. Run the successful checkpoint again on the committed publication. Keep the full audit read-only. The command is `node tools/site/audit.mjs site`.

**Corrected 2026-12-16 after plan review:**

1. Require a successful audit of the publishing checkout before Pages upload and in pack CI. Assert the ordering in tests/test_site.py.
2. Exercise demo controls by keyboard, including weight, italic, family, size, filters, pagination, empty search and clearing. Assert output, selection and focus continuity and repeat axe and clipping checks on changed states.
3. Check exact clipboard text, accessible success and refusal feedback, label restoration and retry on the index.
4. Verify the independent matrix of results, reject skips and test individual mutations including single-theme and single-width faults. Force browser loss, timeout and interruption and prove cleanup and retry in tools/site tests.
5. Require visible keyboard access to https://github.com/rizonesoft/ImpossibleFonts/blob/main/todo/implementation-plan.md and reject stale Open points content, the old fragment and dangling navigation.

**Build order:**

1. Audit all 36 pages. Done when: each fault is listed.
2. Fix them in the specimen source. Done when: the audit is clean.

- [x] Run axe over the index and all 35 specimens, light and dark, at 360 and 1280 px, from `tools/site/audit.mjs`. Done when: each fault has its page and element. Cheaper substitute: the index only.
- [x] Correct contrast, headings, labels and focus in the specimen sources. Done when: the audit reports none. Cheaper substitute: hiding the element.
- [x] Stop sideways scrolling and cut letters at 360 px. Done when: the page is as wide as the window on all 36. Cheaper substitute: a smaller font for everything.
- [x] Give every page a title, a description, a canonical address and the social picture. Done when: a test finds the four on all 36. Cheaper substitute: the index only.
- [x] Replace the Open points block of `site/index.html` with a link to the roadmap. Done when: the visible link reaches the exact plan by keyboard and the old section and fragment are gone. Cheaper substitute: keeping both.
- [x] Commit: `site: readable for everyone`

**Test checkpoint:** `node tools/site/audit.mjs site` exits 0, and exits 1 when one label is removed.

> **Verified:** 2026-12-17 | §2 | 53fa1457c4f0665e23217a28a5c50834c0a99d56
> **Review:** `docs/reviews/d01-t03-s2.json`

## 3. Downloads on the release page

> **Started:** 2026-12-16T23:05Z

The archive description in `docs/collection/README.md` records the 2.000 delivery. Publish a current release and make individual downloads discoverable.

**Phase:** 1
**Needs:** none
**Surface:** no

**Corrected 2026-12-17:** Generate deterministic release assets by enumerating each catalogue family and the exact system inventory. Independently validate paths, licences, archive layouts, hashes and reproducibility. Check the staged downloads before publishing immutable tag assets via the release workflow. Test tag cleanup, full readback and HTTP links on every specimen and in the README. Repair tag range handling at the source of the v2.009 pre-commit failure.

**Threat model:** Trusted operator, repository scripts and tagged commits on main. GitHub Actions hosted Linux, local WSL, Python 3.13/3.14. Treat paths, names, CLI inputs, files, tag events and archives as untrusted. Refuse escaping or duplicate names, links, special files, incomplete and stale inputs and mixed versions. Read tracked files at the selected commit and reject uncommitted differences in release inputs. The Git database and runner are trusted. Validate portable extraction names and reject hard links and special files before access. No concurrent malicious path changes. Keep private material out, never overwrite a release or destroy unrelated data. Use the workflow's scoped token, no new credentials. Verify exact tag commit and tree, handle publication failures and retries. Only remove the dedicated test release and test tag after verifying ownership.

Include each catalogue family's fonts, declared licences, docs and either substitution or config, with the family slug as the archive root. Retain every path of system underneath system. Store a deterministic member order, permissions, ZIP timestamps, regular files and UTF-8 names. Verify member bytes, membership and SHA256SUMS against the actual source inventory. Test missing licence, changed archive and checksum, normalized duplicates, unsafe inputs and interruption. Ensure pack and Markdown links, publisher metadata, workflow assertions and publication inventory agree. Run site and pack checks and rendered audit.

The tag job in `.github/workflows/pre-commit-commits.yml` fails on new tags. In run 49889655288 a zero push base selected all reachable commits, so a new tag on already checked main was charged for a historical private-reference refusal on 16c002c. Verify the original reference is absent in today's inputs and the tag tree is safe to publish. Resolve the trusted main tip from checkout, ensure the trusted checker validates the tag tip even if the introduced range is empty, and check every introduced commit outside that history. Keep all branch and PR range checking and rejection of unsafe files. Test a normal main tag, orphan introduced commits, missing refs and blocked files. Include pre-commit-commits.yml in this section's scope as a failed release gate.

**Publication:** Use tools/site.py for the external family link in the publication landmark. Use stable slug.zip names on releases/latest/download and a separate collection zip. Preserve the index rule. Publish and read back only a new scoped release-test-* prerelease with latest disabled, then remove both dedicated objects. No historical backfill. Publish a real release from the next appropriate version tag to verify all links before they go live. Use ZIP_STORED for byte stability at fixed timestamps, with sorted UTF-8 paths, explicit modes and no local metadata. Mutate actual members, timestamps, permissions, checksums and missing source licences.

**Verification:** Build with `python3 tools/release_assets.py` and verify with `--check` in a clean checkout. Store only under ignored `build/release/`. Check existing outputs read-only, and use a temporary build on a fresh checkout with none. Serialize writers and checks with the repository lock. Reject bad input or failed writes with exit 1 and an actionable path. Exercise contention, failed staging, interrupted publication and retry. Compare the entire tag payload against the private-input policy. Run tests in `tests/test_release_assets.py`, the pack and site gates, tag workflow and hosted download checks. Confirm the public 37 files at the same commit by SHA256, no change to an existing version tag and no test release left.

**Corrected 2026-12-17 after plan review:**

1. Ship the reviewed publisher first in §5. GitHub cannot run a new tag workflow on the trusted main history until its code lands. Keep the site and README unchanged through this step. Then exercise the live tags in §3 before committing the links. Failure leaves the existing pages intact.
2. Require successful Pack and pre-commit jobs on the exact tagged commit before publishing. Reject pending, stale, missing, failed and cancelled evidence.
3. Use stable asset names. State clearly that links fetch the latest released family, which can differ from a newer preview. Publish the version inventory with the release and identify it inside each ZIP using the corresponding family documentation. Reject outdated promotion and test the preview transition.
4. Stage privately in a draft tied to the exact tag and commit. Resume only verified owned drafts. Reject conflicting data and prove recovery during upload and after public visibility. Accept completed retries only after complete readback.
5. Accept only newly created annotated version tags matching v2.010's numeric format or dedicated release-test- tags with unique hexadecimal suffixes. Resolve and verify the tagged main commit. Reject off-main, moved, replaced, deleted, malformed and unrelated events without publishing.
6. Match each expected slug to exactly one visible download on its specimen and one in the README. Verify actual public destinations and SHA256 against the source assets, including the collection. Test duplicate, missing and swapped links.
7. Coordinate with the checkout directory lock and the actual build/pack.lock used by tools/pack.py. Test contention with the pack writer.
8. Validate a complete staged set before replacement. Preserve the prior verified set on failure. Refuse partial, unrelated or mixed outputs, and test interruption and retry.
9. Require exactly 35 family archives, one system archive and 36 unique checksum entries. Compare every member with the independent committed source inventory. Reject missing, extra and altered entries even with rewritten checksums.
10. Test both config and substitution directories with their original names.
11. Treat the 2.000 delivery notes as historical. The maintained README defines the current archive and link contract.

**Build order:**

1. Verify the publisher shipped by §5 on the release commit. Done when: all 37 assets pass independent readback twice.
2. Publish the test and production tags before adding links. Done when: the release page has every asset, all links resolve and the test tag and release are gone.

- [x] Pack one zip per family, with its fonts, licences, docs and substitution or config files, in `tools/release_assets.py`. Done when: the same commit gives the same bytes twice. Cheaper substitute: zipping the folder.
- [x] Pack the whole collection once, as `system/` is. Done when: its content equals `system/` file for file. Cheaper substitute: a second layout.
- [x] Write `SHA256SUMS` beside them. Done when: each line matches its file. Cheaper substitute: no sums.
- [x] Publish the files for a pushed tag from `.github/workflows/release.yml`. Done when: the release of a test tag has 37 files, and the test tag is removed again. Cheaper substitute: uploading by hand.
- [x] Link the zip from each family's page and from `README.md`. Done when: each link returns 200 and the SHA256 of the expected published ZIP after the release. Cheaper substitute: the release page only.
- [x] Commit: `releases: one download per family`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/release_assets.py --check` exits 0, and exits 1 when a licence is missing from a zip.

> **Verified:** 2026-12-17 | §3 | 8d5946b158903e9afca5e6945e008cf5da9834cd
> **Review:** `docs/reviews/d01-t03-s3.json`

## 4. Guide for people who want to help

> **Started:** 2026-12-17T07:11Z

**Corrected 2026-12-17:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-17T07:10Z; its review chain is kept as `docs/reviews/01-pack/D01-T03-s4-chain1.md`.

The repository is public, and a reader cannot tell how to report a wrong letter or which licence a drawing must have.

**Phase:** 1
**Needs:** none
**Surface:** no

**Corrected 2026-12-17:** The profile scores 42. The four original additions omit a pull request template, and GitHub private vulnerability reporting is disabled here. Use the owner's public GitHub profile email as the private destination for reports. Do not change shared settings. Verify the conduct template against the SDK and record differences in the review record.

**Threat model:** Trusted repository and SDK policy sources, public GitHub rendering and community profile, Linux or WSL with Python 3.12 or newer for ordinary checks and Python 3.13 or 3.14 for the rebuild launcher. Treat reports and attached files as untrusted. Do not solicit private measurements, proprietary files, sensitive screenshots or public crash samples. No execution of attachments, automated issue submission, email or changes to hosted settings. Local edits only by the runner, with plain tracked files and normal Git recovery.

**Corrected 2026-12-17 after plan review:** Include the documented Python 3.12 check environment. Use Python 3.13 for the pinned generation example. Prove the following before stamp.

1. Put a privacy warning before public form inputs, direct crashes to SECURITY.md and allow text-only reports. Check the rendered form, required details and optional safe picture without submitting.
2. Run a source-to-specimen example on Molybdenum in scratch. Include actual TTF and WOFF2 generation, version, documentation and catalogue updates, local and published specimens, visual inspection, comparison, site and pack builds and checks.
3. Name the target family's licence and provenance requirements, including permission, notices, naming restrictions and non-OFL cases. Compare with LICENSES.md and the pull request prompts.
4. Verify the public owner email against the GitHub profile. Require it in both policies and reject links to the disabled route. If no verified address exists, park for the owner rather than guess.
5. Read back the template and compare its full body and actionable source, permission and proof prompts through GitHub's pullRequestTemplates field. Do not open a pull request.
6. Check the Python versions against the README and rebuild guide. Distinguish ordinary checks, recipe Python and the rebuild caller.
7. Retry a delayed profile index or unavailable service within a bounded window. Repair confirmed omissions. Unresolved hosted evidence leaves the row open and an unavailable host is a parking condition.

**Corrected 2026-12-17 after the replacement plan review:** Separate local proof from checks that need a pushed candidate. Before committing, exercise the exact documented generation, comparison and verification commands with a deliberate changed glyph in a disposable clean copy. Confirm new coordinates in TTF, WOFF2, both specimen fonts and system. The form requires observed and expected appearance plus application and platform for reproduction. Check those fields in GitHub's rendered template after push.

**Build order:**

1. Read what Impossible SDK has. Done when: the differences are listed.
2. Write them for fonts. Done when: GitHub finds all three root files, the issue form and the pull request template.

- [x] Write `CONTRIBUTING.md`: how to report a glyph, how to change a font in its source, and which licences a contribution may have. Done when: it distinguishes comparison in `tools/rebuild.py` from generation, covers licensed-host constraints, specimens, `tools/site.py`, `tools/pack.py` and tests, and cites `LICENSES.md`. Cheaper substitute: a link to the SDK.
- [x] Write `SECURITY.md`: how to report a font file that crashes a program. Done when: it names a private way to report. Cheaper substitute: the issue list.
- [x] Take `CODE_OF_CONDUCT.md` from Impossible SDK. Done when: the contact is right. Cheaper substitute: leaving it out.
- [x] Add an issue form `.github/ISSUE_TEMPLATE/glyph.yml` that asks for family, style, character, size and a picture. Done when: the local schema passes and GitHub shows it after push, with required observed and expected results and reproduction details. Cheaper substitute: a blank issue.
- [x] Add `.github/PULL_REQUEST_TEMPLATE.md` for font source, permissions and proof. Done when: GitHub recognizes the template and the profile reaches 100. Cheaper substitute: free text.
- [x] Commit: `docs: how to help`

**Test checkpoint:** Before commit, `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests -p test_community.py` passes and a scratch rebuild from the guide propagates the edited glyph. Before stamp, `gh api repos/rizonesoft/ImpossibleFonts/community/profile --jq .health_percentage` prints 100 after the push. Check actual profile entries, rendered documents and the GitHub glyph form without posting. Assert the required fields and private contact locally. Retry transient indexing delays and record any host limitation.

> **Verified:** 2026-12-17 | §4 | 65e172ff7dade2e2dd07643dba3b5b31cf6e8dce
> **Review:** `docs/reviews/d01-t03-s4.json`

## 5. Checked release publisher

> **Started:** 2026-12-16T23:55Z

The tag gate rejected the v2.009 push and there is no hosted publisher. Deliver the tooling without public links first. Section 3 owns the first live run, production release and site activation.

**Phase:** 1
**Needs:** none
**Surface:** no

**Threat model:** Trusted operator, repository scripts and tagged commits on main. GitHub Actions hosted Linux, local WSL, Python 3.13/3.14. Treat paths, names, CLI inputs, files, tag events and archives as untrusted. Refuse escaping or duplicate names, links, special files, incomplete and stale inputs and mixed versions. Read tracked files at the selected commit and reject uncommitted differences in release inputs. The Git database and runner are trusted. Validate portable extraction names and reject hard links and special files before access. No concurrent malicious path changes. Keep private material out, never overwrite a release or destroy unrelated data. Use the workflow's scoped token, no new credentials. Verify exact tag commit and tree, handle publication failures and retries. Only remove the dedicated test release and test tag after verifying ownership.

Include each catalogue family's fonts, declared licences, docs and either substitution or config, with the family slug as the archive root. Retain every path of system underneath system. Store a deterministic member order, permissions, ZIP timestamps, regular files and UTF-8 names. Verify member bytes, membership and SHA256SUMS against the actual source inventory. Test missing licence, changed archive and checksum, normalized duplicates, unsafe inputs and interruption. Ensure pack, publisher metadata, workflow assertions and publication inventory agree. Section 3 verifies the live links and rendered site.

The tag job in `.github/workflows/pre-commit-commits.yml` fails on new tags. In run 49889655288 a zero push base selected all reachable commits, so a new tag on already checked main was charged for a historical private-reference refusal on 16c002c. Verify the original reference is absent in today's inputs and the tag tree is safe to publish. Resolve the trusted main tip from checkout, ensure the trusted checker validates the tag tip even if the introduced range is empty, and check every introduced commit outside that history. Keep all branch and PR range checking and rejection of unsafe files. Test a normal main tag, orphan introduced commits, missing refs and blocked files. Include pre-commit-commits.yml in this section's scope as a failed release gate.

**Publisher contract after plan review:**

1. Scan every tracked blob in the tagged tree with the trusted private-input checker. Exercise inherited prohibited data with an empty introduced range. Check introduced history separately and check the tip even inside main.
2. Wait up to 75 minutes for both tag checks, then refuse. A rerun of the release job on the same event may retry. Test pending to success exactly once, timeout and terminal failure.
3. Require the tag push runs of pack.yml and pre-commit-commits.yml for this project, tag, commit and creation interval. Verify the current attempts and job results, including both measured jobs. Registry is skipped only on the tag. Require the exact main push Pack run including registry and main pre-commit success too. Reject conflicting evidence, manual runs and schedules as substitutes.
4. Accept only creation of annotated v[1-9][0-9]*[.][0-9]{3} or release-test-[0-9a-f]{32} tags. Bind the annotated tag object, peeled main commit and system tree at entry. Recheck before promotion and on retry. Reject deletion, movement, same-commit replacement, off-main history and malformed events.
5. Serialize publishers with one Actions concurrency group. Resume only the bot's draft for the original run, tag object, tree, commit and exact version inventory. Compare every existing byte and upload only missing assets. Reject unrelated or conflicting state. Immediately before promotion check gates, ref and current latest version again. Test competing versions, lost promotion responses and read-only retry. Test releases stay prereleases with latest disabled.
6. Require exactly 35 slug.zip archives and system.zip plus SHA256SUMS with 36 unique filenames. Use ZIP_STORED, sorted portable names, fixed modes and timestamps. Compare all names, bytes and metadata with an independently enumerated Git tree. Mutate missing and extra entries, config and substitution, modes, times, filenames and checksum entries even with recomputed hashes.
7. Check HEAD against the requested commit. Reject staged, unstaged and untracked input differences, unsafe files and partial or mixed outputs with exit 1 and a diagnostic. Check existing outputs read-only and verify a fresh checkout in temporary storage. Test preservation on refusal, lock contention, failed writes and retries.
8. Record every slug, name and catalogue version in the release description. Require each archived docs/README.md to identify the corresponding version. Section 3 links to these stable filenames only after live verification.
9. Assert workflow triggers, minimal permissions, serialization, exact invocation and failure propagation. Exercise the real command with a mock GitHub service covering failed gates, private upload and readback, promotion, interruption, retry and public byte comparison. Section 3 owns the live exercise.

**Build order:**

1. Check local ZIPs independently from the tracked sources. Done when: removing a licensed member fails even with a matching checksum.
2. Prepare the tag gate and hosted workflow. Done when: tests prove safe publication, refusal and recovery without changing public links.

- [x] Build `tools/release_assets.py` for 35 families and the exact system tree. Done when: sorted portable members have fixed timestamps and modes and the same bytes on repeat builds. Cheaper substitute: recursive folder copies.
- [x] Verify `build/release/` independently against the tagged inputs. Done when: all root licences, fonts, docs, config or substitution directories and every system byte match, with 36 unique checksum entries in SHA256SUMS. Cheaper substitute: trust ZIP CRCs.
- [x] Protect output replacement in `tools/release_assets.py`. Done when: contention with the pack and site locks, unsafe paths, staging failure, interruption and retry leave unrelated files and the previous valid result intact. Cheaper substitute: overwrite in place.
- [x] Repair `.github/workflows/pre-commit-commits.yml` for new tags. Done when: the trusted checker verifies the tip, private input policy and introduced commits, and branch and PR checks remain intact. Cheaper substitute: skip tags.
- [x] Gate `.github/workflows/release.yml` on annotated tag creation, main history and successful Pack and pre-commit results for the exact candidate. Done when: wrong events and missing, pending, stale, cancelled and failed checks cannot publish. Cheaper substitute: assume separate workflows finish in order.
- [x] Publish only verified drafts via `tools/release_publish.py` from `.github/workflows/release.yml`. Done when: tests cover interruption, conflict, idempotent retry, stale promotion, private readback, test prerelease isolation and final public readback of 37 assets. Cheaper substitute: create a visible release before uploads finish.
- [x] Add `tests/test_release_assets.py` and Pack CI checks. Done when: mutated archives, licences, unsafe paths and publication failures are rejected and a fresh checkout passes. Cheaper substitute: exercise only the happy path.
- [x] Commit: `releases: verify assets before publishing tags`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/release_assets.py --check` exits 0 with 37 verified files and 1 when an archive licence is removed and the sums rewritten. A clean checkout without outputs verifies in temporary storage.

> **Verified:** 2026-12-17 | §5 | 76091d9af929af82fea793f126abcc336eff25f5
> **Review:** `docs/reviews/d01-t03-s5.json`

## 6. README, site and family links that repair themselves

> **Started:** 2026-12-23T00:46Z

**Corrected 2026-12-23:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-22T20:48Z; its review chain is kept as `docs/reviews/01-pack/D01-T03-s6-chain1.md`.

The operator asked on 2026-12-22 at 20:53: "make sure the existing pages are correct, up to date, and properly interlinked", and "For all of this, implement drift detection and automatic repair." T01 §4 holds the links that the sibling sites owe this one, with `tools/links.py`. This section holds what this repository owes: its own README, site, docs and About box, its links to the family, and the repair.

**Read 2026-12-22 on commit 23ef66c:**

- `README.md` and `site/index.html` name `https://rizonesoft.github.io/ImpossibleBrand/`. Brand now answers at `https://brand.impossibleos.co/`, and the old address redirects.
- Calculator, Sudoku, Minesweeper and Screensavers have claimed addresses under `impossibleos.co`. Their repositories were not readable by the names tried that day, so none is linked yet.
- Impossible Symbols get a public repository and a site of their own, `https://github.com/rizonesoft/Iodine` and `https://iodine.impossibleos.co/`, decided by the operator on 2026-12-22 between 21:00 and 21:05. That site offers the font of the latest release here and shows which symbols it has. Judging the symbols and building the font stay in this repository. The two link each other.
- The site is published only when `site/` changes. Nothing compares the live copy with the repository afterwards. `tools/site.py check` compares the specimens, the catalogue versions and the files on disk.
- The tile of Iodine said 733 glyphs and that of Germanium 1,390, both old. `tests/test_limits.py` now compares that number with the fonts. The other numbers of the tiles have no test.

**Corrected 2026-12-22 after the plan review:** ten gaps were found. The rules, items and threat model below are the corrected ones. The first version read a family list from another site, let the job change the About box and named no order between a repair and a publication.

**Rules:**

1. `tools/facts.py` owns the generated parts of `README.md` and `site/index.html`. Each stands between one opening and one closing comment that names it. A missing, doubled, nested or unknown marker is refused before anything is written. Every byte outside the parts stays.
2. The facts are: the number of families and of font files from `system/manifest.json`, the glyphs of each tile from the font named in its text, the number of families with an exact width match from `pack/families.json`, and the family links. A test counts each one again in another way. Versions stay as they are today: `tools/site.py` refuses a label that differs from the catalogue, and nobody rewrites it.
3. Both files are built and checked in memory first, and then each is replaced as a whole. After an interruption or a full disk each file is old or new, never cut, and the next run completes the pair.
4. The family list is `site/family.json` of this repository: name, repository, address and whether it is linked. It is written by hand, so no text of another site enters a page. A repository must match `rizonesoft/<name>`, and an address must be `https://impossibleos.co/` or one label below it. The check follows no redirect and sends no token to these addresses. D01 T03 §8 moves the list to the family map of Impossible SDK.
5. A member is linked when its repository is public and its page answers 200. The scheduled job sets `linked` to true the first time it sees both, and it never sets it back. A linked member that does not answer in three tries is reported in the issue of that run, and its link stays until somebody decides.
6. The site is published by `pages.yml` alone. It writes `files.json` into the artifact, with the commit and the digest of every file. The live copy is right when that commit is the last one on main that changed `site/` or `pages.yml`, and every listed file has the digest of the repository, with none missing and none too many.
7. The job repairs in this order: write the generated parts, bring the digests of both files in the publication inventories under `docs/reviews/02-fonts/` up to date, run `tools/site.py check`, commit, push, start `pages.yml`, wait for it and read the live copy back. A refused push ends the run before anything is published. If main moved on or a publication is under way, the job leaves the repair to the next run.
8. The token of a workflow may not change the About box. The job compares it and reports. `tools/site_live.py about --repair` sets description, topics and home address with the login of whoever runs it, and reads them back.
9. What stays wrong goes into one issue with a fixed title, opened by the job. Each run replaces its text, and a clean run closes it. The job reads the number and the author of that issue, never its text or comments. The faults that it can name are: a broken marker, a number, a link, a member, the About box and a live file. Prose that is no longer true belongs to D01 T03 §8.
10. The page says honestly what does not work yet.

**Corrected 2026-12-23 after the second plan review:** ten more gaps were found. These rules are added:

11. `tools/web.py` alone reads the pages of the family and the API of GitHub. The reader of `tools/facts.py` checks the family list for every tool. The source of Brand, OS and SDK is read through `api.github.com`, so no other host is needed. A second in which one byte arrives does not extend the time: the whole answer has one limit, and so has each command of `gh` and `git`, in time and in size.
12. The live `files.json` must hold exactly the paths and digests of the repository. A missing, an extra and a wrong entry are each named, apart from the comparison of the files themselves. A name that the live site invents is shown only when it is plain.
13. The job gives its publication a random mark, which `pages.yml` puts into the name of the run. Only that run counts, for the commit that the job checked, and only when it ended in success. When main moved on in the meantime, the job steps aside.
14. A run that stops early writes the place where it stopped into the same issue, tries this once, and still ends with 2. The text of the error stays in the log.
15. The number of families comes from `system/manifest.json`. When the families of the catalogue differ from it, nothing is written.
16. The card of Iodine is a generated part. Its guide belongs to the font package, so the job does not write it: `tools/site.py` refuses a guide whose address differs from the list, and the issue names it.
17. A member without a link is printed as not linked, with the reason. A linked member is asked three times, also after a 404. A permanent redirect, silence and a repository that is no longer public are reported apart, and the link stays in each case.
18. A run that stepped aside ends with the line `DEFERRED` and proves nothing. A run that compared the site ends with `VERIFIED` and the commit.

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with CPython 3.13 and 3.14, and GitHub Actions. The fonts, the catalogue and the family list are files of this repository, read without following links. The live site, the pages of the siblings and the answers of GitHub are untrusted: HTTPS only, hosts under `impossibleos.co` and `api.github.com` only, no redirect, bounded in time and size, never run. Names and addresses are matched against a pattern and escaped for Markdown and HTML. The scheduled job runs from main on a schedule or by hand, holds write access to contents, actions and issues of this repository alone, takes no text from an issue or pull request, and commits `README.md`, `site/index.html`, `site/family.json` and the digests of these files only. One concurrency group keeps two repairs apart. An offline sibling, a full disk, a refused push or an interrupted publication leaves the last good copy in place, and the next run succeeds. No new credential is made.

**Build order:**

1. Correct what is wrong today. Done when: the README, the site, the guides and the About box agree with the fonts and the catalogue.
2. Link the family from one list. Done when: each public member with a page is linked in the README and on the site.
3. Detect drift and repair it. Done when: each planted fault is found, repaired or reported, and the live copy equals the repository byte for byte.

- [x] Change the address of Impossible Brand in `README.md` and `site/index.html`, and ask each address of `site/family.json` for a 200 in `tools/links.py`. Done when: no published file names `rizonesoft.github.io/ImpossibleBrand`, the check of Brand's source works as before, a silent public page is named, and a family list with a prohibited address is refused. Cheaper substitute: rely on the redirect.
- [x] Read `README.md`, `site/index.html`, `docs/site.md`, `docs/rebuild.md`, `CONTRIBUTING.md` and the 35 guides against the released fonts. Done when: `docs/reviews/01-pack/` lists each file with what was wrong, and each fault is corrected. Cheaper substitute: the README alone.
- [x] Write the generated parts with `tools/facts.py`, which `tools/site.py` calls in `build` and `check`. Done when: a stale part of each kind fails the real `tools/site.py check`, `build` restores it, a catalogue that differs from the pack is refused, and a separate count in the test agrees with each. Cheaper substitute: a test that only reports.
- [x] Refuse a broken marker and keep the rest of the file in `tools/facts.py`. Done when: a missing, doubled, nested and unknown marker, a full disk and a stop between the two files each leave whole files, and the next `build` ends the same as an undisturbed one. Cheaper substitute: the good case alone.
- [x] Add `site/family.json` and generate the family links from it. Done when: Impossible OS, SDK, Brand and Iodine are linked in the README and on the site, Iodine also from its card and its guide, a stale address in either is found, and a program without a page is not. Cheaper substitute: links typed into both files.
- [x] Refuse a hostile family record in `tools/facts.py`. Done when: markup, a foreign host, a port, a user name, a private address, plain HTTP, a redirect and a foreign repository are each refused in Markdown and in HTML. Cheaper substitute: escaping alone.
- [x] Write `files.json` into the artifact in `.github/workflows/pages.yml`. Done when: the live site names its commit and the digest of each file. Cheaper substitute: compare the start page.
- [x] Compare the live site with the repository in `tools/site_live.py`. Done when: an older deployment, an obsolete, a missing and a changed file, and a missing and a wrong entry of `files.json`, each give exit 1 and their name, and an unreadable, an endless and a slow answer give exit 2. Cheaper substitute: ask for the start page only.
- [x] Write `pack/about.json` with description, topics and home address, and compare and repair the About box with `tools/site_live.py about`. Done when: each of the three is found when changed, set back and read back, and a refused write is reported. Cheaper substitute: look at it once.
- [x] Repair in the order of rule 7 with `tools/site_live.py repair`. Done when: `tests/test_site_live.py` runs the command against a local repository and a local site, and a clean run, a stale number, a refused push, a main that moved on, a publication under way, a failed, a foreign and an overtaken publication and the run after each end as the rules say, and the inventory tests pass after a repair. Cheaper substitute: the good case alone.
- [x] Open, update and close the one issue in `tools/site_live.py repair`. Done when: two runs with the same fault leave one issue, a clean run closes it, a foreign issue of the same title is left alone, a run that stops at the family list, the check, the push, the publication or the comparison is told in the issue, and a refused write ends with 2. Cheaper substitute: a red run without an issue.
- [x] Add `.github/workflows/site-live.yml`. Done when: a test reads its schedule, rights, group and command, and a run started by hand on main ends with `VERIFIED` after a planted stale number was repaired by a commit of the allowed files, published by the run that it started, and read back. Cheaper substitute: the test alone.
- [x] Look at the README on GitHub and at the site in light and dark, at 360 and 1280 pixels. Done when: the pictures are in `docs/reviews/01-pack/`, and the audit of `tools/site/audit.mjs` passes. Cheaper substitute: the audit alone.
- [x] Explain the check and the repair in `docs/site.md`. Done when: it names each command, what the job may change and how to stop it. Cheaper substitute: a comment in the workflow.
- [x] Commit: `site: README, site and family links repair themselves`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check` and `python3 tools/site_live.py` exit 0, `uv run --no-project --with-requirements tools/requirements.txt python -m unittest tests.test_facts tests.test_site_live tests.test_links tests.test_site` passes, and the last run of `site-live.yml` that was not deferred ends with `VERIFIED`.

> **Verified:** 2026-12-23 | §6 | 4c45e7b9c66e4a9e1778706f8996b47b731628ae
> **Review:** `docs/reviews/d01-t03-s6.json`

## 7. Periodic table that shows every family and style
> **Started:** 2026-12-23T01:17Z

The operator asked on 2026-12-22 at 21:57: "its GitHub pages should showcase all the assets in a clever way with drift detection and repair for all assets", Selenium UI included. The watcher proposed the shape, and it is taken: the periodic table of the banner becomes the start page, and a tile opens its family. §6 holds the family links, the live comparison and the scheduled repair. This section adds the table, the family view and a check that covers every family and style.

**Read 2026-12-22 on commit 025a9fb:** `site/index.html` is a page of 35 cards in eight groups with a map of Windows names. Each card links to the specimen of its family, and each specimen has its own form. `site/` takes 64 MB. No page shows all styles of every family, and no test asks for a style.

**Measured 2026-12-23 on commit 94ca883:** the 35 families have 268 static styles as WOFF2, and 15 variable files in Argon, Germanium, Gold, Neodymium, Francium and Silicon. 139 of these files are on no page: 40 MB, of which 25 MB are the five full fonts of Neodymium. A copy in `site/` adds nothing to the Git history, because Git keeps equal files once. The start page loads 39 sample fonts of 5.3 MB. The 35 families stand for 33 elements: Argon, Argon Narrow and Argon Rounded share one.

**Rules:**

1. All means all. Tiles, styles, axes, scripts, sizes, licences and Windows names come from `pack/families.json` and the font files. A family or style without a place fails the check, and so does a place without a font. The number and place of an element and the group and sample style of a family stand in `site/elements.json`, which only the site reads, so the pack and Impossible OS stay as they are.
2. The table is a table of elements in 18 columns: each family stands where its element stands, with symbol, number and name, and its letters are set in the family itself. The tile of Argon leads to its three families. The places without a family show their symbol faintly and are not read out. On a narrow screen the table gives way to the list. The eight groups are colours with a text label. A list with a search field gives the same families in reading order.
3. A tile opens `site/<family>/`, the address of today. The view has the visitor's own text, every style, every axis, sizes from 9 px, the scripts of the font, the licence and the download. The specimen of the family stays below it, byte for byte as its own generator wrote it. The view uses class names and font names of its own, so neither changes the other.
4. No Windows font is on the site, in the repository or in a picture. The overlay asks the visitor's own computer for the font by `local()`. It computes the difference in width of the visitor's text in the page and sends it nowhere. A name that a system answers with another font is told apart by comparing it with a name that no system has and with the default font. Where the font is missing or cannot be told, the page says so and shows the family alone. No measured width of a Windows font is published.
5. One switch sets a sample document in the Windows names and shows which family answers for each.
6. Nothing heavy loads before it is wanted. The table uses small subsets, a family view loads one style first, and Neodymium loads its samples until the visitor asks for the full font, with its size on the button.
7. It works with the keyboard, a screen reader, 200 percent zoom, a phone, light, dark and reduced motion. Without scripts the list and the links still work.
8. A subset, a generated page, a picture of the README and a live copy are repaired by the job of §6. A font, a specimen's prose and a version are not: they become an issue that names the family and style.

**Corrected 2026-12-23 after the plan review:**

9. The table has 33 places with a tile, and 35 families are reached from it. The tile of Argon opens a small menu with its three families. Escape and a click outside close it, and the focus returns to the tile.
10. The Windows names come from `substitutes` in `system/manifest.json`, which the pack check already compares with the shipped rules, and not from the text of `replaces`. Each of the 80 names leads to one family and face, the regional and UI names of Neodymium included.
11. A loaded font proves nothing about the letters on the screen. The tests list the files, styles and axes by reading the fonts themselves, and compare the drawn letters with a drawing of the same file made without the page. A control that is not connected and a wrong face must fail.
12. The page cannot know which font a computer gives for a name, and it does not claim to. It says "the font your computer gives for Arial". It shows no difference when the text needs a second font, when the style is missing, or when the answer equals the default font.
13. The family view starts with the regular style, 32 px and a sample text. Size runs from 9 to 160 px. An empty field shows the sample. Reset brings the start back. A font that fails says so and offers another try, and a late answer never replaces a newer choice. A letter that the font lacks is marked. Licence and ZIP lead to the files of this family.
14. The specimen stands in the same page between two markers. What stands between them equals the body of the published specimen of today, with the links and head lines that `tools/site.py` already inserts. The view's own script asks for elements inside its own part only.
15. Search shows the number of hits, an empty result with a button that clears it, and keeps the focus. An address with a family in it, and Back and Forward, clear the search first. An unknown, broken or encoded name in the address leads to the table and is never written into the page.
16. The sample document starts in our families. The switch says which state is on, goes both ways, and marks each part whose Windows font is missing.
17. The README picture shows fifteen families in one style each. `identity/impossible-fonts/inputs.json` lists the digest of everything drawn in it: the fonts, the Brand wallpaper at one commit, and the wordmark font. A changed input makes the banner old, and `tools/identity.py banner` draws the two banners alone. A fault in any other style is said to be outside the picture.
18. The repair job of §6 may commit these files more: `site/index.html`, `site/<family>/index.html`, `site/type/`, the table subsets, the two banners and the inventories that hold their digests. A font, a specimen, a guide text and a version stay refused.
19. Every generated file is written beside its place, read back and then moved. A full disk, a refused right, a locked file and a stop in the middle leave whole files, name the file, and the next run finishes.
20. The threat model in full: Current Chromium, Firefox and Safari as readers, on Windows, Linux, macOS and phones. Linux and WSL with CPython 3.13 and 3.14 and Node 22, and GitHub Actions for the repair, as builders. The inputs are this repository's fonts, catalogue and templates, and for the banner the Brand wallpaper at one commit and one wordmark font, each checked by digest. The visitor's text stays in the page and is written as text, never as markup. The address fragment and the names of local fonts are untrusted and are matched against the catalogue. A link, a special file or a path outside the repository is refused. One builder holds the lock of `tools/site.py`, and a second one ends with a message. A full disk, a refused right and an interrupted build leave whole files, and the check names what is missing. The page sends no request to another host.

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Current Chromium, Firefox and Safari as readers, and Linux and WSL with pinned Python and Node as builder. The inputs are this repository's fonts, catalogue and templates. The visitor's text stays in the page and is written as text, never as markup. The address fragment and the names of local fonts are untrusted and are matched against the catalogue. One builder holds the lock of `tools/site.py`. An interrupted build leaves complete files, and the check names what is missing. No request goes to another host.

**Build order:**

1. Generate the table and the list from the catalogue. Done when: 33 tiles, 35 families behind them and 35 list entries stand in the page without a typed count.
2. Generate the family view. Done when: every style and axis of every family can be seen and tried.
3. Add the overlay and the sample document. Done when: both work on Windows with its fonts, and say what is missing elsewhere.
4. Check and repair. Done when: a planted drift of each kind of asset is repaired or reported.

- [x] Write `site/elements.json` with symbol, number, name, row and column of all 118 elements, and the group and sample style of each family. Done when: `tests/test_showcase.py` compares it with a second list of all 118 elements in the test, typed from the IUPAC table, refuses a missing element, two in one place, a wrong symbol, a family without an element, an unknown group and a sample style that the family lacks, and `tools/pack.py check` is unchanged. Cheaper substitute: places typed into the page.
- [x] Generate the table and the list in `site/index.html` from `tools/site.py`. Done when: every family is reached by pointer, keyboard and search, the menu of Argon returns the focus, each tile stands in its column and is drawn in its own font, and an empty search can be cleared. Cheaper substitute: a picture of the table with links.
- [x] Copy the 139 missing WOFF2 files into `site/type/<family>/` in `tools/site.py`. Done when: every WOFF2 file of the families is on the site by digest, and a missing, changed and extra copy each fail `check`. Cheaper substitute: links to GitHub.
- [x] Generate the family view of `site/<family>/index.html`. Done when: a browser test types a text with markup in it, walks all 268 styles and every axis of the 15 variable files, and compares each drawing with one of the same file made outside the page. A planted wrong face, a dead control, a failed font and a late answer are each caught.
- [x] Keep the specimen and the view apart in `tools/site.py`. Done when: the part between the markers equals the specimen of the last release, and working either one changes nothing in the other. Cheaper substitute: a frame around the specimen.
- [x] Treat the address and the visitor's text as text in `tools/site/showcase.js`. Done when: markup, a broken escape, an encoded tag and an unknown family add no element, send no request and leave the page usable. Cheaper substitute: one case of each. Cheaper substitute: one weight of each family.
- [x] Show the scripts of a font with a sample of each in the family view. Done when: each script of the coverage table has a sample whose characters the font holds and are drawn in it. Cheaper substitute: Latin alone.
- [x] Add the overlay of the Windows font with `local()`. Done when: with a local open font under the asked name the shown difference equals one measured outside the page. A missing font, an answer equal to the default, an unrelated font, a mixed script and a missing style each show what rule 12 says. Cheaper substitute: the measured counts of `docs/widths.md` as text.
- [x] Look at the overlay on the operator's Windows computer. Done when: `docs/reviews/01-pack/` says for each family looked at what was expected and what was seen, without a picture or a width of a Windows font. Cheaper substitute: the Linux test alone.
- [x] Add the switch for a sample document in the Windows names. Done when: a test switches both ways and finds the face that `system/manifest.json` names drawn in the heading, text, code, formula and symbols, and a changed label alone fails. Cheaper substitute: the map of names.
- [x] Bound the weight of the start page and of a family view in `tools/site/audit.mjs`. Done when: the start page loads less than 1.5 MB, a family view less than 1 MB before a choice apart from its specimen, no other font file is asked for before a choice, the full Neodymium is asked for only by its button with its size, and a planted full font fails. Cheaper substitute: a note in the guide.
- [x] Draw the banners alone from recorded inputs in `tools/identity.py banner`. Done when: a clean checkout draws both, a changed font and a wrong digest are named, and the icons stay byte for byte. Cheaper substitute: an issue that asks for a new banner.
- [x] Compare every family and style in `tools/site_live.py`: source, built font, copy on the site, live copy and README picture. Done when: a planted fault in each of the five is named by family and style, and a style outside the picture is said to be so. Cheaper substitute: the 35 families without their styles.
- [x] Repair each kind of generated copy in `.github/workflows/site-live.yml`. Done when: `tests/test_site_live.py` repairs a wrong subset, a missing page, an old picture and an old live file through the command of the job, reads them back, and reports a wrong font, specimen and version without touching them.
- [x] Survive a full disk, a refused right, a locked file, a second builder and a stop in `tools/site.py`. Done when: each is planted, names its file, leaves whole files, and the next build succeeds. Cheaper substitute: the stop alone. Cheaper substitute: a red run without a repair.
- [x] Keep every link of today working in `site/index.html`. Done when: a test opens each `#<family>` address and each specimen of the last release and lands at the same family, and with scripts off every family is still reached. Cheaper substitute: a redirect of the start page.
- [x] Look at the table and at five families, Selenium UI among them, at 360 and 1280 pixels, light and dark. Done when: the pictures are in `docs/reviews/01-pack/`, the audit passes on every page and on each open menu, error and empty state, and at 200 percent zoom and with reduced motion.
- [x] Run the exercises of `tests/test_showcase.py` in Chromium, Firefox and WebKit, in the job `check` of `.github/workflows/pack.yml`. Done when: the job fails without one of the browsers, and counts of families, styles and axes that the test takes from the fonts are all reached. Cheaper substitute: Chromium alone. Cheaper substitute: the audit alone.
- [x] Explain the table, the view and the repair in `docs/site.md`, and tell `impossible/watcher` when it is online. Done when: the guide names each command and the message is sent. Cheaper substitute: the changelog.
- [x] Commit: `site: a periodic table that shows every family and style`

**Test checkpoint:** `uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check`, `node tools/site/audit.mjs site` and `python3 tools/site_live.py` exit 0, and `uv run --no-project --with-requirements tools/requirements.txt python -m unittest tests.test_site tests.test_showcase tests.test_site_live` passes.

> **Verified:** 2026-12-23 | §7 | ae2d9daf753228040cd225e88b4b4c9a99ba489f
> **Review:** `docs/reviews/d01-t03-s7.json`

## 8. Family map rows and sources of the guides

The operator asked on 2026-12-22 at 22:03: "between the repos, like Fonts, Brand, SDK, Iodine, Apps, etc., everything should be kept in sync, and there should be no drift", and: "We also need to implement mechanisms for doc and GitHub pages drift." Impossible SDK owns one map, `family.json`, and one tool, `family_sync.py`. This section holds what is ours: our rows, our checks reading those rows instead of a second list, and guides that name their sources. §6 owns the live site and its repair.

**Read 2026-12-22 on commit b294fa4:** three checks know one pair each: `tools/symbols.py status` (drawings from the SDK), `tools/os_sync.py status` (the pack in Impossible OS, which has no entry for it yet) and `tools/links.py` (links of the siblings). The social picture, the icon and the banner come from `identity/`, with the wallpaper of Brand. No guide names its sources.

**Rules:**

1. `pack/family-rows.json` holds each thing that this repository takes from another or gives to it: owner, path, consumer, path there and kind (`copy`, `pin`, `made`, `live` or `docs`). The SDK's map reads it from our main branch. Until that map exists, our tools read the file by themselves, and moving over changes no row.
2. A copied file without a row fails the check, and so does a row without a file.
3. This repository repairs only itself. An owner or a consumer that is behind gets one message, and the message is not repeated while it is open.
4. A fetch that fails keeps the last good copy. It is reported when it lasts a day.
5. A guide names its sources in a comment at its head: files, commands and settings, with one digest of them all at its last review. A changed source makes the guide stale until somebody has read it and set the digest anew. No tool sets it by itself, and no tool rewrites prose.
6. A fact that can be computed is generated, as §6 has it, and is no source.
7. A repair never touches a file that a working session has changed. The session gets it as its next small task.

**Corrected 2026-12-23 after the plan review:**

8. `site/family.json` of §6 stays the one list of the family's names, repositories, addresses and links here. A row names a sibling by its name in that list and holds no address of its own. When the SDK's map exists, the list becomes a row of kind `copy`: it is compared field by field with the map, and a difference is named. No foreign text enters a page by itself.
9. Each kind has one comparison. `copy`: the bytes at one commit are equal. `pin`: the recorded commit is an ancestor of the owner's main, and newer changes to the path are counted as behind. `made`: the digests of the inputs equal those of the last making. `live`: the public file equals the one here. `docs`: rule 5. The states of `tools/os_sync.py`, "not registered" among them, stay as they are and are shown as they are.
10. What must have a row is found without the rows: files that name a sibling's commit, files equal to one of a sibling, generated files with a recorded input, public addresses, and guides. A test takes one away of each kind.
11. `tools/siblings.py` is the only way to a sibling. It resolves each sibling's main once in a run, reads files at that commit over HTTPS from two GitHub hosts, follows no redirect to another host, takes at most 5 MB a file, 10 seconds a request and 50 seconds a run. The nested readers get the commit handed to them.
12. Exit codes: 0 all in step, 1 something is behind or changed, 2 something could not be read and nothing is known to be wrong. With both, 1, and both are listed.
13. The copy in this repository is the last good copy, and nothing is overwritten by a fetch. The daily job keeps the time of the first failure of each row in a small state file. Two failed days in a row open an issue, a success clears the time, and a lost state file counts as a first failure.
14. A sibling is told by `python3 tools/family_rows.py tell`, which this session runs between sections. One key for each row and state keeps a message from being sent twice. A new state is a new message, and a failed message is sent again at the next run.
15. The digest of a guide is made from the bytes of its sources, in the order of their names, with the generated parts of §6 left out. A command is a source by its file, a setting by its file and key. `reviewed` takes the digest that `check` showed, and refuses when a source has changed since, when the guide has other changes, and when a named source is missing. It writes that one line of that one guide.
16. A guide is every Markdown file for a reader: the README files, `CONTRIBUTING.md`, `SECURITY.md`, `docs/`, `docs/quality/`, `docs/collection/` and those of each family. Instructions for agents, plans, reviews, run files, licences and the changelog are not. The test makes its own list from Git, so a new guide without sources fails.
17. A command in a guide is read and never run. Known forms are `python`, `python3`, `uv run`, `node` and `bash` with a file of this repository, over several lines, with quotes and variables. Its file and its options are compared with the options that the file's own source declares. A form that is not known is listed and does not pass in silence.
18. Links are asked for over HTTPS only, with a bound on time and size, and never at a private address. 404 and 410 are dead, and other failures are unreachable. A pull request runs the checks without a token and without the net.
19. The guides are inputs of the publication inventories. The commit that adds the comments refreshes `docs/reviews/02-fonts/*/publication.json`, and every publication test runs.
20. A red row or guide and a red page have an issue each, so a clean page never closes an open row.
21. The threat model in full: Linux and WSL with CPython 3.13 and 3.14, and GitHub Actions. The files of the siblings are untrusted data from public HTTPS addresses at one resolved commit, bounded in time and size, never run and never followed further. The guides, their sources, commands and links are untrusted too, because a pull request may change them: they are read, never run, and a pull request has no token. Paths in rows and guides are relative, stay inside their repository and name no link or special file. Many readers may run at once. There are two writers: the job of §6 with a token for this repository alone, and `tools/guides.py reviewed` on a person's computer, which writes one guide beside its place, reads it back and moves it, and refuses when the guide has changed since it was read. A full disk, a refused right and a stop leave the old file. No credential, private measurement or Windows font is read or named.

**Corrected 2026-12-23 while building:**

22. The SDK's map exists since 1756caaa as `site/family.json` with `members` and `rows`, so our rows have the fields of its rows and `site/family.json` is a row of kind `copy`.
23. A sibling's start page is read where a visitor sees it, at its public address, and no longer in its source: the source in Impossible SDK became a template without the links. The cases of `tests/test_links.py` stay, and its planted pages are the public ones.
24. Impossible Iodine reads our font from the latest release at each run and keeps no copy and no commit of it, so there is nothing that could fall behind and no row. Its link to us has one.
25. A report about the fonts (`docs/widths.md`, `docs/quality/`) is of kind `made` and compared by version, because making it again needs the checkers or a licensed Windows. A guide that a tool writes whole names no sources.
26. Impossible SDK asked on 2026-12-23 (message 1798015428959996-1c393f) for our rows in its list, for one list, and for its daily repair. Our rows go to its lane in a message, because this session never writes in a sibling. Each row about us there is compared with ours by `tools/family_rows.py`, so two lists cannot say two things. The rows of the symbols carry `review`, because a new drawing is taken only after it was judged. The daily repair of Impossible SDK is not called: `.github/workflows/site-live.yml` already repairs the site, and nothing else here may move without a judgement.

**Corrected 2026-12-23 after the review round:**

27. `tools/siblings.py` resolves the main of a sibling and reads its files, for `tools/family_rows.py`, `tools/links.py` and `tools/os_sync.py` alike. The history of the symbols is the one thing that Git brings, because it is more than a thousand drawings at two commits: `tools/sdk_history.py` takes the commit from `tools/siblings.py` and the paths from the rows, and has its own limits of time and size.
28. The generated site is compared in `status` file by file with what its sources make. Only the outlines of the fonts that are cut from others are left to `tools/site.py check` in Pack, because cutting them takes minutes, and the line in `status` says how many.
29. A row of kind `live` repeats the address of `site/family.json`, because Impossible SDK reads the rows by it. Any other address is refused, so there is one place to change it.
30. Our rows are missing in the map of Impossible SDK until its lane has added them. `status` says so until then.

**Phase:** 2
**Needs:** none
**Surface:** no

**Threat model:** Linux and WSL with CPython 3.13 and 3.14, and GitHub Actions. The files of the siblings are untrusted data from public HTTPS addresses at one resolved commit, bounded in time and size, never run and never followed further. Paths in rows are relative, stay inside their repository and name no link or special file. Many readers may run at once. The only writer is the job of §6 with a token for this repository alone. No credential, private measurement or Windows font is read or named.

**Build order:**

1. Write the rows. Done when: each copied, pinned, made and live thing of this repository has one.
2. Let the three tools read them. Done when: none holds an address or path of a sibling of its own.
3. Name the sources of each guide and find a stale one. Done when: a changed command makes its guide fail by name.

- [x] Write `pack/family-rows.json` with the rows for the symbols, the pack in Impossible OS, the font in Iodine, the Brand wallpaper, the README pictures, the site and the About box. Done when: `tests/test_family_rows.py` refuses a missing, doubled or unknown field, a path outside its repository, an unknown kind and a sibling that `site/family.json` lacks. Cheaper substitute: a list in the guide.
- [x] Find what has no row in `tools/family_rows.py`. Done when: one thing of each of the five kinds without its row, and a row without its thing, are named with exit 1.
- [x] Read siblings through `tools/siblings.py` alone. Done when: a moving main, a file too large, a foreign redirect, a stall and a missing commit are each planted, and a run ends within a minute. Cheaper substitute: read the folder by eye.
- [x] Let `tools/os_sync.py`, `tools/links.py` and `tools/symbols.py` read their sibling from the rows. Done when: their tests pass unchanged, and a changed row changes what each one reads. Cheaper substitute: a test that compares two lists.
- [x] Print every row in `tools/family_rows.py status` as in step, behind, changed or unreachable. Done when: each state of each kind is planted and shown, a mix ends with 1 and lists both, unreachable alone ends with 2, and the run takes less than a minute.
- [x] Compare `site/family.json` with the map of Impossible SDK in `tools/family_rows.py`. Done when: a planted map with another address and another `linked` state is named field by field, and a missing map changes nothing. Cheaper substitute: a line in the guide.
- [x] Tell a sibling once with `tools/family_rows.py tell`. Done when: a test sends one message for a state, none for the same state, one for a new state, and again after a failure. Cheaper substitute: a message by hand.
- [x] Report an outage of two days from the state file of the daily job. Done when: one, two and three failed days, a success between them and a lost file give the results of rule 13. Cheaper substitute: an issue at the first failure. Cheaper substitute: three commands.
- [x] Name the sources of every guide of rule 16 in a comment at its head. Done when: a test with its own list from Git refuses a guide without sources and a source that does not exist, and all publication tests pass. Cheaper substitute: the guides in `docs/` alone.
- [x] Find a stale guide in `tools/guides.py`. Done when: a changed option, path, version and setting each name the guide and the source, a changed generated part does not, and `tools/guides.py reviewed <guide> <digest>` changes one line and refuses each case of rule 15. Cheaper substitute: the date of the last commit.
- [x] Check the commands and links in the guides in `tools/guides.py`. Done when: the commands of `docs/rebuild.md` and `docs/site.md` are all recognized, a broken twin of each form, a missing file, a missing heading and a dead link are named by file and line, an unreachable host gives exit 2, and nothing is run. Cheaper substitute: the links alone.
- [x] Read each stale guide against its source and correct it. Done when: `docs/reviews/01-pack/` names each guide with what was found and corrected, and `tools/guides.py check` exits 0 on main. Cheaper substitute: set all digests at once.
- [x] Run both checks in `.github/workflows/pack.yml`, and once a day in `.github/workflows/site-live.yml`. Done when: a planted changed row and a planted stale guide each make both runs red by themselves, the daily job opens one issue for rows and guides, updates it, and closes it after a recovery, and a clean page does not close it. Cheaper substitute: the daily job alone.
- [x] Tell `impossible/apps` where the rows are, and explain both tools in `docs/site.md`. Done when: the message is sent and the guide names each command and state. Cheaper substitute: the message alone.
- [x] Commit: `sync: rows of the family map, and guides that name their sources`

**Test checkpoint:** `python3 tools/family_rows.py check` and `python3 tools/guides.py check` exit 0, and `uv run --no-project --with-requirements tools/requirements.txt python -m unittest tests.test_family_rows tests.test_guides tests.test_nickel tests.test_calcium` passes.

> **Verified:** 2026-12-23 | §8 | 346f281092ec398a8368688c0c2cd83499cf997d
> **Review:** `docs/reviews/d01-t03-s8.json`

## Verification

- `https://fonts.impossibleos.co/` shows every family in the version of `system/manifest.json`.
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
