"""Exercise recovery without changing a tracked file."""
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase, mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import molybdenum as publication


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
            if data == b"before":
                raise KeyboardInterrupt
            if path.suffix == ".woff2":
                raise PermissionError
            put(path, data)

        with mock.patch.object(publication, "replace", fail), self.assertRaises(KeyboardInterrupt):
            self.publish()
        with self.assertRaises(ValueError):
            self.publish()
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
