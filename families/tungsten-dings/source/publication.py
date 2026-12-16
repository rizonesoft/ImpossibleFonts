"""Stage a complete generator run before replacing any published file."""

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


@contextmanager
def publication(destination):
    root = Path(destination).absolute()
    directory(root)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        staging = Path(temp)
        output = staging / "new"
        output.mkdir()
        yield output
        changes = []
        for index, source in enumerate(sorted(output.rglob("*"))):
            if source.is_dir():
                continue
            target = root / source.relative_to(output)
            directory(target.parent)
            backup = None
            mode = 0o644
            try:
                entry = target.lstat()
            except FileNotFoundError:
                pass
            else:
                if not stat.S_ISREG(entry.st_mode) or entry.st_nlink != 1:
                    raise ValueError("unsafe publication target")
                mode = stat.S_IMODE(entry.st_mode)
                backup = staging / f"old-{index}"
                prepare(backup, target.read_bytes(), mode)
            prepared = staging / f"ready-{index}"
            prepare(prepared, source.read_bytes(), mode)
            changes.append((prepared, target, backup))
        applied = []
        try:
            for prepared, target, backup in changes:
                applied.append((prepared, target, backup))
                os.replace(prepared, target)
        except BaseException:
            for prepared, target, backup in reversed(applied):
                if prepared.exists():
                    continue
                if backup is None:
                    target.unlink()
                else:
                    os.replace(backup, target)
            raise
