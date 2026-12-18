"""Rebuild the Molybdenum family, site and pack together from a Linux checkout."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import rebuild

ROOT = Path(__file__).resolve().parents[1]
FAMILY = "families/molybdenum"
JOURNAL = "build/molybdenum-recovery.json"
OUTPUTS = {
    "site/assets/fonts/Molybdenum-Regular.woff2", "site/molybdenum/f/Molybdenum-Regular.woff2",
    "site/molybdenum/index.html", "system/Molybdenum-Regular.ttf", "system/manifest.json",
    *(f"{FAMILY}/{name}" for name in (
        "fonts/ttf/Molybdenum-Regular.ttf", "fonts/woff2/Molybdenum-Regular.woff2",
        "docs/molybdenum-mapping.csv", "docs/molybdenum-mapping.md",
        "docs/checks/review/molybdenum-controls.png", "docs/checks/review/molybdenum-slots.png",
        "samples/molybdenum-controls.png", "samples/molybdenum-sample.png", "samples/molybdenum-sample.txt",
        "specimen/f/Molybdenum-Regular.woff2", "specimen/index.html")),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(root, name):
    path = rebuild.child(root, name)
    before = path.lstat()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())):
            raise ValueError(f"replaced input {name}")
        data = stream.read(before.st_size + 1)
    after = rebuild.child(root, name).lstat()
    if not os.path.samestat(before, after) or before.st_ctime_ns != after.st_ctime_ns or len(data) != before.st_size:
        raise ValueError(f"unstable input {name}")
    return data


def sync(folder):
    fd = os.open(folder, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            tmp.chmod(0o644 if not path.name.endswith("-recovery.json") else 0o600)
            tmp.replace(path)
            sync(path.parent)
        finally:
            tmp.unlink(missing_ok=True)


def complete(root, expected, journal_name):
    for name, data in expected.items():
        if read(root, name) != data:
            raise ValueError(f"verification failed for {name}")
    (root / journal_name).unlink()
    sync(root / "build")


def recover(root, journal_name=JOURNAL, outputs=OUTPUTS):
    records = json.loads(read(root, journal_name))
    if not isinstance(records, dict) or not records or not records.keys() <= outputs:
        raise ValueError("invalid recovery file")
    original = {}
    for name, record in records.items():
        if not isinstance(record, list) or len(record) not in (3, 4) or not all(isinstance(v, str) for v in record):
            raise ValueError("invalid recovery entry")
        encoded, before, after = record[:3]
        # A journal from the first publisher has only the candidate digest.
        if len(record) == 4 and digest(base64.b64decode(record[3], validate=True)) != after:
            raise ValueError(f"damaged candidate copy for {name}")
        original[name] = base64.b64decode(encoded, validate=True)
        if digest(original[name]) != before or digest(read(root, name)) not in (before, after):
            raise ValueError(f"intervening change to {name}")
    for name, data in original.items():
        current = read(root, name)
        if current != data:
            if digest(current) != records[name][2]:
                raise ValueError(f"intervening change to {name}")
            replace(root / name, data)
    complete(root, original, journal_name)


def publish(root, original, candidate, journal_name=JOURNAL, outputs=OUTPUTS):
    journal = rebuild.child(root, journal_name)
    if journal.exists() or not original.keys() <= outputs or original.keys() != candidate.keys():
        raise ValueError("invalid publication or recovery pending")
    if not original:
        return
    records = {name: [base64.b64encode(data).decode(), digest(data), digest(candidate[name]),
                      base64.b64encode(candidate[name]).decode()]
               for name, data in original.items()}
    payload = json.dumps(records).encode()
    replace(journal, payload)
    if read(root, journal_name) != payload:
        raise ValueError("recovery journal readback failed")
    try:
        for name, data in candidate.items():
            if read(root, name) != original[name]:
                raise ValueError(f"changed during build: {name}")
            replace(root / name, data)
        complete(root, candidate, journal_name)
    except BaseException:
        if journal.exists():
            recover(root, journal_name, outputs)
        raise


def generate(stage):
    home = stage / FAMILY
    work = stage / "build"
    work.mkdir()
    shutil.copytree(home / "specimen/f", work / "ui")

    def run(*args, build=True):
        requirements = "tools/requirements-build.txt" if build else "tools/requirements.txt"
        rebuild.command(["uv", "run", "--no-project", "--python", "3.13", "--with-requirements",
                         requirements, "python", "-I", *args], stage)

    src = home / "source"
    font = home / "fonts/ttf/Molybdenum-Regular.ttf"
    run(src / "build_molybdenum.py", work / "raw.ttf", work / "mapping.csv")
    run("-m", "ttfautohint", "--symbol", "--no-info", "--windows-compatibility", work / "raw.ttf", work / "hinted.ttf")
    run(src / "finish.py", work / "hinted.ttf", font, home / "fonts/woff2/Molybdenum-Regular.woff2")
    run(src / "make_docs.py", "molybdenum", font, work / "mapping.csv", home)
    sheet = home / "samples/molybdenum-controls.png"
    run(src / "sheet_molyb.py", font, sheet)
    run(src / "gen_specimen.py", "molybdenum", home, work / "ui")
    run(src / "sheet.py", font, work / "review")
    review = home / "docs/checks/review"
    shutil.copyfile(sheet, review / sheet.name)
    shutil.copyfile(work / "review-grid.png", review / "molybdenum-slots.png")
    for action in ("build", "check"):
        for tool in ("tools/site.py", "tools/pack.py"):
            run(tool, action, build=False)


def build(root):
    paths = ["families", "site", "substitution", "system", "pack", "tools/site.py", "tools/pack.py",
             "tools/requirements*.txt", ".codex/skills/font-family-builder/scripts/check_site.py"]
    names = subprocess.check_output(["git", "ls-files", "-z", "--", *paths], cwd=root).decode().split("\0")[:-1]
    if not OUTPUTS <= set(names):
        raise ValueError("incomplete Molybdenum checkout")
    with tempfile.TemporaryDirectory(dir=root / "build") as directory:
        stage = Path(directory)
        prior = {}
        for name in names:
            data = read(root, name)
            prior[name] = digest(data)
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        generate(stage)
        old, new = {}, {}
        for name in names:
            current = read(root, name)
            if digest(current) != prior[name]:
                raise ValueError(f"changed during build: {name}")
            generated = read(stage, name)
            if current != generated:
                if name not in OUTPUTS:
                    raise ValueError(f"unexpected change: {name}")
                old[name], new[name] = current, generated
        publish(root, old, new)
        print(f"Molybdenum verified, {len(new)} files updated")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "recover"))
    args = parser.parse_args()
    fd = os.open(ROOT, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rebuild.child(ROOT, "build").mkdir(exist_ok=True)
        if args.action == "recover":
            recover(ROOT)
        elif rebuild.child(ROOT, JOURNAL).exists():
            raise ValueError("recovery pending, run tools/molybdenum.py recover")
        else:
            build(ROOT)
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"molybdenum: {exc}")
