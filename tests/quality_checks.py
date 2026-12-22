"""Run in the isolated quality environment, including real pack mutants."""
import copy
import errno
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import time
import unittest
import warnings
from unittest.mock import patch

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import quality as q
import quality_publish as pub


class Publication(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "docs/quality"
        self.folder.mkdir(parents=True)
        self.live = self.folder / "a.md"
        self.live.write_bytes(b"previous")
        self.new = {"a.md": b"new", "b.md": b"another"}
        self.old = pub.fingerprint(self.folder)

    def write(self, verify=lambda: None):
        with pub.locked(self.root, True) as old:
            pub.publish(self.root, old, self.new, verify)

    def test_competing_publish_and_io_errors(self):
        with pub.locked(self.root, True):
            with self.assertRaises(BlockingIOError):
                self.write()
        for target, code in [(pub.molybdenum.replace, errno.ENOSPC), (pub.exchange, errno.EACCES)]:
            with patch.object(sys.modules[target.__module__], target.__name__, side_effect=OSError(code, "fault")):
                with self.assertRaises(OSError):
                    self.write()
            self.assertEqual(pub.fingerprint(self.folder), self.old)
        self.write()
        self.assertEqual(self.live.read_bytes(), b"new")

    def test_open_report_handle_survives(self):
        with self.live.open("r+b") as opened:
            def edit():
                if self.live.read_bytes() == b"new":
                    opened.write(b"changed!")
                    opened.flush()

            with self.assertRaises(ValueError):
                self.write(edit)
            opened.write(b"changed!")
            opened.flush()
            self.assertTrue(os.path.samestat(self.live.stat(), os.fstat(opened.fileno())))
        self.assertEqual(self.live.read_bytes(), b"changed!")

    def test_pre_exchange_save_can_retry(self):
        with self.assertRaises(ValueError):
            self.write(lambda: self.live.write_bytes(b"edit"))
        self.assertEqual(self.live.read_bytes(), b"edit")
        self.write()
        self.assertEqual(self.live.read_bytes(), b"new")

    def test_interrupted_exchange(self):
        def check():
            if self.live.read_bytes() == b"new":
                raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            self.write(check)
        self.assertEqual(pub.fingerprint(self.folder), self.old)
        # Simulate death before the finally block by exiting the publishing process.
        pid = os.fork()
        if not pid:
            try:
                self.write(lambda: os._exit(42) if self.live.read_bytes() == b"new" else None)
            finally:
                os._exit(1)
        self.assertEqual(os.waitpid(pid, 0)[1], 42 << 8)
        self.live.write_bytes(b"edit")
        with self.assertRaises(ValueError):
            pub.recover(self.root)
        self.assertEqual(self.live.read_bytes(), b"edit")
        self.live.write_bytes(b"new")
        pub.recover(self.root)
        self.assertEqual(pub.fingerprint(self.folder), self.old)
        self.write()
        self.assertEqual(set(self.new), {p.name for p in self.folder.iterdir()})


class Worker(unittest.TestCase):
    def test_cff_outlines_released_after_use(self):
        from quality_worker import testable
        face = testable.Font("Neodymium-Regular-0.ttf")
        with TTFont(ROOT / "system/Neodymium-Regular.ttc", fontNumber=0, lazy=True) as font:
            face.ttFont = font
            glyph = font.getBestCmap()[65]
            font.getGlyphSet()
            with patch.object(font, "getGlyphOrder", return_value=[glyph]):
                outlines = face.outlines_dict
                self.assertEqual(next(iter(outlines))[0], glyph)
                self.assertTrue(next(iter(outlines.values())))
                self.assertNotIn("outlines_dict", vars(face).keys())

    def test_bitmap_reader_closes_source(self):
        with warnings.catch_warnings(record=True) as recorded:
            warnings.simplefilter("always", ResourceWarning)
            self.assertEqual(len(q.strikes(ROOT / "system/Bismuth.fon")), 10)
        self.assertFalse(any(w.category is ResourceWarning for w in recorded))

    def test_cff_width_iteration(self):
        from quality_worker import CFFMetrics
        with TTFont(ROOT / "system/Neodymium-Regular.ttc", fontNumber=5, lazy=True) as font:
            self.assertIn("CFF ", font)
            view = CFFMetrics(font)
            order = view["glyf"].glyphs
            self.assertEqual(len(order), len(set(order)))
            self.assertEqual(set(order), set(font["hmtx"].metrics))
            self.assertIs(view["hmtx"], font["hmtx"])

    def test_optional_math_and_symbol_maps(self):
        from quality_worker import PackFont, reachability_copy
        with PackFont(ROOT / "system/Thallium-Regular.ttf") as font:
            copy = reachability_copy(font)
            self.assertIsNone(font["MATH"].table.MathGlyphInfo.MathTopAccentAttachment)
            self.assertEqual(copy["MATH"].table.MathGlyphInfo.MathTopAccentAttachment.TopAccentCoverage.glyphs, [])
        with PackFont(ROOT / "system/Molybdenum-Regular.ttf") as font:
            self.assertEqual(font.getBestCmap(), font["cmap"].getcmap(3, 0).cmap)
            self.assertIsNone(font.getBestCmap(((3, 1),)))

    def test_write_reuses_only_matching_groups(self):
        manifest = json.loads((ROOT / "system/manifest.json").read_bytes())
        ledger = json.loads((ROOT / "docs/quality/ledger.json").read_bytes())
        grouped = q.groups(manifest)
        key = ("francium", "Francium")
        before = copy.deepcopy(ledger)
        changed = grouped[key][0][0]
        changed["sha256"] = "0" * 64

        def replay(group, entries, collections):
            return copy.deepcopy(ledger["checks"][group[0]][group[1]])

        with patch.object(q, "containers", return_value=ledger["containers"]), \
                patch.object(q, "scan", side_effect=replay) as scan:
            records, _, _ = q.evaluate(manifest, None, ledger, None, write=True)
            self.assertEqual([c.args[0] for c in scan.call_args_list], [key])
            self.assertEqual(records, ledger["checks"])
            self.assertEqual(ledger, before)
            # New wording for a known finding scans nothing but the changed fonts.
            reworded = copy.deepcopy(ledger)
            reworded["checker_inputs"]["quality-notes.json"] = "0" * 64
            scan.reset_mock()
            q.evaluate(manifest, None, reworded, None, write=True)
            self.assertEqual([c.args[0] for c in scan.call_args_list], [key])
            for filename in ("quality_worker.py", "quality-profile.json", "requirements-quality.txt"):
                stale = copy.deepcopy(ledger)
                stale["checker_inputs"][filename] = "0" * 64
                scan.reset_mock()
                q.evaluate(manifest, None, stale, None, write=True)
                self.assertCountEqual([c.args[0] for c in scan.call_args_list], grouped)
            scan.reset_mock()
            q.evaluate(manifest, None, ledger, None)
            self.assertCountEqual([c.args[0] for c in scan.call_args_list], grouped)

    def test_private_mount(self):
        import measure
        with tempfile.TemporaryDirectory() as tmp, patch.object(measure, "directory", return_value=Path(tmp)):
            with self.assertRaisesRegex(ValueError, "overlap"):
                q.sandbox(Path(tmp), ["/usr/bin/true"])

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            def execute(script, seconds=10):
                return q.sandbox(folder, [sys.executable, "-I", "-c", script], seconds)

            self.assertEqual(execute("import socket; assert socket.if_nameindex() == [(1, 'lo')]"), 0)
            self.assertNotEqual(execute("import socket; socket.create_connection(('192.0.2.1', 443), 1)"), 0)
            with self.assertRaisesRegex(q.Refusal, "timed out"):
                execute("""import os, time
if not os.fork():
    os.setsid()
    open('started', 'w').close()
    time.sleep(2)
    open('escaped', 'w').close()
time.sleep(4)""", 1)
            self.assertTrue((folder / "started").exists())
            time.sleep(1.5)
            self.assertFalse((folder / "escaped").exists())

    def test_report_size_and_confidentiality(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = json.loads((ROOT / "system/manifest.json").read_bytes())
            entries = q.groups(manifest)["iodine", "Iodine"]

            def oversized(folder, argv, *args):
                if "/worker.py" in argv:
                    with (folder / "report.json").open("wb") as stream:
                        stream.write(b"secret diagnostic")
                        stream.truncate(64 * 1024**2)
                return 0

            with patch.object(q, "sandbox", oversized), self.assertRaises(q.Refusal) as caught:
                q.inspect_group(folder, entries)
            self.assertNotIn("secret diagnostic", str(caught.exception))

    def test_finding_identity_and_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = json.loads((ROOT / "system/manifest.json").read_bytes())
            status, names, report = q.inspect_group(Path(tmp), q.groups(manifest)["iodine", "Iodine"])
            original = q.results(status, names, report)
            bad = next(c for s in report["sections"] for c in s["checks"] if c["result"] == "FAIL")
            log = next(e for e in bad["logs"] if e["status"] == "FAIL")
            bad["logs"].append(copy.deepcopy(log))
            self.assertNotEqual(original, q.results(status, names, report))
            bad["logs"].pop()
            log["message"]["message"] = "never publish this diagnostic"
            self.assertNotEqual(original, q.results(status, names, report))
            self.assertNotIn("never publish", str(q.results(status, names, report)))
            for fault in ("ERROR", "FATAL", "unexpected"):
                log["status"] = fault
                with self.assertRaises(q.Refusal):
                    q.results(status, names, report)
            log["status"] = "FAIL"
            checks = report["sections"][0]["checks"]
            checks.append(checks[0])
            with self.assertRaises(q.Refusal):
                q.results(status, names, report)
            checks.pop()
            removed = checks.pop()
            for totals in (report["sections"][0]["result"], report["result"]):
                totals[removed["result"]] -= 1
                if not totals[removed["result"]]:
                    del totals[removed["result"]]
            with self.assertRaisesRegex(q.Refusal, "incomplete checker profile"):
                q.results(status, names, report)

class Guides(unittest.TestCase):
    def test_reports_and_sources(self):
        manifest = json.loads((ROOT / "system/manifest.json").read_bytes())
        for family in manifest["families"]:
            slug = family["slug"]
            guide = ROOT / "families" / slug / "docs/README.md"
            link = f"../../../docs/quality/{slug}.md"
            self.assertIn(f"[Current pack checks]({link})", guide.read_text())
            self.assertTrue((guide.parent / link).read_text().startswith(
                f"# {family['name']} {family['version']}\n"))
        overview = (ROOT / "docs/collection/README.md").read_text()
        for slug in ("thallium", "lutetium-mono", "terbium"):
            self.assertIn(f"(../quality/{slug}.md)", overview)
        self.assertNotIn("fontbakery was not run", overview.lower())


class Mutants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        for source in q.pack.inputs(ROOT):
            target = cls.root / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        for rel in ("docs/quality", "families/bismuth/fonts/bdf"):
            shutil.copytree(ROOT / rel, cls.root / rel)
        for source in (ROOT / "tools").glob("quality*"):
            (cls.root / "tools").mkdir(exist_ok=True)
            shutil.copyfile(source, cls.root / "tools" / source.name)
        shutil.copyfile(ROOT / "tools/requirements-quality.txt", cls.root / "tools/requirements-quality.txt")
        q.pack.main(["build"], cls.root)

    def command(self, reason):
        stream = StringIO()
        with patch.object(q, "ROOT", self.root), patch.object(sys, "argv", ["quality.py", "--check"]), \
                redirect_stderr(stream), redirect_stdout(stream):
            self.assertEqual(q.main(), 1)
        self.assertIn(reason, stream.getvalue())

    def test_shard_counts_only_scanned_groups(self):
        stream = StringIO()
        previous = json.loads((self.root / "docs/quality/ledger.json").read_bytes())

        def replay(key, entries, collections):
            return previous["checks"][key[0]][key[1]]

        with patch.object(q, "ROOT", self.root), patch.object(q, "scan", side_effect=replay) as scan, \
                patch.object(sys, "argv", ["quality.py", "--check", "--shard", "1"]), redirect_stdout(stream):
            self.assertEqual(q.main(), 0)
        self.assertEqual(scan.call_count, 3)
        self.assertEqual(sum(len(call.args[1]) for call in scan.call_args_list), 8)
        self.assertEqual(stream.getvalue().strip(), "Verified 3 groups (8 outline faces) on shard 1")

    def mutate(self, name, transform, reason, group):
        target, = (self.root / "families").rglob(name)
        original = target.read_bytes()
        start = pub.fingerprint(self.root / "docs/quality")
        try:
            target.write_bytes(transform(original))
            q.pack.main(["build"], self.root)
            q.pack.main(["check"], self.root)
            before = q.pack.inventory(self.root / "system")
            self.command(reason)
            self.assertEqual(q.pack.inventory(self.root / "system"), before)
            self.assertEqual(pub.fingerprint(self.root / "docs/quality"), start)
        finally:
            target.write_bytes(original)
            q.pack.main(["build"], self.root)
            q.pack.main(["check"], self.root)
            self.assertEqual(q.pack.inventory(self.root / "system"), q.pack.inventory(ROOT / "system"))

        stream = StringIO()
        with patch.object(q, "ROOT", self.root), patch.object(sys, "argv", ["quality.py", "--check", "--group", group]), \
                redirect_stdout(stream):
            self.assertEqual(q.main(), 0)
        self.assertIn(f"Verified {group} and containers", stream.getvalue())
        self.assertEqual(pub.fingerprint(self.root / "docs/quality"), start)

    def test_ots_and_later_member(self):
        def corrupt(data, index):
            with TTFont(BytesIO(data), fontNumber=index, lazy=True) as font:
                pos = font.reader.tables["head"].offset + 12
            return data[:pos] + bytes(4) + data[pos+4:]

        self.mutate("Argon-Bold.ttf", lambda data: corrupt(data, 0), "OTS rejected Argon-Bold.ttf", "Argon")
        self.mutate("Neodymium-Regular.ttc", lambda data: corrupt(data, 5), "OTS rejected Neodymium-Regular-5.ttf",
                    "Neodymium Mono JP")

    def test_siblings(self):
        def drift(data):
            with TTFont(BytesIO(data), recalcTimestamp=False) as font:
                font["post"].underlineThickness += 17
                stream = BytesIO()
                font.save(stream)
                return stream.getvalue()

        self.mutate("Calcium-Bold.ttf", drift, "Calcium family opentype/family/underline_thickness", "Calcium")

    def test_bitmap(self):
        def damage(data):
            from verify_bismuth import fon_fonts
            strike = fon_fonts(self.root / "system/Bismuth.fon")[-1]
            offset = data.index(strike) + struct.unpack_from("<H", strike, 120 + 4 * 65)[0]
            return data[:offset] + bytes([data[offset] ^ 128]) + data[offset+1:]

        q.strikes(ROOT / "system/Bismuth.fon")
        self.mutate("Bismuth.fon", damage, "Bismuth FON pixels differ", "Bismuth 10x18")

    def test_duplicate_catalogue(self):
        path = self.root / "pack/families.json"
        original = path.read_text()
        try:
            path.write_text(original.replace('"slug":', '"slug":"duplicate", "slug":', 1))
            with self.assertRaisesRegex(q.pack.PackError, "duplicate key"):
                q.pack.catalogue(self.root)
        finally:
            path.write_text(original)

    def test_requirements_before_read(self):
        path = self.root / "tools/requirements-quality.txt"
        backup = path.with_suffix(".backup")
        path.rename(backup)
        os.mkfifo(path)
        try:
            # Keep the negative control bounded even if a regression opens the pipe.
            original = Path.read_text
            attempts = []

            def read(p, *args, **kwargs):
                if p == path:
                    attempts.append(p)
                    raise OSError("unsafe read")
                return original(p, *args, **kwargs)

            with patch.object(Path, "read_text", read):
                self.command("invalid input")
            self.assertEqual(attempts, [])
        finally:
            path.unlink()
            backup.rename(path)

    def test_unsafe_and_changing(self):
        path = self.root / "system/extra.ttf"
        for create in (lambda: path.symlink_to("manifest.json"),
                       lambda: os.link(path.parent / "manifest.json", path),
                       lambda: os.mkfifo(path), lambda: path.write_bytes(b"unexpected")):
            create()
            try:
                self.command("pack differs" if path.is_file() and not path.is_symlink()
                             and path.stat().st_nlink == 1 else "invalid input")
            finally:
                path.unlink()
        baseline = pub.fingerprint(self.root / "docs/quality")

        def mutate(manifest, shard, previous, selected):
            path.write_bytes(b"changed")
            path.unlink()
            return previous["checks"], previous["containers"], "unexpected success"

        with patch.object(q, "evaluate", mutate):
            self.command("invalid input or failed check (PackError)")
        self.assertEqual(pub.fingerprint(self.root / "docs/quality"), baseline)


if __name__ == "__main__":
    unittest.main()
