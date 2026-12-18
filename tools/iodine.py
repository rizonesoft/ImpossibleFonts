"""Promote a checked Iodine publication or recover the previous version."""
import argparse
import fcntl
import os
from pathlib import Path
import sys

import molybdenum as transaction
import rebuild

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = "build/iodine-recovery.json"
OUTPUTS = {
    "CHANGELOG.md", "README.md", "LICENSES.md", "docs/collection/README.md", "docs/rebuild.md",
    "pack/families.json", "substitution/45-impossible-os-fonts.conf", "site/index.html",
    "site/assets/fonts/Iodine-Regular.woff2", "site/assets/fonts/licences/Iodine-LICENSE.txt",
    "site/iodine/index.html", "site/iodine/LICENSE.txt", "site/iodine/f/LICENSE-Iodine.txt",
    "site/iodine/f/Iodine-Regular.woff2", "system/Iodine-Regular.ttf", "system/manifest.json",
    "system/licences/iodine/LICENSE.txt",
    *("families/iodine/" + p for p in (
        "LICENSE.txt", "docs/README.md", "docs/codepoints.csv", "docs/coverage.txt", "docs/gaps.csv",
        "docs/iodine-map.json", "docs/iodine.css", "docs/sources.csv", "fonts/ttf/Iodine-Regular.ttf",
        "fonts/woff2/Iodine-Regular.woff2", "source/README.md", "source/specimen_template.html", "specimen/f/LICENSE-Iodine.txt",
        "specimen/f/Iodine-Regular.woff2", "specimen/index.html", "substitution/iodine-font-substitutes.reg")),
}


def promote(root, before, stage):
    old, new = {}, {}
    for key in sorted(OUTPUTS):
        expected = transaction.read(before, key)
        data = transaction.read(stage, key)
        if transaction.read(root, key) != expected:
            raise ValueError(f"changed during build: {key}")
        if expected != data:
            old[key], new[key] = expected, data
    transaction.publish(root, old, new, JOURNAL, OUTPUTS)


def run(root, before=None, stage=None):
    fd = os.open(root, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rebuild.child(root, "build").mkdir(exist_ok=True)
        if before is None:
            transaction.recover(root, JOURNAL, OUTPUTS)
        else:
            promote(root, before, stage)
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    publish = commands.add_parser("publish")
    publish.add_argument("prior", type=Path)
    publish.add_argument("candidate", type=Path)
    commands.add_parser("recover")
    args = parser.parse_args()
    if args.action == "recover":
        run(ROOT)
    else:
        run(ROOT, args.prior, args.candidate)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f"iodine: {exc}")
