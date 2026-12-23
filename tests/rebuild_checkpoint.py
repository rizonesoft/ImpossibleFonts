"""Run with the pinned build requirements to exercise the real two-output recipe."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import rebuild as rb


class Recovery(unittest.TestCase):
    def test_molybdenum_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "pack", root / "pack")
            family = Path("families/molybdenum")
            shutil.copytree(ROOT / family, root / family)
            (root / "tests/fixtures").mkdir(parents=True)
            shutil.copyfile(ROOT / "tests/fixtures/speed.json", root / "tests/fixtures/speed.json")
            work = root / "build/rebuild/molybdenum"
            finish = root / family / "source/finish.py"
            original = finish.read_bytes()
            # Stall after the real TTF has been written and before WOFF2.
            finish.write_bytes(
                original.replace(
                    b"t = TTFont(sys.argv[2]",
                    b"import time\ntime.sleep(8)\nt = TTFont(sys.argv[2]",
                )
            )
            command = rb.command

            def bounded(argv, cwd):
                command(argv, cwd, 2 if "source/finish.py" in argv else 30)

            with (
                patch.object(rb, "command", bounded),
                self.assertRaisesRegex(ValueError, "timed out"),
            ):
                rb.run(root, ["molybdenum"])
            ttf = work / "fonts/ttf/Molybdenum-Regular.ttf"
            web = work / "fonts/woff2/Molybdenum-Regular.woff2"
            self.assertTrue(ttf.is_file())
            self.assertFalse(web.exists())
            finish.write_bytes(original)
            rb.run(root, ["molybdenum"])
            self.assertTrue(ttf.is_file() and web.is_file())
            self.assertEqual(rb.compare(ROOT / family / "fonts", work / "fonts"), [])


if __name__ == "__main__":
    unittest.main()
