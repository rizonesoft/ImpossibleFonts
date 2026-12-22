"""Publish the reviewed Cesium files together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import amend, reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/cesium/publication.json"
JOURNAL = "build/cesium-recovery.json"
AMENDMENT = "build/cesium-amendment-recovery.json"
HOME = "families/cesium/"
OUTPUTS = {
    "CHANGELOG.md", "docs/collection/README.md", "docs/widths.md",
    "docs/quality/cesium.md", "docs/quality/ledger.json", "pack/families.json",
    *(f"docs/reviews/02-fonts/{name}/publication.json"
      for name in ("calcium", "francium", "germanium", "nickel-mono", "serif")),
    "site/index.html", "site/cesium/index.html", "site/assets/fonts/Cesium-Regular.woff2",
    "substitution/45-impossible-os-fonts.conf", "system/licences/cesium/CHANGES-Cesium.txt", "system/manifest.json",
    "tests/publication_numbers.json",
    *(HOME + key for key in ("CHANGES-Cesium.txt", "docs/README.md", "source/build_tg.py", "source/cyrillic_post.py",
                             "source/specimen_cesium.py", "specimen/index.html")),
}
for style in ("Regular", "Italic", "Bold", "BoldItalic"):
    name = f"Cesium-{style}"
    OUTPUTS |= {HOME + f"fonts/ttf/{name}.ttf", f"system/{name}.ttf",
                *(f"{folder}/{name}.woff2" for folder in (HOME + "fonts/woff2", HOME + "specimen/f", "site/cesium/f"))}


def run(root, before=None, stage=None):
    reviewed(root, before, stage, lambda _: OUTPUTS, PROOF, JOURNAL)


def revise(root, before=None, stage=None):
    amend(root, before, stage, lambda _: OUTPUTS, PROOF, AMENDMENT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    commands = parser.add_subparsers(dest="action", required=True)
    for name, text in (("publish", "install the release"), ("amend", "install a later edit and its proof")):
        command = commands.add_parser(name, help=text)
        command.add_argument("prior", type=Path)
        command.add_argument("candidate", type=Path)
    commands.add_parser("recover")
    args = parser.parse_args()
    try:
        if args.action == "recover":
            (revise if (args.root / AMENDMENT).exists() else run)(args.root.absolute())
        else:
            (revise if args.action == "amend" else run)(args.root.absolute(), args.prior, checked(args.candidate))
    except (OSError, ValueError) as error:
        sys.exit(f"Cesium publication failed: {error}")
