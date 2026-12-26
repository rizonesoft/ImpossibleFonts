<!-- guide: sources="tools/site.py tools/facts.py tools/site_live.py tools/showcase.py tools/web.py .github/workflows/site-live.yml tools/family_rows.py tools/guides.py tools/siblings.py" digest=f2f33ec6ff0d096a00b22d5ce5b1fc051a0533d5f4d79b1a7d8ed875eac8d5fb2ef9a206 reviewed=2026-12-26 -->
# Publishing the specimen site

Install the matching Chromium headless shell once with `uv run --no-project --with-requirements tools/requirements.txt python -m playwright install --only-shell chromium`. The checker reads the static index at 360 and 1280 pixels with scripts and network disabled. Keep every part of a version label visible and accessible, including inline formatting.

Run these commands at the repository root after updating a family. Commit the family sources, changed local copies and site together. The build updates mapped local specimen fonts and publishes all specimens and index assets. Check compares paths and bytes without writing. Both Pack and Pages check the checkout before further work.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/site.py build
uv run --no-project --with-requirements tools/requirements.txt python tools/site.py check
```

Edit specimen markup, comparison fonts and other original resources in `families/<slug>/specimen/`. Edit the index at `site/index.html`. When changing a version in `pack/families.json`, update the family card with a visible version label matching the catalogue, including any inline formatting, and update its version in the fontconfig example where present. The index describes repository files. Publish archive links only when downloads exist.

The builder locks the checkout directory during publication. On failure, correct the reported path and rerun. Inspect unexpected files manually. A failed write leaves earlier replacements complete. Each file is written beside its place as `.site-*.tmp`, read back, and only then moved there. `check` refuses such a file that a stopped writer left, and the next `build` removes it.

## The periodic table and the family views

`tools/showcase.py` generates the start page's table, its list and the part of each family page above the specimen. `tools/site.py build` writes them, and `check` refuses a stale one. Everything comes from `pack/families.json`, `system/manifest.json` and the fonts. One file is written by hand: `site/elements.json`, with the place of all 118 elements, and for each family its element, its group and the style that its tile shows. A new family needs one entry there, or the build stops and names it. A script button names the styles that hold its letters when another style lacks them, and then brings the first of them along.

The build writes five kinds of files. Do not edit them.

| Files | What they are |
| --- | --- |
| `site/assets/tiles/` | A small font for each family with the letters of its tile |
| `site/type/<family>/` | Each web font that the specimen of the family does not already publish, and the Mono faces of Neodymium in some letters |
| `site/assets/none.woff2` | A font in which each letter is empty and very wide. The view finds the letters that another font lacks with it |
| `site/assets/showcase.js`, `showcase.css` | Copies of the sources in `tools/site/` |
| `site/<family>/index.html` | The view and the specimen between two markers |

The view stands in a shadow root, so its styles and names cannot touch the specimen. The specimen between the markers equals `families/<slug>/specimen/index.html` with the links that the publisher adds. The words of the bar and the view are set in Selenium UI. `tools/showcase.py` cuts its Regular and Semibold to the letters that they use and writes them into `site/assets/showcase.js`, so a view still asks for one font file before a choice. Without scripts the bar has the font of the system. The view takes its colours from the page around it, by the names `--bg`, `--ink` and `--acc`, so it is light and dark as the specimen is.

The overlay asks the visitor's computer for a Windows font by its name. No such font is on the site, and no measured width is published. The page says "the font your computer gives for" that name, because it cannot know more. It shows no difference when the font is missing, lacks a letter or is drawn as the default font of the browser. Each Windows name of `system/manifest.json` is offered at the style that answers it. The choice returns only when that style is on the page, and a late answer for an earlier choice is dropped.

`tests/test_showcase.py` walks every style and axis in Chromium, Firefox and WebKit. Install them once with `uv run --no-project --with-requirements tools/requirements.txt python -m playwright install --only-shell chromium firefox webkit`. `tools/site/audit.mjs` holds the limits of what a page loads before a choice: 1.5 MB for the start page, 1 MB and one style for a view. The view of Neodymium opens with its language samples, and its five full fonts wait for a button that shows their size. The audit opens each specimen once without the script of the view, and counts every other file as the view's own. The large font of Neon does not wait, because the specimen on the same page loads it anyway.

## Downloads

Release assets belong to the tagged commit. The README and each published specimen link to the latest stable release. The preview tracks main and can be newer. The release description and each family archive's `docs/README.md` identify what was downloaded. Keep the local specimens independent of GitHub and the index free of archive links.

From the checkout root run `python3 tools/release_assets.py` to create one ZIP for each family, `system.zip` and `SHA256SUMS` in `build/release/`. Use `python3 tools/release_assets.py --check` for read-only comparison, or temporary verification when the output directory is absent. Move an older set aside before building another commit. Inspect unexpected entries and keep the old set until verification succeeds.

On green main, set `version` to the next unused number in the form `2.010` and `changes` to a single line describing the release. Run `uv run --no-project --with-requirements tools/requirements.txt python tools/os_sync.py release "$version" "$changes"` to check the pack, push the new annotated tag and notify Impossible OS. The workflow waits for completed job results even when GitHub already reports a successful run. The existing 75-minute deadline covers that wait. It verifies the tag and main jobs, reads all draft assets back, promotes the draft, and compares every public file again. On interruption, rerun the same workflow run. The publisher verifies ownership and existing assets before retrying. A conflict needs investigation. Never replace a version tag. A release failure leaves the public links pointing to the last stable release until promotion.

## Numbers and links that keep themselves right

`tools/facts.py` writes the parts of `README.md` and `site/index.html` that stand between `<!-- facts:NAME -->` and `<!-- /facts -->`: the number of families and font files, the number of families whose widths match, the glyphs on each tile, the points that Iodine fills, the head of each card with its Windows names, and the links to the rest of the family. `tools/site.py build` writes them and `check` refuses a stale one. Do not type into such a part. Each family has one card, in the group that `site/elements.json` names. The number of families must be the same in `pack/families.json` and `system/manifest.json`, or nothing is written. The marker of a tile names the font that it counts: `<!-- facts:glyphs families/<slug>/fonts/ttf/<file>.ttf -->`. A family whose tile counts another font than its Regular stands in `COUNTED` in the same tool.

The family links come from `site/family.json`. Each record has a name, a short name for the menu, a repository, an address, `linked` and `header`. The README and the foot of the first page link each linked member, and the menu only those with `header`, as Impossible SDK's own list has it. Set `linked` to false until the page answers. The daily job sets it to true when the repository is public and the page answers. It never takes a link away: a linked member that is silent in three tries, has moved or is no longer public is reported. The guide of Iodine names one of these addresses by hand, and `check` refuses it when it differs from the list. `tools/web.py` reads all these pages: HTTPS on `impossibleos.co` and two hosts of GitHub only, no redirect, with a limit for size and for the whole time. Siblings are read through `tools/siblings.py` alone, at one commit of their main. A member that becomes linked gets its `live` row in `pack/family-rows.json` from the same job. Its Heliograph lane is the name of its repository in small letters, without "Impossible". Name it in `LANES` of `tools/family_rows.py` only when the lane has another name.

## The live copy

The Pages workflow writes `site.json` into the published site, with the last commit that changed the site and the digest of every other file, and puts a link to that commit at the foot of the first page. From a checkout with its full history run:

```sh
python3 tools/site_live.py
python3 tools/site_live.py about
```

The first compares every live file with the checkout, and names the family and style of a font. `python3 tools/site_live.py styles` compares each web font with its desktop font, table by table and outline by outline, which takes some minutes, and tells whether the README picture shows that style and is still true. The five web fonts of Neodymium are regional parts of one large font, so there the names, axes, widths and drawings are compared at both ends of the axis. `CHARACTERS` in `tools/showcase.py` holds a digest of the characters of each. A release that changes them changes that line. A desktop font without a web font is a fault too. The second command compares the About box on GitHub with `pack/about.json`, and `about --repair` sets it with your own GitHub login. Exit 0 means equal, 1 names each difference, and 2 means that something could not be read.

`.github/workflows/site-live.yml` runs `tools/site_live.py repair` once a day. It builds the site and the README pictures again. It may change `README.md`, `site/index.html`, `site/family.json`, `pack/family-rows.json`, the family pages, `site/type/`, the tile fonts, the two copies of the showcase, the two banners with their `inputs.json`, and the digests of these files under `docs/reviews/02-fonts/`. It may start the Pages workflow. A wrong font, specimen, guide or version is never touched: it goes into the issue with its family and style. While a font is wrong the job generates and publishes nothing, because a copy would spread it. A part that cannot be made leaves nothing behind. It commits as `github-actions[bot]`. If main moves on, also just before the push, or a publication is under way, it leaves the work to the next run. Such a run ends with the line `DEFERRED` and has checked nothing. A run that did the comparison ends with `VERIFIED` and the commit. The whole work has 70 minutes, and writing the issue ten more. It waits for the publication that it started itself, which it knows by the name of the run, and that one must succeed for the commit that the job checked. What it cannot repair goes into one issue, which it updates each day and closes when all is right. A run that stops early names the place in the same issue. To start it by hand run `gh workflow run site-live.yml`. To stop it run `gh workflow disable site-live.yml`.

## The family map and the sources of the guides

`pack/family-rows.json` has a row for each thing that this repository takes from another one of the family or gives to it. It has the form of the rows in Impossible SDK's `site/family.json`: kind, owner, path there, consumer and path here. A sibling is named by its repository in `site/family.json` of this repository, and the public address in a row of kind `live` must be the one that list has, so an address changes there first.

| Kind | In step means |
| --- | --- |
| `copy` | The bytes equal the owner's at the pinned commit, or on its main when no pin covers the path. `site/family.json` is compared with that of Impossible SDK, field by field, and the rows about us in both directions. That map holds what one repository copies or pins from another, and the pin of Impossible OS once it is registered there. Links, made files and guides stand in our list alone |
| `pin` | The commit is on the owner's main, and the path has not changed since. Where we hold a part of a folder, only that part counts: the files named beside the commit, or those of a `part` row |
| `made` | The tool in `from` would write the same again. The site is compared without the outlines of the fonts that are cut from others, and the line says how many, because `tools/site.py check` makes them again in Pack. Reports about the fonts are compared by version |
| `live` | The public page is the one of this checkout, or links to this site |
| `docs` | Each guide in that place fits its sources |

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/family_rows.py check
uv run --no-project --with-requirements tools/requirements.txt python tools/family_rows.py status
uv run --no-project --with-requirements tools/requirements.txt python tools/family_rows.py tell
```

