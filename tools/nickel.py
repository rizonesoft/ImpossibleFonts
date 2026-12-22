"""Publish the reviewed Nickel Mono files together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import amend, reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/nickel-mono/publication.json"
JOURNAL = "build/nickel-recovery.json"
AMENDMENT = "build/nickel-amendment-recovery.json"
HOME = "families/nickel-mono/"
OUTPUTS = {
    "CHANGELOG.md", "README.md", "docs/collection/README.md", "docs/rebuild.md", "docs/widths.md",
    "docs/quality/ledger.json", "docs/quality/nickel-mono.md", "pack/bases.json", "pack/families.json",
    *(f"docs/reviews/02-fonts/{name}/publication.json" for name in ("calcium", "francium", "germanium")),
    "site/index.html", "site/assets/fonts/NickelMono-Regular.woff2", "site/assets/fonts/licences/NickelMono-OFL.txt",
    "substitution/45-impossible-os-fonts.conf", "substitution/impossible-os-font-substitutes.reg",
    "system/impossible-os-font-substitutes.reg", "system/licences/nickel-mono/OFL.txt", "system/manifest.json",
    "tests/publication_numbers.json",
    *(HOME + key for key in (
        "OFL.txt", "config/45-nickel-mono.conf", "docs/README.md", "source/README.md",
        "source/base/SourceCodePro-OFL.txt", "source/base/SourceCodePro[wght].ttf",
        *(f"source/tools/{name}.py" for name in ("build_nickel", "cyrillic", "finish_nickel", "specimen")))),
    *(f"{folder}/{key}" for folder in (HOME + "specimen", "site/nickel-mono") for key in (
        "index.html", "fonts/NickelMono-Variable.woff2", "fonts/NickelMono-VariableItalic.woff2")),
    "site/nickel-mono/OFL.txt",
}
for slope in ("", "Italic"):
    OUTPUTS |= {HOME + f"fonts/variable/NickelMono{slope and '-Italic'}[wght].ttf",
                HOME + f"fonts/woff2/NickelMono-Variable{slope}.woff2"}
    for weight in ("ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"):
        stem = "NickelMono-" + ("Italic" if slope and weight == "Regular" else weight + slope)
        OUTPUTS |= {HOME + f"fonts/ttf/{stem}.ttf", HOME + f"fonts/woff2/{stem}.woff2", f"system/{stem}.ttf"}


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
        sys.exit(f"Nickel Mono publication failed: {error}")
