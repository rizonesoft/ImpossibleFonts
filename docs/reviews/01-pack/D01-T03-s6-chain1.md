# D01 T03 §6 README, site and family links that repair themselves

## Plan self-check:

1. Each kind of drift has a planted fault: a stale number, a wrong family list, a silent sibling, a changed About box, and a changed, missing and extra live file. A fault that a machine may repair is repaired in the test, and one in prose must become an issue.
2. `tools/site.py check` ends with 1 for a stale generated part, and `tools/site_live.py` with 1 for a difference and 2 when it cannot read. A repair is undone by reverting one commit of generated parts.
3. The scheduled job reads the live copy back after it publishes, so a publication that did not arrive stays red.
4. GitHub Pages, `gh`, `actions/deploy-pages` and the schedule trigger are in use in this account today: `.github/workflows/pages.yml` here, and `site-live.yml` in Impossible OS and Impossible SDK.
5. The paths were read on 2026-12-22: `README.md`, `site/index.html`, `tools/site.py`, `tools/links.py`, `tests/test_links.py`, `tools/site/audit.mjs`, `docs/site.md` and `.github/workflows/pages.yml` exist. `site/family.json`, `pack/about.json`, `tools/site_live.py`, `tests/test_site_live.py` and `.github/workflows/site-live.yml` are new.
6. No file changes its form. Generated parts of `README.md` and `site/index.html` gain markers, and the text around them stays.
7. An empty, doubled, too long or unknown field in the family list, an address outside HTTPS and text with markup are refused.
8. The job has one concurrency group, and `tools/site.py build` keeps its lock. A second run finds nothing to do.
9. The check runs on Linux and WSL with CPython 3.13 and 3.14. The repair runs on GitHub only.
10. The new tools use the standard library and the readers that refuse links and special files.
11. Every item names one outcome, a path, a Done when and a cheaper substitute.
12. After an interrupted publication, a refused push or an offline sibling the last good copy stays, and the next run starts anew.
13. The threat model names the platforms, the reader, the writer, the untrusted text and the rights of the job.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-22T20:47:06Z
- Candidate: 744c5b95949dc1e5b0172ed597902ef1f4e2541e
- Effort: medium
- Lenses: plan
- Lines: 24
- Digest: 20e2070307c9e93b

1. **P1.** The live checker cannot discover extra files or prove the correct deployment is live. §6 lines 298, 304, 306 and 312. Path: A deployment leaves an obsolete file online, or the previous deployment remains live after a failed publication. Evidence: traced `.github/workflows/pages.yml:42-48` and `TODO-03-site-and-releases.md:304`. The workflow uploads `site/` without a published inventory. Comparing expected URLs with the deployed commit can pass against an entirely outdated deployment. Add an authoritative deployment inventory, identify the intended commit independently, check the deployed identity against it and test obsolete files, stale deployments, missing files, changed bytes and unreadable responses.

2. **P1.** The repair workflow has no reliable publication sequence. §6 lines 292, 298 and 306-307. Path: The scheduled job pushes repaired files using `GITHUB_TOKEN`, or an ordinary main-branch publication overlaps the repair. Evidence: traced `.github/workflows/pages.yml:4-18,20-27`. The existing publisher relies on push or manual dispatch and uses the `pages` concurrency group. [GitHub suppresses ordinary workflow triggers from repository-token pushes](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow). Specify explicit publication of the accepted repair commit, coordination with the existing publisher, completion and propagation checks, and recovery from interrupted publication. Test that a refused push never publishes rejected bytes and an older run cannot overwrite a newer deployment.

3. **P1.** The threat model does not prevent hostile family records from directing privileged requests or publishing deceptive links. §6 lines 283-284, 292, 303 and 307. Path: A compromised public family list supplies an attacker-controlled address, a redirect, a private network destination or a misleading repository identity. Evidence: traced `TODO-03-site-and-releases.md:283-284,292,303`. Field validation and escaping alone do not establish which destinations belong to the family. Define trusted repository and hostname boundaries, reject unsafe destinations and redirects, keep authenticated GitHub requests separate from public fetches, and test hostile records through both Markdown and HTML generation.

4. **P1.** Generated-region repair can overwrite handwritten content or accept an incomplete repair. §6 lines 282, 285, 292 and 302-307. Path: A contributor removes, duplicates or misplaces a marker, or the disk fills between README and site writes. Evidence: traced `tools/site.py:343-359,382-390`. Existing publication replaces individual files sequentially. Restricting commits to generated file paths does not protect the prose inside those files. Require unambiguous marker validation, preservation of all bytes outside owned regions, complete staging and validation before publication, and recovery after partial writes. Test malformed markers, disk-full failures, interruption and successful reruns with unchanged prose and source fonts.

