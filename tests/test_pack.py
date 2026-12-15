"""The pack's rules, on real families in a scratch copy."""
import fcntl
import signal
import threading
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pack

KEPT = ("sulfur-symbol", "molybdenum", "selenium-ui", "neon")


class Pack(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        for slug in KEPT:
            shutil.copytree(ROOT / "families" / slug, self.root / "families" / slug)
        listed = json.loads((ROOT / "pack/families.json").read_text(encoding="utf-8"))
        listed["families"] = [family for family in listed["families"] if family["slug"] in KEPT]
        (self.root / "pack").mkdir()
        (self.root / "pack/families.json").write_text(json.dumps(listed), encoding="utf-8")
        (self.root / "substitution").mkdir()
        self.registry = self.root / "substitution" / pack.REGISTRY
        self.registry.write_text('"Symbol"="Sulfur Symbol"\n', encoding="utf-8")
        defaults, pack.DEFAULTS = pack.DEFAULTS, {"cjk": {}, "ui": "Selenium UI", "emoji": "Neon"}
        self.addCleanup(setattr, pack, "DEFAULTS", defaults)

        self.policy = self.root / "pack/fallback.json"
        self.routes = [{"script": code, "locale": None, "families": ["Selenium UI", "Neon", "Sulfur Symbol", "Molybdenum"]}
                       for code in ("Latn", "default")]
        self.policy.write_text(json.dumps(self.routes))

    def timeout(self, signum, frame):
        self.fail("fallback.json refusal timed out")

    def test_policy_refusals(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        good = self.policy.read_bytes()
        for raw in (None, b"\xff", b"{", b'{"a":1,"a":2}', b"{}", b"[null]", b"[]",
                    good.replace(b'"Latn"', b'[]'), good.replace(b'null', b'{}'),
                    good.replace(b'"Neon"', b'1'), good.replace(b'Neon', b'Missing'),
                    good.replace(b'Molybdenum', b'Sulfur Symbol'), good.replace(b'Latn', b'default'),
                    good.replace(b'"Neon", "Sulfur Symbol"', b'"Sulfur Symbol", "Neon"'),
                    "link", "hard", "fifo"):
            with self.subTest(raw=raw):
                self.policy.unlink()
                if raw == "link":
                    self.policy.symlink_to(self.registry)
                elif raw == "hard":
                    os.link(self.registry, self.policy)
                elif raw == "fifo":
                    os.mkfifo(self.policy)
                elif raw is not None:
                    self.policy.write_bytes(raw)
                previous = signal.signal(signal.SIGALRM, self.timeout)
                try:
                    signal.alarm(5)
                    self.refused("fallback.json")
                finally:
                    signal.alarm(0)
                    signal.signal(signal.SIGALRM, previous)
                self.assertEqual(pack.listing(self.root / "system"), before)
                self.policy.unlink(missing_ok=True)
                self.policy.write_bytes(good)
                self.run_pack("check")

    def test_reorder_and_restore(self):
        self.run_pack("build")
        for expected in ("Molybdenum", "Sulfur Symbol"):
            for route in self.routes:
                route["families"][-2:] = reversed(route["families"][-2:])
            self.policy.write_text(json.dumps(self.routes))
            self.refused("manifest.json", "check")
            self.run_pack("build")
            data = json.loads((self.root / "system/manifest.json").read_text())
            self.assertEqual(data["fallback"], self.routes)
            order = data["fallback"][0]["families"]
            slots = {}
            for entry in data["fonts"]:
                with TTFont(self.root / "system" / entry["file"]) as font:
                    table = font["cmap"].getcmap(3, 0)
                    if table:
                        slots[entry["faces"][0]["family"]] = table.cmap
            self.assertEqual(next(name for name in order if 0xf030 in slots.get(name, {})), expected)

    def test_queued_build_plans_after_lock(self):
        self.run_pack("build")
        reached = threading.Event()
        real = fcntl.flock

        def acquire(file, mode):
            reached.set()
            real(file, mode)

        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(1) as pool, mock.patch.object(fcntl, "flock", acquire):
            with (self.root / "build/pack.lock").open("r") as lock:
                real(lock, fcntl.LOCK_EX)
                self.policy.write_text("[]")
                future = pool.submit(self.run_pack, "build")
                self.assertTrue(reached.wait(5))
                self.policy.write_text(json.dumps(self.routes))
            future.result()
        self.run_pack("check")

    def run_pack(self, command):
        pack.main([command], self.root)

    def refused(self, words, command="build"):
        with self.assertRaisesRegex(pack.PackError, words):
            self.run_pack(command)

    def edit(self, slug, change):
        path = next((self.root / "families" / slug / "fonts/ttf").glob("*.ttf"))
        font = TTFont(path)
        change(font)
        font.save(path)

    def test_registry_refusals_preserve_pack(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        path = self.root / "pack/families.json"
        data = json.loads(path.read_text())
        data["families"][0]["protected"] = "false"
        path.write_text(json.dumps(data))
        self.refused("protected")
        self.assertEqual(before, pack.listing(self.root / "system"))

    def test_face_value_collision(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")

        def rename(font):
            for record in font["name"].names:
                if record.nameID == 4:
                    record.string = "MOLYBDENUM REGULAR".encode(record.getEncoding())
        self.edit("sulfur-symbol", rename)
        self.refused("face registry")
        self.assertEqual(before, pack.listing(self.root / "system"))

    def test_file_value_collision(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        folder = self.root / "families/molybdenum/fonts/fon"
        folder.mkdir()
        for name in ("a.fon", "b.fon"):
            shutil.copyfile(ROOT / "system/Bismuth.fon", folder / name)
        # Distinct face labels with the same bitmap file value.
        sizes = pack.bitmap_faces(folder / "a.fon")
        other = [item | {"registry_name": "Other " + item["registry_name"]} for item in sizes]
        with mock.patch.object(pack, "bitmap_faces", side_effect=[sizes, other]):
            self.refused("file registry")
        self.assertEqual(before, pack.listing(self.root / "system"))

    def test_zero_em(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        self.edit("molybdenum", lambda font: setattr(font["head"], "unitsPerEm", 0))
        self.refused("metrics")
        self.assertEqual(before, pack.listing(self.root / "system"))

    def test_missing_metrics(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        self.edit("molybdenum", lambda font: font.__delitem__("hhea"))
        self.refused("metrics")
        self.assertEqual(before, pack.listing(self.root / "system"))

    def test_build_then_check(self):
        self.run_pack("build")
        self.run_pack("check")
        manifest = json.loads((self.root / "system/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual([family["slug"] for family in manifest["families"]], sorted(KEPT))
        self.assertTrue((self.root / "system/licences/molybdenum/OFL.txt").is_file())

    def test_a_changed_removed_or_extra_file_is_stale(self):
        for spoil in (lambda s: (s / "manifest.json").write_text("{}"), lambda s: next(s.glob("*.ttf")).unlink(),
                      lambda s: (s / "Extra.ttf").write_bytes(b"x")):
            self.run_pack("build")
            spoil(self.root / "system")
            self.refused("is not what its sources build", "check")

    def test_restricted_embedding_is_refused(self):  # Bismuth 1.000 was delivered so, against its own licence
        self.edit("molybdenum", lambda font: setattr(font["OS/2"], "fsType", 4))
        self.refused("fsType 4")

    def test_a_substitute_without_a_font_is_refused(self):
        self.registry.write_text('"Symbol"="Sulphur Symbol"\n', encoding="utf-8")
        self.refused("Sulphur Symbol")

    def test_a_missing_licence_is_refused(self):
        (self.root / "families/molybdenum/OFL.txt").unlink()
        self.refused("OFL.txt is missing")

    def test_a_link_is_not_a_font(self):
        self.run_pack("build")
        font = next((self.root / "system").glob("*.ttf"))
        font.unlink()
        font.symlink_to(next((self.root / "families").rglob(font.name)))
        self.refused("is not what its sources build", "check")
        self.run_pack("build")
        (self.root / "system/Extra.ttf").symlink_to(next((self.root / "families").rglob("*.ttf")))
        self.refused("first Extra.ttf", "check")

    def test_a_failed_build_keeps_the_old_pack(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        self.edit("molybdenum", lambda font: setattr(font["head"], "fontRevision", 9.0))
        real = os.replace

        def full_disk(source, target):
            if Path(source).name == "new":
                raise OSError("no space left")
            real(source, target)
        with mock.patch.object(pack.os, "replace", full_disk), self.assertRaises(OSError):
            self.run_pack("build")
        self.assertEqual(pack.listing(self.root / "system"), before)

    def test_a_variable_font_is_refused(self):
        variable = next((ROOT / "families/nickel-mono/fonts/variable").glob("*.ttf"))
        shutil.copyfile(variable, self.root / "families/molybdenum/fonts/ttf/Variable.ttf")
        self.refused("is a variable font")

    def test_a_substitution_is_never_skipped(self):
        for text, words in (('"Symbol" = "Sulfur Symbol"', "is not a substitution"), ('"Symbol"="Sulfur Symbol"\n"SYMBOL"="Sulfur Symbol"', "a second time")):
            self.registry.write_text(text, encoding="utf-8")
            self.refused(words)

    def test_the_bitmap_library_is_read(self):
        library = ROOT / "families/bismuth/fonts/fon/Bismuth.fon"
        found = pack.bitmap_faces(library)
        self.assertEqual({face["family"] for face in found}, {"Bismuth"})
        self.assertEqual(sorted(tuple(face["cell"]) for face in found),
                         [(4, 6), (5, 12), (6, 8), (7, 12), (8, 8), (8, 12), (10, 18), (12, 16), (16, 8), (16, 12)])
        short = self.root / "Short.fon"
        for missing in (1, 2000):
            short.write_bytes(library.read_bytes()[:-missing])
            with self.assertRaisesRegex(pack.PackError, "cut short"):
                pack.bitmap_faces(short)

    def test_an_unlisted_family_is_refused(self):
        (self.root / "families/unobtainium").mkdir()
        self.refused("unobtainium")


if __name__ == "__main__":
    unittest.main()