`check` needs no network. It names what has no row and each row without its thing. `status` asks the siblings and prints each row as in step, behind, changed or unreachable, and the copy in Impossible OS in the words of `tools/os_sync.py`. Exit 0 means that all is in step, 1 that something is behind or changed, and 2 that something could not be read and nothing is known to be wrong. What is known to be wrong stays known when another part of the same row is silent. The whole look at the net has 50 seconds. `tell` sends a sibling one message for each new state on its side, and another sentence about the same state is no news. No tool here changes a sibling, and what we are behind in ourselves is our own next task.

Each guide names its sources on its first line: files, or a value in a JSON file such as `pack/families.json#families.argon`. The digest has eight characters for each source. When one changes, `check` names the guide and the source. Read the guide against it, correct and commit it, and then write the digest that `check` showed. No tool does that by itself. A publication record under `docs/reviews/02-fonts/` that lists the guide needs its new digest in the same commit, and the tests name the record that lacks it.

```sh
python3 tools/guides.py check
python3 tools/guides.py links
```

`check` also reads each command and each link inside the repository and runs nothing. A command of an unknown form is named too, so add its form to `tools/guides.py` or write the command in a known one. An option counts only when the source of the tool declares it for that action. A block of any language is read, and outside the languages of a terminal only the lines that start like a command. `links` asks for the pages of other sites, in 15 seconds each and four minutes for all. It calls the number that it has checked to be public, for each redirect again, and reads no page. A page that answers 404 or 410 is dead, and any other failure is unreachable, with exit 2. `docs/quality/` and `docs/widths.md` are written by their tools and have a row of kind `made` instead.

