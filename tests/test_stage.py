"""Nothing is published from a stage whose checks did not pass on exactly its files."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import stage

PUBLISHERS = ("calcium", "cesium", "display", "francium", "germanium", "iodine", "limits", "nickel", "serif", "source_serif", "variable")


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

    def test_the_run_on_github(self):
        """The same receipt, from a run on exactly this commit in which each check passed."""
        head = subprocess.run(["git", "-C", str(self.root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        good = [{"name": f"Run python3 {' '.join(command)}" + (" --durations 20" if name == "suite" else ""), "conclusion": "success"}
                for name, command in stage.CHECKS.items()]

        def answer(steps, sha=head):
            def gh(*command):
                if command[1] == "list":
                    self.assertIn(head, command)
                    return [{"databaseId": 7, "headSha": sha}] if steps else []
                return {"jobs": [{"steps": steps}]}
            return patch.object(stage, "gh", gh)

        with answer(good):
            stage.github(self.root)
        self.assertEqual(stage.checked(self.root), self.root)
        bad = [[], good[1:], good[:2], [{**good[0], "conclusion": "failure"}, *good[1:]], [*good[:2], {**good[2], "conclusion": None}],
               [*good[:2], {**good[2], "name": good[2]["name"].replace("tests", "tests_of_one")}]]
        for steps in bad:
            with self.subTest(steps=steps), answer(steps):
                with self.assertRaisesRegex(ValueError, "no run of Pack"):
                    stage.github(self.root)
                with self.assertRaisesRegex(ValueError, "unchecked stage"):
                    stage.checked(self.root)
        with answer(good, "0" * 40), self.assertRaisesRegex(ValueError, "no run of Pack"):
            stage.github(self.root)
        (self.root / "font").write_text("two")
        with answer(good), self.assertRaisesRegex(ValueError, "not committed"):
            stage.github(self.root)

    def test_the_steps_of_pack_are_those_checks(self):
        text = (ROOT / ".github/workflows/pack.yml").read_text()
        for command in stage.CHECKS.values():
            self.assertRegex(text, rf"- run: python3 {' '.join(command)}(?: |\n)")

    def test_part_of_the_checks(self):
        self.check()
        receipt = self.root / stage.RECEIPT
        receipt.write_text(json.dumps({**json.loads(receipt.read_text()), "passed": ["pack"]}))
        with self.assertRaisesRegex(ValueError, "changed after its checks"):
            self.checked()

    def test_a_receipt_that_is_no_plain_file(self):
        """A link, a pipe, a long file and a key that stands twice are refused, and nothing waits for a writer."""
        self.check()
        receipt = self.root / stage.RECEIPT
        good = receipt.read_text()
        self.checked()
        other = self.root / "build/other.json"
        for plant in (lambda: (other.write_text(good), receipt.symlink_to(other)), lambda: os.mkfifo(receipt),
                      lambda: receipt.write_text(good + " " * 5000), lambda: receipt.write_text('{"passed": [],' + good[1:])):
            receipt.unlink()
            plant()
            with self.assertRaisesRegex(ValueError, "unchecked stage"):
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
