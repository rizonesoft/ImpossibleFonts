"""Bismuth comparison controls use the same packet as the Windows renderer."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import windows_fonts as wf


class Bismuth(unittest.TestCase):
    def test_pixels(self):
        _, strikes = wf.inputs(ROOT)
        self.assertEqual(len(strikes), 10)
        for (width, height), expected in strikes.items():
            self.assertEqual(len(expected), 256 * width * height)
            for renderer in ("GDI", "console"):
                for code in (0, 13, 65, 255):
                    damaged = bytearray(expected)
                    damaged[code * width * height] ^= 1
                    with self.assertRaisesRegex(ValueError, f"{renderer} {width}x{height} byte {code}: 1 pixel"):
                        wf.compare(renderer, (width, height), expected, damaged)

    def test_input_boundary(self):
        import shutil
        import tempfile
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "system").mkdir()
            for name in ("Bismuth.fon", "manifest.json"):
                shutil.copyfile(ROOT / "system" / name, root / "system" / name)
            font = root / "system/Bismuth.fon"
            linked = root / "linked"
            linked.hardlink_to(font)
            with self.assertRaisesRegex(ValueError, "unsafe input"):
                wf.inputs(root)
            linked.unlink()
            linked.symlink_to(font)
            with self.assertRaisesRegex(ValueError, "linked input"):
                wf.source(root, "linked")
            font.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "integrity"):
                wf.inputs(root)
            shutil.copyfile(ROOT / "system/Bismuth.fon", font)
            bdf = Path("families/bismuth/fonts/bdf")
            shutil.copytree(ROOT / bdf, root / bdf)

            def substitute(*args):
                font.write_bytes(b"replacement")
                return {"restored": True}

            with patch.object(wf, "ROOT", root), patch.object(wf, "windows", side_effect=substitute):
                self.assertEqual(wf.main(["bismuth"]), 1)

    def test_outline_fallback(self):
        import html
        for path in ("families/tellurium-mono/specimen/index.html", "site/tellurium-mono/index.html",
                     "families/tellurium-mono/source/tools/specimen.py",
                     "families/cobalt-mono/source/tools/specimen.py"):
            text = html.unescape((ROOT / path).read_text())
            self.assertFalse("Terminal and the console" in text, path)
            self.assertTrue("<accept><family>Bismuth 8x12</family><family>Tellurium Mono</family></accept>" in text, path)
        self.assertIn("collection maps Terminal to Bismuth", (ROOT / "families/tellurium-mono/docs/README.md").read_text())
        self.assertIn("Bismuth", next((ROOT / "families/tellurium-mono/substitution").glob("*.conf")).read_text())

    def test_mapping(self):
        import hashlib
        import html
        import json

        mapping = json.loads((ROOT / "system/manifest.json").read_bytes())["substitutes"]
        self.assertEqual(mapping.pop("Terminal"), "Bismuth")
        self.assertEqual(mapping.pop("Franklin Gothic Book"), "Francium Book")
        # The other 78 mappings from the 2.011 pack stay unchanged.
        self.assertEqual(hashlib.sha256(json.dumps(mapping, sort_keys=True).encode()).hexdigest(),
                         "169ff9562c4b8788c6c75e2903d6d4d971eec0c7205bf7532d5efb0677858468")
        retired = "optional-terminal-bismuth.reg"
        self.assertFalse((ROOT / "substitution" / retired).exists())
        for path in ("substitution/impossible-os-font-substitutes.reg",
                     "families/bismuth/substitution/bismuth-substitutes.reg", "docs/collection/README.md",
                     "families/bismuth/docs/README.md", "site/index.html",
                     "families/bismuth/specimen/index.html", "site/bismuth/index.html"):
            text = html.unescape((ROOT / path).read_text())
            self.assertIn('"Terminal"="Bismuth"', text, path)
            for stale in (retired, '"Terminal"="Tellurium Mono"', "untested on Windows", "Not yet tried",
                          "not been loaded on a real Windows", "alternative to the collection"):
                self.assertNotIn(stale, text, path)


class NativeRefusals(unittest.TestCase):
    """Exercise the Windows control flow without requiring a desktop in CI."""

    def setUp(self):
        import ctypes
        import importlib.util
        from unittest.mock import MagicMock, patch

        spec = importlib.util.spec_from_file_location("windows_raster", ROOT / "tools/windows_raster.py")
        self.native = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, winreg=MagicMock()), patch.object(ctypes, "WinDLL", MagicMock(), create=True):
            spec.loader.exec_module(self.native)

    def test_pack_guard_and_cleanup(self):
        import json
        import tempfile
        from unittest.mock import Mock, patch

        with patch.dict(sys.modules, windows_raster=self.native):
            import windows_pack as wp
        wp.k.CreateMutexW.return_value = 123
        with patch.object(wp.c, "get_last_error", return_value=183, create=True), self.assertRaisesRegex(
                RuntimeError, "another pack proof"):
            wp.guard({})
        wp.k.CloseHandle.assert_called_once()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "Temp").mkdir()
            wp.wr.local = Mock(return_value=base)
            wp.wr.worker = Mock(side_effect=["same", RuntimeError("lost worker"), "same"])
            with patch.object(wp, "identity", return_value=[1]), patch.object(
                    wp.c, "get_last_error", return_value=0, create=True), self.assertRaisesRegex(
                    RuntimeError, "lost worker"):
                wp.guard({})
            self.assertEqual([a.args[1] for a in wp.wr.worker.call_args_list],
                             ["pack-snapshot", "pack-stage", "pack-snapshot"])
            folder = base / "Temp"
            prefix = wp.staging_prefix(folder)
            self.assertFalse(prefix.exists())
            unrelated = folder / "ImpossiblePack-unrelated"
            unrelated.mkdir()
            packet = {"manifest": {"fonts": []}}
            ledger = {"folder": folder.name, "prefix": prefix.name, "files": {}}
            for name in ("a.ttf", "b.ttf"):
                data = name.encode()
                wp.staged(prefix, name).write_bytes(data)
                sha = wp.hashlib.sha256(data).hexdigest()
                packet["manifest"]["fonts"].append({"file": name, "sha256": sha})
                ledger["files"][name] = [prefix.name + name, sha]
            wp.staged(prefix, "owned.json").write_text(json.dumps(ledger))
            unlink = Path.unlink
            calls = []

            def locked_once(path):
                calls.append(path.name.removeprefix(prefix.name))
                if len(calls) == 1:
                    raise PermissionError("sharing")
                return unlink(path)

            with patch.object(wp, "identity", side_effect=lambda p: p.name), patch.object(
                    Path, "unlink", locked_once), patch.object(wp.time, "sleep"):
                wp.recover(folder, packet)
            self.assertEqual(calls, ["a.ttf", "b.ttf", "a.ttf", "owned.json"])
            self.assertEqual(list(folder.iterdir()), [unrelated])

            legacy = folder / "ImpossiblePack-1ab_cd23"
            legacy.mkdir()
            entry = legacy / "a.ttf"
            receipt = legacy / "owned.json"
            digest = packet["manifest"]["fonts"][0]["sha256"]
            receipt.write_text(json.dumps({"folder": [1, 2, 3], "files": {entry.name: [entry.name, digest]}}))
            entry.write_bytes(b"replacement")
            with patch.object(wp, "identity", side_effect=lambda p: [1, 2, 3] if p == legacy else p.name):
                with self.assertRaisesRegex(RuntimeError, "replaced"):
                    wp.recover(folder, packet)
                self.assertEqual(entry.read_bytes(), b"replacement")
                self.assertTrue(receipt.is_file())
                entry.write_bytes(b"a.ttf")
                with patch.object(Path, "rmdir", side_effect=InterruptedError), self.assertRaises(InterruptedError):
                    wp.recover(folder, packet)
                self.assertTrue(legacy.is_dir())
                self.assertEqual(list(legacy.iterdir()), [])
                with patch.object(Path, "unlink", side_effect=InterruptedError), self.assertRaises(InterruptedError):
                    wp.recover(folder, packet)
                self.assertFalse(legacy.exists())
                wp.recover(folder, packet)
            self.assertEqual(list(folder.iterdir()), [unrelated])

    def test_script_letters(self):
        """The check draws each Greek and Cyrillic letter and each language form, also a letter that lost its ink."""
        from fontTools.ttLib import TTFont
        from fontTools.ttLib.tables._g_l_y_f import Glyph
        found = {}
        for path in ("families/calcium/fonts/ttf/Calcium-Regular.ttf", "families/cesium/fonts/ttf/Cesium-Regular.ttf",
                     "families/lutetium-mono/fonts/ttf/LutetiumMono-Regular.ttf"):
            with TTFont(ROOT / path) as font:
                gids, cmap = wf.script_letters(font), font.getBestCmap()
                self.assertTrue({font.getGlyphID(cmap[ord(c)]) for c in "яЂґ"} <= set(gids), path)
                self.assertNotIn(font.getGlyphID(cmap[ord("H")]), gids)
                found[path] = len(gids) - len({cmap[c] for c in cmap if 0x370 <= c < 0x530 and chr(c).isalpha()})
                font["glyf"][cmap[ord("я")]] = Glyph()
                self.assertEqual(wf.script_letters(font), gids)
        with TTFont(ROOT / "families/indium/fonts/ttf/IndiumDisplay-SemiBold.ttf") as font:
            gids, cmap = wf.script_letters(font), font.getBestCmap()
            polytonic = {font.getGlyphID(name) for cp, name in cmap.items() if 0x1F00 <= cp < 0x2000 and chr(cp).isalpha()}
            self.assertGreater(len(polytonic), 200)
            self.assertLessEqual(polytonic, set(gids))
        self.assertTrue(any(count > 0 for count in found.values()), found)

    def test_regional_target(self):
        import json
        from unittest.mock import patch

        from fontTools.ttLib import TTFont

        with patch.dict(sys.modules, windows_raster=self.native):
            from windows_pack import verify_member
        manifest = json.loads((ROOT / "system/manifest.json").read_bytes())
        target = manifest["substitutes"]["Microsoft YaHei"]
        record = next(r for r in manifest["fonts"] if r["file"] == "Neodymium-Regular.ttc")
        index, = [s["index"] for s in record["faces"] if s["gdi_family"] == target]
        path = ROOT / "system" / record["file"]
        with TTFont(path, fontNumber=index) as correct, TTFont(path, fontNumber=0) as jp:
            verify_member(path.read_bytes(), index, correct.reader["name"])
            with self.assertRaisesRegex(RuntimeError, "collection index"):
                verify_member(path.read_bytes(), index, jp.reader["name"])

    def test_gdi_missing_ink(self):
        from unittest.mock import patch
        with patch.dict(sys.modules, windows_raster=self.native):
            from windows_pack import lost_ink
        self.assertFalse(lost_ink(b"\0\0\xff", b"\0\0\xff", 1, 2, "whole"))
        self.assertTrue(lost_ink(b"\xff\0\xff", b"\0\0\xff", 1, 2, "clipped"))
        with self.assertRaisesRegex(RuntimeError, "changed ink"):
            lost_ink(b"\xff\xff\xff", b"\0\0\xff", 1, 2, "missing")
        with self.assertRaisesRegex(RuntimeError, "invalid reference"):
            lost_ink(b"\xff", b"\xff", 0, 1, "blank")

    def test_registration(self):
        import base64
        import tempfile
        from unittest.mock import Mock, patch

        n = self.native
        font = base64.b64encode((ROOT / "system/Bismuth.fon").read_bytes())
        with tempfile.TemporaryDirectory() as folder:
            n.local = Mock(return_value=Path(folder))
            root = Path(folder) / "Temp"
            root.mkdir()
            n.k.CreateFileW.return_value = 42
            n.worker = Mock(side_effect=RuntimeError("already installed"))
            with self.assertRaisesRegex(RuntimeError, "already installed"):
                n.guard({"font": font})
            n.worker.assert_called_once_with({}, "snapshot", 25)
            n.g.AddFontResourceExW.assert_not_called()
            n.g.RemoveFontResourceExW.assert_not_called()

            original = n.write_owned

            def interrupted(path, data, owned):
                original(path, data[:1], owned)
                raise OSError("interrupted")

            n.worker = Mock(return_value="initial")
            with patch.object(n, "write_owned", interrupted), self.assertRaisesRegex(OSError, "interrupted"):
                n.supervise({"font": font})
            self.assertFalse(list(root.iterdir()))

            for failure, final, reason in [(RuntimeError("timeout"), "initial", "timeout"),
                                           ({}, "changed", "inventory changed")]:
                n.worker = Mock(side_effect=["initial", failure, final])
                with self.assertRaisesRegex(RuntimeError, reason):
                    n.guard({"font": font})
                n.worker = Mock(side_effect=[failure, True])
                if isinstance(failure, Exception):
                    with self.assertRaisesRegex(RuntimeError, reason):
                        n.supervise({"font": font})
                else:
                    n.supervise({"font": font})
                self.assertEqual([call.args[1] for call in n.worker.call_args_list],
                                 ["registered", "recover"])
                self.assertFalse(list(root.iterdir()))

            def extra(packet, action, *args):
                if action == "registered":
                    (Path(packet["path"]).parent / "foreign").write_bytes(b"unrelated")
                return {}

            n.worker = extra
            with self.assertRaisesRegex(RuntimeError, "unexpected temporary files"):
                n.supervise({"font": font})
            self.assertEqual(next(root.glob("*/foreign")).read_bytes(), b"unrelated")

            n.worker = Mock(side_effect=[RuntimeError("timeout"), RuntimeError("failed recovery")])
            with self.assertRaisesRegex(RuntimeError, "unconfirmed removal"):
                n.supervise({"font": font})
            with self.assertRaisesRegex(RuntimeError, "prior registration"):
                n.supervise({"font": font})

    def test_separate_results(self):
        from unittest.mock import Mock

        n = self.native
        n.g.AddFontResourceExW.return_value = 10
        n.fonts = Mock(return_value=[("Bismuth", x, y, 1) for x, y in sorted(wf.CELLS)])
        n.gdi = Mock(return_value="pixels")
        n.render = Mock(side_effect=RuntimeError("no capture"))
        result = n.registered({"path": "owned", "cells": wf.CELLS, "crash": False})
        self.assertEqual(len(result["GDI"]), 10)
        self.assertEqual(result["console_error"], "no capture")
        n.g.RemoveFontResourceExW.assert_called_once_with("owned", 0, None)

    def test_console(self):
        from unittest.mock import patch

        n = self.native
        n.k.GetConsoleWindow.return_value = None
        with self.assertRaisesRegex(RuntimeError, "classic console"):
            n.render({"crash": False})
        with self.assertRaisesRegex(RuntimeError, "substitution"):
            n.console(None, None, 4, 6, wf.CP437)

        def selected(handle, maximum, ptr):
            ptr._obj.name = "Bismuth"
            ptr._obj.cell = n.Coord(4, 6)
            return True

        def info(handle, ptr):
            ptr._obj.window = n.Rect(0, 0, 15, 15)
            return True

        def damage(code):
            def read(handle, cells, *args):
                for i in range(256):
                    cells[i] = grid[i] if i != code else 0xf0041
                return True
            return read

        grid = []
        n.k.GetCurrentConsoleFontEx.side_effect = selected
        n.k.GetConsoleScreenBufferInfoEx.side_effect = info
        n.k.WriteConsoleOutputW.side_effect = lambda handle, cells, *args: grid.__setitem__(slice(None), cells) or True
        with patch.object(n.time, "sleep"):
            for byte in (0, 13):
                n.k.ReadConsoleOutputW.side_effect = damage(byte)
                with self.assertRaisesRegex(RuntimeError, f"readback byte {byte} "):
                    n.console(None, None, 4, 6, wf.CP437)
            n.k.ReadConsoleOutputW.side_effect = damage(None)
            n.u.GetDpiForWindow.return_value = 96
            with self.assertRaisesRegex(RuntimeError, "physical scaling"):
                n.console(None, None, 4, 6, wf.CP437)

            def client(hwnd, ptr):
                ptr._obj.right, ptr._obj.bottom = 64, 96
                return True

            n.u.GetClientRect.side_effect = client
            n.u.PrintWindow.return_value = False
            with patch.object(n, "surface") as surface:
                surface.return_value.__enter__.return_value = (None, [])
                with self.assertRaisesRegex(RuntimeError, "capture"):
                    n.console(None, None, 4, 6, wf.CP437)

    def test_inventory_content(self):
        import os
        import tempfile
        from unittest.mock import patch

        n = self.native
        with tempfile.TemporaryDirectory() as folder, patch.object(n, "local", return_value=Path(folder)), \
                patch.object(n, "registry", return_value=None), patch.object(n, "fonts", return_value=[]):
            path = Path(folder) / "Microsoft/Windows/Fonts/test.fon"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"one")
            original = path.stat()
            before = n.inventory()
            path.write_bytes(b"two")
            os.utime(path, ns=(original.st_atime_ns, original.st_mtime_ns))
            self.assertNotEqual(n.inventory(), before)

    def test_deadline_and_final_snapshot(self):
        import subprocess
        from unittest.mock import Mock, patch

        n = self.native
        for failure in ("unexpected temporary files", "sharing violation", "supervisor timeout"):
            n.worker = Mock(side_effect=["initial", RuntimeError(failure), "initial"])
            with self.assertRaisesRegex(RuntimeError, failure):
                n.guard({})
            self.assertEqual([call.args[1] for call in n.worker.call_args_list], ["snapshot", "supervise", "snapshot"])
            self.assertLessEqual(n.worker.call_args_list[1].args[2], 150)
        proc = Mock(pid=999999)
        proc.communicate.side_effect = subprocess.TimeoutExpired("test", 1)
        with patch.object(subprocess, "Popen", return_value=proc), patch.object(wf.os, "killpg") as kill:
            with self.assertRaises(subprocess.TimeoutExpired):
                wf.invoke(["test"], b"{}")
            kill.assert_called_once()
            proc.wait.assert_called_once()
            self.assertLessEqual(proc.communicate.call_args.kwargs["timeout"], 240)

    def test_auxiliary_deadline(self):
        import subprocess
        from unittest.mock import Mock, patch

        for tool in ("git", "wslpath"):
            proc = Mock(pid=999999)
            proc.communicate.side_effect = subprocess.TimeoutExpired(tool, 1)
            with patch.object(subprocess, "Popen", return_value=proc), patch.object(wf.os, "killpg") as kill:
                with self.assertRaises(subprocess.TimeoutExpired):
                    wf.support([tool])
                kill.assert_called_once()
                proc.wait.assert_called_once()
                self.assertEqual(proc.communicate.call_args.kwargs["timeout"], 30)

    def test_interrupt_waits_for_cleanup(self):
        import signal
        import subprocess
        from unittest.mock import Mock, patch

        proc = Mock(pid=999999, returncode=0)
        completed = []

        def during(*args, **kwargs):
            signal.raise_signal(signal.SIGINT)
            completed.append(True)
            return b'{}', None

        proc.communicate.side_effect = during
        with patch.object(subprocess, "Popen", return_value=proc), patch.object(wf.os, "killpg") as kill:
            with self.assertRaises(KeyboardInterrupt):
                wf.invoke(["test"], b"{}")
            kill.assert_not_called()
            self.assertEqual(completed, [True])


class Pack(unittest.TestCase):
    def test_registry_inventory(self):
        import json
        manifest = json.loads((ROOT / "system/manifest.json").read_bytes())
        reg = (ROOT / "substitution/impossible-os-font-substitutes.reg").read_bytes()
        wf.targets(manifest, reg)
        bare = b"\n".join(line for line in reg.splitlines() if line.startswith(b'"'))
        for changed in (bare, reg + reg, reg.replace(b'"Arial"="Argon"', b''), reg + b'"Arial"="Argon"\n',
                        reg.replace(b'"Arial"="Argon"', b'"Arial"="Gold"')):
            with self.assertRaises(ValueError):
                wf.targets(manifest, changed)

    def test_originals(self):
        names = ["Arial", "Segoe UI", "Times New Roman", "Courier New"]
        wf.originals(names)
        for name in names:
            with self.assertRaises(ValueError):
                wf.originals(set(names) - {name})

    def test_system_extras(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "rogue.ttf").touch()
            with self.assertRaises(ValueError):
                wf.inventory_paths(folder, set())

    def test_committed_exceptions(self):
        from unittest.mock import patch
        with patch.object(wf, "stable", return_value=b"{}"), self.assertRaisesRegex(ValueError, "drift"):
            wf.reviewed_clips(ROOT)

    def test_width_coordinate(self):
        import variable_windows as native
        native.verify_width({b"wdth": 75}, 3)
        with self.assertRaisesRegex(ValueError, "width"):
            native.verify_width({b"wdth": 100}, 3)

    def test_reviewed_clipping(self):
        expected = {"Example.ttf#0": ["U+0122"]}
        wf.verify_clipping({"Example.ttf#0": [0x122]}, expected)
        for damaged in ({}, {"Example.ttf#0": [0x122, 0x31e]}, {"Example.ttf#1": [0x122]}):
            with self.assertRaisesRegex(ValueError, "clipping changed"):
                wf.verify_clipping(damaged, expected)

    def test_missing_family_and_link(self):
        import json
        import tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            filename = "system/manifest.json"
            for key in (filename, "system/impossible-os-font-substitutes.reg",
                        "substitution/impossible-os-font-substitutes.reg"):
                (root / key).parent.mkdir(exist_ok=True)
                (root / key).write_bytes((ROOT / key).read_bytes())
            first = json.loads((root / filename).read_bytes())["fonts"][0]["file"]
            with patch.object(wf, "ROOT", root), patch.object(wf, "support",
                    side_effect=lambda args, **kw: b"expected" if "ls-tree" in args else
                    (ROOT / args[-1].split(":")[-1]).read_bytes()):
                with self.assertRaisesRegex(ValueError, "unsafe input"):
                    wf.pack_inputs(root)
                (root / "system" / first).symlink_to(ROOT / "system" / first)
                with self.assertRaisesRegex(ValueError, "linked input"):
                    wf.pack_inputs(root)