Pack runs both checks. The daily job runs `tools/family_rows.py daily` after the repair, and keeps what it finds in an issue of its own. A sibling that is silent counts after a day.

## Reading and testing the pages

The publisher adds a collection landmark with a return link and family download, a description for the family, the canonical address and the social preview to each specimen. The index owns its own metadata. Only a self-canonical link in the exact published form is exempt from resource checks. Ordinary links to the roadmap and other sites are reader navigation. The image for sharing is in `site/assets/social-preview.png`.

Use Node 22 with the same Chromium revision as the Python check. From the repository root run the following commands.

```sh
npm ci --prefix tools/site --ignore-scripts --no-audit --no-fund
node --test tools/site/audit.test.mjs
node tools/site/audit.mjs site
python3 tests/site_label.py
```

Each run renders the index and every specimen in fresh offline Chromium contexts at 360 and 1280 CSS pixels in both colour schemes, two pages at a time. A successful audit prints 144 distinct results. A diagnostic identifies the page, width, scheme, rule and element. Fix the family specimen and its generator or template together, rebuild and run the checks again. The audit only reads the site. Pack runs the fault tests and the audit. The separate label job removes the index sample label in a temporary copy and expects the CLI to exit 1 with findings for that control in all four combinations. Pages independently checks and audits the exact files before upload.

