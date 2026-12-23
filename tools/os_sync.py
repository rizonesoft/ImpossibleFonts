#!/usr/bin/env python3
"""Compare the fonts inside Impossible OS with this pack, and announce a pack to it.

    python3 tools/os_sync.py status              where the OS stands; exit 1 on drift, 0 otherwise
    python3 tools/os_sync.py imported            exit 0 once the OS has imported the pack (the plan's impossible-os-import need)
    python3 tools/os_sync.py release <version> <what changed>
                                                 check, tag and push this commit's pack, then tell the OS lane

The OS pins this repository by commit in its todo/imports.json, under "impossible-fonts", and records the git tree id
of the folder it copied. Both sides are read from committed main branches, never from a working tree.

    not-registered   the OS has no such source yet                         (the OS's own roadmap adds it)
    not-imported     registered, nothing copied yet
    current          the copy is system/ of this main, byte for byte
    behind           the copy is an older system/ of this repository       corrected by a release: the OS moves its pin
    drift            the copy is not what its pin says, or has no pin                  corrected in the OS by pulling the pin again
"""
import argparse
import fcntl
import os
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import siblings

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "impossible-fonts"
OS = siblings.repository("todo/imports.json")
OS_REMOTE = f"https://github.com/rizonesoft/{OS}.git"


class SyncError(RuntimeError):
    pass


def git(folder, *arguments, check=True):
    done = subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True, text=True, timeout=600)
    if check and done.returncode:
        raise SyncError(f"git {arguments[0]} failed: {done.stderr.strip()[-300:]}")
    return done.stdout.strip() if done.returncode == 0 else None


def compare(fonts, main, system, os_main):
    """The state of the copy in `system` at `os_main`, judged against this repository at `main`: (state, sentence)."""
    raw = git(system, "show", f"{os_main}:todo/imports.json", check=False)
    if raw is None:
        raise SyncError("the OS has no readable todo/imports.json")
    source = json.loads(raw).get("sources", {}).get(SOURCE)
    if source is None or not source.get("commit"):
        ours = set(git(fonts, "ls-tree", "--name-only", f"{main}:system").splitlines()) - {"manifest.json", "licences"}  # names others use too
        left = [name for name in git(system, "ls-tree", "-r", "--name-only", os_main).splitlines() if name.rsplit("/", 1)[-1] in ours]
        if left:
            return "drift", f"{left[0].rpartition('/')[0]} holds a copy of the pack that no pin names"
    if source is None:
        return "not-registered", f"Impossible OS has no {SOURCE} source in todo/imports.json yet"
    pin = source.get("commit")
    if not pin:
        return "not-imported", f"registered at {source.get('path')}, nothing imported yet"
    if not isinstance(pin, str) or not re.fullmatch(r"[0-9a-f]{40}", pin):
        return "drift", f"the pin {pin!r} is not a full commit id, so it can come to mean another pack"
    if git(fonts, "merge-base", "--is-ancestor", pin, main, check=False) is None:
        return "drift", f"the pin {pin[:12]} is not on the main branch of this repository"
    pinned = git(fonts, "rev-parse", "--verify", "--quiet", f"{pin}:system", check=False)
    if pinned is None:
        return "drift", f"the pin {pin[:12]} has no system/ folder"
    copied = git(system, "rev-parse", "--verify", "--quiet", f"{os_main}:{source['path']}", check=False)
    if copied != pinned:
        return "drift", f"{source['path']} is tree {str(copied)[:12]}, its pin {pin[:12]} holds {pinned[:12]}"
    if pinned == git(fonts, "rev-parse", f"{main}:system"):
        return "current", f"the OS holds this pack ({pinned[:12]})"
    return "behind", f"the OS holds the pack of {pin[:12]}; main has a newer one"


def verdict(state, imported=False):
    """The exit code: `imported` asks whether a sound copy is there, `status` only whether something is wrong."""
    return int(state not in ("current", "behind")) if imported else int(state == "drift")


def look(root, family):
    """(state, sentence) at the commit of the OS that the caller has resolved, for tools/family_rows.py."""
    commit = family.head(f"rizonesoft/{OS}")
    try:
        with tempfile.TemporaryDirectory(prefix="fonts-os-") as scratch:
            git(scratch, "init", "--quiet", "--bare", "os.git")
            there = Path(scratch) / "os.git"
            git(there, "remote", "add", "origin", OS_REMOTE)
            git(there, "config", "remote.origin.promisor", "true")
            git(there, "fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin", commit)
            return compare(root, "HEAD", there, commit)
    except (SyncError, subprocess.TimeoutExpired) as error:
        raise siblings.Unreachable(str(error)) from None


