"""Publish the reviewed variable font migration or restore its prior inventory."""
import argparse
import json
from pathlib import Path
import sys

from calcium import locked, read
import molybdenum as transaction
import rebuild
from stage import checked

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = "build/variable-recovery.json"
PROOF = "docs/reviews/02-fonts/variable/publication.json"


def inventory(root):
    baseline = json.loads(read(root, "tests/variable_baseline.json"), object_pairs_hook=rebuild.unique)
    files = {key.split("#")[0] for key in baseline}
    files.update("system/" + Path(key).name for key in list(files) if "/ttf/" in key or "/otc/" in key)
    for slug, stem in (("argon", "Argon"), ("germanium", "Germanium"), ("gold", "Gold"),
                       ("tellurium-mono", "TelluriumMono"), ("neodymium", "Neodymium")):
        files.update({f"families/{slug}/docs/README.md", f"docs/quality/{slug}.md",
                      f"site/assets/fonts/{stem}-Regular.woff2"})
        if slug == "neodymium":
            subsets = [f"f/{prefix}{region}.woff2" for prefix in ("Base", stem, stem + "UI")
                       for region in ("JP", "KR", "SC", "TC", "HK")]
        elif slug == "tellurium-mono":
            subsets = [f"fonts/{stem}-Variable{suffix}.woff2" for suffix in ("", "Italic")]
        else:
            subsets = [f"f/{stem}{suffix}-VF.woff2" for suffix in ("", "-Italic")]
        for folder in (f"families/{slug}/specimen", f"site/{slug}"):
            files.update(f"{folder}/{name}" for name in ["index.html", *subsets])
    return files | {"docs/quality/ledger.json", "system/manifest.json", "pack/families.json",
                    "docs/widths.md", "docs/collection/README.md", "docs/specs/2026-12-15-font-system-design.md",
                    "CHANGELOG.md", "site/index.html", "substitution/45-impossible-os-fonts.conf"}


def run(root, before=None, stage=None):
    reviewed(root, before, stage, inventory, PROOF, JOURNAL)


def reviewed(root, before, stage, inventory, proof_path, journal):
    """Install a complete reviewed set, allowing new files only with a null prior hash."""
    def prior(folder, key):
        return transaction.optional(folder, key, limit=64 * 1024**2)

    with locked(root):
        paths = inventory(root)
        proof = json.loads(read(root, proof_path), object_pairs_hook=rebuild.unique)
        if proof.keys() != paths:
            raise ValueError("incomplete publication inventory")

        def verify(column):
            for key in paths:
                if transaction.fingerprint(prior(root, key)) != proof[key][column]:
                    raise ValueError(f"changed during publication {key}")

        if before is None:
            transaction.recover(root, journal, paths, proof=proof)
            verify(0)
            return

        old, new = {}, {}
        for folder in (before, stage):
            for component in (*reversed(folder.absolute().parents), folder.absolute()):
                rebuild.safe(component)
        for key in sorted(paths):
            old[key], new[key] = prior(before, key), read(stage, key)
            if [transaction.fingerprint(old[key]), transaction.digest(new[key])] != proof[key]:
                raise ValueError(f"unreviewed bytes {key}")
            if prior(root, key) != old[key]:
                raise ValueError(f"changed during build {key}")
        transaction.publish(root, old, new, journal, paths, lambda: verify(1))


def amend(root, before, stage, inventory, proof_path, journal):
    """Install a later edit of published files with its proof. Without checkouts, restore an interrupted one."""
    outputs = {*inventory(root), proof_path}
    with locked(root):
        if before is None:
            transaction.recover(root, journal, outputs)
            return
        proofs = [json.loads(read(folder, proof_path), object_pairs_hook=rebuild.unique) for folder in (before, stage)]
        if any(proof.keys() != outputs - {proof_path} for proof in proofs) or any(
                proofs[0][key][0] != proofs[1][key][0] for key in proofs[0]):
            raise ValueError("amendment differs from the published inventory")
        paths = [key for key in sorted(proofs[0]) if proofs[0][key][1] != proofs[1][key][1]]
        if not paths:
            raise ValueError("nothing to amend")
        for key, (_, digest) in proofs[0].items():
            if transaction.digest(transaction.read(root, key, limit=64 * 1024**2)) != digest:
                raise ValueError(f"changed since publication {key}")
        old, new = {}, {}
        for key in (*paths, proof_path):
            old[key], new[key] = (transaction.read(folder, key, limit=64 * 1024**2) for folder in (before, stage))
            if key != proof_path and [transaction.digest(old[key]), transaction.digest(new[key])] != [
                    proof[key][1] for proof in proofs]:
                raise ValueError(f"unreviewed bytes {key}")
            if transaction.read(root, key, limit=64 * 1024**2) != old[key]:
                raise ValueError(f"changed since publication {key}")
        transaction.publish(root, old, new, journal, outputs)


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
            run(ROOT, args.prior, checked(args.candidate))
    except (OSError, ValueError) as error:
        sys.exit(f"Variable publication failed: {error}")
