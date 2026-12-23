# Publishing the specimen site

Install the matching Chromium headless shell once with `uv run --no-project --with-requirements tools/requirements.txt python -m playwright install --only-shell chromium`. The checker reads the static index at 360 and 1280 pixels with scripts and network disabled. Keep every part of a version label visible and accessible, including inline formatting.

Run these commands at the repository root after updating a family. Commit the family sources, changed local copies and site together. The build updates mapped local specimen fonts and publishes all specimens and index assets. Check compares paths and bytes without writing. Both Pack and Pages check the checkout before further work.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/site.py build
uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check
```

Edit specimen markup, comparison fonts and other original resources in `families/<slug>/specimen/`. Edit the index at `site/index.html`. When changing a version in `pack/families.json`, update the family card with a visible version label matching the catalogue, including any inline formatting, and update its version in the fontconfig example where present. The index describes repository files. Publish archive links only when downloads exist.

The builder locks the checkout directory during publication. On failure, correct the reported path and rerun. Inspect unexpected files manually. A failed write leaves earlier replacements complete. A stopped writer's staging file in ignored `build/` is outside the site and never reused.

## Downloads

Release assets belong to the tagged commit. The README and each published specimen link to the latest stable release. The preview tracks main and can be newer. The release description and each family archive's `docs/README.md` identify what was downloaded. Keep the local specimens independent of GitHub and the index free of archive links.

From the checkout root run `python3 tools/release_assets.py` to create one ZIP for each family, `system.zip` and `SHA256SUMS` in `build/release/`. Use `python3 tools/release_assets.py --check` for read-only comparison, or temporary verification when the output directory is absent. Move an older set aside before building another commit. Inspect unexpected entries and keep the old set until verification succeeds.

On green main, set `version` to the next unused number in the form `2.010` and `changes` to a single line describing the release. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/os_sync.py release "$version" "$changes"` to check the pack, push the new annotated tag and notify Impossible OS. The workflow waits for completed job results even when GitHub already reports a successful run. The existing 75-minute deadline covers that wait. It verifies the tag and main jobs, reads all draft assets back, promotes the draft, and compares every public file again. On interruption, rerun the same workflow run. The publisher verifies ownership and existing assets before retrying. A conflict needs investigation. Never replace a version tag. A release failure leaves the public links pointing to the last stable release until promotion.

## Numbers and links that keep themselves right

`tools/facts.py` writes the parts of `README.md` and `site/index.html` that stand between `<!-- facts:NAME -->` and `<!-- /facts -->`: the number of families and font files, the number of families whose widths match, the glyphs on each tile, and the links to the rest of the family. `tools/site.py build` writes them and `check` refuses a stale one. Do not type into such a part. The number of families must be the same in `pack/families.json` and `system/manifest.json`, or nothing is written. A tile that needs another number names its font: `<!-- facts:glyphs families/<slug>/fonts/ttf/<file>.ttf -->`.

The family links come from `site/family.json`. Each record has a name, a short name for the menu, a repository, an address and `linked`. Set `linked` to false until the page answers. The daily job sets it to true when the repository is public and the page answers. It never takes a link away: a linked member that is silent in three tries, has moved or is no longer public is reported. The guide of Iodine names one of these addresses by hand, and `check` refuses it when it differs from the list. `tools/web.py` reads all these pages: HTTPS on `impossibleos.co` and `api.github.com` only, no redirect, with a limit for size and for the whole time.

## The live copy

The Pages workflow writes `files.json` into the published site, with the commit it was made from and the digest of every file. From a checkout with its full history run:

```sh
python3 tools/site_live.py
python3 tools/site_live.py about
```

The first compares every live file with the checkout. The second compares the About box on GitHub with `pack/about.json`, and `about --repair` sets it with your own GitHub login. Exit 0 means equal, 1 names each difference, and 2 means that something could not be read.

