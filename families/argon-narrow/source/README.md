# Argon Narrow source

Argon Narrow is a modified version of Liberation Sans Narrow 1.07.6 sources (name table 1.07.5; Copyright 2010 Oracle and/or
its affiliates), taken from the upstream `liberation-sans-narrow` repository at commit
`5462920fee502b688604472e65af49af951bdd56`. LIBERATION is a trademark of Red Hat, Inc.; it is used here
only to say where the design comes from, and not in the modified font's names or file names. The
licence is the GNU GPL v2 with the font exceptions in `../License.txt`; the full GPL text is `../COPYING`.

## Files

| File | What it is |
|---|---|
| `src/Regular.sfd`, `Bold.sfd`, `Italic.sfd`, `BoldItalic.sfd` | The unmodified upstream FontForge sources, renamed. These are the preferred form for editing. |
| `tools/build_argon_narrow.py` | The whole build: new figures, width fixes, new glyphs, metrics, names, features, hinting, WOFF2 |
| `tools/small_figures.pe` | FontForge script that draws ⁰ ⁶ ⁹ and the superior signs from the regular figures |
| `tools/fontlib.py` | Small outline helpers shared with Argon (written for this project) |
| `tools/verify_argon_narrow.py` | Compares a built font with a JSON of reference widths and metrics |
| `tools/read_metrics.py` | Writes that JSON from a font you have a licence for (only numbers are read) |
| `tools/glyphsheet.py`, `small_sizes.py`, `tile.py`, `doc_images.py` | The check sheets and the pictures in `docs/` |

## Build

Needs FontForge (command line, with Python or native scripting), Python 3 with fontTools,
ttfautohint-py and brotli.

```
python3 tools/build_argon_narrow.py src out
```

writes `out/fonts/ttf/ArgonNarrow-*.ttf` and `out/fonts/woff2/ArgonNarrow-*.woff2`.

## Checking against Arial Narrow

The target widths for the handful of characters that had drifted are a table of numbers in
`build_argon_narrow.py`. To check a build yourself, run `read_metrics.py` on your own copy of
Arial Narrow and then `verify_argon_narrow.py` on each style. Arial Narrow itself is not part of this
package.
