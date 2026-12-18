"""Recover the complete Iodine output set without touching the checkout."""
import errno
import fcntl
import os
from pathlib import Path
import sys
import tempfile
from unittest import TestCase, mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import iodine


class Publication(TestCase):
    def test_publication(self):
        with tempfile.TemporaryDirectory() as temp:
            root, prior, stage = [Path(temp) / n for n in ("working", "prior", "candidate")]
            for folder in (root, prior, stage):
                for key in iodine.OUTPUTS:
                    path = folder / key
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(b"after" if folder == stage else b"before")

            def check(data):
                for key in iodine.OUTPUTS:
                    self.assertEqual((root / key).read_bytes(), data, key)

            fd = os.open(root, os.O_DIRECTORY)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                with self.assertRaises(BlockingIOError):
                    iodine.run(root, prior, stage)
            finally:
                os.close(fd)
            check(b"before")
            put = iodine.transaction.replace
            first, last = sorted(iodine.OUTPUTS)[::len(iodine.OUTPUTS)-1]
            for failure in (OSError(errno.ENOSPC, "full"), KeyboardInterrupt(), PermissionError()):
                def interrupted(path, data):
                    if path == root / last:
                        raise failure
                    if data == b"before" and isinstance(failure, PermissionError):
                        raise PermissionError("sharing denial on rollback")
                    put(path, data)

                with mock.patch.object(iodine.transaction, "replace", interrupted), self.assertRaises(type(failure)):
                    iodine.run(root, prior, stage)
                if isinstance(failure, PermissionError):
                    (root / first).write_bytes(b"edited")
                    with self.assertRaisesRegex(ValueError, "intervening"):
                        iodine.run(root)
                    self.assertEqual((root / first).read_bytes(), b"edited")
                    (root / first).write_bytes(b"after")
                    iodine.run(root)
                check(b"before")
                self.assertFalse((root / iodine.JOURNAL).exists())
            iodine.run(root, prior, stage)
            check(b"after")
