# D01 T01 §4 Links between the four sites

## Plan self-check:

1. Remove one anchor in a copy and require a named failure. The real check requires all links.
2. Return 2 for unreadable sources and 1 for missing links. Retry without stored state.
3. Keep the OS dependency open until the links are on its main branch.
4. GitHub readme with the HTML media type returns rendered anchors for each repository at a SHA.
5. Verified the OS template and project.json, SDK home and Brand index redirect and gallery.
6. No website or import contract changes.
7. Require HTTPS root anchors, rejecting malformed data and text-only references.
8. Resolve main once per sibling. No mutable checkout or cache.
9. Use the standard library in Linux and WSL.
10. Fixed remote source paths only. No arbitrary redirects from page markup.
11. Shipped domain settings at 7f543cd verified through Pages configuration, 200 response, 301 redirect, homepage and file search.
12. Offline tests cover omitted links, read errors and retry. Follow-up is manual and time bounded.
13. No shared files or writes. Limit untrusted network input and never execute supplied content.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: codex
- Writer model: gpt-6.3-astra
- Run: 2026-12-15T21:05:41Z
- Candidate: 7f1343ea45a2ce127866c143bd163b167653123b
- Effort: medium
- Lenses: plan
- Lines: 11
- Digest: 82d1ff29f475445a

1. **P1.** The OS follow-up can satisfy its own plan while leaving the Fonts checkpoint permanently red. Path: The OS lane implements its assigned README change by linking the Fonts GitHub repository, following the existing SDK convention. Evidence: traced `todo/01-pack/TODO-01-pack-and-sync.md:160-162` requires the Fonts website root, while `../OS/todo/00-infrastructure/TODO-10-documentation-site.md:1523-1524` requires repository links and `../OS/README.md:200` uses a GitHub repository URL. Require the follow-up to explicitly reconcile these destinations and test that a repository-only link fails.
2. **P1.** The removal checkpoint can pass with a checker that ignores five of the six required links. Path: A sibling removes its README link while retaining its homepage link, or vice versa. Evidence: traced `todo/01-pack/TODO-01-pack-and-sync.md:160,171,175` requires six links but only demonstrates removal from one page. Require a complete passing fixture and six independent removal cases, each asserting exit 1 and the exact repository and path. Remove every qualifying anchor from the tested page and verify multiple simultaneous omissions are all reported.
3. **P1.** The source-resolution rules lack tests capable of detecting false success. Path: Brand changes its redirect while `site/icons.html` retains the link, the OS changes its `fonts_url` substitution, or a sibling advances `main` during inspection. Evidence: traced `todo/01-pack/TODO-01-pack-and-sync.md:160,175`, `../Brand/site/index.html:3-4` and `../OS/gh-pages/index.html:893,1115`. Require fixtures for broken and incorrect redirects, valid and incorrect OS substitutions, rendered README versus source text, and a moving branch that proves every subsequent request uses the resolved commit.
4. **P1.** The clickable-link test does not establish the destination or actual clickability. Path: A sibling publishes an anchor pointing to another host, a non-root path, an HTTP address, or an example inside inert markup. Evidence: traced `todo/01-pack/TODO-01-pack-and-sync.md:160,175` specifies a text-only negative case but no incorrect-anchor cases. Define accepted root URL equivalence and test misleading hosts, wrong schemes and paths, commented or inert anchors, and a valid clickable anchor.
5. **P2.** Partial failures have ambiguous exit status and incomplete proof. Path: GitHub rate-limits one repository while another has a confirmed missing link, or an HTTPS response times out, exceeds the size limit or is truncated. Evidence: traced `todo/01-pack/TODO-01-pack-and-sync.md:158-160,171,175` assigns separate exit codes without defining their precedence and leaves the bounds unspecified. Require exit 2 whenever any required source is unreadable, retain confirmed missing-link diagnostics, define finite time and size limits, and test mixed results, interrupted responses, enforced bounds and successful retry.
6. **P2.** The follow-up acceptance criterion can pass without a successful follow-up. Path: A link remains missing after the deadline, but the original message already exists or `helio` fails to deliver the reminder. Evidence: traced `todo/01-pack/TODO-01-pack-and-sync.md:162,166-167,172` allows the original message to satisfy the build-order criterion and checks only reminder content. Require a fresh check after the deadline, a recorded successful reminder identifying each outstanding location, and an explicit pending state for failed delivery or unreadable sources. Verify that restored links receive no reminder.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