The original axe scan found insufficient contrast on 18 pages, scrollable regions without keyboard access on 13, missing main landmarks on 26, content outside landmarks on all 35 published specimens and a skipped heading level in Selenium UI. The family styles now wrap long text or provide local scrolling for code, long single-line samples, formulas and bitmap grids. The three dark-only specimens gained light palettes. Tab reaches editable text, copy controls and the roadmap. The character browser moves focus into new results and symbol searches clear the previous selection when nothing matches.

The browser runs page scripts and measurements in separate JavaScript worlds sharing the rendered DOM. The audit checks local navigation, including fragments on other pages. Each matrix entry requires an axe result with the observed location, viewport and theme. Use Tab to reach a glyph preview and the arrow keys to move within the group in Boron, Cerium, Germanium, Gold, Platinum, Silicon, Titanium, Neon and Neodymium.

The audit runs automated axe rules for WCAG A and AA through 2.2 and best practices. It also measures the layout and tests keyboard sequences on every page, including pagination, comparison settings and empty searches. It looks again with the menu of Argon open, with an empty search and with a font that fails. At 1280 pixels the start page and five families are also looked at with reduced motion and with the 640 pixels that 200 percent zoom leaves. The copy tests simulate granted and denied clipboard writes inside the page. These checks cannot certify WCAG conformance, speech output, individual glyph ink bounds or rendering in other browsers. Inspect the rendered fonts as part of each design change.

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

The index uses 35 regular samples plus Indium SemiBold, Indium Display SemiBold and Tungsten Dings 2 and 3. Bismuth uses Bismuth8x12 Regular, Francium uses Book, Silicon uses SiliconText Regular and Neodymium uses the supplied NeodymiumSC specimen. Neon uses a colour subset of its family WOFF2 for the index sample, space and zero width joiner. The same 40 licences are also published with family prefixes under `site/assets/fonts/licences/`. Author lists and change logs remain in the family and pack.
