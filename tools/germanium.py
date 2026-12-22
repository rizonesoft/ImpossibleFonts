"""Publish the reviewed Germanium files together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import amend, reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/germanium/publication.json"
JOURNAL = "build/germanium-recovery.json"
AMENDMENT = "build/germanium-amendment-recovery.json"
OUTPUTS = {
    "CHANGELOG.md",
    "docs/reviews/02-fonts/windows/README.md",
    "docs/reviews/02-fonts/windows/clipped.json",
    "families/germanium/OFL.txt",
    "pack/bases.json",
    "README.md",
    "docs/collection/README.md",
    "docs/quality/germanium.md",
    "docs/quality/ledger.json",
    "docs/rebuild.md",
    "docs/reviews/02-fonts/calcium/publication.json",
    "docs/reviews/02-fonts/francium/publication.json",
    "docs/widths.md",
    "families/germanium/docs/README.md",
    "families/germanium/source/README.md",
    "families/germanium/source/template.html",
    "families/germanium/specimen/f/Germanium-Italic-VF.woff2",
    "families/germanium/specimen/f/Germanium-VF.woff2",
    "families/germanium/specimen/index.html",
    "families/germanium/substitution/46-impossible-os-germanium.conf",
    "families/germanium/substitution/germanium-font-substitutes.reg",
    "families/titanium/source/make_specimen.py",
    "pack/families.json",
    "site/assets/fonts/Germanium-Regular.woff2",
    "site/assets/fonts/licences/Germanium-OFL.txt",
    "site/germanium/OFL.txt",
    "site/germanium/f/Germanium-Italic-VF.woff2",
    "site/germanium/f/Germanium-VF.woff2",
    "site/germanium/index.html",
    "site/index.html",
    "substitution/45-impossible-os-fonts.conf",
    "substitution/impossible-os-font-substitutes.reg",
    "system/impossible-os-font-substitutes.reg",
    "system/licences/germanium/OFL.txt",
    "system/manifest.json",
    "tests/publication_numbers.json",
    "tests/variable_baseline.json",
}
for slope in ("", "Italic"):
    for weight in ("Regular", "Medium", "SemiBold", "Bold", "Variable"):
        if weight == "Variable":
            stem = "Germanium" + ("-Italic" if slope else "") + "[wght]"
            folder = "variable"
        else:
            stem = "Germanium-" + ("Italic" if slope and weight == "Regular" else weight + slope)
            folder = "ttf"
            OUTPUTS.add(f"system/{stem}.ttf")
        OUTPUTS.update({f"families/germanium/fonts/{folder}/{stem}.ttf",
                        f"families/germanium/fonts/woff2/{stem}.woff2"})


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
        sys.exit(f"Germanium publication failed: {error}")