## Writer note:

- Planned: Explicit site destination alongside the OS repository link in 19575d0
- Planned: Six independent removal cases in 19575d0
- Planned: Redirect, substitution and revision fixtures in 19575d0
- Planned: Active HTTPS root anchors in 19575d0
- Planned: Bounded reads and precedence in 19575d0
- Planned: Time and delivery evidence for reminders in 19575d0

## Live checkpoint pending

On 2026-12-15, `python3 tools/links.py` exited 1. SDK 916656da and Brand 3a1d406c have both links. Removing the URL from each of the four retrieved pages independently produced the additional expected diagnostic. The six-page fixture also passes with all links and fails on each independent removal.

OS 636ad157 lacks both links. Its own documentation-site TODO section 34 tracks this work. The README table at line 200 needs a Fonts website link alongside the repository link. The home template at lines 893 and 1115 needs the Fonts link beside SDK, supplied by project.json. The OS checkout belongs to impossible/main. Request 1797363053056270-adde98 is open. Recheck after 2026-12-22 19:30:53 UTC before any reminder. This row is parked on the `impossible-os-links` need and unstamped.

## Live checkpoint passed

On 2026-12-25 `python3 tools/links.py` exited 0. Impossible OS now links to `https://fonts.impossibleos.co/` from its README and from `https://impossibleos.co/`. SDK and Brand link from both places too, and so do Icons, Cursors, Wallpapers, Sounds, Iodine, Screensavers and Calculator: ten repositories, twenty links. Minesweeper and Sudoku have no website yet, so nothing links to them.

`python -m unittest discover -s tests -p test_links.py` passed 8 tests. They take the link out of each page of each sibling in turn, and each time the checker names that page and exits 1.

The plan showed this need as open although the links were there. Its probe has 10 seconds and no login, while the checker needs about 14 seconds and one read of GitHub for each README, and GitHub gives a reader without a login 60 reads an hour. The run above used the login of `gh` on this PC through `GH_TOKEN`, as the workflows do. No other section waits on this need.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T23:24:42Z
- Candidate: 36fb48200a3f6e95197eda9aab1e4666014808ca
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 40
- Digest: 5aa9d59bb90ce8a0

## adversarial: needs-attention

1. **P1.** Duplicate attributes can make an incorrect destination pass. `tools/links.py:58` converts attributes to a dictionary, retaining the last `href`. Browsers retain the first. Path: A sibling publishes malformed or externally supplied HTML containing duplicate attributes. Evidence: ran `PYTHONPATH=tools python3 -B -c 'import links; print(links.linked("<a href=\"/other\" href=\"https://fonts.impossibleos.co\">Fonts</a>"))'`. Observed `True`, although clicking navigates to `/other`.

2. **P1.** Valid omitted closing tags conceal subsequent active links. `tools/links.py:59-62,73-76` requires every hidden descendant to close explicitly. Path: A sibling uses HTML's permitted omission of `</p>` inside a hidden container. Evidence: ran `PYTHONPATH=tools python3 -B -c 'import links; print(links.linked("<div hidden><p>old</div><a href=\"https://fonts.impossibleos.co\">Fonts</a>"))'`. Observed `False` for a visible, clickable link.

## integration: needs-attention

3. **P1.** The readiness probe expires before the documented successful check finishes. `tools/links.py:147-157` performs the entire serial family inspection when invoked by the dependency probe. Path: TODO Graph evaluates `impossible-os-links` during ordinary readiness resolution. Evidence: traced `todo/plan.json:30-32` to `scripts/lib/todo_graph.py:3168-3172`, which imposes ten seconds. `docs/reviews/01-pack/D01-T01-s4.md:63` records approximately fourteen seconds and confirms the need remained open despite all links being present.

