"""Publish the reviewed variable font migration or restore its prior inventory."""
import argparse
import json
from pathlib import Path
import sys

from calcium import locked, read
import molybdenum as transaction
import rebuild

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = "build/variable-recovery.json"
PROOF = "docs/reviews/02-fonts/variable/publication.json"


def inventory(root):
    baseline = json.loads(read(root, "tests/variable_baseline.json"), object_pairs_hook=rebuild.unique)
    files = {key.split("#")[0] for key in baseline}
    files.update("system/" + Path(key).name for key in list(files) if "/ttf/" in key or "/otc/" in key)
    for slug, stem in (("argon", "Argon"), ("germanium", "Germanium"), ("gold", "Gold"),
                       ("tellurium-mono", "TelluriumMono"), ("neodymium", "Neodymium")):
        files.update({f"families/{slug}/docs/README.md", f"docs/quality/{slug}.md",
                      f"site/assets/fonts/{stem}-Regular.woff2"})
        if slug == "neodymium":
            subsets = [f"f/{prefix}{region}.woff2" for prefix in ("Base", stem, stem + "UI")
                       for region in ("JP", "KR", "SC", "TC", "HK")]
        elif slug == "tellurium-mono":
            subsets = [f"fonts/{stem}-Variable{suffix}.woff2" for suffix in ("", "Italic")]
        else:
            subsets = [f"f/{stem}{suffix}-VF.woff2" for suffix in ("", "-Italic")]
        for folder in (f"families/{slug}/specimen", f"site/{slug}"):
            files.update(f"{folder}/{name}" for name in ["index.html", *subsets])
    return files | {"docs/quality/ledger.json", "system/manifest.json", "pack/families.json",
                    "docs/widths.md", "docs/collection/README.md", "docs/specs/2026-12-15-font-system-design.md",
                    "CHANGELOG.md", "site/index.html", "substitution/45-impossible-os-fonts.conf"}


def run(root, before=None, stage=None):
    with locked(root):
        proof = json.loads(read(root, PROOF), object_pairs_hook=rebuild.unique)
        paths = inventory(root)
        if proof.keys() != paths:
            raise ValueError("incomplete publication inventory")

        def verify(column):
            for key in paths:
                if transaction.digest(read(root, key)) != proof[key][column]:
                    raise ValueError(f"changed during publication {key}")

        if before is None:
            records = json.loads(transaction.read(root, JOURNAL), object_pairs_hook=rebuild.unique)
            if records.keys() != paths or any(records[k][1:3] != proof[k] for k in paths):
                raise ValueError("recovery differs from reviewed inventory")
            del records
            transaction.recover(root, JOURNAL, paths)
            verify(0)
            return

        old, new = {}, {}
        for folder in (before, stage):
            for component in (*reversed(folder.absolute().parents), folder.absolute()):
                rebuild.safe(component)
        for key in sorted(paths):
            old[key], new[key] = read(before, key), read(stage, key)
            if [transaction.digest(old[key]), transaction.digest(new[key])] != proof[key]:
                raise ValueError(f"unreviewed bytes {key}")
            if read(root, key) != old[key]:
                raise ValueError(f"changed during build {key}")
        transaction.publish(root, old, new, JOURNAL, paths, lambda: verify(1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    publish = commands.add_parser("publish")
    publish.add_argument("prior", type=Path)
    publish.add_argument("candidate", type=Path)
    commands.add_parser("recover")
    args = parser.parse_args()
    try:
        if args.action == "recover":
            run(ROOT)
        else:
            run(ROOT, args.prior, args.candidate)
    except (OSError, ValueError) as error:
        sys.exit(f"Variable publication failed: {error}")
