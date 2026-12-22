"""Rebuild the Molybdenum family, site and pack together from a Linux checkout."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
import re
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


def read(root, name, *, limit=None):
    path = rebuild.child(root, name)
    before = path.lstat()
    if limit is not None and before.st_size > limit:
        raise ValueError(f"oversized input {name}")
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


def move_new(src, dest):
    """Install only into a vacant name, including during rollback."""
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(src), -100, os.fsencode(dest), 1):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), dest)
    sync(dest.parent)
    if src.parent != dest.parent:
        sync(src.parent)


def replace(path, data):
    # Keep the inode anonymous until it is durable and verified. A killed
    # publisher cannot leave a partial sibling in a pack or specimen.
    fd = os.open(path.parent, os.O_TMPFILE | os.O_RDWR, 0o600)
    with os.fdopen(fd, "w+b") as stream:
        if stream.write(data) != len(data):
            raise OSError("incomplete publication write")
        stream.flush()
        os.fchmod(fd, 0o600 if path.name.endswith("-recovery.json") else 0o644)
        os.fsync(fd)
        stream.seek(0)
        if stream.read(len(data) + 1) != data:
            raise OSError("publication readback failed")
        # linkat follows the open descriptor and refuses an occupied name.
        os.link(f"/proc/self/fd/{fd}", path, src_dir_fd=fd, follow_symlinks=True)
        sync(path.parent)


def optional(root, name, *, limit=None):
    try:
        return read(root, name, limit=limit)
    except FileNotFoundError:
        if rebuild.child(root, name).exists():
            raise
        return None


def fingerprint(data):
    return None if data is None else digest(data)


def retire(root, name, expected, destination):
    # No check-then-overwrite. Move the actual inode out first. Retain it
    # even on success so writers with an existing descriptor lose no bytes.
    path = rebuild.child(root, name)
    move_new(path, destination)
    if fingerprint(optional(destination.parent, destination.name)) != expected:
        move_new(destination, path)
        raise ValueError(f"intervening change to {name}")


def complete(root, expected, journal_name, verify=None):
    for name, data in expected.items():
        if optional(root, name) != data:
            raise ValueError(f"verification failed for {name}")
    if verify:
        verify()
    (root / journal_name).unlink()
    sync(root / "build")


# Two base64 copies of the largest reviewed inventory (237 MiB each)
# plus paths and hashes. Enforce the same bound before any promotion.
JOURNAL_LIMIT = 768 * 1024**2


def recover(root, journal_name=JOURNAL, outputs=OUTPUTS, *, proof=None):
    records = json.loads(read(root, journal_name, limit=JOURNAL_LIMIT), object_pairs_hook=rebuild.unique)
    if not isinstance(records, dict) or not records or not records.keys() <= outputs:
        raise ValueError("invalid recovery file")
    if proof is not None and (records.keys() != outputs or any(
            not isinstance(value, list) or value[1:3] != proof[key] for key, value in records.items())):
        raise ValueError("recovery differs from reviewed inventory")
    original = {}
    for name, record in records.items():
        if not isinstance(record, list) or len(record) not in (3, 4, 5):
            raise ValueError("invalid recovery entry")
        encoded, before, after = record[:3]
        if len(record) == 5 and not re.fullmatch(r"build/retired-[^/]+/[0-9]+", str(record[4])):
            raise ValueError("invalid recovery entry")
        if len(record) >= 4 and (None if record[3] is None else digest(base64.b64decode(record[3], validate=True))) != after:
            raise ValueError(f"damaged candidate copy for {name}")
        original[name] = None if encoded is None else base64.b64decode(encoded, validate=True)
        if fingerprint(original[name]) != before:
            raise ValueError(f"damaged original copy for {name}")
        current = fingerprint(optional(root, name))
        if current not in (before, after):
            if current is not None or len(record) != 5:
                raise ValueError(f"intervening change to {name}")
            # A kill between retirement and installation leaves a vacant slot.
            retired = rebuild.child(root, record[4])
            if fingerprint(optional(retired.parent, retired.name)) != before:
                raise ValueError(f"missing retirement evidence for {name}")
    for name, data in original.items():
        current = optional(root, name)
        if current != data:
            retired = rebuild.child(root, records[name][4]) if len(records[name]) == 5 else None
            if current is not None:
                if digest(current) != records[name][2]:
                    raise ValueError(f"intervening change to {name}")
                if retired and retired.parent.is_dir():
                    saved = retired.with_name(retired.name + "-candidate")
                else:
                    saved = Path(tempfile.mkdtemp(dir=root / "build", prefix="rollback-")) / Path(name).name
                retire(root, name, digest(current), saved)
            if data is not None:
                try:
                    # The retired original is still on the disk. Moving it back
                    # needs no room for its data, so a full disk cannot stop it.
                    if retired and fingerprint(optional(retired.parent, retired.name)) == records[name][1]:
                        move_new(retired, root / name)
                    else:
                        replace(root / name, data)
                except BaseException:
                    if current is not None and optional(root, name) is None:
                        move_new(saved, root / name)
                    raise
    complete(root, original, journal_name)


def publish(root, original, candidate, journal_name=JOURNAL, outputs=OUTPUTS, verify=None):
    journal = rebuild.child(root, journal_name)
    if journal.exists() or not original.keys() <= outputs or original.keys() != candidate.keys():
        raise ValueError("invalid publication or recovery pending")
    if not original:
        return
    saved = Path(tempfile.mkdtemp(dir=root / "build", prefix="retired-"))
    records = {name: [None if data is None else base64.b64encode(data).decode(), fingerprint(data),
                      fingerprint(candidate[name]), None if candidate[name] is None else base64.b64encode(candidate[name]).decode(),
                      str((saved / str(i)).relative_to(root))]
               for i, (name, data) in enumerate(original.items())}
    payload = json.dumps(records).encode()
    if len(payload) > JOURNAL_LIMIT:
        raise ValueError("oversized publication journal")
    replace(journal, payload)
    if read(root, journal_name, limit=JOURNAL_LIMIT) != payload:
        raise ValueError("recovery journal readback failed")
    try:
        for name, data in candidate.items():
            if optional(root, name) != original[name]:
                raise ValueError(f"changed during build: {name}")
            if original[name] is not None:
                retire(root, name, records[name][1], root / records[name][4])
            if data is not None:
                # A new file may open a new folder. A rollback leaves that folder empty.
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                replace(root / name, data)
        complete(root, candidate, journal_name, verify)
    except BaseException:
        if journal.exists():
            recover(root, journal_name, set(records), proof={k: v[1:3] for k, v in records.items()})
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
