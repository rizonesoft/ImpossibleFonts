"""Publish the reviewed Barium, Copper, Iridium and Francium files together or restore the prior set."""
import argparse
from pathlib import Path
import sys

from stage import checked
from variable import amend, reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/display/publication.json"
JOURNAL = "build/display-recovery.json"
AMENDMENT = "build/display-amendment-recovery.json"
WEIGHTS = "Light", "SemiLight", "Regular", "SemiBold", "Bold"
STYLES = {
    "barium": ["SemiCondensed", "Condensed", *WEIGHTS, *(weight + width for weight in WEIGHTS if weight != "Regular"
                                                         for width in ("SemiCondensed", "Condensed"))],
    "copper": ["Light", "LightItalic", "Regular", "Italic", "Bold", "BoldItalic"],
    "iridium": ["Regular"],
    "francium": ["Book", "BookItalic", "Medium", "MediumItalic", "Demi", "DemiItalic", "Heavy", "HeavyItalic",
                 "MediumCond", "DemiCond"],
}
VARIABLE = "FranciumVariable[wght]", "FranciumVariable-Italic[wght]"
DONORS = {
    "barium": ["sofiasans/OFL.txt", *(f"sofiasans/SofiaSans{width}Condensed[wght].ttf" for width in ("Semi", "", "Extra"))],
    "copper": ["base/PlaypenSans-OFL.txt", "base/PlaypenSans[wght].ttf"],
    "iridium": ["sofiasans/OFL.txt", "sofiasans/SofiaSansExtraCondensed[wght].ttf"],
    "francium": ["commissioner/OFL.txt", "commissioner/Commissioner[FLAR,VOLM,slnt,wght].ttf"],
}
OUTPUTS = {
    "CHANGELOG.md", "README.md", "docs/collection/README.md", "docs/rebuild.md", "docs/widths.md",
    "docs/quality/ledger.json", "pack/bases.json", "pack/families.json",
    *(f"docs/reviews/02-fonts/{name}/publication.json"
      for name in ("calcium", "cesium", "francium", "germanium", "nickel-mono", "serif")),
    "families/argon-rounded/source/make_specimen.py", "families/barium/source/display_scripts.py",
    "families/copper/source/specimen_copper.py", "families/copper/source/specimen_lib.py",
    "site/index.html", "substitution/45-impossible-os-fonts.conf", "system/manifest.json", "tests/publication_numbers.json",
}
for slug, styles in STYLES.items():
    home, name = f"families/{slug}/", slug.title()
    texts = ["OFL.txt"] + ([] if slug == "copper" else [f"CHANGES-{name}.txt"])
    OUTPUTS |= {
        f"docs/quality/{slug}.md", *(home + key for key in ("docs/README.md", "source/README.md", "specimen/index.html")),
        *(home + text for text in texts), *(f"system/licences/{slug}/{text}" for text in texts),
        home + f"source/build_{slug}.py", f"site/{slug}/index.html",
        f"site/{slug}/OFL.txt", f"site/assets/fonts/licences/{name}-OFL.txt",
        f"site/assets/fonts/{name}-Regular.woff2", *(home + "source/" + key for key in DONORS[slug]),
    }
    if slug != "copper":
        OUTPUTS |= {home + "source/common.py", home + "source/make_specimen.py"}
    for style in styles:
        OUTPUTS |= {home + f"fonts/ttf/{name}-{style}.ttf", f"system/{name}-{style}.ttf",
                    *(f"{folder}/{name}-{style}.woff2" for folder in
                      (home + "fonts/woff2", home + "specimen/f", f"site/{slug}/f"))}
for name in VARIABLE:
    OUTPUTS |= {f"families/francium/fonts/variable/{name}.ttf",
                *(f"{folder}/{name}.woff2" for folder in
                  ("families/francium/fonts/woff2", "families/francium/specimen/f", "site/francium/f"))}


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
        sys.exit(f"Display publication failed: {error}")
