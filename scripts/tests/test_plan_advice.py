"""The adviser `scripts/plan-advice.sh` starts ends with the script, even when the script is killed outright."""

import os
import pathlib
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "plan-advice.sh"

# `usage` answers nothing; a review records its process group, then works for a bounded time.
FAKE_AGY = '''#!/bin/sh
[ "$1" = usage ] && exit 0
ps -o pgid= -p $$ | tr -d ' ' > "$FAKE_AGY_GROUP.tmp"
mv "$FAKE_AGY_GROUP.tmp" "$FAKE_AGY_GROUP"
sleep 60
'''


def wait_for(condition, seconds=10):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.05)
    return condition()


def group_alive(group):
    """A zombie no longer runs, so it does not count."""
    rows = subprocess.run(["ps", "-eo", "pgid=,stat="], capture_output=True, text=True, check=True).stdout.split("\n")
    return any(row.split()[0] == str(group) and not row.split()[1].startswith("Z") for row in rows if row.strip())


@unittest.skipUnless(shutil.which("setpriv"), "needs setpriv (Linux)")
class AdviserLifetime(unittest.TestCase):
    def test_adviser_ends_when_the_script_is_killed(self):
        # 2026-12-15: a runner's end killed the script before its EXIT trap, and the adviser it left behind
        # held the checkout as a live writer, so the runner could not start again.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=True)
        (root / "scripts").mkdir()
        (root / "bin").mkdir()
        script = root / "scripts" / SCRIPT.name
        script.write_bytes(SCRIPT.read_bytes())
        fake = root / "bin" / "agy"
        fake.write_text(FAKE_AGY)
        fake.chmod(0o755)
        record = root / "group"
        env = dict(os.environ, RUN_ENGINE="codex", FAKE_AGY_GROUP=str(record),
                   PATH=f"{root / 'bin'}:{os.environ['PATH']}")
        process = subprocess.Popen(["bash", str(script), "todo/x.md", "1"], env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        group = None
        try:
            self.assertTrue(wait_for(record.exists), "the adviser never started")
            group = int(record.read_text())
            self.assertNotEqual(group, process.pid)
            process.kill()  # only the script: SIGKILL runs no trap
            process.wait()
            self.assertTrue(wait_for(lambda: not group_alive(group)), "the adviser outlived the script")
        finally:
            for target in (process.pid, group):
                if target:
                    try:
                        os.killpg(target, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            process.wait()


if __name__ == "__main__":
    unittest.main()
