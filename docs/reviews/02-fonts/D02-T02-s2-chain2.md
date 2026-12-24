# D02 T02 §2 Greek and Cyrillic in Calcium

The first chain is kept as `D02-T02-s2-chain1.md`. It ended complete on a commit whose Pack was red in one fixture, and the kit has no pass after a complete one. This chain reviews the section as it stands on main.

## Plan self-check:

1. A missing measurement keeps the selection for a retry, a damaged donor stops the build, and the four fonts of v2.017 fail on coverage with the same assertions.
2. `tools/calcium.py` publishes from a checked stage and recovers from its journal. `tests/test_calcium.py` stops it, fills the disk and edits a file in between.
3. Every published file is read back against `docs/reviews/02-fonts/calcium/publication.json`, and an isolated rebuild must equal the fonts.
4. The reviewer, GitHub Pack and the Windows desktop were all used on 2026-12-23.
5. Read on 2026-12-23: `families/calcium/source/build_calcium_1100.py`, `families/calcium/docs/README.md`, `tools/calcium.py`, `tests/test_calcium.py`, `tests/fixtures/calcium` and the four sheets under `docs/reviews/02-fonts/calcium/` exist.
6. The names, substitution, 624 older mappings and their widths stay as in 1.100, so a document that uses Cambria does not move.
7. A letter without its glyph, a shifted accent, a wrong script flag, a width that is one unit off and a missing fixture are each refused.
8. One publisher writes at a time, under the lock of the pack.
9. The recipes run on Linux and WSL with pinned Python 3.13. Only the comparison with Cambria needs the licensed Windows.
10. No measured width, identifier or outline of a Windows font is written into the repository or a log.
11. Every item names a path, one outcome and a cheaper substitute.
12. No font byte changes in this chain. A finding that needs one goes through the stage and the publisher again.
13. The threat model names the host, the runtime, the licensed reader, the donors, the writers and the recovery.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-23T19:16:50Z
- Candidate: d388b7c9258aab71f13040fed38b2ca0d9d8d0bb
- Effort: medium
- Lenses: plan
- Lines: 9
- Digest: 95ed1d8a6e9e8b81

1. **P1.** The licensed evidence does not establish a complete rebuild of the reviewed candidate. Path: A subsequent family, recipe or measurement-reader change leaves all eight Calcium files unchanged while invalidating the earlier 35-family result. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:104,125-126,133,142`, `.github/workflows/pack.yml:114` and `tests/rebuild_serif.py:42-71`. GitHub exercises synthetic measurements. The eight digests cannot establish pack-wide equality. Require evidence tied to the complete reviewed build inputs and outputs, or repeat the licensed audit and rebuild on the candidate.
2. **P2.** The retirement checkpoint can succeed without rebuilding anything. Path: The December 23 verification has already retired the selection when this section repeats the command. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:120,126` and `tools/rebuild.py:906-915`. Require 35 equal results and `verified selection retired`. Reject `selection already absent, synced directory, no rebuild` as proof and specify fresh measurement and retry when needed.
3. **P2.** The threat model excludes required measurement consumers and legitimate Windows inputs. Path: The licensed WSL audit and isolated recipes consume private numeric records, and Windows can maintain hard-linked installed reference fonts. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:107,137`, `docs/private-metrics.md:4-8,16-18` and `tools/widths.py:472`. Distinguish restricted access to original font files from authorized private measurement consumption. Preserve the narrowly documented Windows hard-link exception and require rejection elsewhere.
4. **P2.** The release trigger confuses an outstanding OS adoption with an unpublished pack. Path: The OS remains behind after a release while its lane awaits adoption. Evidence: traced `todo/02-fonts/TODO-02-document-fonts.md:121,133`, `AGENTS.md:16` and `tools/os_sync.py:67-77,144-158`. `behind` compares pack trees and does not establish whether the candidate tree already has a release. Require checking existing release identity before creating another tag, distinguishing pending adoption from a genuinely unpublished pack, and verifying the resulting tag and notification.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## What was adopted

All four gaps were right. They are rules 9 and 11 of the section and its threat model.

- Planned: gap 1 in ed8760da0b4404daa4f30ad8639414121189a212
- Planned: gap 2 in ed8760da0b4404daa4f30ad8639414121189a212
- Planned: gap 3 in ed8760da0b4404daa4f30ad8639414121189a212
- Planned: gap 4 in ed8760da0b4404daa4f30ad8639414121189a212

## What was built

Calcium 1.102 and Germanium 1.104. `families/calcium/source/alphabets.py`, which both families use, now keeps the donor's own bearings. A letter is made narrower only when its advance asks for it, and never because its tail reaches past that advance. A regional form that would need less than 0.75 of its width is left out. That is one form: the upright Bulgarian т.

The twelve static fonts were compared with the released ones, glyph by glyph. Only Greek, Cyrillic, their punctuation and the Bulgarian forms changed. No advance, character map or line metric changed. Each upright font has one glyph less, the squeezed Bulgarian т.

## What the sheets show

All twelve sheets were looked at on 2026-12-24, large and at 9 to 16 px.

- Calcium Regular and Bold: Greek and Cyrillic have an even rhythm, and the accents stand clear of the letters. In Bulgarian text т has its plain form.
- Calcium Italic and Bold Italic: the tails of р, у and б reach under their neighbours, and no gap is left inside a word such as "Доброе утро, работы". The Serbian and Macedonian forms are there, with their overbar.
- Germanium Regular, Medium, SemiBold and Bold: the same even rhythm in each weight, and nothing is clipped.
- Germanium Italic, Medium Italic, SemiBold Italic and Bold Italic: the same as the italics of Calcium, and no letters collide.
- One thing is wrong that this section did not cause. In Germanium Regular the π is heavier than its neighbours, and the μ has a tail of another design. Both are Gelasio's own drawings, which section 8 kept. They get a section of their own.
