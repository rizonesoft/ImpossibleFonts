<!-- guide: sources="pack/families.json#families.argon-narrow pack/bases.json#argon-narrow families/argon-narrow/source/tools/build_argon_narrow.py" digest=242a64a87188ff34c17eac3f reviewed=2026-12-23 -->
# Argon Narrow source

Follow [the private measurement procedure](../../../docs/private-metrics.md) before building. Set `IMPOSSIBLE_METRICS` to the verified snapshot digest.

Argon Narrow is a modified version of Liberation Sans Narrow 1.07.6 sources (name table 1.07.5; Copyright 2010 Oracle and/or
its affiliates), taken from the upstream `liberation-sans-narrow` repository at commit
`5462920fee502b688604472e65af49af951bdd56`. LIBERATION is a trademark of Red Hat, Inc.; it is used here
only to say where the design comes from, and not in the modified font's names or file names. The
licence is the GNU GPL v2 with the font exceptions in `../License.txt`; the full GPL text is `../COPYING`.

## Build

Use Linux x86-64 in WSL with bubblewrap, uv in ~/.local/bin and Python 3.13 available to uv. Run the following from the repository root after selecting the private snapshot. The [launcher](../../../docs/rebuild.md) checks the four SFDs against pack/bases.json, stages small_figures.pe and runs the verified FontForge 20251009 AppImage without FUSE. The first run downloads about 59 MB. A warm standalone build takes about four seconds.

~~~sh
command -p python3 -I tools/rebuild.py argon-narrow
~~~

Expect `argon-narrow: equal` and exit 0. Each style in build/rebuild/argon-narrow/fonts is checked against its desktop and web publication. The generator receives a single family record in memory. It adjusts advances and composite positions, draws superior and inferior figures and adds layout features before hinting.

To check the Regular style against the selection, run the following from the same directory. The other style arguments are Bold, Italic and BoldItalic. Use the matching filename. The command exits 1 for mismatches. The angle is checked against the open SFD.

~~~sh
uv run --no-project --with-requirements tools/requirements.txt python -I families/argon-narrow/source/tools/verify_argon_narrow.py build/rebuild/argon-narrow/fonts/ttf/ArgonNarrow-Regular.ttf Regular
~~~

To regenerate the specimen from families/argon-narrow, copy the four published WOFF2 files into specimen/f and run `uv run --no-project --with-requirements ../../tools/requirements-build.txt python -I source/tools/specimen_gen.py fonts/ttf specimen/index.html`. Preserve the four OriginalNarrow comparison fonts.