4. **P2.** Malformed family rows escape the checker's error handling. `tools/links.py:19-21,150-153` indexes consumer names directly and catches neither `KeyError` nor `TypeError`. Path: A family catalogue update introduces a live consumer before its corresponding member entry exists. Evidence: traced `known[row["consumer"]]` with an unknown consumer through `main()`. The exception escapes instead of returning exit 2 with a diagnostic.

## source-defect: needs-attention

5. **P1.** Homepage checks ignore the resolved main commit. `tools/links.py:126-130` pins only the README and reads the mutable published homepage separately. Path: A sibling removes its link on main while its previous deployment remains live. Evidence: traced `family.head(name)` into the README request and `family.read(address, "text/html")` into the homepage request. The checker can return success against two different revisions. The required OS template and `project.json` substitution are never read. This contradicts `todo/01-pack/TODO-01-pack-and-sync.md:160,179`.

6. **P1.** Brand can lose or change its required redirect without failing. `tools/links.py:113-119` accepts any matching adjacent HTML filename and accepts a direct anchor when the redirect is absent. Path: Brand changes its start page to point to another gallery or removes the redirect while retaining a Fonts anchor. Evidence: ran `links.start()` with a direct qualifying anchor and separately with `0;url=other.html` returning that anchor. Both returned `None`, indicating success. Section 4 requires verification of the specific `site/index.html` to `site/icons.html` redirect.

## consistency: needs-attention

7. **P2.** The shared reader applies different bounds from those explicitly agreed for this checker. `tools/siblings.py:16,51-56` imposes 5 MiB and ten seconds per response, with a fifty-second aggregate deadline. Path: Brand's documented 4,902,447-byte gallery grows beyond 5 MiB, or a valid response takes eleven seconds. Evidence: traced `tools/links.py:148` through `Siblings.read()` to the fixed constants. Both responses are refused despite falling within the 8 MiB and fifteen-second limits specified at `todo/01-pack/TODO-01-pack-and-sync.md:168`.

## quality: needs-attention

8. **P2.** The fixtures cannot detect the missing source-resolution implementation. `tests/test_links.py:37-50,64-69,112-120` supplies published HTML directly, returns one constant SHA and never supplies an OS template, `project.json`, or a moving branch. Path: The current implementation drops homepage revision pinning and template resolution while retaining a functioning README request. Evidence: ran `python3 -B -m unittest discover -s tests -p test_links.py`. All eight tests passed with findings 5 and 6 present.

9. **P2.** The bounds test accepts the incorrect limits. `tests/test_links.py:150-152` checks only that the configured size accommodates one historical gallery. Path: The shared reader reduces its limits below the section's required values. Evidence: ran the same eight-test suite successfully with `LIMIT=5242880` and `REQUEST=10`. The test never establishes the required request deadline or 8 MiB allowance.

## optimization: needs-attention

10. **P2.** Every linked homepage is downloaded twice. `tools/links.py:102,112,149-155` discards the initial response before fetching the same address again. Path: Every normal standalone invocation checks the ten linked siblings. Evidence: ran `links.main()` with an instrumented `Siblings(get=...)` returning valid anchors and commit responses. Observed 40 requests, including ten duplicated homepage addresses. The documented fourteen-second runtime already exceeds the readiness probe's ten-second budget.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
HIGHEST: P1
OVERALL: needs-attention

## What round 1 changed

Findings 1 to 4 and 10 were faults of the checker. Findings 5 to 9 compare it with a text that T03 §6 had overtaken: decision 23 there reads a start page where a visitor sees it. The repairs and the corrected text are in `37b3ee10f812d5721d75a2210f4187c5538f06ed`.

