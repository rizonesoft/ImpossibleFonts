"""A published file and its record are committed together."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RECORD = "docs/reviews/02-fonts/one/publication.json"


class Records(unittest.TestCase):
    def test_a_file_without_its_record_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def run(*command):
                return subprocess.run(command, cwd=root, capture_output=True, text=True)

            def write(name, text):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
                self.assertEqual(run("git", "add", name).returncode, 0)

            def record(**files):
                write(RECORD, json.dumps({f"{name}.md": [None, hashlib.sha256(text.encode()).hexdigest()] for name, text in files.items()}))

            def check():
                return run(sys.executable, "-I", str(ROOT / "scripts/records.py"), "staged")

            def commit():
                self.assertEqual(run("git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x").returncode, 0)

            run("git", "init", "-q")
            write("guide.md", "one")
            record(guide="one")
            self.assertEqual(check().returncode, 0)
            commit()
            write("guide.md", "two")
            # The working tree has the new record, and the commit does not.
            (root / RECORD).write_text("{}")
            refused = check()
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn(f"{RECORD} does not have the staged bytes of guide.md", refused.stderr)
            record(guide="two")
            self.assertEqual(check().returncode, 0)
            commit()
            record(guide="three")
            self.assertNotEqual(check().returncode, 0)
            record(guide="two")
            write("other.md", "free")
            self.assertEqual(check().returncode, 0)
            run("git", "rm", "-qf", "guide.md")
            self.assertNotEqual(check().returncode, 0)

            # An entry that leaves its record hides no change of its file, and neither does a record that is deleted.
            write("guide.md", "three")
            record(other="free")
            self.assertIn("guide.md", check().stderr)
            run("git", "rm", "-qf", RECORD)
            self.assertIn("guide.md", check().stderr)
            record(guide="two")
            # An object that git cannot read is no file that is absent.
            lost = run("git", "rev-parse", "HEAD:guide.md").stdout.strip()
            stored = root / ".git/objects" / lost[:2] / lost[2:]
            stored.rename(root / "kept")
            self.assertNotEqual(check().returncode, 0)
            (root / "kept").rename(stored)

            # The record of an older release is behind already, so it holds up no later commit.
            write("guide.md", "four")
            commit()
            write("guide.md", "five")
            self.assertEqual(check().returncode, 0)

    def test_the_hook_runs_it(self):
        self.assertIn('"$scripts_dir/records.py" staged || exit 1', (ROOT / "scripts/hooks/pre-commit").read_text())


if __name__ == "__main__":
    unittest.main()
