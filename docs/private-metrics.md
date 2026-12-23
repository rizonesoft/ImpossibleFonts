<!-- guide: sources="tools/measure.py" digest=e50abb0e reviewed=2026-12-23 -->
# Private font measurements

Run in the WSL checkout on the licensed Windows machine. In `.conclave/local.toml`, set `paths.metrics` to an existing directory owned by your user with permissions 0700 on a Linux filesystem outside the checkout. Use `mkdir -m 700 "$HOME/.impossible-font-metrics"` and set `metrics = "~/.impossible-font-metrics"` under `[paths]` for a new installation. The local settings reader also supports owner defaults. Never put the snapshot or the Windows fonts in Git.

Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` from the repository root. The command prints a file name made from the digest and a .json suffix. Set `IMPOSSIBLE_METRICS` to just the 64 hexadecimal characters before the suffix in the shell running the family scripts.

When changing a reference assignment, verify the filename, face and variable location independently before updating `EXPECTED_INVENTORY` in `tools/measure.py`. It is the SHA-256 of the canonical JSON encoding of the public slug-to-style mappings, including unmatched styles. It contains no measurements. The installed reader verifies multi-link selections against this inventory and checks the full name on the opened face.

The commit hook checks every desktop family label against the open families and bases reviewed in this repository, including each collection face. Adding a new open source requires verifying its licence and recording the new family labels in `OPEN_FAMILIES` in `scripts/private_fonts.py`. Commit and push the label registration before the first font using it. The hosted range check trusts the scripts from the previous push. Verify the registration push is green before adding the font. The bitmap check accepts the Bismuth family and reads container and family metadata only.

The inventory in `pack/families.json` names every desktop style for the 28 measured families. A null entry means the variant has no direct counterpart. The reader verifies the full name against the expected family and style without storing it. Vanadium ExtraLight borrows Verdana Regular for spacing. Its catalogue entry names Vanadium-Regular under `borrowed_from`, and its numeric snapshot record carries `borrowed` equal to 1. Exclude borrowed entries when counting direct matches. Location names select the corresponding named variable instances. A default location uses the unmodified reference. The Cambria collection supplies two separate faces. Symbol lookups use public maps. The public map digests in `tools/measure.py` pin the reviewed Unicode assignments, overrides and Adobe widths. They hash UTF-8 text with LF line endings. When intentionally changing a map, review the changed drawings and assignments, update its single copy (`symbol-slots.csv` in `families/sulfur-symbol/source`, the others in `families/tungsten-dings/source/data`) and replace the relevant public digest. The private snapshot digest is separate. The private data holds numeric widths and layout fields, never drawings. The open drawings determine the geometry of Tungsten Dings and Rhodium Web.

The command reports an operation on failure and exits 1. Check the local settings, directory ownership and permissions, or the named input as indicated. If publication or readback stops, check available space and retry. An interrupt exits 130. An error before linking leaves no partial target. An error after linking can leave a complete snapshot that the retry verifies and reuses. Only success prints the snapshot filename.

Repository inputs must be regular files with one link. The restricted reader accepts Windows-managed hard links only for installed references directly in `/mnt/c/Windows/Fonts`. It never writes to that directory. A symbolic link or a non-directory parent is invalid for both input types. Private snapshot files also require exactly one link.

Each consumer compares the selected snapshot with a fresh measurement of the current inventory. After a reference update, run the command again and select the new digest. If a lock is busy, retry when the other process finishes. If a file is missing or damaged, use a new private directory or restore the licensed input. The tool never replaces an existing snapshot. Keep snapshots private through the dependent builds and final width checks. Use the retirement command below after verification.

The Git hook inspects changed blobs in staged, commit and commit-range modes for private JSON formats and Windows reference family labels in desktop fonts. Tests use open fixtures only. This protects against accidental inclusion, including renamed files. It does not inspect archives or deliberately disguised data.

## Final verification and retirement

Run the standalone audit with the selected snapshot before the final build. Each line of [the ledger](widths.md) reports only aggregate differences and agreement indicators. The public layout digest covers the open fonts, including unpaired variants. It cannot select a private snapshot.

```sh
uv run --no-project --with-requirements tools/requirements.txt python tools/widths.py
command -p python3 -I tools/rebuild.py --all --retire
```

Use the second command only after all other consumers finish. It holds the rebuild lock, checks the explicit selection, runs all 35 builds and checks the same private file again under the private lock. A successful audit permits removal of that file alone. A failed build or audit leaves it available. Ordinary rebuilds and standalone audits retain it.

After an interruption or storage failure, repair the storage issue and retry with the same selection. If removal already took place, the retry verifies the requested identity against fresh measurements, synchronizes the directory and reports absence without running a build. For another build, repeat measurement and select its result as above. Keep both the filename and the selection private.
