"""Check the generated symbol guides against the public Unicode inputs."""

import csv
import json
import os
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import measure

SOURCE = ROOT / "families/tungsten-dings/source"
MAPS = {
    "tungsten-dings": {"wingdings": "", "wingdings2": "-2", "wingdings3": "-3"},
    "rhodium-web": {"webdings": ""},
}


def check_assets(folder, slug):
    docs = folder / "docs"
    expected = {slug + suffix + "-mapping.csv" for suffix in MAPS[slug].values()}
    assert {p.name for p in docs.glob("*-mapping.csv")} == expected
    data = SOURCE / "data"
    overrides = json.loads(measure.public_map(data / "overrides.json", "overrides.json"))
    for key, suffix in MAPS[slug].items():
        stem = slug + suffix
        slots = measure.dings_map(data / (key + ".txt"), key)
        for code, change in overrides.get(key, {}).items():
            if "draw" in change:
                slots[int(code, 16)] = None
        slots.pop(32, None)
        with (docs / (stem + "-mapping.csv")).open() as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == len(slots)
        for row, slot in zip(rows, sorted(slots)):
            assert len(row) == 8 and None not in row and None not in row.values()
            assert row["slot"] == f"0x{slot:02X}"
            assert row["symbol_code_point"] == f"U+F0{slot:02X}"
            code = slots[slot]
            assert row["unicode"] == (f"U+{code:04X}" if code else "")
        markdown = (docs / (stem + "-mapping.md")).read_text()
        assert not any(c in markdown for c in ("\u2013", "\u2014"))
        assert all(len(line) <= 120 for line in markdown.splitlines() if line.startswith("|"))
        if key == "wingdings":
            assert "| null | Four-pane window" in markdown
        sample = (folder / "samples" / (stem + "-sample.txt")).read_text()
        lines = sample.splitlines()[2:]
        codes = [int(s, 16) for line in lines[::2] for s in line.split()]
        assert codes == [ord(c) - 0xF000 for line in lines[1::2] for c in line]
        assert sorted(codes) == sorted({32, *slots})


class SymbolAssets(unittest.TestCase):
    def test_guides(self):
        for slug in MAPS:
            with self.subTest(slug=slug):
                check_assets(ROOT / "families" / slug, slug)

    def test_link_and_failure(self):
        publish = runpy.run_path(str(SOURCE / "publication.py"))["publication"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "map.csv"
            other = root / "other"
            other.write_bytes(b"original")
            for link in (target.symlink_to, target.hardlink_to):
                link(other)
                with self.assertRaises(ValueError), publish(root) as output:
                    (output / target.name).write_bytes(b"changed")
                self.assertEqual(other.read_bytes(), b"original")
                target.unlink()
            target.write_bytes(b"original")
            replace = os.replace

            def fail(src, dst):
                if Path(dst) == other:
                    raise OSError(28, "no space")
                return replace(src, dst)

            with patch.object(os, "replace", fail), self.assertRaises(OSError), publish(root) as output:
                for name in (target.name, other.name):
                    (output / name).write_bytes(b"new")
            for path in (other, target):
                self.assertEqual(path.read_bytes(), b"original")
            with self.assertRaises(InterruptedError), publish(root) as output:
                (output / target.name).write_bytes(b"partial")
                raise InterruptedError
            self.assertEqual(target.read_bytes(), b"original")

    def test_restart_after_crash_and_failed_restore(self):
        publish = runpy.run_path(str(SOURCE / "publication.py"))["publication"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b, c = [root / name for name in ("a", "b", "c")]
            for target in (a, b, c):
                target.write_bytes(b"original")
            replace = os.replace

            def crash(src, dst):
                replace(src, dst)
                if Path(dst) == b:
                    os._exit(12)

            pid = os.fork()
            if pid == 0:
                try:
                    with patch.object(os, "replace", crash), publish(root) as output:
                        for name in ("a", "b", "c"):
                            (output / name).write_bytes(b"new")
                finally:
                    os._exit(13)
            self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 12)
            self.assertEqual(a.read_bytes(), b"new")
            self.assertEqual(c.read_bytes(), b"original")

            def fail(src, dst):
                if Path(dst) == b:
                    raise OSError("storage unavailable")
                replace(src, dst)

            with patch.object(os, "replace", fail), self.assertRaises(OSError), publish(root):
                self.fail("new generation started before recovery")
            self.assertEqual(a.read_bytes(), b"original")
            with publish(root) as output:
                for target in (a, b, c):
                    self.assertEqual(target.read_bytes(), b"original")
                    (output / target.name).write_bytes(b"retry")
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["a", "b", "c"])
            for target in (a, b, c):
                self.assertEqual(target.read_bytes(), b"retry")

    def test_retirement_failure_restores_all_files(self):
        publish = runpy.run_path(str(SOURCE / "publication.py"))["publication"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("a", "b"):
                (root / name).write_bytes(b"previous")
            rename = Path.rename
            attempts = []

            def full(source, destination):
                if source.name == ".symbol-publication" and not attempts:
                    attempts.append(source)
                    raise OSError(28, "retirement failed")
                return rename(source, destination)

            with patch.object(Path, "rename", full), self.assertRaises(OSError), publish(root) as output:
                for name in ("a", "b", "c"):
                    (output / name).write_bytes(b"replacement")
            for name in ("a", "b"):
                self.assertEqual((root / name).read_bytes(), b"previous")
            self.assertFalse((root / "c").exists())
            with publish(root) as output:
                (output / "a").write_bytes(b"retry")
            self.assertEqual((root / "a").read_bytes(), b"retry")

    def test_storage_errors_before_publication(self):
        publish = runpy.run_path(str(SOURCE / "publication.py"))["publication"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "first"
            target.write_bytes(b"prior")
            scan = os.scandir

            def fail_scan(path):
                if not isinstance(path, int) and Path(path).name == "second":
                    raise OSError(5, "cannot scan output")
                return scan(path)

            with patch.object(os, "scandir", fail_scan), self.assertRaisesRegex(OSError, "cannot scan"), publish(root) as output:
                (output / "first").write_bytes(b"new")
                (output / "second").mkdir()
                (output / "second/map.csv").write_bytes(b"new")
            self.assertEqual(target.read_bytes(), b"prior")
            self.assertFalse((root / "second").exists())
            original = os.lstat

            def fail_lookup(path, *args, **kwargs):
                if Path(path).name == ".symbol-publication":
                    raise OSError(5, "cannot inspect journal")
                return original(path, *args, **kwargs)

            with patch.object(os, "lstat", fail_lookup), self.assertRaisesRegex(OSError, "inspect journal"), publish(root):
                self.fail("generator ran despite a storage error")
            with publish(root) as output:
                (output / "first").write_bytes(b"retry")
            self.assertEqual(target.read_bytes(), b"retry")