def status(imported=False):
    git(ROOT, "fetch", "--quiet", "origin", "main")
    with tempfile.TemporaryDirectory(prefix="fonts-os-") as scratch:
        # no blobs: the ledger is fetched when it is read, and a tree id needs none
        git(scratch, "clone", "--quiet", "--bare", "--depth", "1", "--filter=blob:none", "--branch", "main", OS_REMOTE, "os.git")
        state, sentence = compare(ROOT, "origin/main", Path(scratch) / "os.git", "HEAD")
    print(f"{state}: {sentence}")
    return verdict(state, imported)


VERSION = re.compile(r"v([1-9][0-9]*)\.([0-9]{3})")
TEST = re.compile(r"release-test-[a-f0-9]{32}")


def annotation(root, tag, commit):
    """Derive a single permitted annotated object from the push ref and commit.

    Use the commit timestamp and project identity so verification never has to
    trust a fresh lookup of a movable ref. Release notes go to the OS separately.
    """
    if not (VERSION.fullmatch(tag) or TEST.fullmatch(tag)):
        raise SyncError("invalid release tag")
    timestamp = git(root, "show", "-s", "--format=%ct", commit)
    tree = git(root, "rev-parse", f"{commit}:system")
    return (f"object {commit}\ntype commit\ntag {tag}\ntagger Impossible Fonts <> {timestamp} +0000\n\n"
            f"Impossible Fonts {tag}\nsystem {tree}\n").encode()


def create_tag(root, tag, commit):
    data = annotation(root, tag, commit)
    oid = subprocess.check_output(["git", "mktag"], cwd=root, input=data).decode().strip()
    ref = "refs/tags/" + tag
    if git(root, "rev-parse", "--verify", "--quiet", ref, check=False) != oid:
        git(root, "update-ref", ref, oid, "0"*40)


def release(version, changes, *, adopt=False):
    fd = os.open(ROOT, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return locked_release(version, changes, adopt)
    finally:
        os.close(fd)


def locked_release(version, changes, adopt):
    if not VERSION.fullmatch("v" + version) or not changes.strip() or "\n" in changes:
        raise SyncError("expected a version such as 2.001 and one line saying what changed")
    commit = git(ROOT, "rev-parse", "HEAD")

    def still():
        pending = ROOT / "build/iodine-recovery.json"
        if pending.is_symlink() or pending.exists():
            raise SyncError("Iodine recovery pending, run python3 tools/iodine.py recover")
        pending = ROOT / "build/molybdenum-recovery.json"
        if pending.is_symlink() or pending.exists():
            raise SyncError("Molybdenum recovery pending, run python3 tools/molybdenum.py recover")
        if git(ROOT, "status", "--porcelain") or git(ROOT, "rev-parse", "HEAD") != commit:
            raise SyncError("the checkout has local changes or has moved: a release is one checked commit")
    still()
    subprocess.run([sys.executable, str(ROOT / "tools/pack.py"), "check"], check=True, cwd=ROOT)
    still()
    git(ROOT, "fetch", "--quiet", "origin", "main")
    still()
    tag = f"v{version}"
    if commit != git(ROOT, "rev-parse", "origin/main"):
        raise SyncError("HEAD is not origin/main: push it, or check out main")
    existing = git(ROOT, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}", check=False)
    if existing and existing != commit:
        raise SyncError(f"{tag} already names {existing[:12]}: a published tag never moves")
    still()
    create_tag(ROOT, tag, commit)
    still()
    git(ROOT, "push", "--quiet", "origin", f"refs/tags/{tag}")
    still()
    tree = git(ROOT, "rev-parse", f"{commit}:system")
    body = f"{tag}\ncommit {commit}\nsystem/ tree {tree}\n{changes}\n"
    subprocess.run(["helio", "--as", "impossible/fonts", "tell", "impossible/main", f"Fonts release {tag}: {changes}"[:118],
                    "--key", f"fonts-release-{tag}"], input=body, text=True, check=True, cwd=ROOT)
    if adopt:
        subprocess.run(["helio", "--as", "impossible/fonts", "ask", "impossible/main",
                        f"Fonts {tag} is ready: adopt {commit}", "--key", f"fonts-adopt-{tag}"],
                       input=body, text=True, check=True, cwd=ROOT)
    print(f"released {tag} at {commit[:12]}, system/ {tree[:12]}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    commands.add_parser("imported")
    new = commands.add_parser("release")
    new.add_argument("version")
    new.add_argument("changes")
    new.add_argument("--adopt", action="store_true", help="request OS adoption of a requested pack")
    given = parser.parse_args()
    return release(given.version, given.changes, adopt=given.adopt) if given.command == "release" else status(given.command == "imported")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (SyncError, OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"os-sync: {error}")
