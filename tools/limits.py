"""Publish docs/limits.md, Lutetium Mono 1.003 and the default serif together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import amend, reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/limits/publication.json"
JOURNAL = "build/limits-recovery.json"
AMENDMENT = "build/limits-amendment-recovery.json"
HOME = "families/lutetium-mono/"
OUTPUTS = {
    "CHANGELOG.md", "docs/collection/README.md", "docs/limits.md", "docs/widths.md",
    "docs/quality/lutetium-mono.md", "docs/quality/ledger.json", "pack/families.json",
    *(f"docs/reviews/02-fonts/{name}/publication.json"
      for name in ("calcium", "cesium", "display", "francium", "germanium", "nickel-mono", "serif")),
    "site/index.html", "site/lutetium-mono/index.html", "site/assets/fonts/LutetiumMono-Regular.woff2",
    "substitution/45-impossible-os-fonts.conf", "substitution/impossible-os-font-substitutes.reg",
    "substitution/optional-marlett-molybdenum.reg", "system/impossible-os-font-substitutes.reg",
    "system/manifest.json", "tests/publication_numbers.json",
    *(HOME + key for key in ("docs/README.md", "source/tools/build_lutetium.py", "specimen/index.html")),
}
for style in ("Regular", "Oblique", "Bold", "BoldOblique"):
    name = f"LutetiumMono-{style}"
    OUTPUTS |= {HOME + f"fonts/ttf/{name}.ttf", f"system/{name}.ttf",
                *(f"{folder}/{name}.woff2" for folder in
                  (HOME + "fonts/woff2", HOME + "specimen/fonts", "site/lutetium-mono/fonts"))}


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
        sys.exit(f"Limits publication failed: {error}")
