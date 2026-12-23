<!-- guide: sources="pack/families.json#families.bismuth pack/bases.json#bismuth families/bismuth/source/build_bismuth.py families/bismuth/source/finish_otb.py" digest=f4f046e230076a2c43c139415b034e91 reviewed=2026-12-23 -->
# Building Bismuth 1.002

Use Linux x86-64 with bubblewrap, uv in ~/.local/bin, Python 3.13 available to uv and bdftopcf 1.1 from xfonts-utils in /usr/bin. Check with `bdftopcf -version`. No private selection is required. From the repository root run the following.

~~~sh
command -p python3 -I tools/rebuild.py bismuth
uv run --no-project --with-requirements tools/requirements-build.txt python -I families/bismuth/source/verify_bismuth.py build/rebuild/bismuth
~~~

Expect `bismuth: equal` followed by zero verification failures. A warm build takes about six seconds. The first run downloads the 59 MB FontForge 20251009 AppImage. The [launcher](../../../docs/rebuild.md) verifies and extracts it without FUSE and uses it for all ten OpenType bitmap files.

The verified [inputs](../../../pack/bases.json) are Terminus 4.49.1 (ter-u12n, ter-u16n, ter-u18n) and X11 misc-fixed (4x6 and 5x8). See [Terminus licence](inputs/licences/Terminus-OFL.txt) and [X11 attribution](inputs/licences/xfonts-base-copyright.txt). The recipe in cells.py places the drawings in ten cells and draws joins, blocks and shades. The build produces BDF, PCF, PSF, Windows FON, TTF and WOFF2, then FontForge converts the fresh BDFs to OTB and finish_otb.py sets stable dates. FreeType reads PCF directly. The verifier also decodes the BDF, console and Windows files and checks both outline formats and the OTB strikes.

To regenerate the sheets, code page table and samples, run `uv run --no-project --with-requirements tools/requirements-build.txt python -I families/bismuth/source/make_docs.py OUTPUT` with a fresh output directory. The specimen in specimen/index.html uses the ten web fonts and before-after.png in specimen/f.

No Microsoft font data is used or needed. Terminal's cell sizes are the ones Windows lists publicly
for its console raster font (4x6, 6x8, 8x8, 16x8, 5x12, 7x12, 8x12, 16x12, 12x16, 10x18), and the
character order is the standard IBM PC code page 437.
