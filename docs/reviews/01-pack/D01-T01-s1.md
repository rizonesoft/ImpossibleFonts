# D01 T01 §1 Rebuild command and pinned bases

## Plan self-check:

1. Build from an empty directory, move one glyph point in a fixture and require a named difference and exit 1. Corrupt a cached byte separately.
2. Require named failures, atomic cache publication, process group teardown and a clean retry after an interrupted build.
3. Explicit empty lists distinguish original drawings from missing hashes. Molybdenum owns the first command here.
4. The source README supplies the three font commands. The caller has only fontTools, so the runner must invoke the pinned environment.
5. The catalogue has 35 entries and no build key. The source contains the drawing and finishing scripts. T02 supplies later commands.
6. The new build key is additive. tools/pack.py selects manifest fields explicitly. No installed fonts or existing pins change.
7. Reject invalid UTF-8, duplicate keys, missing slugs and malformed hashes before staging any input. Markdown is not parsed by the runner.
8. Use a nonblocking exclusive build lock and test a second invocation while held. Publish only verified complete downloads.
9. Linux and WSL support process groups and flock. Use argument vectors and test paths with spaces. Native Windows is outside this runner.
10. Validate paths before writes and reject linked ancestors and special files. Only staged outputs belong in the work directory.
11. Each action has a path, observable failure and substitute. The new catalogue recipe cites the family build instructions.
12. Test interrupted download, write failure, timeout and retry. The graph must validate and the generated plan must stay current.
13. The threat model covers CPython on Linux and WSL, concurrent runs, special objects, trusted scripts and untrusted remote and cached inputs.
