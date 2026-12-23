"""Read two public Impossible SDK snapshots without checking out a working tree."""
import os
from pathlib import Path
import re
import resource
import rebuild
import siblings
import subprocess
import tempfile

from iodine_inputs import METADATA, require

ROW = siblings.row(kind="pin", to="families/iodine/source/symbols.json")
SDK, ICONS = ROW["owner"], ROW["from"]
LICENCE = siblings.row(kind="copy", to="families/iodine/source/sdk/LICENSE")["from"]
REMOTE = f"https://github.com/rizonesoft/{SDK}.git"
LIMIT = 64 << 20


class Unavailable(RuntimeError):
    pass


def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT))


def git(folder, *args, data=b"", seconds=120):
    env = dict(PATH=os.defpath, HOME=str(folder), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
               GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1",
               GIT_ALLOW_PROTOCOL="https" if REMOTE.startswith("https://") else "file")
    command = ["git", "-c", "core.hooksPath=/dev/null", "-c", "credential.helper=",
               "-c", "gc.auto=0", "-c", "maintenance.auto=false", *args]
    if args[0] == "fetch":
        # The bare clone has commits and trees only. Advertising them as
        # common history can suppress objects in the explicit blob request.
        command[1:1] = ["-c", "fetch.negotiationAlgorithm=noop"]
    with tempfile.TemporaryFile(dir=folder) as output, tempfile.TemporaryFile(dir=folder) as request:
        request.write(data)
        request.seek(0)
        try:
            rebuild.command(command, folder, seconds, label=f"SDK git {args[0]}", stdin=request,
                            stdout=output, stderr=subprocess.DEVNULL, env=env, preexec_fn=limits)
        except (ValueError, OSError) as exc:
            raise Unavailable(str(exc)) from exc
        if output.tell() >= LIMIT:
            raise Unavailable("SDK output exceeded size limit")
        output.seek(0)
        return output.read()


def maximum(path):
    return 2**21 if path in METADATA else 131072


def tree(root, commit):
    paths = {}
    for entry in git(root, "ls-tree", "-rz", commit, "--", ICONS, LICENCE).split(b"\0")[:-1]:
        header, path = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        try:
            name = path.decode()
        except UnicodeDecodeError:
            raise Unavailable("invalid SDK path encoding") from None
        if mode != b"100644" or kind != b"blob" or name in paths or not re.fullmatch(
                r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", name) or {".", ".."} & set(name.split("/")):
            raise Unavailable("unsafe SDK path or object")
        if name in METADATA or re.fullmatch(rf"{re.escape(ICONS)}/(regular|accent|filled)/.*[.]svg", name):
            paths[name] = oid
    if not METADATA <= paths.keys() or len(paths) > 20000:
        raise Unavailable("incomplete or oversized SDK inventory")
    return paths


def newest():
    """The commit of main, from the one reader of the siblings. Git then brings that commit and no other."""
    try:
        return siblings.Siblings().head(f"rizonesoft/{SDK}")
    except (siblings.Unreachable, siblings.Missing) as error:
        raise Unavailable(str(error)) from None


def compare(pin):
    require(isinstance(pin, str) and re.fullmatch("[a-f0-9]{40}", pin), "expected full commit on SDK main")
    tip = newest()
    with tempfile.TemporaryDirectory(prefix="sdk-history-") as tmp:
        root = Path(tmp)
        git(root, "clone", "--bare", "--filter=blob:none", "--no-tags", "--single-branch",
            "--branch", "main", REMOTE, "history")
        repo = root / "history"
        require(pin.encode() in git(repo, "rev-list", tip).splitlines(), "pin not on SDK main")
        old, new = tree(repo, pin), tree(repo, tip)
        ids = sorted(set(old.values()) | set(new.values()))
        request = b"".join(oid + b"\n" for oid in ids)
        git(repo, "fetch", "--no-tags", "--no-write-fetch-head", "origin", "--stdin", data=request)
        result = git(repo, "cat-file", "--batch", data=request)
        blobs = {}
        pos = 0
        for oid in ids:
            end = result.index(b"\n", pos)
            key, kind, size = result[pos:end].split()
            pos = end + 1
            end = pos + int(size)
            if key != oid or kind != b"blob" or end-pos > 2**21 or result[end:end+1] != b"\n":
                raise Unavailable("invalid or oversized SDK blob")
            blobs[key] = result[pos:end]
            pos = end + 1
        for paths in (old, new):
            if any(len(blobs[oid]) > maximum(name) for name, oid in paths.items()):
                raise Unavailable("oversized SDK input")
        return ({name: blobs[key] for name, key in old.items()},
                {name: blobs[key] for name, key in new.items()}, tip)
