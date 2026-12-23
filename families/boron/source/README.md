<!-- guide: sources="pack/families.json#families.boron pack/bases.json#boron families/boron/source/build_tg.py families/boron/source/respace.py families/boron/source/tgbuild.py" digest=80b107cdae1d75935249cbdc0542e19b8edbca50 reviewed=2026-12-23 -->
# Building Boron

The open base is TeX Gyre Bonum. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. Preserve the line height while shifting the Windows line box down for Regular and Bold to protect descenders.

The Cyrillic letters come from the four URW Bookman files in base/. The recipe borrows families/platinum/source/cyrillic_urw.py to fit them after the respacing and before hinting. A letter whose cell differs from its natural width is scaled across, and its upright strokes then get their own weight back.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py boron` from the repository root. A standalone run took about 13 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/boron/fonts. Expect `boron: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/boron, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/make_specimen.py boron fonts/ttf/Boron-Regular.ttf specimen source/specimen_config.py` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
