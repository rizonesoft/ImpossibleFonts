"""Nothing is published from a stage whose checks did not pass on exactly its files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import stage

PUBLISHERS = ("calcium", "cesium", "display", "francium", "germanium", "iodine", "limits", "nickel", "serif", "variable")


class Stage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        (self.root / ".gitignore").write_text("build/\n")
        (self.root / "font").write_text("one")
        self.git("init", "-q")
        self.commit()
        self.checks = {"pack": ["-c", "pass"], "suite": ["-c", "import pathlib; pathlib.Path('build').mkdir(exist_ok=True)"]}

    def git(self, *command):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *command], check=True,
                       capture_output=True, timeout=60)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "stage")

    def check(self, **checks):
        with patch.object(stage, "CHECKS", {**self.checks, **checks}):
            stage.check(self.root)

    def checked(self):
        with patch.object(stage, "CHECKS", self.checks):
            return stage.checked(self.root)

    def test_passed(self):
        self.check()
        self.assertEqual(self.checked(), self.root)

    def test_never_checked(self):
        with self.assertRaisesRegex(ValueError, "unchecked stage"):
            self.checked()

    def test_failed_check_takes_the_old_receipt_away(self):
        self.check()
        with self.assertRaisesRegex(ValueError, "suite failed with 3"):
            self.check(suite=["-c", "raise SystemExit(3)"])
        with self.assertRaisesRegex(ValueError, "unchecked stage"):
            self.checked()

    def test_changed_after_the_checks(self):
        self.check()
        (self.root / "font").write_text("two")
        with self.assertRaisesRegex(ValueError, "not committed"):
            self.checked()
        self.commit()
        with self.assertRaisesRegex(ValueError, "changed after its checks"):
            self.checked()

    def test_changed_during_the_checks(self):
        with self.assertRaisesRegex(ValueError, "not committed"):
            self.check(suite=["-c", "open('font', 'w').write('three')"])
        self.assertFalse((self.root / stage.RECEIPT).exists())

    def test_part_of_the_checks(self):
        self.check()
        receipt = self.root / stage.RECEIPT
        receipt.write_text(json.dumps({**json.loads(receipt.read_text()), "passed": ["pack"]}))
        with self.assertRaisesRegex(ValueError, "changed after its checks"):
            self.checked()

    def test_the_three_checks(self):
        """The suite, the pack check and the inventory check of the plan, and nothing weaker."""
        self.assertEqual({name: " ".join(command) for name, command in stage.CHECKS.items()}, {
            "pack": "tools/pack.py check", "site": "tools/site.py check", "suite": "-m unittest discover -s tests"})

    def test_every_publisher_asks(self):
        """Each command that installs a release or an amendment stops at a stage without a receipt."""
        found = {path.stem for path in (ROOT / "tools").glob("*.py") if 'add_argument("candidate"' in path.read_text()}
        self.assertEqual(found, set(PUBLISHERS))
        for name in PUBLISHERS:
            with self.subTest(publisher=name):
                done = subprocess.run([sys.executable, str(ROOT / f"tools/{name}.py"), "publish", str(self.root), str(self.root)],
                                      capture_output=True, text=True, timeout=120)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("unchecked stage", done.stderr)


if __name__ == "__main__":
    unittest.main()
