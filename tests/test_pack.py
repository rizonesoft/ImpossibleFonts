"""The pack's rules, on real families in a scratch copy."""
import fcntl
import signal
import subprocess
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
                       for code in ("Latn", "Grek", "Cyrl", "default")]
        self.policy.write_text(json.dumps(self.routes))

    def test_policy_refusals(self):
        # Run the shipped entry point with its real defaults in a private pack.
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "tools").mkdir()
            shutil.copyfile(ROOT / "tools/pack.py", root / "tools/pack.py")
            shutil.copytree(ROOT / "pack", root / "pack")
            shutil.copytree(ROOT / "substitution", root / "substitution")
            for family in pack.catalogue(ROOT):
                home = ROOT / "families" / family["slug"]
                files = [home / path for path in family["licence_files"]]
                files.extend(f for pattern in pack.INSTALLED for f in home.glob(pattern))
                for source in files:
                    target = root / source.relative_to(ROOT)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, target)
            source = Path("families/bismuth/source/cp437.py")
            (root / source.parent).mkdir()
            shutil.copyfile(ROOT / source, root / source)
            self.check_cli_policy(root)

    def check_cli_policy(self, root):
        def cli(command, expected):
            with subprocess.Popen([sys.executable, "tools/pack.py", command], cwd=root,
                                  start_new_session=True, stderr=subprocess.PIPE, text=True) as child:
                try:
                    _, error = child.communicate(timeout=45)
                except BaseException:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.communicate()
                    raise
                self.assertEqual(child.returncode, expected, error)
                return error

        cli("build", 0)
        before = pack.listing(root / "system")
        policy = root / "pack/fallback.json"
        good = policy.read_bytes()
        ordinary = "missing or not an ordinary file"
        cases = [(None, ordinary), (b"\xff", "decode"), (b"{", "Expecting property name"),
                 (b'{"a":1,"a":2}', "duplicate key"), (b"{}", "expected a list"),
                 (b"[null]", "invalid route"), (b"[]", "missing routes"),
                 (good.replace(b'"Latn"', b'[]'), "unexpected route"),
                 (good.replace(b'null', b'{}'), "unexpected route"),
                 (good.replace(b'"Neon"', b'1'), "invalid families"),
                 (good.replace(b'Neon', b'Missing'), "uninstalled family"),
                 (good.replace(b'Molybdenum', b'Sulfur Symbol'), "duplicate"),
                 (good.replace(b'Latn', b'default'), "duplicate"),
                 (good.replace(b'"Neon", "Manganese Math"', b'"Manganese Math", "Neon"'), "symbol order"),
                 ("link", ordinary), ("hard", "hard link"), ("fifo", ordinary)]
        for index, (raw, reason) in enumerate(cases):
            with self.subTest(case=index, reason=reason):
                policy.unlink(missing_ok=True)
                if raw == "link":
                    policy.symlink_to(root / "pack/families.json")
                elif raw == "hard":
                    os.link(root / "pack/families.json", policy)
                elif raw == "fifo":
                    os.mkfifo(policy)
                elif raw is not None:
                    policy.write_bytes(raw)
                error = cli("build", 1)
                self.assertIn("pack: fallback.json", error)
                self.assertIn(reason, error)
                self.assertEqual(pack.listing(root / "system"), before)
                policy.unlink(missing_ok=True)
                policy.write_bytes(good)
                cli("check", 0)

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

    @staticmethod
    def save_input(path, data):
        # Direct writable opens are excluded by read leases. Exercise an
        # editor that saves a new inode over the leased path instead.
        edited = path.with_suffix(".edited")
        edited.write_text(data)
        edited.replace(path)

    def test_changed_pack_inputs(self):
        self.run_pack("build")
        system = self.root / "system"
        original = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        write = Path.write_bytes

        def inject(path, data):
            if path.name == pack.REGISTRY:
                self.save_input(self.registry, "intervening edit")
            return write(path, data)

        with mock.patch.object(Path, "write_bytes", inject):
            self.refused("changed")
        self.assertEqual(original, pack.listing(system))
        self.assertEqual(self.registry.read_bytes(), b"intervening edit")

    def test_changed_catalogue_before_install(self):
        self.run_pack("build")
        previous = pack.listing(self.root / "system")
        self.registry.write_text(self.registry.read_text() + "\n")
        catalogue = self.root / "pack/families.json"
        write = Path.write_bytes

        def inject(path, data):
            if path.name == pack.REGISTRY:
                self.save_input(catalogue, catalogue.read_text() + "\n")
            return write(path, data)

        with mock.patch.object(Path, "write_bytes", inject):
            self.refused("changed")
        self.assertEqual(previous, pack.listing(self.root / "system"))
        self.run_pack("build")
        self.run_pack("check")

    def test_interrupted_cleanup(self):
        self.run_pack("build")
        self.registry.write_text(self.registry.read_text() + "\n")
        remove = shutil.rmtree

        def partial(path, *args, **kwargs):
            if (path / "old").is_dir():
                next((path / "old").glob("*.ttf")).unlink()
                raise KeyboardInterrupt
            remove(path, *args, **kwargs)

        with mock.patch.object(shutil, "rmtree", partial), self.assertRaises(KeyboardInterrupt):
            self.run_pack("build")
        self.run_pack("check")
        self.run_pack("build")

    def test_tampered_install(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        self.registry.write_text(self.registry.read_text() + "\n")
        rename = os.replace

        def change(src, dst):
            if src.name == "new":
                (src / "SeleniumUI-Italic.ttf").write_bytes(b"changed")
            rename(src, dst)

        with mock.patch.object(os, "replace", change):
            self.refused("intervening")
        self.assertEqual(before, pack.listing(self.root / "system"))
        self.run_pack("build")
        self.run_pack("check")

    def test_linked_build_and_special_inventory(self):
        target = self.root / "elsewhere"
        target.mkdir()
        (self.root / "build").symlink_to(target)
        self.refused("link")
        self.assertFalse(list(target.iterdir()))
        (self.root / "build").unlink()
        self.run_pack("build")
        fifo = self.root / "system/pipe"
        os.mkfifo(fifo)
        writer = os.open(fifo, os.O_RDWR | os.O_NONBLOCK)
        try:
            with mock.patch.object(Path, "read_bytes", autospec=True, side_effect=self.guard_fifo(fifo)):
                self.refused("ordinary")
        finally:
            os.close(writer)

    @staticmethod
    def guard_fifo(fifo):
        read = Path.read_bytes

        def checked(path):
            if path == fifo:
                raise AssertionError("reading a FIFO would hang")
            return read(path)
        return checked

    def test_registry_change_during_planning(self):
        read = pack.substitutes

        def changed(root):
            mapping = read(root)
            self.save_input(self.registry, '"Symbol"="Selenium UI"\n')
            return mapping

        with mock.patch.object(pack, "substitutes", changed):
            self.refused("changed")
        self.assertFalse((self.root / "system").exists())

    def test_partial_writes(self):
        self.run_pack("build")
        before = pack.listing(self.root / "system")
        self.registry.write_text(self.registry.read_text() + "\n")

        def stage(path, blob):
            path.write_text("partial")
            raise OSError(28, "disk full")

        def journal(data, stream):
            stream.write("[")
            raise OSError(28, "disk full")

        for fault in (mock.patch.object(Path, "write_bytes", stage), mock.patch.object(json, "dump", journal)):
            with fault, self.assertRaisesRegex(OSError, "disk full"):
                self.run_pack("build")
            self.assertEqual(before, pack.listing(self.root / "system"))
        self.run_pack("build")
        self.run_pack("check")

    def test_edit_after_exchange(self):
        self.run_pack("build")
        system = self.root / "system"
        previous = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        rename = os.replace

        def late(src, dst):
            rename(src, dst)
            if src.name == "new":
                self.save_input(self.registry, '"Symbol"="Selenium UI"\n')

        with mock.patch.object(os, "replace", late):
            self.refused("changed")
        self.assertEqual(pack.listing(system), previous)
        self.assertEqual(self.registry.read_text(), '"Symbol"="Selenium UI"\n')
        self.run_pack("build")
        self.run_pack("check")

    def test_save_during_final_scan(self):
        self.run_pack("build")
        system = self.root / "system"
        previous = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        scan = pack.inputs

        def save(root):
            result = scan(root)
            if (root / "build/pack/old").exists() and system.exists():
                edited = root / "substitution/edited"
                edited.write_text('"Symbol"="Selenium UI"\n')
                edited.replace(self.registry)
            return result

        with mock.patch.object(pack, "inputs", save):
            self.refused("changed")
        self.assertEqual(previous, pack.listing(system))
        self.assertEqual(self.registry.read_text(), '"Symbol"="Selenium UI"\n')
        self.run_pack("build")
        self.run_pack("check")

    def test_mapped_pack_inputs(self):
        import mmap
        self.run_pack("build")
        system = self.root / "system"
        previous = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        for path in (self.registry, self.root / "pack/families.json",
                     self.root / "families/selenium-ui/fonts/ttf/SeleniumUI-Italic.ttf"):
            with self.subTest(path=path):
                with path.open("r+b") as stream:
                    mapping = mmap.mmap(stream.fileno(), 0)
                with mapping:
                    self.refused("writer")
                    self.assertEqual(previous, pack.listing(system))
        self.run_pack("build")
        self.run_pack("check")

    def test_writable_open_during_exchange(self):
        self.run_pack("build")
        system = self.root / "system"
        previous = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        rename = os.replace

        def compete(src, dst):
            rename(src, dst)
            if src.name == "new":
                with self.assertRaises(BlockingIOError):
                    os.close(os.open(self.registry, os.O_RDWR | os.O_NONBLOCK))

        with mock.patch.object(os, "replace", compete):
            self.refused("writer")
        self.assertEqual(previous, pack.listing(system))
        self.run_pack("build")
        self.run_pack("check")

    def test_installed_edit_during_final_scan(self):
        self.run_pack("build")
        system = self.root / "system"
        previous = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        scan = pack.inputs

        def save(root):
            if (root / "build/pack/old").exists() and system.exists():
                self.save_input(system / pack.REGISTRY, "intervening output")
            return scan(root)

        with mock.patch.object(pack, "inputs", save):
            self.refused("changed")
        self.assertEqual(previous, pack.listing(system))
        saved, = (self.root / "build").glob("pack-conflict-*")
        self.assertEqual((saved / pack.REGISTRY).read_text(), "intervening output")
        self.run_pack("build")
        self.run_pack("check")

    def test_old_pack_writer(self):
        self.run_pack("build")
        system = self.root / "system"
        self.registry.write_text(self.registry.read_text() + "\n")
        previous = pack.listing(system)
        path = system / pack.REGISTRY
        with path.open("r+b") as writer:
            self.refused("writer")
            self.assertEqual(previous, pack.listing(system))
            writer.write(b"edited")
        self.assertTrue(path.read_bytes().startswith(b"edited"))
        self.run_pack("build")
        self.run_pack("check")

    def test_unchanged_build_race(self):
        self.run_pack("build")
        system = self.root / "system"
        scan = pack.inventory

        def save(folder):
            result = scan(folder)
            if folder == system:
                self.save_input(system / pack.REGISTRY, "edited after read")
            return result

        with mock.patch.object(pack, "inventory", save):
            self.refused("changed")
        self.assertEqual((system / pack.REGISTRY).read_text(), "edited after read")
        self.run_pack("build")
        self.run_pack("check")

    def test_full_disk_during_rollback(self):
        self.run_pack("build")
        system = self.root / "system"
        previous = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        mkdir = os.mkdir
        installed = False

        def full(*args, **kwargs):
            if installed:
                raise OSError(28, "disk full")
            return mkdir(*args, **kwargs)

        def fail(*args):
            nonlocal installed
            installed = True
            raise ValueError("failed verification")

        with mock.patch.object(os, "mkdir", full), mock.patch.object(pack, "require_quiet", fail):
            with self.assertRaisesRegex(ValueError, "failed verification"):
                self.run_pack("build")
        self.assertEqual(previous, pack.listing(system))
        self.run_pack("build")
        self.run_pack("check")

    def test_previous_publication_formats(self):
        self.run_pack("build")
        system = self.root / "system"
        expected = pack.listing(system)
        work = self.root / "build/pack"
        for fields in (3, 2, 0):
            for installed in (False, True):
                with self.subTest(fields=fields, installed=installed):
                    work.mkdir()
                    candidate = work / "new"
                    shutil.copytree(system, candidate)
                    (candidate / pack.REGISTRY).write_text("previous staged candidate")
                    record = [expected, pack.listing(candidate), pack.directory_id(candidate)]
                    if fields:
                        (work / "exchange.json").write_text(json.dumps(record[:fields]))
                    system.replace(work / "old")
                    if installed:
                        candidate.replace(system)
                    if fields:
                        with mock.patch.object(pack, "plan", side_effect=pack.PackError("invalid source")):
                            self.refused("invalid source")
                        self.assertEqual(pack.listing(system), expected)
                    self.run_pack("build")
                    self.assertEqual(pack.listing(system), expected)
                    self.assertFalse(work.exists())
                    self.run_pack("check")

    def test_pack_restart(self):
        self.run_pack("build")
        system = self.root / "system"
        original = pack.listing(system)
        self.registry.write_text(self.registry.read_text() + "\n")
        replace = os.replace
        retired = self.root / "build/pack/old"

        def interrupt(src, dst):
            if dst == system:
                if src == retired:
                    raise KeyboardInterrupt
                raise PermissionError("sharing denial")
            replace(src, dst)

        with mock.patch.object(os, "replace", interrupt), self.assertRaises(KeyboardInterrupt):
            self.run_pack("build")
        self.assertEqual(original, pack.listing(retired))
        system.mkdir()
        (system / "edited").write_bytes(b"another writer")
        self.refused("intervening")
        self.assertEqual(original, pack.listing(retired))
        self.assertEqual((system / "edited").read_bytes(), b"another writer")
        (system / "edited").unlink()
        system.rmdir()
        self.run_pack("build")
        self.run_pack("check")
        self.assertFalse(retired.exists())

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
