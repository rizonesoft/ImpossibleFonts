"""Exercise recovery without changing a tracked file."""
import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase, mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import molybdenum as publication


def dying_rollback(failure=KeyboardInterrupt, only=None):
    """Fail the move that puts a retired original back, for every file or for ONLY."""
    move = publication.move_new

    def fail(src, dest):
        if src.parent.name.startswith("retired-") and not src.name.endswith("-candidate") and only in (None, dest):
            raise failure
        move(src, dest)
    return mock.patch.object(publication, "move_new", fail)


class Publication(TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / "build").mkdir()
        self.files = ["families/molybdenum/fonts/ttf/Molybdenum-Regular.ttf",
                      "families/molybdenum/fonts/woff2/Molybdenum-Regular.woff2"]
        self.original = dict.fromkeys(self.files, b"before")
        self.next = dict.fromkeys(self.files, b"after")
        for name in self.files:
            path = self.root / name
            path.parent.mkdir(parents=True)
            path.write_bytes(b"before")

    def publish(self):
        publication.publish(self.root, self.original, self.next)

    def test_sharing_and_interrupt(self):
        put = publication.replace

        def fail(path, data):
            if path.suffix == ".woff2":
                raise PermissionError
            put(path, data)

        with mock.patch.object(publication, "replace", fail), dying_rollback(), self.assertRaises(KeyboardInterrupt):
            self.publish()
        with self.assertRaises(ValueError):
            self.publish()
        journal = self.root / publication.JOURNAL
        record = json.loads(journal.read_bytes())
        for name in self.files:
            self.assertEqual(base64.b64decode(record[name][3]), self.next[name])
        saved = journal.read_bytes()
        record[self.files[1]][3] = base64.b64encode(b"damaged").decode()
        journal.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "damaged candidate"):
            publication.recover(self.root)
        # A journal cannot name another file as the retired original.
        journal.write_bytes(saved)
        record = json.loads(saved)
        other = self.root / "build/other"
        other.write_bytes(b"before")
        record[self.files[0]][4] = "build/other"
        journal.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "invalid recovery entry"):
            publication.recover(self.root)
        self.assertEqual(other.read_bytes(), b"before")
        journal.write_bytes(saved)
        changed = self.root / self.files[0]
        self.assertEqual(changed.read_bytes(), b"after")
        changed.write_bytes(b"intervening edit")
        with self.assertRaises(ValueError):
            publication.recover(self.root)
        self.assertEqual(changed.read_bytes(), b"intervening edit")
        changed.write_bytes(b"after")
        subprocess.run([sys.executable, "-B", "-c",
                        "import molybdenum as m; m.recover(m.Path.cwd())"], cwd=self.root, check=True,
                       env={"PYTHONPATH": str(ROOT / "tools")})
        self.assertEqual(changed.read_bytes(), b"before")
        self.publish()
        self.assertTrue(all((self.root / name).read_bytes() == b"after" for name in self.files))

    def test_denied_replacement(self):
        original = publication.os.link

        def locked(tmp, target, **kwargs):
            if target.suffix == ".woff2" and Path(tmp).read_bytes() == b"after":
                self.assertEqual((self.root / self.files[0]).read_bytes(), b"after")
                raise PermissionError("sharing denial")
            return original(tmp, target, **kwargs)

        with mock.patch.object(publication.os, "link", locked), self.assertRaises(PermissionError):
            self.publish()
        self.assertTrue(all((self.root / name).read_bytes() == b"before" for name in self.files))
        self.assertFalse((self.root / publication.JOURNAL).exists())
        self.publish()
        self.assertTrue(all((self.root / name).read_bytes() == b"after" for name in self.files))

    def test_editor_between_validation_and_install(self):
        real = publication.replace
        first = self.root / self.files[0]

        def intervene(path, data):
            if data == b"after" and path == first:
                first.write_bytes(b"editor")
            real(path, data)

        with mock.patch.object(publication, "replace", intervene), self.assertRaises((ValueError, OSError)):
            self.publish()
        self.assertEqual(first.read_bytes(), b"editor")

    def test_rollback(self):
        put = publication.replace
        for failure in (OSError(28, "full disk"), KeyboardInterrupt()):
            def fail(path, data):
                if path.suffix == ".woff2" and data == b"after":
                    raise failure
                put(path, data)

            with mock.patch.object(publication, "replace", fail), self.assertRaises(type(failure)):
                self.publish()
            self.assertTrue(all((self.root / name).read_bytes() == b"before" for name in self.files))
