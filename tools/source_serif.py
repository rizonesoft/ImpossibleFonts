"""Publish the reviewed Calcium and Germanium files together or restore the prior set.

Both families take Greek and Cyrillic from Source Serif 4 through one module, so a change of it changes both."""
import argparse
from pathlib import Path
import sys

import calcium
import germanium
from stage import checked
from variable import reviewed

ROOT = Path(__file__).resolve().parents[1]
PROOF = "docs/reviews/02-fonts/source-serif/publication.json"
JOURNAL = "build/source-serif-recovery.json"
OUTPUTS = calcium.OUTPUTS | germanium.OUTPUTS | {
    calcium.PROOF, germanium.PROOF, "tests/fixtures/speed.json",
    *(f"docs/reviews/02-fonts/{name}/publication.json" for name in
      ("cesium", "display", "francium", "iodine", "limits", "nickel-mono", "serif")),
    *(f"families/calcium/source/{name}.py" for name in ("alphabets", "build_calcium_1100")),
    *(f"families/germanium/source/{name}.py" for name in ("build_germanium_1100", "scripts_vf")),
    # What the pack and the site make from these fonts, or name with the release.
    "docs/limits.md", "docs/manifest.md", "identity/impossible-fonts/inputs.json", "substitution/optional-marlett-molybdenum.reg",
    *(f"families/calcium/substitution/{name}" for name in ("46-impossible-os-calcium.conf", "calcium-font-substitutes.reg")),
    *(f"site/assets/tiles/{slug}.woff2" for slug in ("calcium", "germanium")),
    *(f"site/type/germanium/Germanium-{style}.woff2" for style in
      ("Regular", "Italic", "Medium", "MediumItalic", "SemiBold", "SemiBoldItalic", "Bold", "BoldItalic")),
}


def run(root, before=None, stage=None):
    reviewed(root, before, stage, lambda _: OUTPUTS, PROOF, JOURNAL)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    commands = parser.add_subparsers(dest="action", required=True)
    publish = commands.add_parser("publish", help="install the release")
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
        sys.exit(f"Source Serif publication failed: {error}")
