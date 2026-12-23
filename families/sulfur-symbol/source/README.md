<!-- guide: sources="pack/families.json#families.sulfur-symbol pack/bases.json#sulfur-symbol families/sulfur-symbol/source/build_sulfur.py families/sulfur-symbol/source/finish.py" digest=360670fe9826824c68f1b20dbcc458b7 reviewed=2026-12-23 -->
# Building Sulfur Symbol

The open inputs come from STIX Two Math 2.12 from @expo-google-fonts/stix-two-math 0.4.0. Use the public Adobe slot widths, apply the selected Windows line spacing, build the symbol and Mac character maps, then hint with ttfautohint. The [base catalogue](../../../pack/bases.json) records the URLs, versions and required SHA-256 digests.

Use WSL with bubblewrap, uv installed in ~/.local/bin and Python 3.13 available to uv. On the licensed Windows host follow [private measurements](../../../docs/private-metrics.md) from the repository root. Configure the private directory and run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py`. Select its private digest with IMPOSSIBLE_METRICS. Remeasure if stale. Never publish the selection or the record.

Run `command -p python3 -I tools/rebuild.py sulfur-symbol` from the repository root. The isolated build writes build/rebuild/sulfur-symbol/fonts and compares every file with the published family. Expect `sulfur-symbol: equal` and exit 0. A standalone run took about 3 seconds with local or cached inputs. See [rebuild checks](../../../docs/rebuild.md) for comparison and retry.

To regenerate the page from families/sulfur-symbol, run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/gen_specimen.py sulfur . ../tungsten-dings/specimen/f`. Refresh the specimen web fonts from fonts/woff2 before running tools/site.py build from the repository root.

- `symbol-slots.csv`: Symbol's 189 slots, the Adobe glyph name, the Unicode character each stands for and the
  width in 1/1000 em. Slots, names and widths are from Adobe's Core 14 `Symbol.afm` (as shipped in the pdfkit npm
  package), which Adobe allows to be copied; the Unicode column follows Adobe's glyph list.

## Files

- `build_sulfur.py`: places each STIX glyph in its slot at the Adobe width, fits glyphs into the line, builds the
  bracket, integral, radical and arrow pieces and the circled ® © ™, and writes the symbol character maps.
- `finish.py`: sets the hinted-font flag and writes the WOFF2.
- `sheet.py`: review sheets (all slots, stacked pieces, text sizes).
- `make_docs.py`: mapping tables in `docs/` and the samples in `samples/`.
- `gen_specimen.py`: the specimen page.
