"""Publish the reviewed Platinum, Boron and Cerium files together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import amend, reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/serif/publication.json"
JOURNAL = "build/serif-recovery.json"
AMENDMENT = "build/serif-amendment-recovery.json"
FAMILIES = {
    "platinum": ("build_platinum", "P052", ("Roman", "Italic", "Bold", "BoldItalic")),
    "boron": ("build_tg", "URWBookman", ("Light", "LightItalic", "Demi", "DemiItalic")),
    "cerium": ("build_tg", "C059", ("Roman", "Italic", "Bold", "BdIta")),
}
OUTPUTS = {
    "CHANGELOG.md", "README.md", "docs/collection/README.md", "docs/rebuild.md", "docs/widths.md",
    "docs/quality/ledger.json", "pack/bases.json", "pack/families.json",
    *(f"docs/reviews/02-fonts/{name}/publication.json" for name in ("calcium", "francium", "germanium", "nickel-mono")),
    "families/platinum/source/cyrillic_urw.py", *(f"families/{slug}/source/make_specimen.py" for slug in ("gold", "platinum")),
    *(f"families/{slug}/source/specimen_config.py" for slug in ("boron", "cerium", "silicon")),
    "site/index.html", "substitution/45-impossible-os-fonts.conf", "substitution/impossible-os-font-substitutes.reg",
    "system/impossible-os-font-substitutes.reg", "system/manifest.json", "tests/publication_numbers.json",
}
for slug, (recipe, donor, cuts) in FAMILIES.items():
    home, name = f"families/{slug}/", slug.title()
    OUTPUTS |= {
        f"docs/quality/{slug}.md", home + f"CHANGES-{name}.txt", home + "docs/README.md", home + "source/README.md",
        home + f"source/{recipe}.py", home + f"substitution/46-impossible-os-{slug}.conf",
        f"site/assets/fonts/{name}-Regular.woff2", f"system/licences/{slug}/CHANGES-{name}.txt",
        *(home + f"source/base/{donor}-{cut}.otf" for cut in cuts),
        *(f"{folder}/{key}" for folder in (home + "specimen", f"site/{slug}") for key in ("index.html",)),
    }
    for style in ("Regular", "Italic", "Bold", "BoldItalic"):
        OUTPUTS |= {home + f"fonts/ttf/{name}-{style}.ttf", home + f"fonts/woff2/{name}-{style}.woff2",
                    home + f"specimen/f/{name}-{style}.woff2", f"site/{slug}/f/{name}-{style}.woff2", f"system/{name}-{style}.ttf"}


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
        sys.exit(f"Serif publication failed: {error}")
