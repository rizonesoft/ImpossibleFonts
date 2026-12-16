# Impossible OS fonts: website

A ready-to-publish static site for the Impossible OS font collection: the collection index at the top and one specimen page per family. It makes no outside requests: every font, including the interface fonts some specimens use (such as Inter, Outfit and Hanken Grotesk, from Google Fonts under the SIL Open Font License 1.1), is served from the site itself.

## What's here

| Path | What it is |
|---|---|
| `index.html` | Collection, type tester, substitution map and roadmap link |
| `assets/fonts/` | The Regular of each family (plus Indium SemiBold and Indium Display SemiBold) used by the index; the Neon file holds only the emoji the index shows; `licences/` holds each family's licence |
| `<family>/index.html` | The family's specimen page, comparing it with its open-source base |
| `<family>/f/` or `<family>/fonts/` | The web fonts that page loads, and the licence files of any interface fonts it uses |
| `<family>/OFL.txt`, `LICENSE` or the GUST, GPL or MIT licence files | The family's licence |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are, without running Jekyll |

The 35 family folders are `argon`, `titanium`, `cobalt-mono`, `tellurium-mono`, `carbon`, `calcium`, `germanium`, `vanadium`, `selenium-ui`, `indium`, `nickel-mono`, `argon-narrow`, `platinum`, `gold`, `cesium`, `copper`, `manganese-math`, `iodine`, `neon`, `neodymium`, `tungsten-dings`, `rhodium-web`, `sulfur-symbol`, `molybdenum`, `thallium`, `terbium`, `lutetium-mono`, `iridium`, `francium`, `barium`, `argon-rounded`, `boron`, `cerium`, `silicon` and `bismuth`. Every link between pages is relative, so the site works at the root of a domain or under a project path such as `https://<user>.github.io/<repo>/`.

## Publish with GitHub Pages

The Pages workflow checks and audits the committed site before uploading this folder. The published address is https://fonts.impossibleos.co/. Every page has a canonical address there and uses the same social preview image. The [roadmap](https://github.com/rizonesoft/ImpossibleFonts/blob/main/todo/implementation-plan.md) tracks planned work.

See [the publishing instructions](https://github.com/rizonesoft/ImpossibleFonts/blob/main/docs/site.md) for the source files, build and offline checks.

## Preview on your computer

Browsers block web fonts opened straight from disk, so serve the folder instead:

```
python3 -m http.server 8000
```

Run that inside this folder, then open http://localhost:8000/.

## Notes

- The specimen pages compare each family with its open-source base (Arimo, Tinos, Cousine, Cascadia Code, Carlito, Caladea, Gelasio, DejaVu Sans, Selawik and Inter), so those base fonts are served too, unmodified, under their own licences as each family's docs describe. No Microsoft system font files are included.
- The Selenium UI page also loads the earlier Selenium UI 1.000 build, to show what changed in 1.100.
- The pages are copies of the `specimen/` folders in each family folder of the collection, with publication metadata and a link back to this index added at the top. After rebuilding a family, run `uv run --no-project --with-requirements tools/requirements.txt python tools/site.py build` from the repository root. See [the source inventory](../docs/site.md).
