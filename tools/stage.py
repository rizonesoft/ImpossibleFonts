"""Check a stage before anything is published from it.

A stage is a separate worktree with one commit that holds the whole release. `check` runs the pack check, the site
check and the whole suite there, and leaves a receipt with the stage's tree. The publishers ask for that receipt.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

RECEIPT = "build/stage-check.json"
CHECKS = {
    "pack": ["tools/pack.py", "check"],
    "site": ["tools/site.py", "check"],
    "suite": ["-m", "unittest", "discover", "-s", "tests"],
}


def tree(stage):
    """The tree of a stage whose files are the committed ones."""
    def git(*command):
        return subprocess.run(["git", "-C", str(stage), *command], capture_output=True, text=True, check=True, timeout=60).stdout.strip()
    try:
        top = Path(git("rev-parse", "--show-toplevel"))
        if top != Path(stage).resolve():
            raise ValueError(f"{stage}: not the root of a checkout")
        if git("status", "--porcelain"):
            raise ValueError(f"{stage}: the stage has files that are not committed")
        return git("rev-parse", "HEAD^{tree}")
    except subprocess.CalledProcessError as error:
        raise ValueError(f"{stage}: not a checkout: {error.stderr.strip()}") from error


def check(stage):
    """Run every check. The receipt appears only when all of them passed on an unchanged tree."""
    receipt = Path(stage) / RECEIPT
    receipt.unlink(missing_ok=True)
    before = tree(stage)
    for name, command in CHECKS.items():
        print(f"{name}: started", flush=True)
        done = subprocess.run([sys.executable, *command], cwd=stage)
        if done.returncode:
            raise ValueError(f"{name} failed with {done.returncode}")
    if tree(stage) != before:
        raise ValueError("the stage changed during its checks")
    receipt.parent.mkdir(exist_ok=True)
    draft = receipt.with_suffix(".tmp")
    draft.write_text(json.dumps({"tree": before, "passed": sorted(CHECKS)}) + "\n", encoding="utf-8")
    os.replace(draft, receipt)
    print(f"stage {before} passed: {', '.join(CHECKS)}")


def checked(stage):
    """Refuse a stage whose checks did not pass on exactly these files."""
    try:
        said = json.loads((Path(stage) / RECEIPT).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"unchecked stage: run tools/stage.py check {stage}") from error
    if said != {"tree": tree(stage), "passed": sorted(CHECKS)}:
        raise ValueError(f"the stage changed after its checks: run tools/stage.py check {stage}")
    return stage


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check"])
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()
    try:
        check(args.stage)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"stage: {error}")
