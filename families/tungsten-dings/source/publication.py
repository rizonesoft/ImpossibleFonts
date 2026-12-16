"""Stage a complete generator run before replacing any published file."""

import fcntl
import hashlib
import json
import os
import stat
import tempfile
from contextlib import contextmanager
from pathlib import Path


def directory(path):
    for part in (*reversed(path.parents), path):
        part.mkdir(exist_ok=True)
        if not stat.S_ISDIR(part.lstat().st_mode):
            raise ValueError("unsafe output directory")


def prepare(path, data, mode):
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError("short publication write")
        stream.flush()
        os.fsync(stream.fileno())
    if path.read_bytes() != data:
        raise OSError("publication readback failed")
    path.chmod(mode)


def outputs(folder):
    # Globs and path predicates can silently turn an I/O failure into missing output.
    for source in sorted(folder.iterdir()):
        entry = source.lstat()
        if stat.S_ISDIR(entry.st_mode):
            yield from outputs(source)
        elif stat.S_ISREG(entry.st_mode) and entry.st_nlink == 1:
            yield source
        else:
            raise ValueError("unsafe staged output")


def digest(path):
    try:
        entry = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(entry.st_mode) or entry.st_nlink != 1:
        raise ValueError("unsafe publication target")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recover(root, pending, retired):
    if not stat.S_ISDIR(os.lstat(pending).st_mode):
        raise ValueError("unsafe recovery journal")
    manifest = pending / "manifest.json"
    if not digest(manifest):
        raise ValueError("missing recovery manifest")
    entries = json.loads(manifest.read_bytes())
    failures = []
    for index, (name, before, after) in reversed(list(enumerate(entries))):
        try:
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts or relative.parts[0] == pending.name:
                raise ValueError("unsafe recovery path")
            target = root / relative
            directory(target.parent)
            current = digest(target)
            if current == before:
                continue
            if current != after:
                raise ValueError("publication changed outside this run")
            if before is None:
                target.unlink()
            else:
                backup = pending / f"old-{index}"
                if digest(backup) != before:
                    raise ValueError("damaged backup")
                os.replace(backup, target)
            if digest(target) != before:
                raise OSError("restored file failed verification")
        except (OSError, ValueError) as error:
            failures.append(error)
    if failures:
        raise OSError("publication recovery incomplete, preserve journal and retry") from failures[0]
    pending.rename(retired)


@contextmanager
def publication(destination):
    root = Path(destination).absolute()
    directory(root)
    lock = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        pending = root / ".symbol-publication"
        try:
            os.lstat(pending)
        except FileNotFoundError:
            pass
        else:
            with tempfile.TemporaryDirectory(dir=root) as temp:
                recover(root, pending, Path(temp) / "retired")
        # Reuse the original staging name for retirement so no directory allocation
        # is required between installing the new files and committing the batch.
        with tempfile.TemporaryDirectory(dir=root, ignore_cleanup_errors=True) as temp:
            staging = Path(temp)
            output = staging / "new"
            output.mkdir()
            yield output
            entries = []
            for source in outputs(output):
                target = root / source.relative_to(output)
                directory(target.parent)
                before, after = digest(target), digest(source)
                if after is None:
                    raise ValueError("missing staged output")
                if before == after:
                    continue
                index = len(entries)
                mode = 0o644
                if before is not None:
                    mode = stat.S_IMODE(target.stat().st_mode)
                    prepare(staging / f"old-{index}", target.read_bytes(), mode)
                prepare(staging / f"ready-{index}", source.read_bytes(), mode)
                entries.append((str(source.relative_to(output)), before, after))
            if not entries:
                return
            prepare(staging / "manifest.json", json.dumps(entries).encode(), 0o600)
            staging.rename(pending)
            try:
                for index, (name, _, after) in enumerate(entries):
                    target = root / name
                    os.replace(pending / f"ready-{index}", target)
                    if digest(target) != after:
                        raise OSError("publication readback failed")
                # This rename commits the batch. A failed rename still owes full rollback.
                pending.rename(staging)
            except BaseException:
                recover(root, pending, staging)
                raise
    finally:
        os.close(lock)
