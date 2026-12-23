<!-- guide: sources="AGENTS.md .github/workflows/pack.yml tools/requirements.txt" digest=958d6322670d417e9e6961ac reviewed=2026-12-23 -->
# Contributing to Impossible Fonts

## Is a character wrong?

[Report a glyph](https://github.com/rizonesoft/ImpossibleFonts/issues/new?template=glyph.yml). Include the family and version, style, character or Unicode sequence, size and units, application and operating system. Explain what you saw, what you expected and how to reproduce it. A short text example is enough. A cropped picture helps if it is safe to share publicly.

For crashes or possible security problems use [private reporting](SECURITY.md). For community concerns see the [code of conduct](CODE_OF_CONDUCT.md).

## Can we distribute the change?

Find the target family in [LICENSES.md](LICENSES.md) and read its licence files. Contribute original drawings you have permission to distribute under those terms. For an imported drawing, identify the source, revision, licence and permission to modify and redistribute it. Keep all copyright and licence notices. Leave proprietary fonts, outlines copied from them and private measurements out of reports and patches.

- For SIL OFL families, keep the OFL and avoid any Reserved Font Name.
- For the GUST families, follow the naming request and update the family change record.
- For the Bitstream Vera and Arev families, follow the modified-name and distribution restrictions.
- For Argon Narrow, include the corresponding source and preserve the GPL font exception.
- For Iodine, keep the MIT notice with the drawing credits.

Tools, documentation, specimen pages, substitution rules and site code use GPL-3.0-only. Keep the licences of fonts embedded in those pages.

## How do I change a drawing?

Use Linux or WSL with uv. Ordinary pack checks support Python 3.12 or newer. Use Python 3.13 or 3.14 for the rebuild launcher, which selects Python 3.13 for the pinned recipes. Install bubblewrap for isolated builds. For a measured family, follow the [licensed Windows host instructions](docs/rebuild.md) or send the drawing change and ask a maintainer to rebuild it. The example below needs no Windows fonts.

Start in a clean copy. The generation commands replace the family outputs. Run the blocks in order from the repository root using Bash. For Molybdenum, change the drawing in [build_molybdenum.py](families/molybdenum/source/build_molybdenum.py). For example, the left scroll arrow is `arrowleft`, slot `3`. Keep its advance and verify the direction and alignment beside the right arrow.

For a changed font, advance its version in the unique identifier, version string and `head.fontRevision` in that source. Match it in `pack/families.json`, the family's `docs/README.md`, the Molybdenum text in `source/gen_specimen.py`, the family card and fontconfig example in `site/index.html` and the corresponding comment in `substitution/45-impossible-os-fonts.conf`. Document the drawing change and add a regression that fails with the old drawing.

Run the staged build with the repository's tracked files in place. It reads current working files, including your edits. It requires an up-to-date pack and site apart from the Molybdenum outputs.

```bash
set -eu
check_fonts() { uv run --no-project --with-requirements tools/requirements.txt python "$@"; }
check_fonts -m playwright install --only-shell chromium firefox webkit
python3 tools/molybdenum.py build
command -p python3 -I tools/rebuild.py molybdenum
check_fonts tools/site.py check
check_fonts tools/pack.py check
```

The publisher holds the checkout lock and runs the recipe in a disposable copy under `build/`. It runs `build_molybdenum.py`, ttfautohint and `finish.py` before regenerating the mapping, samples and specimen with `make_docs.py`, `sheet_molyb.py`, `sheet.py` and `gen_specimen.py`. It runs `tools/site.py build` and `tools/pack.py build` there, then checks both. It replaces only verified Molybdenum outputs and records both the prior and candidate bytes with their hashes in `build/molybdenum-recovery.json` until verification finishes.

If publication fails, release any file lock or free disk space. If the recovery file remains, run `python3 tools/molybdenum.py recover` before retrying the build. Recovery refuses to overwrite intervening edits. Preserve those edits separately and reconcile them with the recorded versions before retrying. Never commit or release a mixed set.

Inspect `families/molybdenum/docs/checks/review/molybdenum-controls.png`, `families/molybdenum/docs/checks/review/molybdenum-slots.png`, the samples and the local specimen at 9 to 16 pixels and large. Check the layers, clipping and both grip directions. On a licensed Windows host, run `python3 tools/windows_fonts.py molybdenum` from WSL to verify placement.

The comparison in `tools/rebuild.py` works in disposable `build/rebuild/molybdenum/`. Expect `equal`. It never replaces the family files. If it reports a difference, check the build source, dependencies and outputs before continuing. Inspect the generated `site/molybdenum/` page alongside the local specimen. Never edit `system/` by hand.

Before running the suite, [review the publication numbers](docs/rebuild.md#reviewing-publication-numbers). Compare the source and regenerated pages with the new font version and verify any changed counts against their measurements. A version bump changes the recorded paragraphs for the specimen generator, site index and fontconfig substitution file. Use the inventory command in the linked instructions and update only the entries you verified in `tests/publication_numbers.json`.

## What goes in the pull request?

Run `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` in the checkout. Include the source, tests, version and documentation, generated family files, specimens and pack. Review the diff for unrelated changes. Explain the visual result and any checks that need a maintainer. A change to a recorded reference needs evidence for the new result.
