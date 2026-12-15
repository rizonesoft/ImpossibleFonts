"""The plan's Windows sections are offered only where Windows really answers."""
import subprocess
import sys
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


if __name__ == "__main__":
    unittest.main()
