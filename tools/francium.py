"""Publish the reviewed Francium files together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/francium/publication.json"
JOURNAL = "build/francium-recovery.json"
STATIC = ("Book", "BookItalic", "Medium", "MediumItalic", "Demi", "DemiItalic",
          "Heavy", "HeavyItalic", "MediumCond", "DemiCond")
VARIABLE = ("Variable[wght]", "Variable-Italic[wght]")
OUTPUTS = {
    "tests/publication_numbers.json", "docs/reviews/02-fonts/calcium/publication.json",
    "CHANGELOG.md", "README.md", "docs/collection/README.md", "docs/rebuild.md", "docs/widths.md",
    "docs/quality/francium.md", "docs/quality/ledger.json", "pack/families.json", "pack/site.json",
    "substitution/45-impossible-os-fonts.conf", "substitution/impossible-os-font-substitutes.reg",
    "site/index.html", "site/assets/fonts/Francium-Regular.woff2", "site/francium/index.html",
    "system/licences/francium/CHANGES-Francium.txt", "system/manifest.json",
    "system/impossible-os-font-substitutes.reg", "tools/site.py", "tools/measure.py", "tools/quality.py",
    *(f"families/{family}/source/make_specimen.py" for family in ("francium", "barium", "iridium", "argon-rounded")),
    *("families/francium/" + key for key in (
        "CHANGES-Francium.txt", "docs/README.md", "source/README.md", "source/common.py",
        "source/build_francium.py", "specimen/index.html", "substitution/francium-font-substitutes.reg",
        "substitution/46-impossible-os-francium.conf")),
}
for style in STATIC + VARIABLE:
    stem = "Francium" + ("" if style in VARIABLE else "-") + style
    folder = "variable" if style in VARIABLE else "ttf"
    OUTPUTS.add(f"families/francium/fonts/{folder}/{stem}.ttf")
    if style in STATIC:
        OUTPUTS.add(f"system/{stem}.ttf")
    for web in ("families/francium/fonts/woff2", "families/francium/specimen/f", "site/francium/f"):
        OUTPUTS.add(f"{web}/{stem}.woff2")


def run(root, before=None, stage=None):
    reviewed(root, before, stage, lambda _: OUTPUTS, PROOF, JOURNAL)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    commands = parser.add_subparsers(dest="action", required=True)
    publish = commands.add_parser("publish")
    publish.add_argument("prior", type=Path)
    publish.add_argument("candidate", type=Path)
    commands.add_parser("recover")
    args = parser.parse_args()
    try:
        if args.action == "recover":
            run(args.root.absolute())
        else:
            run(args.root.absolute(), args.prior, checked(args.candidate))
    except (OSError, ValueError) as error:
        sys.exit(f"Francium publication failed: {error}")
