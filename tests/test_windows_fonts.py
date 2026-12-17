"""Bismuth comparison controls use the same packet as the Windows renderer."""
from pathlib import Path
import sys
import unittest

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
        import tempfile
        import shutil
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
            with patch.object(wf, "ROOT", ROOT), patch.object(wf, "windows", return_value={"restored": True}), \
                    patch.object(wf, "inputs", side_effect=[(b"first", {}), (b"second", {})]):
                self.assertEqual(wf.main(["bismuth"]), 1)

    def test_mapping(self):
        import hashlib
        import html
        import json

        mapping = json.loads((ROOT / "system/manifest.json").read_bytes())["substitutes"]
        self.assertEqual(mapping.pop("Terminal"), "Bismuth")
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

    def test_registration(self):
        import base64
        import tempfile
        from unittest.mock import Mock, patch

        n = self.native
        font = base64.b64encode((ROOT / "system/Bismuth.fon").read_bytes())
        n.fonts = Mock(return_value=["existing"])
        with self.assertRaisesRegex(RuntimeError, "already installed"):
            n.supervise(dict(font=font))
        n.g.AddFontResourceExW.assert_not_called()
        n.g.RemoveFontResourceExW.assert_not_called()
        with tempfile.TemporaryDirectory() as folder, patch.object(tempfile, "tempdir", folder):
            n.k.GetDriveTypeW.return_value = 3
            n.inventory = Mock(return_value=[])
            n.fonts.side_effect = [[], [("Bismuth", x, y, 1) for x, y in sorted(wf.CELLS)], []]
            n.g.AddFontResourceExW.return_value = 10

            def extra(packet):
                (next(Path(folder).iterdir()) / "foreign").write_bytes(b"unrelated")

            n.worker = extra
            with self.assertRaisesRegex(RuntimeError, "unexpected temporary files"):
                n.supervise(dict(font=font, cells=wf.CELLS))
            n.g.RemoveFontResourceExW.assert_called_once_with(*n.g.AddFontResourceExW.call_args.args)
            self.assertEqual(next(Path(folder).glob("*/foreign")).read_bytes(), b"unrelated")

    def test_console(self):
        from unittest.mock import patch

        n = self.native
        n.k.GetConsoleWindow.return_value = None
        with self.assertRaisesRegex(RuntimeError, "classic console"):
            n.render(dict(crash=False))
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
