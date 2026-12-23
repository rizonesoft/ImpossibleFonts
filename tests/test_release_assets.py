"""Release inventories from small real Git trees and the actual tag gate."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import release_assets as assets


class Tree(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root).decode().strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "build/release"
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "core.hooksPath", "/dev/null")
        families = []
        for i in range(35):
            slug = f"family-{i}"
            families.append(dict(slug=slug, version="1.000", name=slug, licence_files=["LICENSE"]))
            folder = self.root / "families" / slug
            for name in ("docs/README.md", "fonts/font.ttf", "LICENSE",
                         "config/x" if i else "substitution/y"):
                path = folder / name
                path.parent.mkdir(exist_ok=True, parents=True)
                marker = '<!-- guide: sources="tools/x.py" digest=0 reviewed=2026-12-23 -->\n' if i % 2 else ""
                path.write_text(f"{marker}# {slug} 1.000\n" if name.endswith(".md") else name)
        (self.root / "pack").mkdir()
        (self.root / "pack/families.json").write_text(json.dumps(dict(schema=1, families=families)))
        (self.root / "system").mkdir()
        self.file = self.root / "system/file"
        self.file.write_text("installed")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.head = self.git("rev-parse", "HEAD")


class Archives(Tree):
    def command(self, *args, fail=False):
        result = subprocess.run([sys.executable, ROOT / "tools/release_assets.py", *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, int(fail), result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        if fail:
            self.assertIn("release:", result.stderr)
        else:
            self.assertIn("37", result.stdout)

    def test_clean_and_repeat(self):
        self.command("--check")
        self.assertFalse(self.out.parent.exists())
        self.command()
        self.assertEqual(len(list(self.out.iterdir())), 37)
        before = {p.name: p.read_bytes() for p in self.out.iterdir()}
        self.out.rename(self.root / "prior")
        self.command()
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.out.iterdir()})
        for slug, member in (("family-0", "substitution/y"), ("family-1", "config/x"), ("system", "file")):
            with zipfile.ZipFile(self.out / (slug + ".zip")) as z:
                self.assertEqual(z.read(slug + "/" + member), b"installed" if slug == "system" else member.encode())
        self.command("--check", "--commit", self.head)

    def test_forged_sums(self):
        self.command()
        sums = self.out / "SHA256SUMS"
        original = sums.read_text()
        for change in ("missing licence", "extra", "missing config", "missing substitution",
                       "time", "mode", "content", "case"):
            with self.subTest(change=change):
                slug = "family-0" if change.endswith("substitution") else "family-1"
                path = self.out / (slug + ".zip")
                raw = path.read_bytes()
                with zipfile.ZipFile(path) as z:
                    members = [(m, z.read(m)) for m in z.infolist()]
                with zipfile.ZipFile(path, "w") as z:
                    for m, data in members:
                        if change == "missing licence" and m.filename.endswith("/LICENSE"):
                            continue
                        if change in ("missing config", "missing substitution") and "/"+change.split()[1]+"/" in m.filename:
                            continue
                        if change == "mode":
                            m.external_attr = 0o100755 << 16
                        if change == "time":
                            m.date_time = (2000, 1, 1, 0, 0, 0)
                        z.writestr(m, data + b"!" if change == "content" else data)
                    if change in ("extra", "case"):
                        z.writestr(slug + ("/extra" if change == "extra" else "/license"), b"x")
                sums.write_text(original.replace(hashlib.sha256(raw).hexdigest(),
                                                 hashlib.sha256(path.read_bytes()).hexdigest()))
                self.command("--check", fail=True)
                path.write_bytes(raw)
                sums.write_text(original)
        sums.write_text(original + original.splitlines(True)[0])
        self.command("--check", fail=True)
        sums.write_text(original)
        (self.out / "system.zip").rename(self.out / "other.zip")
        self.command("--check", fail=True)
        self.command(fail=True)
        self.assertTrue((self.out / "other.zip").exists())

    def test_dirty_and_unsafe(self):
        self.command()
        before = (self.out / "SHA256SUMS").stat()
        self.command("--check", "--commit", "0"*40, fail=True)
        self.file.write_text("dirty")
        self.command("--check", fail=True)
        self.git("add", "system")
        self.file.write_text("installed")
        self.command(fail=True)
        self.git("add", "system")
        extra = self.file.with_name("extra")
        extra.touch()
        self.command(fail=True)
        extra.unlink()
        self.file.unlink()
        target = self.root / "target"
        target.write_text("installed")
        self.file.symlink_to(target)
        self.command(fail=True)
        self.file.unlink()
        os.link(target, self.file)
        self.command(fail=True)
        self.file.unlink()
        os.mkfifo(self.file)
        self.command(fail=True)
        self.assertEqual(before.st_mtime_ns, (self.out / "SHA256SUMS").stat().st_mtime_ns)

    def test_contention_and_recovery(self):
        self.out.parent.mkdir()
        for path in (self.root, self.out.parent / "pack.lock"):
            fd = os.open(path, os.O_RDONLY if path == self.root else os.O_CREAT | os.O_RDWR)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                self.command(fail=True)
            finally:
                os.close(fd)
        with mock.patch.object(zipfile.ZipFile, "writestr", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                assets.run(self.root)
        self.assertFalse(self.out.exists())
        with mock.patch.object(Path, "rename", side_effect=OSError("interrupted")):
            with self.assertRaisesRegex(OSError, "interrupted"):
                assets.run(self.root)
        self.assertFalse(self.out.exists())
        self.command()
        prior = (self.out / "system.zip").stat()
        self.command()
        self.assertEqual(prior.st_ino, (self.out / "system.zip").stat().st_ino)
        (self.out / "system.zip").unlink()
        self.command("--check", fail=True)
        self.assertFalse((self.out / "system.zip").exists())


class TagGate(Tree):
    def test_pack_writer_respects_release_even_before_lock_file_exists(self):
        import pack
        fd = os.open(self.root, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            real = fcntl.flock

            def try_only(handle, mode):
                real(handle, mode | fcntl.LOCK_NB)

            with mock.patch.object(pack, "process") as process, mock.patch.object(fcntl, "flock", try_only):
                with self.assertRaises(BlockingIOError):
                    pack.main(["build"], self.root)
                process.assert_not_called()
        finally:
            os.close(fd)

    def gate(self, expected, trusted=None, ref="refs/tags/v2.010"):
        import yaml
        steps = yaml.safe_load((ROOT / ".github/workflows/pre-commit-commits.yml").read_text())[
            "jobs"]["pre-commit-commits"]["steps"]
        env = dict(os.environ, EVENT_NAME="push", PUSH_BEFORE="0"*40, PUSH_AFTER=self.git("rev-parse", "HEAD"),
                   GITHUB_REF=ref, GITHUB_REF_NAME_FULL=ref, DEFAULT_BRANCH="main", RUNNER_TEMP=str(self.root),
                   GITHUB_OUTPUT=str(self.root / "outputs"))
        if trusted:
            self.git("update-ref", "refs/remotes/origin/main", trusted)
        for step in steps[-2:]:
            res = subprocess.run(["bash", "-c", step["run"]], cwd=self.root, env=env, text=True, capture_output=True)
            if res.returncode:
                break
            for line in (self.root / "outputs").read_text().splitlines():
                key, value = line.split("=", 1)
                env[key.upper()] = value
        if expected:
            self.assertNotEqual(res.returncode, 0)
            self.assertIn(expected, res.stderr)
        else:
            self.assertEqual(res.returncode, 0, res.stderr)

    def test_tag_range_and_inherited_files(self):
        scripts = self.root / "scripts"
        (scripts / "hooks").mkdir(parents=True)
        shutil.copy(ROOT / "scripts/private_fonts.py", scripts)
        (scripts / "hooks/pre-commit").write_text('echo "$@" >> calls\n# --commit-range\n')
        self.git("add", "scripts")
        self.git("commit", "-qm", "trusted")
        tip = self.git("rev-parse", "HEAD")
        self.gate("trusted default branch")
        self.gate(None, tip)
        self.assertEqual((self.root / "calls").read_text().splitlines(),
                         [f"--commit-range {tip} {tip}", f"--commit {tip}"])
        (self.root / "private").write_text(json.dumps({"private_metrics": 1}))
        self.git("add", "private")
        self.git("commit", "-qm", "older")
        self.git("commit", "--allow-empty", "-qm", "tip")
        self.gate("private reference", "HEAD")
        self.gate("private reference", tip)
        self.assertIn(f"--commit-range {tip} {self.git('rev-parse', 'HEAD')}",
                      (self.root / "calls").read_text())
        # A new branch is checked from the default branch on, and not from the first commit of the repository.
        (self.root / "calls").unlink()
        self.gate(None, tip, "refs/heads/waiting/one")
        self.assertEqual((self.root / "calls").read_text().splitlines(), [f"--commit-range {tip} {self.git('rev-parse', 'HEAD')}"])

    def test_local_header_and_mode_must_match_committed_bytes(self):
        assets.run(self.root)
        path = self.out / "system.zip"
        raw = path.read_bytes()
        changed = bytearray(raw)
        changed[10] ^= 1
        path.write_bytes(changed)
        sums = self.out / "SHA256SUMS"
        sums.write_text(sums.read_text().replace(hashlib.sha256(raw).hexdigest(), hashlib.sha256(changed).hexdigest()))
        with self.assertRaises(ValueError):
            assets.run(self.root, check=True)
        self.file.chmod(0o755)
        with self.assertRaisesRegex(ValueError, "dirty"):
            assets.run(self.root, check=True)

    def test_duplicate_root_licences(self):
        path = self.root / "pack/families.json"
        data = json.loads(path.read_text())
        data["families"][0]["licence_files"].append("License")
        path.write_text(json.dumps(data))
        (self.root / "families/family-0/License").write_text("more")
        self.git("add", "families", "pack")
        self.git("commit", "-qm", "collision")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assets.run(self.root)

    def test_real_hook_rejects_removed_private_blob_on_orphan_history(self):
        scripts = self.root / "scripts"
        (scripts / "hooks").mkdir(parents=True)
        for file in ("hooks/pre-commit", "private_fonts.py"):
            shutil.copy(ROOT / "scripts" / file, scripts / file)
        self.git("add", "scripts")
        self.git("commit", "-qm", "trusted")
        tip = self.git("rev-parse", "HEAD")
        tree = self.git("rev-parse", "HEAD^{tree}")
        (self.root / "private").write_text(json.dumps({"private_metrics": 1}))
        self.git("add", "private")
        orphan = self.git("commit-tree", self.git("write-tree"), "-m", "private")
        clean = self.git("commit-tree", tree, "-p", orphan, "-m", "removed")
        self.git("update-ref", "HEAD", clean)
        self.gate(orphan + ": private reference", tip)
