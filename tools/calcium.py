"""Publish or recover a reviewed Calcium build in the main checkout."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import sys

import molybdenum as transaction
import rebuild

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = "build/calcium-recovery.json"
PROOF = "docs/reviews/02-fonts/calcium/publication.json"
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")
OUTPUTS = {
    "CHANGELOG.md", "README.md", "docs/collection/README.md", "docs/rebuild.md", "docs/widths.md",
    "docs/quality/calcium.md", "docs/quality/ledger.json", "pack/families.json",
    "substitution/45-impossible-os-fonts.conf", "site/index.html", "site/assets/fonts/Calcium-Regular.woff2",
    "site/assets/fonts/licences/Calcium-OFL.txt", "site/calcium/OFL.txt", "site/calcium/index.html",
    "system/licences/calcium/OFL.txt", "system/manifest.json",
    *("families/calcium/" + path for path in ("OFL.txt", "docs/README.md", "source/README.md",
        "source/gen.py", "source/template.html", "specimen/index.html")),
    *(f"{folder}/Calcium-{style}.{suffix}" for style in STYLES for folder, suffix in (
        ("families/calcium/fonts/ttf", "ttf"), ("families/calcium/fonts/woff2", "woff2"),
        ("families/calcium/specimen/f", "woff2"), ("site/calcium/f", "woff2"), ("system", "ttf"))),
}


@contextmanager
def locked(root):
    fd = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rebuild.child(root, "build").mkdir(exist_ok=True)
        yield
    finally:
        os.close(fd)


def read(root, key):
    return transaction.read(root, key, limit=64 * 1024**2)


def run(root, before=None, stage=None):
    with locked(root):
        if before is None:
            transaction.recover(root, JOURNAL, OUTPUTS)
            return
        proof = json.loads(read(root, PROOF), object_pairs_hook=rebuild.unique)
        if proof.keys() != OUTPUTS:
            raise ValueError("incomplete Calcium inventory")
        old, new = {}, {}
        for key in sorted(OUTPUTS):
            prior = read(before, key)
            data = read(stage, key)
            if transaction.digest(data) != proof[key] and (prior != data or "calcium" in key.lower()):
                raise ValueError(f"unreviewed output {key}")
            if read(root, key) != prior:
                raise ValueError(f"changed during build {key}")
            if prior != data:
                old[key], new[key] = prior, data

        def verify():
            for key in OUTPUTS:
                if read(root, key) != read(stage, key):
                    raise ValueError(f"changed during promotion {key}")

        transaction.publish(root, old, new, JOURNAL, OUTPUTS, verify)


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
        sys.exit(f"Calcium publication failed: {error}")
