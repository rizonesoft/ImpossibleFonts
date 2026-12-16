"""Run the publication CLI with a real input label removed on an isolated copy."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory() as name:
        site = Path(name) / "site"
        shutil.copytree(ROOT / "site", site, symlinks=True)
        index = site / "index.html"
        if not index.is_file() or index.is_symlink():
            raise ValueError("expected a regular index")
        source = index.read_text()
        label = ' aria-label="Sample text"'
        if source.count(label) != 1:
            raise ValueError("expected one sample label")
        index.write_text(source.replace(label, ""))
        command = ["node", "tools/site/audit.mjs", str(site)]
        job = subprocess.Popen(command, cwd=ROOT, start_new_session=True, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True)
        try:
            output, _ = job.communicate(timeout=1800)
        finally:
            if job.poll() is None:
                os.killpg(job.pid, signal.SIGKILL)
                job.wait()
        lines = output.splitlines()
        faults = [json.loads(line) for line in lines if line.startswith('["')]
        expected = {f"index.html {width} {theme}" for width in [360, 1280] for theme in ["light", "dark"]}
        if (job.returncode != 1 or {row[0] for row in faults} != expected
                or any(row[1:3] != ["label", "#tt"] for row in faults)
                or len({line for line in lines if line.endswith((" light", " dark"))}) != 144):
            raise AssertionError(f"Unexpected label audit result {job.returncode}\n{output[-1800:]}")
        print("Removed sample label, exit 1, label on #tt in all four index states, 144 measurements")


if __name__ == "__main__":
    main()
