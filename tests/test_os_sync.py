"""The states of the OS's copy, on real git repositories."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import os_sync  # noqa: E402

COPY = "resources/fonts/system"


class Sync(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.fonts, self.os = Path(scratch.name) / "fonts", Path(scratch.name) / "os"
        for folder in (self.fonts, self.os):
            subprocess.run(["git", "init", "-q", "-b", "main", str(folder)], check=True)
        self.first = self.commit(self.fonts, {"system/A.ttf": "one"})

    def commit(self, folder, files):
        for name, text in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")
        subprocess.run(["git", "-C", str(folder), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null",
                        "commit", "-qm", "t"], check=True)
        return os_sync.git(folder, "rev-parse", "HEAD")

    def state(self, sources, copy="one"):
        files = {"todo/imports.json": json.dumps({"schema": 1, "sources": sources})}
        if copy is not None:
            files[f"{COPY}/A.ttf"] = copy
        self.commit(self.os, files)
        return os_sync.compare(self.fonts, "main", self.os, "main")[0]

    def pinned(self, commit):
        return {os_sync.SOURCE: {"path": COPY, "commit": commit}}

    def test_before_the_import(self):
        self.assertEqual(self.state({}, None), "not-registered")
        self.assertEqual(self.state(self.pinned(None), None), "not-imported")

    def test_current_then_behind(self):
        self.assertEqual(self.state(self.pinned(self.first)), "current")
        self.commit(self.fonts, {"system/A.ttf": "two"})
        self.assertEqual(os_sync.compare(self.fonts, "main", self.os, "main")[0], "behind")

    def test_a_change_outside_the_pack_is_not_behind(self):
        self.commit(self.fonts, {"README.md": "words"})
        self.assertEqual(self.state(self.pinned(self.first)), "current")

    def test_an_edited_copy_is_drift(self):
        self.assertEqual(self.state(self.pinned(self.first), "edited in the OS"), "drift")

    def test_an_unknown_pin_is_drift(self):
        self.assertEqual(self.state(self.pinned("0" * 40)), "drift")


if __name__ == "__main__":
    unittest.main()
