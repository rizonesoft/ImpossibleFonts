"""The plan's Windows sections are offered only where Windows really answers."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import windows_host  # noqa: E402


class Host(unittest.TestCase):
    def answer(self, **result):
        with mock.patch.object(windows_host.subprocess, "run", **result):
            return windows_host.met("windows")

    def test_only_a_clear_yes_counts(self):
        def done(code, text):
            return {"return_value": subprocess.CompletedProcess([], code, text, "")}
        self.assertTrue(self.answer(**done(0, "True\r\n")))
        self.assertFalse(self.answer(**done(0, "False\r\n")))
        self.assertFalse(self.answer(**done(1, "True\r\n")))
        self.assertFalse(self.answer(side_effect=FileNotFoundError()))
        self.assertFalse(self.answer(side_effect=subprocess.TimeoutExpired("powershell.exe", 8)))

    def test_a_path_without_windows_folders_still_finds_the_host(self):
        """The unattended runner's tmux server carried no Windows folder, so every Windows row read as unreachable."""
        shell, python = "/mnt/c/Windows/powershell.exe", "/mnt/c/Python314/python.exe"

        def run(argv, **_):
            text = {"wslpath": python if "python" in argv[-1] else shell}.get(argv[0])
            if text is None:
                self.assertEqual(argv[0], shell)
                text = r"C:\Python314\python.exe" if "Get-Command" in argv[-1] else "True"
            return subprocess.CompletedProcess(argv, 0, text + "\n", "")
        with mock.patch.object(windows_host.shutil, "which", return_value=None), \
                mock.patch.object(windows_host.Path, "is_file", return_value=True), \
                mock.patch.object(windows_host.subprocess, "run", side_effect=run):
            self.assertTrue(windows_host.met("windows"))
            self.assertEqual(windows_host.python(), python)

    def test_stripped_windows_path(self):
        """After a restart Windows programs got a PATH of two entries. The recorded PATH still names Python."""
        if not windows_host.met("windows"):
            self.skipTest("needs Windows")
        shell = [windows_host.powershell(), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command"]
        recorded = windows_host.ask([*shell, "('Machine', 'User' | ForEach-Object { [Environment]::GetEnvironmentVariable('Path', $_) }"
                                     " | ForEach-Object { $_ -split ';' } | Where-Object { $_ -and $_ -notlike '*WindowsApps*' }"
                                     " | ForEach-Object { Join-Path $_ 'python.exe' } | Where-Object { Test-Path $_ }).Count"])
        if recorded in ("", "0"):
            self.skipTest("needs Python in the recorded PATH")
        found = windows_host.ask([*shell, "$env:Path = 'C:\\Windows'; " + windows_host.PYTHON])
        self.assertTrue(found.lower().endswith("python.exe"), found)

    def test_store_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            store, real = Path(tmp) / "Microsoft/WindowsApps", Path(tmp) / "Python314"
            for folder in (store, real):
                folder.mkdir(parents=True)
                (folder / "python.exe").touch(0o755)
            with mock.patch.dict(windows_host.os.environ, PATH=f"{store}:{real}"):
                self.assertEqual(windows_host.python(), str(real / "python.exe"))
            with mock.patch.dict(windows_host.os.environ, PATH=str(store)), \
                    mock.patch.object(windows_host, "ask", return_value=""):
                self.assertIsNone(windows_host.python())

    def test_no_windows_python(self):
        with mock.patch.object(windows_host.shutil, "which", return_value=None):
            for result in (dict(side_effect=FileNotFoundError()), dict(side_effect=subprocess.TimeoutExpired("x", 8)),
                           dict(return_value=subprocess.CompletedProcess([], 0, "", ""))):
                with mock.patch.object(windows_host.subprocess, "run", **result):
                    self.assertIsNone(windows_host.python())


if __name__ == "__main__":
    unittest.main()