`.github/workflows/site-live.yml` runs `tools/site_live.py repair` once a day. It may change `README.md`, `site/index.html`, `site/family.json` and the digests of these files under `docs/reviews/02-fonts/`, and it may start the Pages workflow. It commits as `github-actions[bot]`. If main moves on or a publication is under way, it leaves the work to the next run. Such a run ends with the line `DEFERRED` and has checked nothing. A run that did the comparison ends with `VERIFIED` and the commit. It waits for the publication that it started itself, which it knows by the name of the run, and that one must succeed for the commit that the job checked. What it cannot repair goes into one issue, which it updates each day and closes when all is right. A run that stops early names the place in the same issue. To start it by hand run `gh workflow run site-live.yml`. To stop it run `gh workflow disable site-live.yml`.

## Reading and testing the pages

The publisher adds a collection landmark with a return link and family download, a description for the family, the canonical address and the social preview to each specimen. The index owns its own metadata. Only a self-canonical link in the exact published form is exempt from resource checks. Ordinary links to the roadmap and other sites are reader navigation. The image for sharing is in `site/assets/social-preview.png`.

Use Node 22 with the same Chromium revision as the Python check. From the repository root run the following commands.

```sh
npm ci --prefix tools/site --ignore-scripts --no-audit --no-fund
node --test tools/site/audit.test.mjs
node tools/site/audit.mjs site
python3 tests/site_label.py
```

Each run renders the index and every specimen in fresh offline Chromium contexts at 360 and 1280 CSS pixels in both colour schemes. A successful audit prints 144 distinct results. A diagnostic identifies the page, width, scheme, rule and element. Fix the family specimen and its generator or template together, rebuild and run the checks again. The audit only reads the site. Pack runs the fault tests and the audit. The separate label job removes the index sample label in a temporary copy and expects the CLI to exit 1 with findings for that control in all four combinations. Pages independently checks and audits the exact files before upload.

The original axe scan found insufficient contrast on 18 pages, scrollable regions without keyboard access on 13, missing main landmarks on 26, content outside landmarks on all 35 published specimens and a skipped heading level in Selenium UI. The family styles now wrap long text or provide local scrolling for code, long single-line samples, formulas and bitmap grids. The three dark-only specimens gained light palettes. Tab reaches editable text, copy controls and the roadmap. The character browser moves focus into new results and symbol searches clear the previous selection when nothing matches.

The browser runs page scripts and measurements in separate JavaScript worlds sharing the rendered DOM. The audit checks local navigation, including fragments on other pages. Each matrix entry requires an axe result with the observed location, viewport and theme. Use Tab to reach a glyph preview and the arrow keys to move within the group in Boron, Cerium, Germanium, Gold, Platinum, Silicon, Titanium, Neon and Neodymium.

The audit runs automated axe rules for WCAG A and AA through 2.2 and best practices. It also measures the layout and tests keyboard sequences on every page, including pagination, comparison settings and empty searches. The copy tests simulate granted and denied clipboard writes inside the page. These checks cannot certify WCAG conformance, speech output, individual glyph ink bounds or rendering in other browsers. Inspect the rendered fonts as part of each design change.

## Inventory on 2026-12-16

At the first publication check, the only intended differences from its local specimen are the return link in `index.html` and the listed root licence files. Manganese Math contained the only navigation fault. Its link appeared inside the stylesheet and belongs immediately inside the body. All other files matched byte for byte.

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

The 138 ordinary entries in `pack/site.json` use their own filenames under each family's `fonts/woff2/`. Six variable copies in Argon, Germanium and Gold replace the source suffix `[wght].woff2` with `-VF.woff2`. The remaining 119 specimen WOFF2 inputs are independent, including comparison fonts and Neodymium language samples. Add new duplicate paths to the mapping when adding a face.

The index uses 35 regular samples plus Indium SemiBold, Indium Display SemiBold and Tungsten Dings 2 and 3. Bismuth uses Bismuth8x12 Regular, Francium uses Medium, Silicon uses SiliconText Regular and Neodymium uses the supplied NeodymiumSC specimen. Neon uses a colour subset of its family WOFF2 for the index sample, space and zero width joiner. The same 40 licences are also published with family prefixes under `site/assets/fonts/licences/`. Author lists and change logs remain in the family and pack.
