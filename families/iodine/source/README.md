# Building Iodine

The base comes from Fluent UI System Icons Regular and Filled from @fluentui/react-icons 2.0.348 (MIT). The map selects the open drawings. The scale depends on their bounds and the available cell.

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

See the [review record](../../../docs/reviews/02-fonts/D02-T01-s3.md). The current comparison is against Iodine 1.001. This is a drawing review only. It does not install a new font.

Run these commands on Linux or WSL from the checkout root. The first run downloads the public SDK archive and historical Iodine font into build/symbols. Later runs verify those bytes before using them. If a download fails, retry. If a cached object fails its hash check, move that object to scratch before downloading again. A changed archive needs a fresh comparison with the SDK Git objects before updating its digest.

```sh
symbols() { uv run --no-project --with-requirements tools/requirements.txt python tools/symbols.py "$@"; }
symbols blind --output build/unlabelled
symbols card Settings --output build/settings
symbols card all --output build/cards
symbols approvals
symbols group --output build/accepted
```

Use fresh output names directly under build. The unlabelled view is ordered by Regular 20 px drawing digest. The cards use that same drawing at every size. The final grid sorts by meaning and then name. A changed mapping, artist, drawing or verdict invalidates the review. Keep the existing pin and evidence together until the replacement set has passed. The validator checks cached source files, saved cards and Heliograph receipt contents offline. The reviewer checks delivery against the live Heliograph log. For each refusal use the same delivery key on retries, formed as `iodine:<name>:<sha256>` from the 20 px Regular source. The log omits the key. Verify the id against the sender and recipient's key reservation and add that verified key to the message before calling `reconcile`. An unverified log entry is insufficient.

Run `python3 tools/symbols.py status` to compare this pack with SDK main. On WSL install uv first. The command fetches public Git history and selected blobs in temporary storage and verifies the installed desktop font, vendored drawings, approvals, aliases and source table. A different SDK commit alone leaves the result current. See [SDK symbol updates](../../../docs/unattended-prompt.md#sdk-symbol-updates) for the response to each state.

### Installing a reviewed pin

Use an empty direct child of build such as `build/draft`. Keep the current baseline in `symbols.json`, set sdk to the full reviewed commit, archive_sha256 to the SHA-256 of its GitHub codeload ZIP and files to the SHA-256 map of the Git blobs returned by `sdk_history.compare(commit)[0]` in tools/symbols.py's environment. Use the same metadata and published styles as the current record. Compare the downloaded bytes to these objects before accepting an archive change.

Put the completed `approvals.json`, `receipts.json`, refusal cards named for each refused symbol and the initial, approved and blind PNG sheets in the draft beside the pin. Generate cards with `card` and sheets with `grid` from tools/symbols.py. Use the historical baseline face, the new regular drawings and the ordering in `accepted`. The initial sheet includes reopened decisions. Check each card and the group before recording verdicts. Keep the previous pin when a replacement is pending or refused. For an approved removal include a removals list on the new pin with one object per removed approval. Record name, previous (prior SVG SHA-256), sdk (new commit), judge (Codex), verdict (remove) and the reason. Review aliases and slot dispositions as part of the change.

Run `symbols install build/draft`. It checks main ancestry, the ZIP against Git, the complete evidence and the prior approvals. It vendors metadata, the SDK licence and regular drawings as part of the same locked installation. Run `symbols approvals` after installation. If interrupted and build/symbols-recovery.json exists, run `symbols recover` before retrying. If recovery detects an intervening edit, preserve the edit and the journal, reconcile against the two recorded versions and retry recovery. Retired originals remain under build. A clean recovery restores the previous inputs. Rebuild and verify the installed pack before committing.

## Importing approved symbols

The isolated recipe uses the two pinned Fluent inputs, local review records and MIT files in `sdk/` from Impossible SDK commit `55dea45c526cdeac8a91323e231ab57f182d2fc2`. The importer verifies metadata, the 204 regular 20 px SVGs, aliases and verdicts before assigning 199 approved names. It keeps all five refusals on Fluent. It computes the Fluent median before changing the map. It expands strokes, applies masks and converts curves on a 2048 unit em. The 20 ppem strike stores the SDK renderer's alpha samples on the same grid.

Refresh the verified inputs together with their pin and approvals. Regenerate the coverage tables with `python3 -B source/icon_coverage.py docs` from the family directory after copying the recipe map. Generate the specimen next. Keep both MIT notices with all copies.
