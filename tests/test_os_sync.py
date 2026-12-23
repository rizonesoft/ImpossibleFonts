"""The states of the OS's copy, on real git repositories."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import os_sync  # noqa: E402

COPY = "resources/fonts/system"


class Planted:
    """A local repository in the place of the sibling that tools/siblings.py reads."""
    def __init__(self, folder):
        self.folder = folder

    def file(self, repository, path):
        found = os_sync.git(self.folder, "show", f"main:{path}", check=False)
        if found is None:
            raise os_sync.siblings.Missing(path)
        return found.encode()

    def tree(self, repository):
        return {line.split("\t")[1]: line.split()[2] for line in os_sync.git(self.folder, "ls-tree", "-r", "-t", "main").splitlines()}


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
        return os_sync.compare(self.fonts, "main", Planted(self.os))[0]

    def pinned(self, commit):
        return {os_sync.SOURCE: {"path": COPY, "commit": commit}}

    def test_interrupted_publication(self):
        (self.fonts / "build").mkdir()
        (self.fonts / "build/molybdenum-recovery.json").write_text("{}")
        with mock.patch.object(os_sync, "ROOT", self.fonts), self.assertRaisesRegex(os_sync.SyncError, "recovery"):
            os_sync.release("2.014", "fixture")

    def test_iodine_recovery_blocks_release(self):
        (self.fonts / "build").mkdir()
        (self.fonts / "build/iodine-recovery.json").write_text("{}")
        with mock.patch.object(os_sync, "ROOT", self.fonts), self.assertRaisesRegex(os_sync.SyncError, "Iodine recovery"):
            os_sync.release("2.016", "fixture")

    def test_publication_during_fetch(self):
        def fetch(root, *args, **kw):
            if args[0] == "fetch":
                (root / "build").mkdir()
                (root / "build/iodine-recovery.json").write_text("{}")
            return "" if args[0] == "status" else self.first
        with mock.patch.object(os_sync, "ROOT", self.fonts), mock.patch.object(os_sync, "git", fetch), \
                mock.patch.object(os_sync, "create_tag") as tag, mock.patch.object(subprocess, "run"), \
                self.assertRaisesRegex(os_sync.SyncError, "Iodine recovery"):
            os_sync.release("2.016", "fixture")
        tag.assert_not_called()

    def test_retry_notification_keeps_published_tag(self):
        remote = self.fonts.parent / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
        git = lambda *args: os_sync.git(self.fonts, *args)
        git("remote", "add", "origin", str(remote))
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.invalid")
        git("push", "-q", "origin", "main")
        calls = []
        runner = subprocess.run

        def isolated(cmd, **kwargs):
            if cmd[0] == "helio":
                calls.append((cmd, kwargs["input"]))
                if len(calls) == 1:
                    raise subprocess.CalledProcessError(1, cmd)
                return
            return runner(cmd, **kwargs)

        with mock.patch.object(os_sync, "ROOT", self.fonts), mock.patch.object(subprocess, "run", isolated):
            commit = self.commit(self.fonts, {"tools/pack.py": "import sys\nassert sys.argv[1:] == ['check']\n"})
            git("push", "-q", "origin", "main")
            with self.assertRaises(subprocess.CalledProcessError):
                os_sync.release("2.005", "fixture")
            tag = os_sync.git(remote, "rev-parse", "v2.005")
            self.assertEqual(os_sync.git(remote, "cat-file", "-t", tag), "tag")
            self.assertEqual(os_sync.release("2.005", "fixture"), 0)
            self.assertEqual(os_sync.git(remote, "rev-parse", "v2.005"), tag)
            self.assertEqual(os_sync.git(remote, "rev-parse", "v2.005^{}"), commit)
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0], calls[1])
            self.assertIn(git("rev-parse", "HEAD:system"), calls[1][1])
            self.assertIn("impossible/main", calls[1][0])
            self.assertEqual(os_sync.release("2.005", "fixture", adopt=True), 0)
            self.assertEqual(calls[2], calls[1])
            self.assertIn("ask", calls[3][0])
            self.assertIn("impossible/main", calls[3][0])
            self.assertIn(f"Fonts v2.005 is ready: adopt {commit}", calls[3][0])
            self.assertIn("fonts-adopt-v2.005", calls[3][0])
            self.commit(self.fonts, {"system/A.ttf": "changed"})
            git("push", "-q", "origin", "main")
            with self.assertRaisesRegex(os_sync.SyncError, "never moves"):
                os_sync.release("2.005", "changed")
            self.assertEqual(os_sync.git(remote, "rev-parse", "v2.005"), tag)

    def test_release_version_grammar(self):
        self.enterContext(mock.patch.object(os_sync, "ROOT", self.fonts))
        for value in ("0.010", "02.010", "2.٠١٠"):
            with mock.patch.object(os_sync, "git", side_effect=AssertionError("invalid tag reached Git")):
                with self.assertRaises(os_sync.SyncError):
                    os_sync.release(value, "fixture")

    def test_before_the_import(self):
        self.assertEqual(self.state({}, None), "not-registered")
        self.assertEqual(self.state(self.pinned(None), None), "not-imported")

    def test_current_then_behind(self):
        self.assertEqual(self.state(self.pinned(self.first)), "current")
        self.commit(self.fonts, {"system/A.ttf": "two"})
        self.assertEqual(os_sync.compare(self.fonts, "main", Planted(self.os))[0], "behind")

    def test_a_change_outside_the_pack_is_not_behind(self):
        self.commit(self.fonts, {"README.md": "words"})
        self.assertEqual(self.state(self.pinned(self.first)), "current")

    def test_an_edited_copy_is_drift(self):
        self.assertEqual(self.state(self.pinned(self.first), "edited in the OS"), "drift")

    def test_a_pin_that_is_no_commit_of_main_is_drift(self):
        subprocess.run(["git", "-C", str(self.fonts), "checkout", "-q", "-b", "side"], check=True)
        side = self.commit(self.fonts, {"other": "x"})
        for pin in (123, "0" * 40, "HEAD", "main", self.first[:12], side):
            self.assertEqual(self.state(self.pinned(pin)), "drift", pin)

    def test_a_copy_that_lost_its_pin_is_drift(self):
        self.assertEqual(self.state({}), "drift")  # one font left behind is enough
        self.assertEqual(self.state(self.pinned(None)), "drift")

    def test_exit_codes(self):
        for state, wrong, missing in (("not-registered", 0, 1), ("not-imported", 0, 1), ("current", 0, 0), ("behind", 0, 0), ("drift", 1, 1)):
            with mock.patch.object(os_sync, "compare", return_value=(state, "")), mock.patch.object(os_sync, "git"), mock.patch("builtins.print"):
                self.assertEqual((os_sync.status(), os_sync.status(imported=True)), (wrong, missing), state)


if __name__ == "__main__":
    unittest.main()
