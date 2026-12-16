# Publishing the specimen site

Install the matching Chromium headless shell once with `uv run --no-project --with-requirements tools/requirements.txt python -m playwright install --only-shell chromium`. The checker reads the static index at 360 and 1280 pixels with scripts and network disabled. Keep every part of a version label visible and accessible, including inline formatting.

Run these commands at the repository root after updating a family. Commit the family sources, changed local copies and site together. The build updates mapped local specimen fonts and publishes all specimens and index assets. Check compares paths and bytes without writing. Both Pack and Pages check the checkout before further work.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/site.py build
uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check
```

Edit specimen markup, comparison fonts and other original resources in `families/<slug>/specimen/`. Edit the index at `site/index.html`. When changing a version in `pack/families.json`, update the family card with a visible version label matching the catalogue, including any inline formatting, and update its version in the fontconfig example where present. The index describes repository files. Publish archive links only when downloads exist.

The builder locks the checkout directory during publication. On failure, correct the reported path and rerun. Inspect unexpected files manually. A failed write leaves earlier replacements complete. A stopped writer's staging file in ignored `build/` is outside the site and never reused.

## Inventory on 2026-12-16

For each family below, the only intended differences from its local specimen are the return link in `index.html` and the listed root licence files. Manganese Math contained the only navigation fault. Its link appeared inside the stylesheet and belongs immediately inside the body. All other files matched byte for byte.

| Family | Return link | Added licence files |
| --- | --- | --- |
| argon | Wanted | OFL.txt |
| titanium | Wanted | OFL.txt |
| cobalt-mono | Wanted | OFL.txt |
| tellurium-mono | Wanted | OFL.txt |
| carbon | Wanted | OFL.txt |
| calcium | Wanted | OFL.txt |
| germanium | Wanted | OFL.txt |
| vanadium | Wanted | LICENSE |
| selenium-ui | Wanted | OFL.txt |
| indium | Wanted | OFL.txt |
| nickel-mono | Wanted | OFL.txt |
| argon-narrow | Wanted | COPYING, License.txt |
| platinum | Wanted | GUST-FONT-LICENSE.txt, lppl.txt |
| gold | Wanted | OFL.txt |
| cesium | Wanted | GUST-FONT-LICENSE.txt, lppl.txt |
| copper | Wanted | OFL.txt |
| manganese-math | Fault in CSS | OFL.txt |
| iodine | Wanted | LICENSE.txt |
| neon | Wanted | OFL.txt |
| neodymium | Wanted | OFL.txt |
| tungsten-dings | Wanted | OFL.txt |
| rhodium-web | Wanted | OFL.txt |
| sulfur-symbol | Wanted | OFL.txt |
| molybdenum | Wanted | OFL.txt |
| thallium | Wanted | LICENSE |
| terbium | Wanted | OFL.txt |
| lutetium-mono | Wanted | LICENSE |
| iridium | Wanted | OFL.txt |
| francium | Wanted | OFL.txt |
| barium | Wanted | OFL.txt |
| argon-rounded | Wanted | OFL.txt |
| boron | Wanted | GUST-FONT-LICENSE.txt, lppl.txt |
| cerium | Wanted | GUST-FONT-LICENSE.txt, lppl.txt |
| silicon | Wanted | OFL.txt |
| bismuth | Wanted | OFL.txt |

## Web fonts

The 136 ordinary entries in `pack/site.json` use their own filenames under each family's `fonts/woff2/`. Six variable copies in Argon, Germanium and Gold replace the source suffix `[wght].woff2` with `-VF.woff2`. The remaining 119 specimen WOFF2 inputs are independent, including comparison fonts and Neodymium language samples. Add new duplicate paths to the mapping when adding a face.

The index uses 35 regular samples plus Indium SemiBold, Indium Display SemiBold and Tungsten Dings 2 and 3. Bismuth uses Bismuth8x12 Regular, Francium uses Medium, Silicon uses SiliconText Regular and Neodymium uses the supplied NeodymiumSC specimen. Neon uses a colour subset of its family WOFF2 for the index sample, space and zero width joiner. The same 40 licences are also published with family prefixes under `site/assets/fonts/licences/`. Author lists and change logs remain in the family and pack.
