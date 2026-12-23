<!-- guide: sources="pack/families.json#families.platinum pack/bases.json#platinum families/platinum/source/build_platinum.py families/platinum/source/cyrillic_urw.py families/platinum/source/respace.py" digest=5f0b9611833eb1bbf056ef22884e22b20542e19b reviewed=2026-12-23 -->
# Building Platinum

The open base is TeX Gyre Pagella. The [input catalogue](../../../pack/bases.json) records each source, version and SHA-256 digest. Convert the four Pagella sources to TrueType, fit their metrics and hint the results.

The Cyrillic letters come from the four P052 files in base/. cyrillic_urw.py fits them after the respacing and before hinting. A letter whose cell differs from its natural width is scaled across, and its upright strokes then get their own weight back.

Use WSL with a licensed Windows installation, bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. From the repository root follow [private measurements](../../../docs/private-metrics.md) to configure the owner-only directory outside the checkout. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` and select its private digest with IMPOSSIBLE_METRICS. Keep the digest and snapshot private.

Run `command -p python3 -I tools/rebuild.py platinum` from the repository root. A standalone run took about 18 seconds with local or cached inputs. The launcher verifies the pins and private selection, runs offline after fetching the bases and compares every file in build/rebuild/platinum/fonts. Expect `platinum: equal` and exit 0. Remeasure a stale selection before retrying. See [rebuild checks](../../../docs/rebuild.md) for comparisons and recovery.

From families/platinum, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/make_specimen.py pl fonts/ttf/Platinum-Regular.ttf specimen` to regenerate the specimen from its local fonts. Use tools/site.py build from the repository root to refresh the published copy and web fonts.