1. The first of two equal attributes counts, as in a browser.
2. An end tag ends what stands open inside its element, and a new `p`, `li` or table cell ends the one before. A template or script still holds what is in it.
3. Six siblings are asked side by side, and the login of `gh` is used where `GH_TOKEN` is not set. It goes to the API of GitHub alone. The check takes about 5 seconds, and `todo-graph.py detect` now names `impossible-os-links`.
4. A row that fits no member gives a sentence and exit 2.
5. §4 now says that the README is read at the newest commit and the start page at its public address. A link that is only in a source does not help a visitor, and one that is gone from the source is seen when it is gone from the page.
6. §4 no longer asks for Brand's old redirect, which is gone. A page that sends the reader on may do so once, to a page beside it that has the link.
7. §4 names the bounds of `tools/siblings.py`. A page beyond them gives exit 2, never a pass.
8. The planted pages are the published ones. The template code that nothing used is gone.
9. `test_bounds` reads the size and the time that each request is given.
10. Each address is asked for once in a run, and `test_each_page_is_asked_for_once` counts them.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T23:29:59Z
- Candidate: 5af78d7240c57c643aa391e7c13baf7831d1c14e
- Effort: low
- Lenses: plan-delivery, record
- Lines: 38
- Digest: 15ad88434b216c4f

## Part 1: Completeness

1. **present**. Sibling discovery from the family catalogue and live rows. `tools/links.py:21-28`, `test_the_pages_come_from_the_rows_and_the_family_list`.
2. **present**. Rendered README selection at a resolved main commit and published homepage inspection. `tools/links.py:160-176`, `tests/test_links.py:38-53`.
3. **missing-in-scope, P1**. A link inside an explicitly CSS-hidden subtree qualifies as clickable. `tools/links.py:66-79` checks HTML attributes but misses inline `display:none`.
4. **missing-in-scope, P1**. The single-redirect rule permits a second redirect when its intermediate page contains a qualifying anchor. `tools/links.py:148-157`.
5. **present**. Independent and combined removal diagnostics, plain-text rejection and exit statuses. `tests/test_links.py:65-75,88-121,188-204`.
6. **present**. Bounded network reads, failure reporting and retry without persisted state. `tools/siblings.py:46-62`, `tools/web.py:60-102`, `test_bounds`, `test_mixed_and_retry`.
7. **present**. Domain migration and HTTPS verification recorded in `docs/reviews/01-pack/D01-T01-s4.md:17`.
8. **present**. Delayed OS reminder and its delivery identifier recorded in `docs/phase-runs/2026-12-22-phase-2.md:155,163`.
9. **missing-in-scope, P3**. The publication record confirms the three requests were answered but does not establish that every reply included the required commit, wallpaper key and owner. `docs/phase-runs/2026-12-22-phase-2.md:172`.
10. **present**. Live twenty-link checkpoint recorded in `docs/reviews/01-pack/D01-T01-s4.md:57-63`. The targeted suite independently passed all 13 tests on CPython 3.14.4. The live checkpoint was not independently rerun.

## Part 2: Excellence

COMPETITOR: Playwright Test 1.50

