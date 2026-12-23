"""The one publisher of Calcium and Germanium: all of its files change, or none."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import source_serif
import molybdenum as transaction


class Publication(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.prior, self.stage = (Path(tmp.name) / name for name in ("root", "prior", "stage"))
        self.proof = {}
        for number, name in enumerate(sorted(source_serif.OUTPUTS)):
            old, new = f"old {number}".encode(), f"new {number}".encode()
            for folder, data in ((self.root, old), (self.prior, old), (self.stage, new)):
                (folder / name).parent.mkdir(parents=True, exist_ok=True)
                (folder / name).write_bytes(data)
            self.proof[name] = [transaction.digest(old), transaction.digest(new)]
        self.record(self.proof)

    def record(self, proof):
        path = self.root / source_serif.PROOF
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(proof))

    def words(self):
        return {(self.root / name).read_bytes()[:3] for name in source_serif.OUTPUTS}

    def test_all_or_nothing(self):
        source_serif.run(self.root, self.prior, self.stage)
        self.assertEqual(self.words(), {b"new"})

    def test_a_stopped_publication_is_taken_back(self):
        real, done = transaction.replace, []

        def replace(path, data):
            if len(done) == 40:
                done.append(path)
                raise KeyboardInterrupt
            done.append(path)
            return real(path, data)
        with patch.object(transaction, "replace", replace), self.assertRaises(KeyboardInterrupt):
            source_serif.run(self.root, self.prior, self.stage)
        self.assertGreater(len(done), 40)
        self.assertEqual(self.words(), {b"old"})
        self.assertFalse((self.root / source_serif.JOURNAL).exists())

    def test_what_nobody_reviewed_is_refused(self):
        name = "families/calcium/source/alphabets.py"
        for folder, words in ((self.stage, "unreviewed bytes"), (self.root, "changed during build")):
            with self.subTest(words=words):
                right = (folder / name).read_bytes()
                (folder / name).write_bytes(b"other")
                with self.assertRaisesRegex(ValueError, f"{words} {name}"):
                    source_serif.run(self.root, self.prior, self.stage)
                (folder / name).write_bytes(right)
        self.record({key: value for key, value in self.proof.items() if key != name})
        with self.assertRaisesRegex(ValueError, "incomplete publication inventory"):
            source_serif.run(self.root, self.prior, self.stage)
        self.assertEqual(self.words(), {b"old"})

    def test_the_record_fits_the_files(self):
        """Each file is the reviewed one, and the shared module goes with both families."""
        proof = json.loads((ROOT / source_serif.PROOF).read_text())
        self.assertEqual(proof.keys(), source_serif.OUTPUTS)
        self.assertIn("families/calcium/source/alphabets.py", proof)
        for name, (_, new) in proof.items():
            self.assertEqual(transaction.digest((ROOT / name).read_bytes()), new, name)


if __name__ == "__main__":
    unittest.main()
