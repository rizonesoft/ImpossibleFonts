"""Install one checked directory of public quality reports on Linux."""
import ctypes
import fcntl
import json
import os
from contextlib import contextmanager
from pathlib import Path

import molybdenum
import pack
import rebuild


def fingerprint(folder):
    if not rebuild.safe(folder).exists():
        return None
    if not folder.is_dir() or any(not rebuild.safe(p).is_file() for p in folder.iterdir()):
        raise ValueError("unexpected quality report entry")
    return [pack.directory_id(folder), pack.inventory(folder)]


def exchange(a, b):
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(a), -100, os.fsencode(b), 2):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))
    for parent in (a.parent, b.parent):
        molybdenum.sync(parent)


def recover(root):
    work = rebuild.child(root, "build/quality-publication")
    live = rebuild.child(root, "docs/quality")
    marker = rebuild.safe(work / "pending.json")
    stage = work / "reports"
    if marker.exists():
        old, new = json.loads(marker.read_bytes(), object_pairs_hook=rebuild.unique)
        current, saved = fingerprint(live), fingerprint(stage)
        if (current, saved) == (new, old):
            if old is None:
                molybdenum.move_new(live, stage)
            else:
                exchange(live, stage)
        if fingerprint(live) != old or fingerprint(stage) != new:
            raise ValueError("quality publication changed during recovery, preserve both trees")
        marker.unlink()
        molybdenum.sync(work)
    if work.exists():
        pack.discard(work)


@contextmanager
def locked(root, write):
    handle = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(handle, (fcntl.LOCK_EX if write else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        if write:
            recover(root)
        elif rebuild.child(root, "build/quality-publication").exists():
            raise ValueError("interrupted quality publication, recover with --write")
        yield fingerprint(rebuild.child(root, "docs/quality"))
    finally:
        os.close(handle)


def publish(root, old, reports, verify):
    live = root / "docs/quality"
    work = rebuild.child(root, "build/quality-publication")
    work.mkdir(parents=True)
    stage = work / "reports"
    try:
        stage.mkdir()
        for name, data in reports.items():
            if Path(name).name != name:
                raise ValueError("invalid report name")
            molybdenum.replace(stage / name, data)
        new = fingerprint(stage)
        if new[1] != {name: pack.digest(data) for name, data in reports.items()}:
            raise ValueError("incomplete staged reports")
        verify()
        marker = work / "pending.json"
        molybdenum.replace(marker, json.dumps([old, new]).encode())
        if fingerprint(live) != old:
            raise ValueError("intervening report edit")
        if old is None:
            molybdenum.move_new(stage, live)
        else:
            exchange(stage, live)
        if fingerprint(live) != new or fingerprint(stage) != old:
            raise ValueError("quality report exchange changed")
        verify()
        marker.unlink()
        molybdenum.sync(work)
    finally:
        recover(root)
