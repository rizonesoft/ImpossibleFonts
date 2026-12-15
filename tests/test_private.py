"""Offline tests use open drawings only. No Windows font goes into Git."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from fontTools.ttLib import TTFont, TTCollection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import measure as m


class Inventory(unittest.TestCase):
    def test_styles(self):
        entries = json.loads((ROOT / "pack/families.json").read_text())["families"]
        measured = {f["slug"]: f["measured_from"] for f in entries if "measured_from" in f}
        self.assertEqual(set(measured), {f["slug"] for f in entries} - {
            "neon", "neodymium", "iodine", "tellurium-mono", "bismuth", "molybdenum", "indium"})
        for slug, records in measured.items():
            expected = {p.stem for p in (ROOT / "families" / slug / "fonts").rglob("*.ttf")}
            self.assertEqual(set(records), expected, slug)
            self.assertTrue(any(records.values()), slug)
        self.assertEqual(measured["manganese-math"]["ManganeseMath-Regular"], {"file":"cambria.ttc","face":1})
        self.assertEqual(measured["calcium"]["Calcium-Regular"]["face"], 0)



class Private(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / "private files"
        self.out.mkdir(mode=0o700)
        self.src = ROOT / "system/Iodine-Regular.ttf"

    def test_read_known_faces(self):
        collection = TTCollection()
        collection.fonts = [TTFont(self.src), TTFont(self.src)]
        f = collection.fonts[1]
        f["hhea"].ascent = 1876
        f["OS/2"].yStrikeoutSize = 65
        f["hmtx"]["space"] = (412, 0)
        path = self.root / "fixture.ttc"
        collection.save(path)
        collection.close()
        result = m.read(path, face=1)
        self.assertEqual(result["widths"]["32"], 412)
        self.assertEqual(result["hhea"], [1876, 0, 0])
        self.assertEqual(result["strike"][1], 65)
        self.assertNotIn("name", result)
        with self.assertRaises(ValueError):
            m.read(self.root / "missing.ttf")
        with m.Reference(self.src, lazy=True) as font:
            for tag in ["glyf", "loca", "CFF ", "fpgm", "GPOS", "kern", "CBDT", "gvar", "prep"]:
                with self.assertRaises(ValueError):
                    font[tag]

    def test_symbol_only(self):
        with TTFont(ROOT / "system/TungstenDings-Regular.ttf") as font:
            table = font["cmap"].getcmap(3, 0)
            expected = font["hmtx"][table.cmap[0xf021]][0]
            font["cmap"].tables = [table]
            path = self.root / "symbols.ttf"
            font.save(path)
        self.assertEqual(m.read(path, slots={33})["widths"], {"33": expected})
        with self.assertRaises(ValueError):
            m.read(path)

    def test_publish(self):
        data = b'{"private_metrics":1}'
        path = m.publish(self.out, data)
        self.assertEqual(m.publish(self.out, data), path)
        self.assertEqual(path.read_bytes(), data)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        with m.locked(self.out), self.assertRaises(BlockingIOError):
            m.publish(self.out, data)
        for error in (OSError("disk full"), KeyboardInterrupt()):
            with patch.object(m.os, "fsync", side_effect=error), self.assertRaises(type(error)):
                m.publish(self.out, b"next")
            self.assertEqual(list(self.out.iterdir()), [path])
        self.assertEqual(m.publish(self.out, b"next").read_bytes(), b"next")
        path.write_bytes(b"another writer")
        with self.assertRaises(ValueError):
            m.publish(self.out, data)
        self.assertEqual(path.read_bytes(), b"another writer")

    def test_refuse_paths(self):
        alias = self.root / "alias"
        alias.symlink_to(self.out)
        for where in (alias, ROOT / "build", self.out / "..", self.src):
            with self.assertRaises((OSError, ValueError)):
                m.publish(where, b"test")



    def test_consumer(self):
        data = {"private_metrics": 1, "inventory": [1], "families": {"nickel-mono": {"Regular": {"avg": 123}}}}
        path = m.publish(self.out, m.encode(data))
        with patch.object(m, "directory", return_value=self.out), patch.object(m, "collect", return_value=data), \
                patch.dict(m.os.environ, {"IMPOSSIBLE_METRICS": path.stem}):
            self.assertEqual(m.selected("nickel-mono")["Regular"]["avg"], 123)
            data["inventory"] = [2]
            with self.assertRaisesRegex(ValueError, "stale"):
                m.selected("nickel-mono")
            data["inventory"] = [1]
            data["families"]["nickel-mono"]["Regular"]["avg"] += 1
            with self.assertRaisesRegex(ValueError, "stale"):
                m.selected("nickel-mono")
            data["families"]["nickel-mono"]["Regular"]["avg"] -= 1
            for contents in [b"damaged", b'{"private_metrics":1,"families":{}}']:
                path.write_bytes(contents)
                with self.assertRaisesRegex(ValueError, "damaged"):
                    m.selected("nickel-mono")
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                m.selected("nickel-mono")

    def test_math_constants(self):
        src = ROOT / "system/ManganeseMath-Regular.ttf"
        path = self.root / "math.ttf"
        with TTFont(src) as f:
            f["MATH"].table.MathConstants.ScriptPercentScaleDown = 59
            f["MATH"].table.MathConstants.UpperLimitGapMin.Value = 83
            f.save(path)
        result = m.read(path, math_fields=m.MATH_FIELDS)
        self.assertEqual(result["math"]["ScriptPercentScaleDown"], 59)
        self.assertEqual(result["math"]["UpperLimitGapMin"], 83)
        self.assertNotIn("AxisHeight", result["math"])

    def test_public_disclosures(self):
        for slug in ("nickel-mono", "manganese-math", "argon-narrow"):
            folder = ROOT / "families" / slug
            paths = list((folder / "source").rglob("*specimen*"))
            paths.extend((folder / "specimen/index.html", ROOT / "site" / slug / "index.html"))
            for path in paths:
                if path.is_file() and path.suffix in (".py", ".html"):
                    self.assertNotRegex(path.read_text(), r"units wide, as Consolas|lines are [0-9.]+ em apart|"
                                        r"Cambria uses [0-9.]|<th>Cambria</th>|% of the root's height|"
                                        r"Arial Narrow says -[0-9]", path.name)
        for slug in ("tungsten-dings", "rhodium-web"):
            folder = ROOT / "families" / slug / "source"
            self.assertFalse((folder / "data/slot_metrics.json").exists())
            for script in ("build_dings.py", "make_docs.py"):
                self.assertNotIn("slot_metrics.json", (folder / script).read_text())


class CommitCheck(unittest.TestCase):
    def test_modes(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                                                *args], cwd=repo).decode().strip()

            def hook(*args):
                return subprocess.run(["sh", ROOT / "scripts/hooks/pre-commit", *args], cwd=repo,
                                      capture_output=True, text=True)

            git("init", "-q")
            # Only open fixture bytes are staged. No installed Windows font is copied.
            seed = ROOT / "system/Iodine-Regular.ttf"
            path = repo / "renamed.bin"
            path.write_bytes(seed.read_bytes())
            git("add", ".")
            git("commit", "-qm", "open")
            base = git("rev-parse", "HEAD")
            with TTFont(seed) as font:
                font["name"].setName("Arial", 1, 3, 1, 1033)
                font.save(path)
            for kind in ["font", "snapshot", "legacy"]:
                if kind == "snapshot":
                    path.write_text('{"private_metrics":1,"families":{}}')
                if kind == "legacy":
                    path.write_text('{"upm":1,"widths":{"32":1},"vert":{}}')
                git("add", ".")
                result = hook()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("renamed.bin", result.stderr)
                git("commit", "-qm", kind)
                self.assertIn("renamed.bin", hook("--commit", "HEAD").stderr)
            path.write_bytes(seed.read_bytes())
            git("add", ".")
            git("commit", "-qm", "clean")
            self.assertIn("renamed.bin", hook("--commit-range", base, "HEAD").stderr)
            self.assertEqual(hook().returncode, 0)
