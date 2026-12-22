"""Recover the complete Iodine output set without touching the checkout."""
import errno
import fcntl
import os
import shutil
from pathlib import Path
import sys
import tempfile
from unittest import TestCase, mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import iodine
from test_molybdenum_publication import dying_rollback


class Publication(TestCase):
    def test_publication(self):
        with tempfile.TemporaryDirectory() as temp:
            root, prior, stage = [Path(temp) / n for n in ("working", "prior", "candidate")]
            checkout = Path(__file__).resolve().parents[1]
            before, after = {}, {}
            for key in iodine.OUTPUTS:
                data = (checkout / key).read_bytes()
                after[key] = data
                # Force all outputs through the transaction, with the 1.001
                # font and an absent sources table as in the original upgrade.
                if key != iodine.TABLE:
                    before[key] = ((checkout / "tests/fixtures/symbols/Iodine-Regular.ttf").read_bytes()
                                   if key.endswith(".ttf") else b"prior " + data)
                    if "iodine" not in key.lower():
                        # Other family releases legitimately update shared outputs.
                        before[key] = data
            for folder, contents in ((prior, before), (root, before), (stage, after)):
                for name, data in contents.items():
                    target = folder / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
            proof = root / iodine.PROOF
            proof.parent.mkdir(parents=True)
            shutil.copyfile(checkout / iodine.PROOF, proof)

            def check(expected):
                for key in iodine.OUTPUTS:
                    self.assertEqual(iodine.transaction.optional(root, key), expected.get(key), key)

            for name in ("system/Iodine-Regular.ttf", "families/iodine/LICENSE.txt", "site/iodine/index.html"):
                (stage / name).write_bytes(before[name])
                with self.assertRaisesRegex(ValueError, "unreviewed"):
                    iodine.run(root, prior, stage)
                check(before)
                (stage / name).write_bytes(after[name])

            fd = os.open(root, os.O_DIRECTORY)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                with self.assertRaises(BlockingIOError):
                    iodine.run(root, prior, stage)
            finally:
                os.close(fd)
            check(before)
            put = iodine.transaction.replace
            changed = sorted(k for k, data in after.items() if data != before.get(k))
            first, last = changed[0], changed[-1]
            for failure in (OSError(errno.ENOSPC, "full"), KeyboardInterrupt(), PermissionError()):
                def interrupted(path, data):
                    if path == root / last and data == after[last]:
                        raise failure
                    put(path, data)

                # Only the last failure also denies the return of the first original.
                target = root / first if isinstance(failure, PermissionError) else Path()
                with mock.patch.object(iodine.transaction, "replace", interrupted), \
                        dying_rollback(PermissionError, target), self.assertRaises(type(failure)):
                    iodine.run(root, prior, stage)
                if isinstance(failure, PermissionError):
                    (root / first).write_bytes(b"edited")
                    with self.assertRaisesRegex(ValueError, "intervening"):
                        iodine.run(root)
                    self.assertEqual((root / first).read_bytes(), b"edited")
                    (root / first).write_bytes(after[first])
                    iodine.run(root)
                check(before)
                self.assertFalse((root / iodine.JOURNAL).exists())
            iodine.run(root, prior, stage)
            check(after)
