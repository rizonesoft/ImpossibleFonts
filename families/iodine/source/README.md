<!-- guide: sources="pack/families.json#families.iodine pack/bases.json#iodine families/iodine/source/build_iodine.py" digest=64eceb808f0c9f938864b305 reviewed=2026-12-23 -->
# Building Iodine

The drawings are Impossible Symbols, copied from Impossible SDK into `sdk/`. Fluent UI System Icons Regular and Filled from @fluentui/react-icons 2.0.348 (MIT) are read for the scale and stand in for a drawing that was refused. The scale depends on their bounds and the available cell.

Run from the repository root. Allow about 2 seconds with cached inputs. The first run also downloads the bases pinned in `pack/bases.json`. The runner verifies their hashes, builds in scratch with the pinned Python environment and compares the results with the family fonts.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/rebuild.py iodine
```

- `names.py`: reads the documented Segoe code points and names (`data/segoe-fluent-icons.csv`,
  `data/segoe-mdl2-assets.csv`, taken from the Microsoft Learn pages "Segoe Fluent Icons font" and
  "Segoe MDL2 Assets icons") and the Fluent icon list (`data/fluent_bases.json`).
- `match.py`, `extra.py`: match each Segoe name to a Fluent UI System Icons name (whole-name, exact,
  token and prefix rules, plus hand-picked matches in `extra.py`). Writes `auto_map.json`
  (a copy of the result used for 1.000 is `data/auto_map.json`).
- `overrides.py`: hand corrections after the review sheets: mirrored, flipped or turned icons, filled
  variants, and slots left empty on purpose.
- `build_iodine.py` reads the map and verified Fluent fonts from the staged base folder. It computes the scale from the drawings and writes the TTF and icon map. The catalogue converts the TTF to WOFF2 with fontTools.
- `sheet.py`: draws the review sheets in `../docs/checks/review/`.
- `make_woff2.py`: writes the WOFF2 web font.
- `gen_specimen.py`, `specimen_template.html`: write `../specimen/index.html`:
  `python3 -I gen_specimen.py ../docs/codepoints.csv specimen_template.html ../specimen/index.html`.

No script reads Segoe Fluent Icons or Segoe MDL2 Assets font files.

## Which SDK symbols passed review?

See the [review record](../../../docs/reviews/02-fonts/D02-T01-s3.md). The [second record](../../../docs/reviews/02-fonts/D02-T01-s10.md) covers the complete set. The comparison is against the last Iodine without SDK drawings.

Run these commands on Linux or WSL from the checkout root. The first run downloads the public SDK archive and historical Iodine font into build/symbols. Later runs verify those bytes before using them. If a download fails, retry. If a cached object fails its hash check, move that object to scratch before downloading again. A changed archive needs a fresh comparison with the SDK Git objects before updating its digest.

```sh
symbols() { uv run --no-project --with-requirements tools/requirements.txt python tools/symbols.py "$@"; }
symbols blind --output build/unlabelled
symbols card Settings --output build/settings
symbols card all --output build/cards
symbols approvals
symbols group --output build/accepted
```

Use fresh output names directly under build. The unlabelled view is ordered by Regular 20 px drawing digest. The cards use that same drawing at every size. The final grid sorts by meaning and then name. A changed mapping, artist, drawing or verdict invalidates the review. Keep the existing pin and evidence together until the replacement set has passed. The validator checks cached source files, saved cards and Heliograph receipt contents offline. The reviewer checks delivery against the live Heliograph log. For each refusal use the same delivery key on retries, formed as `iodine:<name>:<sha256>` from the 20 px Regular source and cut at 100 characters, the longest key that Heliograph takes. The log omits the key. Verify the id against the sender and recipient's key reservation and add that verified key to the message before calling `reconcile`. An unverified log entry is insufficient.

Run `python3 tools/symbols.py status` to compare this pack with SDK main. On WSL install uv first. The command fetches public Git history and selected blobs in temporary storage and verifies the installed desktop font, vendored drawings, approvals, aliases and source table. A different SDK commit alone leaves the result current. See [SDK symbol updates](../../../docs/unattended-prompt.md#sdk-symbol-updates) for the response to each state.

### Installing a reviewed pin

Use the `symbols` shell function above. Set `SDK_COMMIT` to the full SDK main commit reported by status. Use fresh output directories immediately under build for each run. The first command saves the proposed pin with the historical baseline, Git file hashes and verified codeload archive digest. The second renders the proposed Regular 20 px drawings, including new names that the installed pin lacks.

```sh
symbols draft-pin "$SDK_COMMIT" --output build/draft
symbols draft-cards build/draft --output build/review-cards
```

Run `symbols judge build/draft`. It asks the reviewer pinned in `.conclave/reviewers.toml` about each new or changed drawing, twelve cards at a time, and writes approvals.json, the refusal cards and the removal decisions into the draft. Complete batches stay in `build/draft/answers`, so a second run asks only what is missing. The reviewer judges drawings by Claude. For a drawing by another artist the command stops and names it: Claude looks at its card and saves the verdict in `build/draft/claude.json`, in the form of a saved batch. Look at the approved set yourself. To refuse a symbol that the reviewer approved, add its name and the reason to `build/draft/vetoes.json`. Send each refusal, save its receipt in build/draft/receipts.json and run the command again. Bind each entry to its artist, independent judge, proposed SDK entry and drawing digest and the SHA-256 of its generated card. Preserve reopened judgments. Record every refusal with its delivery receipt and copy that card into build/draft under its exact name. A pending or refused replacement keeps the previous installation. For an approved removal include a removals list on the proposed pin with one object per removed approval. Record name, previous (prior SVG SHA-256), sdk (new commit), judge (Codex, or Claude for a drawing that Claude refused), verdict (remove) and the reason. Review aliases and slot dispositions too.

```sh
symbols draft-sheets build/draft --output build/review-sheets
```

Inspect initial.png, approved.png and blind.png in build/review-sheets. The initial sheet includes reopened decisions, the approved sheet reflects current judgments and the blind sheet orders all drawings by digest. If a decision changes, update the records and render fresh sheets before copying those three PNGs into build/draft. These commands do not install or approve a symbol. Check SDK status again before installation and reconcile any intervening changes.

Run `symbols install build/draft`. It checks main ancestry, the ZIP against Git, the complete evidence and the prior approvals. It vendors metadata, the SDK licence and regular drawings as part of the same locked installation. Run `symbols approvals` after installation. If interrupted and build/symbols-recovery.json exists, run `symbols recover` before retrying. If recovery detects an intervening edit, preserve the edit and the journal, reconcile against the two recorded versions and retry recovery. Retired originals remain under build. A clean recovery restores the previous inputs. Rebuild and verify the installed pack before committing.

## Importing approved symbols

The isolated recipe uses the two pinned Fluent inputs, local review records and MIT files in `sdk/` from the Impossible SDK commit in `symbols.json`. The importer verifies metadata, every regular 20 px SVG, aliases and verdicts before it assigns the approved names. A refused name keeps its Fluent glyph, or stays empty where Fluent has none. It computes the Fluent median before changing the map. It expands strokes, applies masks and converts curves on a 2048 unit em. The 20 ppem strike stores the SDK renderer's alpha samples on the same grid.

Refresh the verified inputs together with their pin and approvals. Regenerate the coverage tables with `python3 -B source/icon_coverage.py docs` from the family directory after copying the recipe map. Generate the specimen next. Keep both MIT notices with all copies.
