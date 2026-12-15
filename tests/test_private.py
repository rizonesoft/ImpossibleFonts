"""Offline tests use open drawings only. No Windows font goes into Git."""
import contextlib
import io
import json
import re
import runpy
from types import SimpleNamespace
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
    def test_reference_assignments(self):
        styles = {
            "argon": "Regular:arial Bold:arialbd Italic:ariali BoldItalic:arialbi",
            "argon-narrow": "Regular:arialn Bold:arialnb Italic:arialni BoldItalic:arialnbi",
            "argon-rounded": "Bold:arlrdbd",
            "boron": "Regular:bookos Bold:bookosb Italic:bookosi BoldItalic:bookosbi",
            "calcium": "Regular:cambria.ttc Bold:cambriab Italic:cambriai BoldItalic:cambriaz",
            "carbon": "Regular:calibri Bold:calibrib Italic:calibrii BoldItalic:calibriz",
            "cerium": "Regular:censcbk Bold:schlbkb Italic:schlbki BoldItalic:schlbkbi",
            "cesium": "Regular:gothic Bold:gothicb Italic:gothici BoldItalic:gothicbi",
            "cobalt-mono": "Regular:cour Bold:courbd Italic:couri BoldItalic:courbi",
            "copper": "Regular:comic Bold:comicbd Italic:comici BoldItalic:comicz",
            "francium": "Medium:framd MediumItalic:framdit Demi:fradm DemiItalic:fradmit Heavy:frahv HeavyItalic:frahvit MediumCond:framdcn DemiCond:fradmcn",
            "germanium": "Regular:georgia Bold:georgiab Italic:georgiai BoldItalic:georgiaz",
            "gold": "Regular:gara Bold:garabd Italic:garait",
            "iridium": "Regular:impact",
            "lutetium-mono": "Regular:lucon",
            "manganese-math": "Regular:cambria.ttc",
            "nickel-mono": "Regular:consola Bold:consolab Italic:consolai BoldItalic:consolaz",
            "platinum": "Regular:pala Bold:palab Italic:palai BoldItalic:palabi",
            "rhodium-web": "Regular:webdings",
            "selenium-ui": "Regular:segoeui Bold:segoeuib Italic:segoeuii BoldItalic:segoeuiz Light:segoeuil LightItalic:seguili Semilight:segoeuisl SemilightItalic:seguisli Semibold:seguisb SemiboldItalic:seguisbi",
            "sulfur-symbol": "Regular:symbol",
            "terbium": "Regular:trebuc Bold:trebucbd Italic:trebucit BoldItalic:trebucbi",
            "thallium": "Regular:tahoma Bold:tahomabd",
            "titanium": "Regular:times Bold:timesbd Italic:timesi BoldItalic:timesbi",
            "vanadium": "Regular:verdana Bold:verdanab Italic:verdanai BoldItalic:verdanaz ExtraLight:verdana",
        }
        for slug, records in m.inventory().items():
            matches = dict(pair.split(":") for pair in styles.get(slug, "").split())
            for key, record in records.items():
                family, _, style = key.partition("-")
                name = matches.get(style.replace("Oblique", "Italic"))
                extras = {}
                if slug == "tungsten-dings":
                    name = {"TungstenDings": "wingding", "TungstenDings2": "wingdng2", "TungstenDings3": "wingdng3"}[family]
                if family == "VanadiumCondensed":
                    name = None
                if slug == "barium":
                    name = "bahnschrift"
                    extras["location"] = style
                if slug == "silicon":
                    name = "SitkaVF-Italic" if "Italic" in key else "SitkaVF"
                    extras["location"] = "default" if "[" in key else key.removeprefix("Silicon").removesuffix("-Regular")
                if name == "cambria.ttc":
                    extras["face"] = int(slug == "manganese-math")
                if name is None:
                    self.assertIsNone(record, key)
                else:
                    self.assertIsNotNone(record, key)
                    expected = name if "." in name else name + ".ttf"
                    self.assertEqual({**record, "file": record["file"].lower()}, {"file": expected.lower(), **extras}, key)

    def test_variable_metrics(self):
        from fontTools.varLib.instancer import instantiateVariableFont
        src = ROOT / "families/argon/fonts/variable/Argon[wght].ttf"
        with TTFont(src) as font:
            bold = instantiateVariableFont(font, {"wght": 700})
            expected = {str(cp): bold["hmtx"][g][0] for cp, g in bold.getBestCmap().items()}
        self.assertNotEqual(m.read(src, location="default")["widths"], expected)
        for value in (None, "", " ", "NotAnInstance"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                m.read(src, location=value)
        with self.assertRaises(ValueError):
            m.read(ROOT / "system/Iodine-Regular.ttf", location="default")
        self.assertEqual(m.read(src, location="Bold")["widths"], expected)

    def test_missing_locations(self):
        path = ROOT / "pack/families.json"
        entries = json.loads(path.read_text())
        for slug, key in (("barium", "Barium-Bold"), ("silicon", "Silicon[opsz,wght]")):
            record = next(f for f in entries["families"] if f["slug"] == slug)["measured_from"][key]
            original = record.pop("location")
            for value in (None, "", " "):
                if value is not None:
                    record["location"] = value
                with self.subTest(key=key, value=value), patch.object(Path, "read_text", return_value=json.dumps(entries)):
                    with self.assertRaisesRegex(ValueError, re.escape(key)):
                        m.inventory()
            record["location"] = original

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
        self.assertTrue(all(v is None for k, v in measured["vanadium"].items() if "Condensed" in k))
        self.assertEqual(measured["vanadium"]["Vanadium-ExtraLight"]["file"], "verdana.ttf")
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
        with self.assertRaisesRegex(ValueError, r"missing\.ttf"):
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
            with self.subTest(error=type(error).__name__), patch.object(m.os, "fsync", side_effect=error), self.assertRaises(type(error)):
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
        public = self.root / "public"
        public.mkdir()
        public.chmod(0o755)
        for where in (alias, ROOT / "build", self.out / "..", self.src, public, Path("relative")):
            with self.subTest(where=where), self.assertRaises((OSError, ValueError)):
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
            for contents in [m.encode(data).replace(b"123", b"124"), b"damaged", b'{"private_metrics":1,"families":{}}']:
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

    def test_required_coverage_and_faces(self):
        with self.assertRaisesRegex(ValueError, "missing.*slot"):
            m.read(ROOT / "system/TungstenDings-Regular.ttf", slots={32, 256})
        with self.assertRaisesRegex(ValueError, "face 99"):
            m.read(self.src, face=99)
        slots = m.slots_for("tungsten-dings", "TungstenDings-Regular")
        self.assertIn(255, slots)
        self.assertEqual(len(slots), 223)
        self.assertEqual(len(m.slots_for("sulfur-symbol", "SulfurSymbol-Regular")), 188)

    def test_invalid_settings_and_busy(self):
        for paths in ("invalid", {"metrics": "~unknown.measurement.test.user"}):
            with patch.object(m, "module") as loader:
                loader.return_value.read_local_settings.return_value = {"paths": paths}
                with self.assertRaises(ValueError):
                    m.directory()
        with patch.object(m, "directory", return_value=self.out), m.locked(self.out), patch.object(m, "collect") as collect:
            self.assertEqual(m.main(), 1)
            collect.assert_not_called()

    def test_access(self):
        from fontTools.ttLib.sfnt import SFNTReader
        seen = set()
        original = SFNTReader.__getitem__
        def observe(reader, tag):
            seen.add(str(tag))
            return original(reader, tag)
        with patch.object(SFNTReader, "__getitem__", observe), patch.object(m.Reference, "__init__", autospec=True,
                side_effect=m.Reference.__init__) as opened:
            m.read(self.src)
        self.assertEqual(opened.call_count, 1)
        self.assertTrue({"cmap", "hhea", "hmtx", "OS/2"} <= seen <= m.Reference.permitted, seen)

    def test_guard_formats(self):
        guard = m.module(ROOT / "scripts/private_fonts.py")
        for clean in (Path(__file__), ROOT / "scripts/private_fonts.py", ROOT / "families/gold/source/build_gold.py"):
            self.assertFalse(guard.private(clean.read_bytes()))
        for source in (b"  line metrics: hhea [7, -2, 0], typo [7, -2, 0], win [7, 2]",
                       b"line spacing: typo = hhea 8/-2/0 (line 10/10), win 8/2, USE_TYPO_METRICS on",
                       b"line metrics: hhea and typo 8/-2/0 (line), win 8/2, USE_TYPO_METRICS on",
                       b"hhea ascent: 7 -> 8\nhhea descent: -2 -> -3",
                       b"- **Clipping in older Windows apps.** Verdana's win ascent and descent (8 / 2) are smaller.",
                       b'{"styles":{"Regular":{"arial_narrow_check":{},"hhea":[1,2,3]}}}',
                       b'{"styles":{"Regular":{"advance_widths_outside_combining_marks":[1]}}}',
                       b'{"private_metrics":1,"families":{}}',
                       b'{"wingdings":{"upm":1,"ascent":1,"slots":{"20":{"adv":1}}}}',
                       b'{"widths":{"32":1},"upm":1,"vert":{}}',
                       b"U+code char  Cambria  Calcium  (per 1000 em)\nU+0020 space 1 2",
                       b"OpenType MATH constants, in em (percent values as stored). Read from Cambria Math"):
            self.assertTrue(guard.private(source))
            self.assertTrue(guard.private(source[:-4]))

    def execute(self, script, *args):
        output = io.StringIO()
        with patch.object(sys, "argv", list(map(str, (script, *args)))), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output), patch.object(sys, "path", sys.path.copy()):
            runpy.run_path(str(script), run_name="__main__")
        return output.getvalue()

    def test_verifier(self):
        script = ROOT / "families/nickel-mono/source/tools/verify_nickel.py"
        records = {"nickel-mono": {"NickelMono-Regular": {"file": "fixture.ttf"}}}
        path = self.root / "fixture.ttf"
        with patch.object(m, "WINDOWS", self.root), patch.object(m, "inventory", return_value=records), \
                patch.object(m, "directory", return_value=self.out), patch.dict(m.os.environ):
            path.write_bytes(self.src.read_bytes())
            m.os.environ["IMPOSSIBLE_METRICS"] = m.publish(self.out, m.encode(m.collect())).stem
            self.assertIn("width differences 0", self.execute(script, self.src, "Regular"))
            with TTFont(self.src) as font:
                font["hhea"].ascent = 13456
                font["hmtx"]["space"] = (12345, 0)
                font.save(path)
            with self.assertRaisesRegex(ValueError, "stale"):
                self.execute(script, self.src, "Regular")
            m.os.environ["IMPOSSIBLE_METRICS"] = m.publish(self.out, m.encode(m.collect())).stem
            report = self.execute(script, self.src, "Regular")
            self.assertRegex(report, r"width differences [1-9]")
            self.assertRegex(report, r"hhea\s+DIFFERENT")
            self.assertNotRegex(report, "12345|13456")

    def test_symbol_builders(self):
        slots = m.slots_for("tungsten-dings", "TungstenDings-Regular")
        for slug in ("tungsten-dings", "rhodium-web"):
            src = ROOT / "families" / slug / "source"
            build = runpy.run_path(str(src / "build_dings.py"))
            data = src / "data"
            bases = SimpleNamespace(record=lambda *_: ("notosans", "sample", build["draw_four_pane_window"]()))
            ref = m.read(ROOT / "system/TungstenDings-Regular.ttf", slots=slots)
            args = ("wingdings", SimpleNamespace(data=data), bases, {"wingdings": ref},
                    json.loads((data / "overrides.json").read_text()), "1.000")
            font, rows = build["build"](*args)
            self.assertEqual(len(rows) + 1, 223)
            self.assertEqual(font["cmap"].getcmap(3, 0).cmap[0xf0ff], "window.fourpane")
            del ref["widths"]["255"]
            with self.assertRaisesRegex(ValueError, "missing required slot FF"):
                build["build"](*args)

    def test_regenerated_pages(self):
        for slug, script, arg, dest in (
                ("nickel-mono", "tools/specimen.py", "nickel", self.root),
                ("manganese-math", "gen_specimen.py", "fonts/ttf/ManganeseMath-Regular.ttf", self.root / "math.html"),
                ("argon-narrow", "tools/specimen_gen.py", "fonts/ttf", self.root / "narrow.html")):
            folder = ROOT / "families" / slug
            self.execute(folder / "source" / script, arg if arg == "nickel" else folder / arg, dest)
            result = (dest / "index.html" if dest == self.root else dest).read_bytes()
            self.assertTrue(result == (folder / "specimen/index.html").read_bytes(), slug)
            if arg == "nickel":
                self.assertIn(b"--lh:normal", result)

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
            self.assertEqual(hook().returncode, 0)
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
