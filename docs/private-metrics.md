# Private font measurements

Run in the WSL checkout on the licensed Windows machine. In `.conclave/local.toml`, set `paths.metrics` to an existing directory owned by your user with permissions 0700 on a Linux filesystem outside the checkout. Use `mkdir -m 700 "$HOME/.impossible-font-metrics"` and set `metrics = "~/.impossible-font-metrics"` under `[paths]` for a new installation. The local settings reader also supports owner defaults. Never put the snapshot or the Windows fonts in Git.

Run `uv run --no-project --with-requirements tools/requirements.txt python tools/measure.py` from the repository root. The command prints a file name made from the digest and a .json suffix. Set `IMPOSSIBLE_METRICS` to just the 64 hexadecimal characters before the suffix in the shell running the family scripts.

The inventory in `pack/families.json` names every desktop style for the 28 measured families. A null entry means the variant has no direct counterpart. Location names select the corresponding named variable instances. A default location uses the unmodified reference. The Cambria collection supplies two separate faces. Symbol lookups use public maps. The private data holds numeric widths and layout fields, never drawings. The open drawings determine the geometry of Tungsten Dings and Rhodium Web.

Each consumer compares the selected snapshot with a fresh measurement of the current inventory. After a reference update, run the command again and select the new digest. If a lock is busy, retry when the other process finishes. If a file is missing or damaged, use a new private directory or restore the licensed input. The tool never replaces an existing snapshot. Keep snapshots private through the dependent builds and final width checks. Section 7 owns retirement.

The Git hook inspects changed blobs in staged, commit and commit-range modes for private JSON formats and Windows reference family labels in desktop fonts. Tests use open fixtures only. This protects against accidental inclusion, including renamed files. It does not inspect archives or deliberately disguised data.