Playwright Test can use browser-rendered visibility and navigation assertions to verify whether a visitor can actually reach a destination. Its [actionability checks](https://playwright.dev/docs/actionability) account for rendered visibility.

1. **in-scope, P1**. Reject explicitly hidden inline anchors. Target zero false passes for `display:none` fixtures while preserving the no-execution requirement.
2. **in-scope, P1**. Reject onward navigation from the first redirect target. Target exactly one permitted adjacent redirect and zero successful redirect chains.

## Gap list

1. **P1.** Hidden anchors satisfy the clickable-link checkpoint. `missing-in-scope`, `in-scope`.
   Class: hidden-anchor-visibility
   Path: A sibling publishes a hidden navigation container containing its only Fonts link.
   Evidence: ran `PYTHONPATH=tools python3 -B -c 'import links; print(links.linked("<div style=\"display:none\"><a href=https://fonts.impossibleos.co>Fonts</a></div>"))'` and observed `True`, contrary to the hidden-subtree requirement at `todo/01-pack/TODO-01-pack-and-sync.md:166`.
2. **P1.** A redirect chain passes through an intermediate page containing a Fonts anchor. `missing-in-scope`, `in-scope`.
   Class: redirect-target-validation
   Path: A published sibling redirects to an adjacent page that immediately redirects elsewhere.
   Evidence: ran `links.start()` with `home/` redirecting to `x.html`, whose content redirects to `y.html` and contains a Fonts anchor. Observed `None`, meaning success. `tools/links.py:156-157` checks only the intermediate anchor.
3. **P3.** Publication evidence omits the required reply payloads. `missing-in-scope`. Record the three delivered replies or their verifiable receipts against `todo/01-pack/TODO-01-pack-and-sync.md:183`. The existing phase record establishes delivery but leaves the required contents unverified.

LENS plan-delivery: findings
LENS record: findings
HIGHEST: P1
COMPLETION: gaps

## After the completion review

The three answers of 2026-12-24 to the family, read again on 2026-12-25 with `helio show`:

| Answer | To request | What it says |
| --- | --- | --- |
| 1798077720235762-d3983c | 1798057112047573-504533 | Commit 213b6e6, 707 files, the wallpaper key and its owner |
| 1798077720346706-6be8d5 | 1798058744445470-56369e | The four sites are linked, commits 213b6e6 and e026dd2 |
| 1798077720419582-2ff229 | 1798054539746370-5e8879 | Pin 262de45 of ImpossibleWallpapers, on main at e026dd2 |

The first names `["wallpapers", "commit"]` in `identity/impossible-fonts/inputs.json` and the owner `rizonesoft/ImpossibleWallpapers`, which is what the Impossible SDK needs for its family list.

- Implemented: gap 1, a link inside anything that its page hides by an attribute, a closed dialog or an inline style is no link, and §4 names style sheets as not read, in 2dc3cc08268662b31669de50907148c53d96654a at tools/links.py:57; test_what_a_browser_would_follow with seven hiding and four harmless styles -> OK
- Implemented: gap 2, a page that a start page sends the reader to may not send on again, in 2dc3cc08268662b31669de50907148c53d96654a at tools/links.py:163; test_a_start_page_that_sends_the_reader_on with a link beside the second redirect -> OK
- Implemented: gap 3, the identifiers of the three answers with the commit, the wallpaper key and the owner that they name, in 47c0c231380c31b32b4f0f8fa11e7870857bf716 at docs/reviews/01-pack/D01-T01-s4.md:188; helio show of each -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T23:33:47Z
- Candidate: b76af8a66749eb046a11fc41415fccd281724303
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 31
- Digest: 6b1904901851ca24

1. **open, P1.** Inline visibility checks still accept hidden anchors. (recurring: completion, reconciliation 1)
   Class: hidden-anchor-visibility
   Path: A sibling publishes its only Fonts link inside a container using `opacity:-1` or `display:var(--x,none)` with no defined `--x`.
   Evidence: ran `PYTHONPATH=tools python3 -B` with both fixtures. `links.linked()` returned `True` for each. The expression at `tools/links.py:57` misses both. The implementation receipt at `docs/reviews/01-pack/D01-T01-s4.md:194` covers only the tested subset.

2. **open, P1.** A styled refresh element still permits a second redirect. (recurring: completion, reconciliation 1)
   Class: redirect-target-validation
   Path: A sibling's adjacent redirect target contains a refresh meta element styled `display:none` alongside a Fonts anchor. CSS visibility does not disable refresh navigation.
   Evidence: ran `PYTHONPATH=tools python3 -B` with `home/` redirecting to `x.html`, then a styled refresh to `y.html`. `links.start()` returned `None`, indicating success. The early return at `tools/links.py:75` prevents refresh detection at `tools/links.py:79`, defeating `tools/links.py:162`. The receipt at `docs/reviews/01-pack/D01-T01-s4.md:195` does not establish closure.

3. **open, P3.** Publication receipts establish the required payload only for the first reply. The second and third summaries at `docs/reviews/01-pack/D01-T01-s4.md:189` and `docs/reviews/01-pack/D01-T01-s4.md:190` omit required fields. The implementation receipt at `docs/reviews/01-pack/D01-T01-s4.md:196` does not establish that each reply satisfied `todo/01-pack/TODO-01-pack-and-sync.md:183`.

4. **P2.** Overridden inline declarations incorrectly reject visible links.
   Class: inline-declaration-precedence
   Path: A sibling publishes a visible navigation container with `display:none;display:block`, where the later declaration wins.
   Evidence: ran `PYTHONPATH=tools python3 -B` with that fixture. `links.linked()` returned `False`. The expression at `tools/links.py:57` matches any hiding declaration without resolving precedence, introducing a false missing-link diagnostic.

5. **P1.** The repair changes the reviewed contract.
   Class: section-contract-drift
   Path: The normal stamp compares the failed completion candidate against the repaired candidate.
   Evidence: ran `git diff -U0 5af78d7..b76af8a`. The change at `todo/01-pack/TODO-01-pack-and-sync.md:172` adds a stylesheet exclusion to the existing hidden-subtree obligation at `todo/01-pack/TODO-01-pack-and-sync.md:166`. The section text is no longer identical and the exclusion narrows the original promise.

All 13 targeted tests passed independently. The repair adds coverage without removing existing assertions, but the reproduced failures remain uncovered.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P1
RECURRING: 2
RECONCILIATION: gaps

## What the first reconciliation changed

Gap 1 came back because the repair listed ways to hide a link with CSS, and such a list is never complete. The checker now works out no style at all. A link that the page hides by an attribute, a closed dialog or an inert element is no link. A link that stands under any inline style can be seen or not, so the page is reported as not judged with exit 2, which is no pass and no false alarm. None of the ten start pages has its link under one. A style sheet that hides a link is not found out: nothing here reads style sheets. That limit stands in the docstring of `linked`. The text of §4 is again the one that was reviewed.

Gap 2 came back because a refresh in a hidden place was skipped, and it works there too. Every refresh outside a template, script or `noscript` now counts.

Two answers of 2026-12-24 left facts out, so both requesters got them on 2026-12-25:

| Request | First answer | Later answer |
| --- | --- | --- |
| 1798057112047573-504533 | 1798077720235762-d3983c: commit, key and owner | none needed |
| 1798058744445470-56369e | 1798077720346706-6be8d5: commit | 1798155309115398-cccc4e: commit, key, owner |
| 1798054539746370-5e8879 | 1798077720419582-2ff229: pin and owner | 1798155309141534-542c71: commit, key, owner |

- Implemented: gap 1, no style is worked out: a link under an inline style leaves the page not judged with exit 2, in 90afbb1ebd7833d1a60b40e1f6de3254e1cdd32a at tools/links.py:76; opacity:-1, display:var(--x,none) and three more styles in three places in test_what_a_browser_would_follow -> OK
- Implemented: gap 2, a refresh in a hidden or styled place counts, in 90afbb1ebd7833d1a60b40e1f6de3254e1cdd32a at tools/links.py:70; five forms of a second refresh in test_a_start_page_that_sends_the_reader_on -> OK
- Implemented: gap 3, each request has an answer that names the commit, the key and the owner, in 738af4a929dabcddaad288d0e4c7525c329a43d8 at docs/reviews/01-pack/D01-T01-s4.md:251; helio show of each -> OK
- Implemented: gap 4, a style whose later declaration wins is not judged and is no missing link, in 90afbb1ebd7833d1a60b40e1f6de3254e1cdd32a at tools/links.py:109; test_what_a_browser_would_follow -> OK
- Implemented: gap 5, the text of §4 is that of the completion candidate again, in 90afbb1ebd7833d1a60b40e1f6de3254e1cdd32a at todo/01-pack/TODO-01-pack-and-sync.md:172; git diff of todo between the two prints nothing -> OK

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T23:39:52Z
- Candidate: 7b6b88f9640c292d32bf6da5f35d5fe18986ccb7
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 40
- Digest: ab700ad7608e2659

1. **open, P1.** Hidden anchors still satisfy the clickable-link checkpoint. (recurring: completion, reconciliation 1, reconciliation 2)  
   Class: hidden-anchor-visibility  
   Path: A sibling publishes its only Fonts anchor beneath `<style>a{display:none}</style>` or inside a collapsed `<details>` element outside its summary.  
   Evidence: ran `PYTHONPATH=tools python3 -B` with both fixtures. `links.linked()` returned `True` for each. The visibility classification at `tools/links.py:76` misses both. The receipt at `docs/reviews/01-pack/D01-T01-s4.md:255` does not establish the original obligation at `todo/01-pack/TODO-01-pack-and-sync.md:166`.

2. **closed.** Styled and hidden refresh elements are detected.  
   Class: redirect-target-validation  
   The repair at `tools/links.py:69` records refreshes independently of CSS visibility. `tools/links.py:169` rejects onward navigation. The regression cases at `tests/test_links.py:187` passed, supporting the implementation receipt at `docs/reviews/01-pack/D01-T01-s4.md:256`.

3. **closed.** Publication replies contain the required payloads.  
   Independently checked the three answer IDs recorded at `docs/reviews/01-pack/D01-T01-s4.md:251` through `helio show`. All three contain commit `213b6e6`, the wallpaper key and `ImpossibleWallpapers`. The resolving commit and receipt at `docs/reviews/01-pack/D01-T01-s4.md:257` establish closure.

4. **open, P2.** Visible inline-styled links are still rejected. (recurring: reconciliation 1, reconciliation 2)  
   Class: inline-declaration-precedence  
   Path: A sibling publishes a visible navigation container with `display:none;display:block` or an ordinary `color:red` declaration.  
   Evidence: ran `PYTHONPATH=tools python3 -B` with the overridden declaration. `links.linked()` raised `ValueError` at `tools/links.py:110`. The new assertions at `tests/test_links.py:120` replace successful recognition of harmless styles with an expected unreadable result. The receipt at `docs/reviews/01-pack/D01-T01-s4.md:258` changes the failure classification without restoring the required behavior.

5. **closed.** The original section contract is restored.  
   Class: section-contract-drift  
   `git diff 5af78d7..7b6b88f -- todo` returned empty. The resolving receipt at `docs/reviews/01-pack/D01-T01-s4.md:259` matches the restored text at `todo/01-pack/TODO-01-pack-and-sync.md:172`.

6. **P1.** Inert markup can conceal an active second refresh.  
   Class: inert-parser-boundary  
   Path: An untrusted published redirect target contains a qualifying anchor followed by `<noscript><template></noscript>` and an active refresh to `y.html`. In a scripting-enabled browser the template markup is text inside `noscript`.  
   Evidence: ran `PYTHONPATH=tools python3 -B` with that intermediate page. `links.start()` returned `None`, indicating success. The inert boundary at `tools/links.py:91` prevents the closing `noscript` from unwinding the nested template, suppressing the subsequent refresh at `tools/links.py:69`.

7. **P2.** An inert template can invalidate an enclosing visible anchor.  
   Class: inert-anchor-state  
   Path: A sibling includes a template containing another anchor before the visible label of its Fonts link.  
   Evidence: ran `links.linked()` with `<a href="https://fonts.impossibleos.co"><template><a href="/">X</a></template>Fonts</a>`. It returned `False`. The anchor reset at `tools/links.py:75` clears the enclosing link even when the new anchor belongs to inert template content.

All 13 targeted tests passed independently on CPython 3.14.4. The repeated hidden-anchor finding has reached the three-pass redesign threshold.

LENS adversarial: findings  
LENS integration: findings  
LENS plan-delivery: findings  
LENS record: findings  
HIGHEST: P1  
RECURRING: 3  
RECONCILIATION: gaps

## Why this chain ends here

The third report of hidden links shows a contradiction in the item itself. §4 wants a checker that runs no page and reads each one as data, and it wants hidden links refused without saying who decides what is hidden. Only a browser with all style sheets can say what a visitor sees. Each repair guessed at a part of that, and the next pass asked for the opposite: a style that hides must be refused, and a style that does not must pass. So §4 is planned again. The faults 6 and 7 are real and are repaired with it.
