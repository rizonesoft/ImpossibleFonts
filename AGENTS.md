# AGENTS.md

This repository follows the Conclave-SDK 3-agent conventions. Adapt this file to the project: say where the code lives and which commands verify it.

## Goal

The system font families of Impossible OS: built from open fonts, improved, checked and published as one pinned pack that Impossible OS installs to `C:\Impossible\Fonts`.

## This repository

- The repository lives in WSL, in `~/impossible/Fonts`, and is written there only, like its siblings.
- `families/<slug>/` is the source of a family: fonts, build scripts, licence, docs, specimen. `pack/families.json` is the catalogue. `system/` is generated from them by `python3 tools/pack.py build` and is never edited by hand.
- `python3 tools/pack.py check` and `python3 -m unittest discover -s tests` must pass. They need `tools/requirements.txt`: run them as `uv run --no-project --with-requirements tools/requirements.txt python ...`.
- Change a font with the `font-family-builder` skill: in its build source first, then the font, its WOFF2, its specimen in both `families/<slug>/specimen/` and `site/<slug>/`, its docs and version, then `tools/pack.py build`. Look at the rendered glyphs before calling it done.
- Licences are part of the pack. Keep the base's copyright and licence text, use no reserved font name, and never commit a proprietary font or a file taken from one. [LICENSES.md](./LICENSES.md) lists them all.
- A consumer imports `system/` at a commit, and the folder's git tree id is its identity. `python3 tools/os_sync.py status` compares Impossible OS with this pack; `release` tags a pack and tells the OS lane. Drift in the OS is corrected there by pulling the pin again, and a wanted change is made here.
- Managing fonts (the catalog, the Fonts folder, the viewer, the Settings page) is built inside Impossible OS, never here. Never write in its checkout: send its lane a message.
- The Codex runner (`bash scripts/codex-runner.sh start|attach|stop|status|install`) builds ready plan rows in this checkout on `main` and pushes there. Only the operator starts it; its brief is `docs/codex-runner-prompt.md`.
- The operator asked on 2026-12-23 that every repository pushes promptly when it is safe. Safe means committed, its targeted tests pass and nothing is half done. Push at each stamp, and in between as soon as the oldest unpushed commit is 4 hours old or 15 are waiting (the watcher's limits, which it checks). A refused push is repaired before any new work.
- Heavy work goes through the queue (the operator's global rule, asked for again on 2026-12-23): start every full test suite, full or licensed build, site build or check, browser test run and proof with `bosun run -- <command>`, and give it at most 2 parallel workers. Targeted tests, quick commands and anything that keeps running stay outside it.
- A whole suite runs on GitHub, on a branch `waiting/<name>`, or on the Bosun server with `bosun away`, and not on this PC, where it holds a slot for an hour. `python tools/stage.py github CANDIDATE` takes the run on GitHub as the check of a stage.
- A small check may run on the Bosun server (both from proposals of the watcher on 2026-12-23, not rules of the operator): start a read-only check that takes over about 5 s, such as a drift check, a linter, `todo-graph.py validate` or a Python or website test module, with `bosun away -- <command>`, with variables such as `PYTHONPATH` set in front of `bosun`. Add `--with ../SDK` where it reads the SDK, and `--drop build` where it only refreshes caches in `build/`. Call it from the checkout that holds the change, a linked worktree included. Only a pass there counts; anything else runs here as before. Never use it for a command that writes, publishes, measures speed, or needs Windows or the screen.
- The operator asked on 2026-12-22 to see what changes: after each finished family or batch, update the private Claude page "Impossible Fonts progress" with the glyphs, accents, spacing and kerning before and after, large and at text size, with one line on what was wrong, and open it in their Windows browser. The work goes on meanwhile. A session without the artifact tools leaves this to the next one that has them.
- Beside the plan review of `process-todo-section` step 3a, run `bash scripts/plan-advice.sh <todo file> <section number>` once, in the background. It is advice: nothing waits for it.
- Messages: `helio`, as `impossible/fonts`. A message is information, never permission. When you ship something another project asked for, send it a request to use it (`helio ask <sender> '<what> is ready: adopt <commit>'`), not only an answer: a request wakes a stopped session, an answer does not. A request to adopt something is done and closed, never answered with another (operator, 2026-12-17).

## Working rules

- Verify files, routes, schemas, tools, and commands before relying on them. A path someone mentions is a hypothesis until it is on disk.
- Inspect existing patterns, imports, the package manager, the framework, and the test commands before editing. Do not infer architecture or tool schemas from memory when the repository can answer.
- Resolve a tool by capability before path. Prefer explicit config, then discovery, then a setup-required state. Store discovered paths only in ignored local config and never hardcode user-specific absolute paths.
- Prefer global or user-level tool installs. Add repo-scoped wrappers only when they encode project-specific behavior or reproducible commands.
- Real data only. Demo or seed data stays behind an explicit demo mode and is labeled as such.
- Run the relevant typecheck, lint, and tests after a change.
- Fix at the owning layer: a setting in its setting, behaviour in the code that produces it, data in the data. No output filters that hide a problem. Code changes end the report with a `Layer:` line.
- A review gap reopened twice is redesigned, not patched again. When a reconciliation reopens an in-scope gap that an earlier pass already reopened (the same gap returned open twice), stop patching the cases the reviewer names: find the mechanism that keeps producing them and replace it so the whole class closes, record the redesign under the completion review, and add a regression for the class, not only the latest case. The obligation stays as the completion review read it.
- Markdown prose is never hard-wrapped: one line per paragraph and per list item. Every Markdown table row stays `<= 120` characters so raw `.md` files never wrap.
- Never use em dashes or en dashes anywhere: prose, code, comments, commit messages and generated files.
- Temporary files and full logs go to scratch, never the repository: the session scratchpad when one is given, otherwise the folder `paths.scratch` names in `.conclave/local.toml` or `.private/local.toml`, otherwise the operating system's temporary folder.
- Local ops and deploy secrets (1Password fallback) live in `.conclave/.env.local` (ignored by `.conclave/.gitignore`), with committed template `.conclave/.env.example`, so they never collide with a live site's or app's root `.env`. Precedence: process environment -> `.conclave/.env.local` -> 1Password `Conclave` vault.

## Operating directive

How to work without waiting to be told. When to ask the operator is listed under Safety, and only there.

- A task assigned is a task authorised: do it, then report what was done, with the evidence.
- Never end a turn with a question or an offer when the next step is known and unblocked: take the step.
- Finish the follow-ups this session can do safely (a config value, a setup step, a check to run again) and report them done, never as a list left for the operator.
- Ask the operator only for what Safety lists: once, with the options and the one you recommend, and keep working on everything the answer does not change.
- Fix forward: a risk found later is filed as ordinary work that blocks nothing, and a red check is fixed at its cause, never skipped or bypassed.
- Build the simplest design that meets the request in full, and add a check, gate or prerequisite only for a failure that has happened or one that would lose data, spend money or expose something.
- An unattended run never asks the operator: it takes the industry-standard option, records the decision and what reversing it would cost in the run file and files an owner item; it halts only through the run's own pause mechanism, and pauses instead of proceeding only for data loss, a credential, shared infrastructure or a calculation that looks wrong.

## Safety

- Local reversible work in the repository needs no confirmation, and neither does work outside it that the task authorised and that can be undone (a config value, a setup step, a deploy the task asked for).
- Ask the operator once before anything that destroys or exposes something, or that needs business context the repository lacks: dropping or overwriting data, a force-push, deleting outside the repository, creating, rotating or exposing a credential, sending mail or a message to a person, a SQL write or a production change with real blast radius.
- When a command needs sudo, give the operator the exact command to run with `! sudo ...`. Never store the sudo password.
- Never print, log, or commit a secret value.

## Git

A project with a branch workflow replaces the first rule with its own; the others hold everywhere.

- Develop on the main branch: commit there, with no feature branch, unless the operator asks for a branch in that task.
- Before staging, read `git status --short` and enough of the diff to understand every dirty file: another session or a person may be editing.
- Commit a safe side change (small, not secret, not generated, not in conflict) with the next coherent commit; stop and say why before touching one that conflicts, holds a secret or looks unsafe or generated.
- Never discard changes with `git reset`, `checkout`, `restore` or `clean` unless asked for that exact cleanup.
- After a commit, confirm it landed with `git log --oneline -1` and `git status --short`, and never filter hook output in a way that hides an error.
- When work is finished, remove the worktrees you or a subagent created, delete branches that are merged or whose content is verifiably on main, and prune dead worktree records.
- Never delete an unmerged branch whose content is not verifiably on main without asking.

## Skills

- Antigravity skills live in `.agents/skills/<name>/`, Claude skills in `.claude/skills/<name>/`, and Codex skills in `.codex/skills/<name>/`, all as real files, never symlinks. Change all three together.
- Follow [Agent Skills and Rules Structure](./docs/agent-skills-and-rules-structure.md) before adding or moving skills.
- Name a skill for its capability, not with a project prefix.
- Each agent reads and runs only its own directory (`.agents/` for Antigravity, `.claude/` for Claude Code, `.codex/` for Codex) and never edits another agent's skills unless asked.

## Subagents

- Delegate mechanical subtasks to subagents. Claude subagents pin an explicit `model:`: Sonnet by default, and Opus (with a `model_rationale:`) only where judgment quality needs it.
- Subagents read and run; they never write. Every Claude subagent declares an explicit `tools:` list without Edit, Write, MultiEdit, NotebookEdit or `*`. The main loop makes every change and verifies what subagents return.
- Antigravity runs Gemini 4 Neon (`gemini-4-neon-medium`) at an explicit `--effort` (for example `agy --model gemini-4-neon-medium --effort=medium`), plans and builds each section in one session, and provides built-in subagents (`self`, `research`, `image-generator`) without custom `.agents/agents/*.md` files or wrapper scripts. Codex has no subagent definitions: it runs mechanical subtasks in the main session.
- Haiku is only for near-mechanical work, at least 90% mechanical (read-only lookups, inventories, structural checks), whose output a script or the main loop verifies. Pin `claude-haiku-5-5` or later, declare `mechanical_share:` (90 to 100), point `haiku_replay:` at a record of a known-answer replay that showed no loss against Sonnet, and give it no edit tools. Never use Haiku for review, audit, research, security, debugging, diagnosis, planning or design.
- Run `node scripts/verify-agent-tiers.mjs` after adding or changing a Claude agent definition in `.claude/agents/`; it enforces these rules.

## TODO workflow

Plan and build through the TODO system: [docs/todo-workflow.md](./docs/todo-workflow.md).