5. **P1.** Sibling eligibility and outage recovery have no persistent state contract. §6 lines 283-284, 303 and 307. Path: A previously linked program stops responding across successive scheduled runs, or the SDK list becomes unavailable after a successful refresh. Evidence: traced `TODO-03-site-and-releases.md:283-284,303,307`. Line 303 excludes silent members while line 284 retains existing links. No step implements the SDK switch, durable last-good list, previous eligibility, first failure time or recovery reset. Define their storage and read-back, distinguish unpublished members from temporarily unreachable members, and test fresh-run recovery before and after 24 hours, including the Iodine card and guide.

6. **P1.** The About repair lacks its source of truth and required write capability. §6 lines 289, 292, 296 and 305-306. Path: The scheduled job encounters a changed homepage, description or topic. Evidence: ran `git ls-tree 744c5b95949dc1e5b0172ed597902ef1f4e2541e pack/about.json` and received no entry. The only TODO reference is line 305. [GitHub requires repository Administration write permission to update repository metadata](https://docs.github.com/en/rest/repos/repos#update-a-repository). Add creation and validation of `pack/about.json`, a repository-scoped authorization mechanism, explicit refusal handling and independent read-back tests for all three fields. Changing the description alone cannot prove the other repairs.

7. **P1.** The number generator conflicts with the existing build contract and lacks independent correctness checks. §6 lines 282, 296, 302 and 307. Path: A font version or coverage figure changes during a normal release. Evidence: traced `tools/site.py:185-192,210-213,230` and `tests/test_site.py:283-291`. The current builder refuses stale versions before generation, and its regression test requires them to remain untouched. Specify generation before validation, distinguish generated version labels from authoritative version data, and update the conflicting test while retaining rejection of invalid source data. Define the source and counting rules for every metric and independently verify each generated value, including coverage denominators and size units. One changed number does not prove all six categories.

8. **P2.** Unrepairable prose drift has no detector or issue lifecycle. §6 lines 285, 301, 306-307. Path: A guide contains an outdated claim, or consecutive scheduled runs encounter the same unresolved fault. Evidence: traced `TODO-03-site-and-releases.md:301,306,373,393-395`. The initial manual audit cannot detect subsequent changes. §8 owns later guide-source checks, but §6 already requires reporting planted prose faults. Define which prose faults §6 detects, how it identifies their file and line, and how it safely creates, updates and resolves one issue without consuming untrusted issue text. Test repeated runs, recovery and issue-write refusal.

9. **P2.** The Brand checker change targets an address that the checker does not contain. §6 line 300. Path: The maintainer updates the public Brand domain and expects the existing reciprocal-link checker to verify it. Evidence: traced `tools/links.py:14-18,118-125,139-156,165-169`. It reads commit-pinned GitHub source and checks a relative redirect to `icons.html`. It does not fetch the old public domain. Specify whether to retain that source check and add a separate public endpoint check, with a regression proving both intended behaviours.

10. **P2.** The checkpoint can pass without exercising the scheduled repair. §6 lines 304-308 and 312. Path: Local generation and the current live site are healthy while the workflow has an incorrect schedule, permissions, concurrency configuration or repair invocation. Evidence: traced `TODO-03-site-and-releases.md:307,312` and `.github/workflows/pages.yml:35-48`. The checkpoint runs two checkers and a unit-test module whose required cases omit the workflow execution and most publication failures. Require a test of the actual workflow entry point and its configuration, including a clean no-op run, successful repair and read-back, exit codes 1 and 2, concurrent execution and recovery on the next run.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## What was adopted

All ten gaps were right, and the section was rewritten under "Corrected 2026-12-22 after the plan review". Five decisions came with it, each with what reversing it costs:

1. The family list stays a hand-written file of this repository, so no foreign text enters a page. Reversing it is one address, which §8 plans.
2. The site carries `files.json` with its commit and digests. Reversing it is one step in `pages.yml`.
3. Only `pages.yml` publishes. The repair commits, pushes and starts it. Reversing it needs a second publisher and a shared lock.
4. The job reports a wrong About box and does not repair it, because GitHub asks for administration rights, and no new credential is made. A login of the operator's account repairs it with one command.
5. Prose that is no longer true is found by §8, which gives each guide its sources.

Where each gap went: 1, the artifact carries files.json with commit and digests, and an old deployment and an obsolete file fail; 2, one order of repair, one publisher, and a refused push that ends before anything is published; 3, a hand-written family list with patterns for repository and address, no redirect and no token; 4, markers that are refused when broken, whole files and a rerun after an interruption; 5, a member has a persistent linked field, and a silent one is reported and keeps its link; 6, pack/about.json, detection by the job and repair with the operator's login; 7, one owner of each fact, versions refused as today, and a second count of each fact in the test; 8, one issue with a fixed title, opened, updated and closed, with a named list of faults; 9, the source check of Brand stays, and a separate check asks each public address; 10, the test runs the repair command itself, and a run on main proves the workflow.

- Planned: gap 1 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 2 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 3 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 4 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 5 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 6 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 7 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 8 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 9 in c35011c7e56211f1678a08771b719aca0c571c8c
- Planned: gap 10 in c35011c7e56211f1678a08771b719aca0c571c8c

## What was built

- Implemented: gap 1, each publication carries `files.json` with its commit and digests, and an older, obsolete, missing or changed file is named, in e002615bc745413cfab09c0162803347a585e165 at tools/site_live.py:125; `test_compare` -> OK
- Implemented: gap 2, the repair commits, starts the publication itself, waits for it and reads the site back, in 4916260768bae16462ceca5e6e0603415a243384 at tools/site_live.py:252; `test_stale_number` and `test_publication_under_way` -> OK
- Implemented: gap 3, a member is a name, a repository of the owner and an address on one host, and nothing follows a redirect, in 4916260768bae16462ceca5e6e0603415a243384 at tools/facts.py:39; `test_hostile_members` and `test_addresses` -> OK
- Implemented: gap 4, a broken marker is refused before anything is written, and each file is replaced as a whole, in 4916260768bae16462ceca5e6e0603415a243384 at tools/facts.py:82; `test_broken_markers` and `test_put_keeps_the_old_file` -> OK
- Implemented: gap 5, the state of each link is the field `linked` of `site/family.json`, which one silent answer does not change, in 4916260768bae16462ceca5e6e0603415a243384 at tools/site_live.py:175; `test_members` -> OK
- Implemented: gap 6, `pack/about.json` is the source of the About box, which the owner repairs with a command, because the job has no right to it, in 4916260768bae16462ceca5e6e0603415a243384 at tools/site_live.py:159; `test_about` -> OK, and the live box has no differences
- Implemented: gap 7, the pages are generated before the check compares them, and a second count in the test agrees, in 4916260768bae16462ceca5e6e0603415a243384 at tools/facts.py:63; `test_numbers_counted_again` -> OK
- Implemented: gap 8, a fault that the job cannot repair opens one issue, which a clean run closes, in 4916260768bae16462ceca5e6e0603415a243384 at tools/site_live.py:226; `test_failed_publication_and_the_issue` -> OK
- Implemented: gap 9, Brand is read by its source at a commit, and each public address is asked for by itself, in 4916260768bae16462ceca5e6e0603415a243384 at tools/links.py:133; `python -m unittest tests.test_links` -> OK
- Implemented: gap 10, the job itself ran on main and repaired a planted number, in 4916260768bae16462ceca5e6e0603415a243384 at .github/workflows/site-live.yml:4; GitHub run 51202489399 -> success

The live proof of 2026-12-23: a commit put the number 99 in `README.md` and `site/index.html`. The job was started by hand. It found both, restored them in one commit, published the site and read it back. Afterwards `tools/site_live.py` and `tools/site_live.py about` both print "no differences". The first comparison had found a fault of its own: Pages leaves hidden files out, so `.nojekyll` is no longer expected there.

## Done-when check:

- Candidate: d7a1a35ee57123a3d630c7399f27a275be75bf2c
1. [PASS] The address of Brand -> no published file names the old one, and tests.test_links passes
2. [PASS] The documents read -> docs/reviews/01-pack/documents/README.md lists each file with its faults, all corrected
3. [PASS] Generated parts -> `test_every_stale_part_is_made_anew` and `test_numbers_counted_again` pass
4. [PASS] Broken markers -> `test_broken_markers`, `test_the_rest_stays` and `test_put_keeps_the_old_file` pass
5. [PASS] Family links -> `test_family_links` passes, and four programs are linked
6. [PASS] Hostile records -> `test_hostile_members` passes
7. [PASS] `files.json` -> the live site names its commit and each digest
8. [PASS] The comparison -> `test_compare` passes, and the live site has no differences
9. [PASS] The About box -> `test_about` passes, and the live box has no differences
10. [PASS] The repair -> the fourteen repair tests of tests/test_site_live.py pass
11. [PASS] The issue -> `test_failed_publication_and_the_issue` and `test_refused_issue` pass
12. [PASS] The scheduled job -> `test_scheduled_job` passes, and GitHub run 51202489399 ended green after the planted number
13. [PASS] The pictures -> eight of the site and the README on GitHub in docs/reviews/01-pack/documents, and the audit passed in Site run 51203957957
14. [PASS] The guide -> docs/site.md names each command, what the job may change and how to stop it
15. [PASS] Commit -> 4916260
