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

```bash
set -eu
mkdir -p build
work=$(mktemp -d "$PWD/build/molybdenum.XXXXXXXX")
family=families/molybdenum
recipe() { uv run --no-project --python 3.13 --with-requirements tools/requirements-build.txt python -I "$@"; }
recipe "$family/source/build_molybdenum.py" "$work/raw.ttf" "$work/mapping.csv"
recipe -m ttfautohint --symbol --no-info --windows-compatibility "$work/raw.ttf" "$work/hinted.ttf"
recipe "$family/source/finish.py" "$work/hinted.ttf" "$family/fonts/ttf/Molybdenum-Regular.ttf" "$family/fonts/woff2/Molybdenum-Regular.woff2"
recipe "$family/source/make_docs.py" molybdenum "$family/fonts/ttf/Molybdenum-Regular.ttf" "$work/mapping.csv" "$family"
recipe "$family/source/sheet_molyb.py" "$family/fonts/ttf/Molybdenum-Regular.ttf" "$family/samples/molybdenum-controls.png"
cp -R "$family/specimen/f" "$work/ui"
recipe "$family/source/gen_specimen.py" molybdenum "$family" "$work/ui"
recipe "$family/source/sheet.py" "$family/fonts/ttf/Molybdenum-Regular.ttf" "$work/review"
cp "$family/samples/molybdenum-controls.png" "$family/docs/checks/review/molybdenum-controls.png"
cp "$work/review-grid.png" "$family/docs/checks/review/molybdenum-slots.png"
```

Inspect the sheets in `$work` and the local `families/molybdenum/specimen/index.html` at 9 to 16 pixels and large. Compare the layers and check for clipping. Inspect the regenerated controls and samples in `families/molybdenum/samples/`. The [family build notes](families/molybdenum/source/README.md) explain the source files.

```bash
check_fonts() { uv run --no-project --with-requirements tools/requirements.txt python "$@"; }
check_fonts -m playwright install --only-shell chromium
command -p python3 -I tools/rebuild.py molybdenum
check_fonts tools/site.py build
check_fonts tools/pack.py build
check_fonts tools/site.py check
check_fonts tools/pack.py check
```

The comparison in `tools/rebuild.py` works in disposable `build/rebuild/molybdenum/`. Expect `equal`. It never replaces the family files. If it reports a difference, check the build source, dependencies and outputs before continuing. Inspect the generated `site/molybdenum/` page alongside the local specimen. Never edit `system/` by hand.

Before running the suite, [review the publication numbers](docs/rebuild.md#reviewing-publication-numbers). Compare the source and regenerated pages with the new font version and verify any changed counts against their measurements. A version bump changes the recorded paragraphs for the specimen generator, site index and fontconfig substitution file. Use the inventory command in the linked instructions and update only the entries you verified in `tests/publication_numbers.json`.

## What goes in the pull request?

Run `uv run --no-project --with-requirements tools/requirements.txt python -m unittest discover -s tests` in the checkout. Include the source, tests, version and documentation, generated family files, specimens and pack. Review the diff for unrelated changes. Explain the visual result and any checks that need a maintainer. A change to a recorded reference needs evidence for the new result.
