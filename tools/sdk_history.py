"""Read two public Impossible SDK snapshots without checking out a working tree."""
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import tempfile

from iodine_inputs import METADATA, require

REMOTE = "https://github.com/rizonesoft/ImpossibleSDK.git"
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
    with tempfile.TemporaryFile(dir=folder) as output, subprocess.Popen(
            command, cwd=folder, env=env, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.DEVNULL,
            start_new_session=True, preexec_fn=limits) as child:
        try:
            child.communicate(data, timeout=seconds)
        except subprocess.TimeoutExpired:
            raise Unavailable(f"SDK git {args[0]} timed out") from None
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        if child.returncode or output.tell() >= LIMIT:
            raise Unavailable(f"SDK git {args[0]} failed or exceeded size limit")
        output.seek(0)
        return output.read()


def tree(root, commit):
    paths = {}
    for entry in git(root, "ls-tree", "-rz", commit, "--", "icons", "LICENSE").split(b"\0")[:-1]:
        header, path = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        name = path.decode()
        if mode != b"100644" or kind != b"blob" or name in paths or not re.fullmatch(
                r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", name) or {".", ".."} & set(name.split("/")):
            raise Unavailable("unsafe SDK path or object")
        if name in METADATA or re.fullmatch(r"icons/(regular|accent|filled)/.*[.]svg", name):
            paths[name] = oid
    if not METADATA <= paths.keys() or len(paths) > 20000:
        raise Unavailable("incomplete or oversized SDK inventory")
    return paths


def compare(pin):
    require(isinstance(pin, str) and re.fullmatch("[a-f0-9]{40}", pin), "expected full commit on SDK main")
    with tempfile.TemporaryDirectory(prefix="sdk-history-") as tmp:
        root = Path(tmp)
        git(root, "clone", "--bare", "--filter=blob:none", "--no-tags", "--single-branch",
            "--branch", "main", REMOTE, "history")
        repo = root / "history"
        tip = git(repo, "rev-parse", "refs/heads/main").decode().strip()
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
            if key != oid or kind != b"blob" or end-pos > 131072 or result[end:end+1] != b"\n":
                raise Unavailable("invalid or oversized SDK blob")
            blobs[key] = result[pos:end]
            pos = end + 1
        return ({name: blobs[key] for name, key in old.items()},
                {name: blobs[key] for name, key in new.items()}, tip)
