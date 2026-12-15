"""Offline proofs of input integrity, isolation and comparison."""

import hashlib
import io
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import rebuild as rb


class Rebuild(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "with spaces"
        self.root.mkdir()
        self.data = b"verified"
        self.item = {
            "name": "base.ttf",
            "version": "1",
            "address": "https://example.invalid/font",
            "sha256": hashlib.sha256(self.data).hexdigest(),
        }

    def test_inventory(self):
        recipes, bases = rb.catalogue(ROOT)
        self.assertEqual(len(recipes), 35)
        self.assertEqual(set(bases), set(recipes))
        self.assertEqual([k for k, v in bases.items() if not v], ["molybdenum"])
        # Counts from the release inventories and family source instructions.
        expected = {}
        for n, names in [
            (1, "selenium-ui nickel-mono manganese-math sulfur-symbol"),
            (2, "argon tellurium-mono germanium gold iodine iridium silicon"),
            (3, "neon"),
            (5, "tungsten-dings bismuth"),
            (6, "copper"),
            (9, "vanadium neodymium"),
            (18, "terbium"),
            (19, "barium"),
            (38, "indium"),
            (
                4,
                (
                    "titanium cobalt-mono carbon calcium argon-narrow platinum cesium rhodium-web "
                    "thallium lutetium-mono francium argon-rounded boron cerium"
                ),
            ),
        ]:
            expected.update(dict.fromkeys(names.split(), n))
        self.assertEqual({k: len(v) for k, v in bases.items() if v}, expected)
        for entries in bases.values():
            for item in entries:
                if not item["address"].startswith("https:"):
                    self.assertEqual(
                        rb.base(self.root, item, ROOT).read_bytes(),
                        (ROOT / item["address"]).read_bytes(),
                    )

    def test_invalid_records(self):
        for override in [
            {"sha256": ""},
            {"name": "../bad"},
            {"address": "/bad"},
            {"member": "../bad"},
            {"version": ""},
            {"address": "http://bad"},
        ]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                rb.validate(self.item | override)
        with self.assertRaises(ValueError):
            rb.validate({k: v for k, v in self.item.items() if k != "sha256"})
        with self.assertRaises(ValueError):
            rb.unique([("a", 1), ("a", 2)])

    def fetch(self, data, item=None):
        with patch.object(rb, "urlopen", return_value=io.BytesIO(data)):
            return rb.base(self.root, item or self.item, ROOT)

    def test_cache(self):
        with (
            patch.object(rb, "urlopen", side_effect=TimeoutError()),
            self.assertRaises(TimeoutError),
        ):
            rb.base(self.root, self.item, ROOT)
        with patch.object(rb, "LIMIT", 3), self.assertRaises(ValueError):
            self.fetch(self.data)
        with self.assertRaises(ValueError):
            self.fetch(self.data[:-1])
        for op in ("write", "replace"):
            with (
                patch.object(rb.os, op, side_effect=OSError("full")),
                self.assertRaises(OSError),
            ):
                self.fetch(self.data)
            self.assertFalse(list(self.root.iterdir()))
        p = self.fetch(self.data)
        self.assertEqual(p.read_bytes(), self.data)
        p.write_bytes(b"Verified")
        with self.assertRaisesRegex(ValueError, "base.ttf"):
            self.fetch(self.data)
        self.assertEqual(p.read_bytes(), b"Verified")

    def test_member(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("sub/base.ttf", self.data)
        data = stream.getvalue()
        item = self.item | {
            "member": "sub/base.ttf",
            "archive_sha256": hashlib.sha256(data).hexdigest(),
        }
        for bad in (
            {"member": "wrong"},
            {"sha256": "a" * 64},
            {"archive_sha256": "b" * 64},
        ):
            with self.assertRaises(ValueError):
                self.fetch(data, item | bad)
        self.assertEqual(self.fetch(data, item).read_bytes(), self.data)

    def test_compare(self):
        src = next((ROOT / "families/molybdenum/fonts/ttf").glob("*.ttf"))
        a, b = self.root / "a", self.root / "b"
        a.mkdir()
        b.mkdir()
        (a / "x.ttf").write_bytes(src.read_bytes())
        f = TTFont(src, recalcTimestamp=False)
        f["head"].modified += 10
        f.save(b / "x.ttf")
        self.assertEqual(rb.compare(a, b), [])
        f["head"].fontRevision += 1
        f.save(b / "x.ttf")
        self.assertIn("head", str(rb.compare(a, b)))
        del f["name"]
        f.save(b / "x.ttf")
        for x, y in [(a, b), (b, a)]:
            self.assertIn("name", str(rb.compare(x, y)))
        (a / "x.ttf").unlink()
        (b / "x.ttf").unlink()
        (a / "bitmap.bdf").write_bytes(b"a")
        self.assertTrue(rb.compare(a, b))
        self.assertTrue(rb.compare(b, a))
        (b / "bitmap.bdf").write_bytes(b"b")
        self.assertIn("bitmap", str(rb.compare(a, b)))
        (b / "bitmap.bdf").write_bytes(b"a")
        c = TTCollection()
        c.fonts = [TTFont(src)]
        c.save(a / "x.ttc")
        c.fonts.append(TTFont(src))
        c.save(b / "x.ttc")
        self.assertIn("count", str(rb.compare(a, b)))
        c.save(a / "x.ttc")
        c.fonts[1]["hhea"].ascent += 1
        c.save(b / "x.ttc")
        self.assertIn("hhea", str(rb.compare(a, b)))

    def test_timeout(self):
        code = """import subprocess,sys,time,os
p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(8)'])
open('ids','w').write(f'{os.getpid()} {p.pid}')
time.sleep(8)"""
        with self.assertRaisesRegex(ValueError, "timed out"):
            rb.command([sys.executable, "-c", code], self.root, 1)
        for pid in (self.root / "ids").read_text().split():
            stat = Path("/proc", pid, "stat")
            if stat.exists():
                self.assertEqual(stat.read_text().split()[2], "Z")
        rb.command([sys.executable, "-c", "pass"], self.root, 3)

    def fixture(self):
        script = [
            "python3",
            "-c",
            "from pathlib import Path;Path('fonts/a.psf').write_bytes(b'a')",
        ]
        recipes = {"molybdenum": [script], "second": [script]}
        entries = {"molybdenum": [], "second": [self.item]}
        patcher = patch.object(rb, "catalogue", return_value=(recipes, entries))
        patcher.start()
        self.addCleanup(patcher.stop)
        for slug in recipes:
            home = self.root / "families" / slug
            (home / "source").mkdir(parents=True)
            (home / "fonts").mkdir()
            (home / "fonts/a.psf").write_bytes(b"a")
        return recipes

    def test_batch_and_retry(self):
        recipes = self.fixture()
        with patch.object(rb, "urlopen", return_value=io.BytesIO(self.data)):
            rb.run(self.root, ["--all"])
        for args in (["missing"], ["second", "second"], []):
            with self.assertRaises(ValueError):
                rb.run(self.root, args)
        recipes["second"] = [["python3", "-c", "raise SystemExit(2)"]]
        with self.assertRaisesRegex(ValueError, "second"):
            rb.run(self.root, list(recipes))
        recipes["second"] = None
        with self.assertRaisesRegex(ValueError, "second"):
            rb.run(self.root, ["--all"])
        recipes["second"] = recipes["molybdenum"]
        rb.run(self.root, ["second"])

    def test_lock(self):
        self.fixture()
        for operation in ("base", "compare"):
            original = getattr(rb, operation)

            def contend(*args, original=original):
                with self.assertRaisesRegex(ValueError, "lock"):
                    rb.run(self.root, ["second"])
                return original(*args)

            with (
                patch.object(rb, operation, side_effect=contend) as called,
                patch.object(rb, "urlopen", return_value=io.BytesIO(self.data)),
            ):
                rb.run(self.root, ["second"])
                called.assert_called_once()

    def test_unsafe(self):
        self.fixture()
        outside = self.root / "outside"
        outside.write_text("preserve")
        for rel in (
            "build",
            "build/bases",
            "build/rebuild",
            "build/rebuild/molybdenum/bad",
            "families/molybdenum/source/link",
            "families/molybdenum/fonts/link",
        ):
            p = self.root / rel
            p.parent.mkdir(exist_ok=True, parents=True)
            if p.is_dir():
                p.rmdir()
            p.symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                rb.run(self.root, ["molybdenum"])
            self.assertEqual(outside.read_text(), "preserve")
            p.unlink()
        os.mkfifo(self.root / "families/molybdenum/source/pipe")
        with self.assertRaisesRegex(ValueError, "unsafe"):
            rb.run(self.root, ["molybdenum"])
