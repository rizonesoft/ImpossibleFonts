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
            "francium": "Book:frabk BookItalic:frabkit Medium:framd MediumItalic:framdit Demi:fradm DemiItalic:fradmit Heavy:frahv HeavyItalic:frahvit MediumCond:framdcn DemiCond:fradmcn",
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
                if slug == "vanadium" and style == "ExtraLight":
                    extras["borrowed_from"] = "Vanadium-Regular"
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

    def test_book_assignments(self):
        entries = json.loads((ROOT / "pack/families.json").read_text())
        styles = next(f for f in entries["families"] if f["slug"] == "francium")["measured_from"]
        a, b = "Francium-Book", "Francium-BookItalic"
        self.assertEqual(m.inventory()["francium"][a], {"file": "FRABK.TTF"})
        self.assertEqual(styles[b], {"file": "FRABKIT.TTF"})
        styles[a], styles[b] = styles[b], styles[a]
        with patch.object(Path, "read_text", return_value=json.dumps(entries)):
            with self.assertRaisesRegex(ValueError, "unexpected reference inventory"):
                m.inventory()
        del styles[b]
        with patch.object(Path, "read_text", return_value=json.dumps(entries)):
            with self.assertRaisesRegex(ValueError, "incorrect reference styles"):
                m.inventory()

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
            for value in (None, "", " ", "Regular", "default" if original == "Bold" else "Text-Bold"):
                if value is not None:
                    record["location"] = value
                with self.subTest(key=key, value=value), patch.object(Path, "read_text", return_value=json.dumps(entries)):
                    with self.assertRaisesRegex(ValueError, re.escape(key)):
                        m.inventory()
            record["location"] = original

    def test_desktop_input_types(self):
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pack").mkdir()
            shutil.copyfile(ROOT / "pack/families.json", root / "pack/families.json")
            for file in (ROOT / "families").glob("*/fonts/**/*.ttf"):
                path = root / file.relative_to(ROOT)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            with patch.object(m, "ROOT", root):
                self.assertEqual(len(m.inventory()), 28)
                path = root / "families/argon/fonts/ttf/Argon-Regular.ttf"
                self.assertTrue(path.is_file())
                original = root / "fixture"
                original.touch()
                for kind in ("symlink", "fifo", "hardlink", "parent"):
                    path.unlink()
                    if kind == "symlink":
                        path.symlink_to(original)
                    elif kind == "fifo":
                        m.os.mkfifo(path)
                    elif kind == "hardlink":
                        path.hardlink_to(original)
                    else:
                        path.touch()
                        path.parent.rename(root / "styles")
                        path.parent.symlink_to(root / "styles", target_is_directory=True)
                    with self.subTest(kind=kind), self.assertRaises(ValueError):
                        m.inventory()

    def test_catalogue_boundary(self):
        data = json.loads((ROOT / "pack/families.json").read_text())
        family = next(f for f in data["families"] if f["slug"] == "sulfur-symbol")
        family["slug"] = "../families/sulfur-symbol"
        with self.subTest(traversal=True), patch.object(Path, "read_text", return_value=json.dumps(data)), patch.object(Path, "rglob") as scan:
            with self.assertRaises(ValueError):
                m.inventory()
            scan.assert_not_called()
        family["slug"] = "sulfur-symbol"
        for bad in ({"file": "another.ttf"}, {"file": "symbol.ttf", "face": 1}):
            family["measured_from"]["SulfurSymbol-Regular"] = bad
            with self.subTest(bad=bad), patch.object(Path, "read_text", return_value=json.dumps(data)):
                with self.assertRaises(ValueError):
                    m.inventory()

    def test_required_style(self):
        path = ROOT / "pack/families.json"
        data = json.loads(path.read_text())
        styles = next(f["measured_from"] for f in data["families"] if f["slug"] == "gold")
        styles["Gold-Regular"] = None
        with patch.object(Path, "read_text", return_value=json.dumps(data)):
            with self.assertRaisesRegex(ValueError, "Gold-Regular"):
                m.inventory()

    def test_borrowed_style(self):
        path = ROOT / "pack/families.json"
        data = json.loads(path.read_text())
        styles = next(f["measured_from"] for f in data["families"] if f["slug"] == "vanadium")
        for wrong in (None, "Vanadium-Bold"):
            styles["Vanadium-ExtraLight"] = {"file": "verdana.ttf"}
            if wrong:
                styles["Vanadium-ExtraLight"]["borrowed_from"] = wrong
            with self.subTest(wrong=wrong), patch.object(Path, "read_text", return_value=json.dumps(data)):
                with self.assertRaisesRegex(ValueError, "Vanadium-ExtraLight"):
                    m.inventory()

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
        self.assertEqual(measured["vanadium"]["Vanadium-ExtraLight"].get("borrowed_from"), "Vanadium-Regular")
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

    def test_reference_identity(self):
        for slug, key, source in (
                ("calcium", "Calcium-Regular", self.src),
                ("barium", "Barium-Bold", ROOT / "families/argon/fonts/variable/Argon[wght].ttf")):
            ref = {"file": source.name}
            if slug == "barium":
                ref["location"] = "Bold"
            with self.subTest(slug=slug), patch.object(m, "WINDOWS", source.parent), \
                    patch.object(m, "inventory", return_value={slug: {key: ref}}):
                with self.assertRaisesRegex(ValueError, "identity"):
                    m.collect()
        coll = TTCollection()
        coll.fonts = [TTFont(self.src), TTFont(self.src)]
        coll.fonts[0]["name"].setName("Cambria", 4, 3, 1, 1033)
        coll.save(self.root / "fixture.ttc")
        coll.close()
        ref = {"file": "fixture.ttc", "face": 0}
        with patch.object(m, "WINDOWS", self.root), patch.object(m, "inventory",
                return_value={"calcium": {"Calcium-Regular": ref}}):
            self.assertIn("Calcium-Regular", m.collect()["families"]["calcium"])
            ref["face"] = 1
            with self.assertRaisesRegex(ValueError, "identity"):
                m.collect()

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

    def test_measurement_name_access(self):
        from fontTools.ttLib.tables._n_a_m_e import table__n_a_m_e
        looked_up = []
        original = table__n_a_m_e.getDebugName
        def observe(table, key):
            looked_up.append(key)
            return original(table, key)
        with patch.object(table__n_a_m_e, "getDebugName", observe):
            m.read(self.src, expected="Iodine Regular")
        self.assertEqual(looked_up, [4])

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
            with TTFont(self.src) as fixture:
                fixture["name"].setName("Consolas", 4, 3, 1, 1033)
                fixture.save(path)
            m.os.environ["IMPOSSIBLE_METRICS"] = m.publish(self.out, m.encode(m.collect())).stem
            self.assertIn("width differences 0", self.execute(script, self.src, "Regular"))
            with TTFont(self.src) as font:
                font["name"].setName("Consolas", 4, 3, 1, 1033)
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
        src = ROOT / "families/tungsten-dings/source"
        build = runpy.run_path(str(src / "build_dings.py"))
        data = src / "data"
        bases = SimpleNamespace(record=lambda *_: ("notosans", "sample", build["draw_four_pane_window"]()))
        for key, info in build["FAMILIES"].items():
            slug = "rhodium-web" if key == "webdings" else "tungsten-dings"
            slots = m.slots_for(slug, info["ps"])
            ref = m.read(ROOT / "families" / slug / "fonts/ttf" / (info["ps"] + ".ttf"), slots=slots)
            args = (key, SimpleNamespace(data=data), bases, {key: ref},
                    json.loads((data / "overrides.json").read_text()), "1.001")
            font, rows = build["build"](*args)
            self.assertEqual(len(rows) + 1, len(slots))
            self.assertTrue(all("scale" not in row for row in rows))
            if key == "wingdings":
                self.assertEqual(len(rows) + 1, 223)
                self.assertEqual(font["cmap"].getcmap(3, 0).cmap[0xf0ff], "window.fourpane")
            del ref["widths"][str(max(slots))]
            with self.assertRaisesRegex(ValueError, f"missing required slot {max(slots):02X}"):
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

    def test_gold_and_nickel_docs(self):
        gold = ROOT / "families/gold"
        for slug in ("gold", "platinum"):
            script = ROOT / "families" / slug / "source/make_specimen.py"
            dest = self.root / slug
            self.execute(script, "gd", gold / "fonts/variable/Gold[wght].ttf", dest)
            page = (dest / "index.html").read_bytes()
            self.assertNotRegex(page.decode(), r"\d+% (narrower|wider)")
            self.assertTrue(page == (gold / "specimen/index.html").read_bytes())
            self.assertNotIn(b"Garamond sets its lines", page)
            platinum = ROOT / "families/platinum"
            self.execute(script, "pl", platinum / "fonts/ttf/Platinum-Regular.ttf", dest)
            page = (dest / "index.html").read_bytes()
            self.assertTrue(page == (platinum / "specimen/index.html").read_bytes())
            self.assertNotIn(b"Palatino Linotype: {pal", page)
        for path in (gold / "docs/README.md", ROOT / "families/nickel-mono/docs/README.md",
                     ROOT / "site/gold/index.html"):
            self.assertNotRegex(path.read_text(), r"Consolas Windows limits \(\d|hhea and typo \d|Garamond sets its lines")

    def test_calcium_selection_flag(self):
        calcium = ROOT / "families/calcium"
        records = {}
        for file in (calcium / "fonts/ttf").glob("*.ttf"):
            with TTFont(file) as font:
                h, o = font["hhea"], font["OS/2"]
                records[file.stem] = dict(widths={}, hhea=[h.ascent, h.descent, h.lineGap],
                    typo=[o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap],
                    win=[o.usWinAscent, o.usWinDescent], useTypoMetrics=not bool(o.fsSelection & 128))
        with patch.object(m, "selected", return_value=records):
            report = self.execute(calcium / "source/check_1100.py", calcium / "fonts/ttf")
        self.assertEqual(report.count("line spacing DIFFERENT"), 4)

    def test_calcium_public_summary(self):
        diagnostic = {"key": [None, "os2_metrics_match_hhea"], "result": "FAIL",
                      "logs": [{"status": "FAIL", "message": "sTypoAscender (123456)"}]}
        path = self.root / "bakery.json"
        path.write_text(json.dumps({"result": {"FAIL": 1}, "sections": [{"checks": [diagnostic]}]}))
        output = self.execute(ROOT / "families/calcium/source/fbsummary.py", path, path)
        self.assertIn("os2_metrics_match_hhea", output)
        self.assertIn("FAIL", output)
        self.assertNotIn("123456", output)

    def test_gold_selected_gap(self):
        gold = ROOT / "families/gold"
        verify = runpy.run_path(str(gold / "source/verify_gold.py"))["matches_lines"]
        with TTFont(gold / "fonts/ttf/Gold-Regular.ttf") as font:
            h = font["hhea"]
            h.lineGap = 13
            record = dict(upm=font["head"].unitsPerEm * 2,
                          hhea=[h.ascent * 2, h.descent * 2, 26])
            self.assertTrue(verify(font, record))
            h.lineGap = 0
            self.assertFalse(verify(font, record))
        self.assertNotIn("prints the line metrics", (gold / "docs/README.md").read_text())

    def test_gold_verification(self):
        gold = ROOT / "families/gold"
        self.assertFalse((gold / "source/msmetrics.py").exists())
        self.assertNotIn("GARA.json", (gold / "docs/README.md").read_text())
        with patch.dict(m.os.environ, {"IMPOSSIBLE_METRICS": ""}), patch.object(
                m, "directory", side_effect=m.MissingDirectory("unconfigured")):
            with self.assertRaisesRegex(ValueError, "IMPOSSIBLE_METRICS"):
                self.execute(gold / "source/verify_gold.py", gold / "source/base", gold / "fonts")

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
            self.assertNotIn("slot_metrics.json", (ROOT / "families/tungsten-dings/source" / script).read_text())


class Command(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        repo = base / "checkout"
        settings = repo / ".conclave"
        settings.mkdir(parents=True)
        loader = ".conclave/local_settings.py"
        (repo / loader).write_bytes((ROOT / loader).read_bytes())
        self.config = settings / "local.toml"
        self.out = base / "private folder"
        self.out.mkdir(mode=0o700)
        self.config.write_text(f'[paths]\nmetrics = "{self.out}"\n')
        self.font = base / "sample.ttf"
        with TTFont(ROOT / "system/Iodine-Regular.ttf") as font:
            font["name"].setName("Consolas", 4, 3, 1, 1033)
            font.save(self.font)
        records = {"nickel-mono": {"NickelMono-Regular": {"file": self.font.name}}}
        self.enterContext(patch.object(m, "ROOT", repo))
        self.enterContext(patch.object(m, "WINDOWS", base))
        self.enterContext(patch.object(m, "inventory", return_value=records))
        self.expected = m.encode(m.collect())
        self.target = self.out / m.filename(self.expected)
        self.previous = m.publish(self.out, b"prior")

    def command(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                status = m.main()
            except KeyboardInterrupt:
                self.fail("interrupt escaped the command")
        return status, out.getvalue(), err.getvalue()

    def failure(self, message, *, status=1, published=False):
        self.assertEqual(self.command(), (status, "", f"measure: {message}\n"))
        self.assertEqual(self.previous.read_bytes(), b"prior")
        files = {self.previous}
        if published:
            files.add(self.target)
            self.assertEqual(self.target.read_bytes(), self.expected)
        self.assertEqual(set(self.out.iterdir()), files)

    def retry(self):
        self.assertEqual(self.command(), (0, f"1 families, 1 reference styles, private snapshot {self.target.name}\n", ""))
        self.assertEqual(self.target.read_bytes(), self.expected)
        self.assertEqual(self.previous.read_bytes(), b"prior")

    def test_configuration(self):
        saved = self.config.read_bytes()
        self.config.write_text("[invalid")
        self.failure("check local settings and paths.metrics")
        self.config.write_bytes(saved)
        self.retry()

    def test_directory(self):
        self.out.chmod(0o755)
        self.failure("check private directory location, ownership and permissions")
        self.out.chmod(0o700)
        self.retry()

    def test_contention(self):
        with m.locked(self.out):
            self.failure("private directory busy, retry later")
        self.retry()

    def test_missing_input(self):
        saved = self.font.read_bytes()
        self.font.unlink()
        self.failure("check reference sample.ttf face 0")
        self.font.write_bytes(saved)
        self.retry()

    def test_reference_lookup(self):
        path = self.font.with_suffix(".ttc")
        collection = TTCollection()
        collection.fonts = [TTFont(self.font), TTFont(self.font)]
        collection.save(path)
        collection.close()
        m.inventory.return_value["nickel-mono"]["NickelMono-Regular"] = {"file": path.name, "face": 0}
        with patch.object(m, "INSTALLED_FONTS", self.font.parent):
            with self.subTest("unapproved"), self.assertRaises(ValueError):
                m.read(self.font, expected="Consolas")
            for links in (1, 2):
                if links == 2:
                    path.with_suffix(".alias").hardlink_to(path)
                with self.subTest(links=links), self.assertRaises(ValueError):
                    m.read(path, face=1, expected="Consolas")
                self.assertTrue(m.read(path, face=0, expected="Consolas")["widths"])
            m.inventory.reset_mock()
            m.collect()
            self.assertEqual(m.inventory.call_count, 1)

    def test_selection_context(self):
        self.retry()
        with patch.dict(m.os.environ, {"IMPOSSIBLE_METRICS": self.target.stem}):
            with self.subTest("catalogue"), patch.object(m, "inventory", side_effect=FileNotFoundError("private")), \
                    self.assertRaisesRegex(ValueError, "inventory"):
                m.selected("nickel-mono")
            with self.subTest("busy"), m.locked(self.out), self.assertRaisesRegex(ValueError, "busy"):
                m.selected("nickel-mono")
            with self.subTest("directory"), patch.object(m, "directory", side_effect=OSError("private")), \
                    self.assertRaisesRegex(ValueError, "configuration"):
                m.selected("nickel-mono")

    def test_installed_reference_boundary(self):
        alias = self.font.with_name("alias.ttf")
        alias.hardlink_to(self.font)
        with patch.object(m, "INSTALLED_FONTS", self.font.parent):
            for name in (alias, self.font):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    m.read(name)
            self.assertEqual(m.encode(m.collect()), self.expected)
            with self.assertRaises(ValueError):
                m.regular_input(self.font)
            with self.assertRaises(ValueError):
                m.read(self.font, face=1, expected="Consolas")
        self.assertEqual(alias.read_bytes(), self.font.read_bytes())

    def test_private_snapshot_links(self):
        self.retry()
        alias = self.out / "backup"
        alias.hardlink_to(self.target)
        with patch.dict(m.os.environ, {"IMPOSSIBLE_METRICS": self.target.stem}):
            with self.assertRaises(ValueError):
                m.selected("nickel-mono")
            with self.assertRaises(ValueError):
                m.publish(self.out, self.expected)
            self.assertTrue(alias.samefile(self.target))
            self.assertEqual(alias.read_bytes(), self.expected)
            alias.unlink()
            self.retry()
            self.assertIn("NickelMono-Regular", m.selected("nickel-mono"))

    def test_consumer_diagnostics(self):
        import traceback
        import rebuild as rb
        original = Path.read_bytes
        for failure in ("missing", "unreadable", "damaged"):
            with self.subTest(failure=failure), patch.dict(m.os.environ, {"IMPOSSIBLE_METRICS": self.target.stem}):
                if failure != "missing":
                    self.target.write_bytes(self.expected if failure == "unreadable" else b"bad")
                    self.target.chmod(0o600)
                def read(path):
                    if path == self.target and failure == "unreadable":
                        raise PermissionError(13, "access denied", str(path))
                    return original(path)
                out, err = io.StringIO(), io.StringIO()
                # The isolated launcher selects the snapshot before starting a recipe.
                with (
                    patch.object(rb, "sys", SimpleNamespace(version_info=(3, 13))),
                    patch.object(rb.shutil, "which", return_value="bwrap"),
                    patch.object(rb.runpy, "run_path", return_value=vars(m)),
                    patch.object(Path, "read_bytes", read),
                    contextlib.redirect_stdout(out),
                    contextlib.redirect_stderr(err),
                ):
                    try:
                        rb.measured(ROOT, "nickel-mono", m.ROOT / "out", ["python3", "-I", "/recipe.py", "nickel-mono"])
                    except (OSError, ValueError):
                        traceback.print_exc()
                    else:
                        self.fail("snapshot problem ignored")
                self.assertNotIn(str(self.out), out.getvalue() + err.getvalue())
                self.assertNotIn(self.target.stem, out.getvalue() + err.getvalue())
                self.assertIn("snapshot", err.getvalue())

    def test_public_hard_links(self):
        for source in (ROOT / "families/tungsten-dings/source/data/webdings.txt",
                       ROOT / "families/tungsten-dings/source/data/overrides.json",
                       ROOT / "families/sulfur-symbol/source/symbol-slots.csv",
                       ROOT / "pack/families.json"):
            original = m.ROOT / source.name
            original.write_bytes(source.read_bytes())
            alias = m.ROOT / ("alias-" + source.name)
            alias.hardlink_to(original)
            for path in (original, alias):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    if source.name == "families.json":
                        m.regular_input(path)
                    else:
                        m.public_map(path, source.name)
            alias.unlink()
            self.assertEqual(m.regular_input(original), original)
        (m.ROOT / "another.ttf").hardlink_to(self.font)
        with self.assertRaises(ValueError):
            m.read(self.font)

    def test_safe_public_inputs(self):
        name = "webdings.txt"
        real = ROOT / "families/tungsten-dings/source/data" / name
        alias = m.ROOT / "alias"
        alias.symlink_to(real)
        parent = m.ROOT / "parent"
        parent.symlink_to(real.parent, target_is_directory=True)
        for path in (alias, parent / name):
            with self.subTest(path=path), self.assertRaises(ValueError):
                m.public_map(path, name)
        linked = m.ROOT / "input"
        linked.symlink_to(self.font.parent, target_is_directory=True)
        with self.subTest(linked=linked), self.assertRaises(ValueError):
            m.read(linked / self.font.name)
        pipe = m.ROOT / "pipe"
        m.os.mkfifo(pipe)
        with patch.object(Path, "read_text", side_effect=AssertionError("special input opened")):
            with self.assertRaises(ValueError):
                m.public_map(pipe, name)

    def test_bad_slot_map(self):
        rel = Path("families/tungsten-dings/source/data")
        folder = m.ROOT / rel
        folder.mkdir(parents=True)
        for source in (ROOT / rel).iterdir():
            (folder / source.name).write_bytes(source.read_bytes())
        m.inventory.return_value = {"tungsten-dings": {"TungstenDings-Regular": {"file": self.font.name}}}
        override = folder / "overrides.json"
        original = override.read_bytes()
        for invalid in ("[]", '{"wingdings":[]}', '{"wingdings":{"FF":false}}'):
            with self.subTest(folder=folder, invalid=invalid):
                override.write_text(invalid)
                with patch.object(m, "public_map", wraps=m.public_map) as calls:
                    self.failure("check the reference inventory and public slot maps")
                    self.assertEqual(calls.call_args.args[0], override)
        override.write_bytes(original)
        self.assertIn(255, m.slots_for("tungsten-dings", "TungstenDings-Regular"))

    def test_public_slot_coverage(self):
        rel = Path("families/sulfur-symbol/source/symbol-slots.csv")
        path = m.ROOT / rel
        path.parent.mkdir(parents=True)
        rows = (ROOT / rel).read_text().splitlines(keepends=True)
        m.inventory.return_value = {"sulfur-symbol": {"SulfurSymbol-Regular": {"file": self.font.name}}}
        for case, body in (("partial", rows[:2]), ("duplicate", rows + [rows[1]]),
                           ("oversize", rows[:1] + ["x" * 140000]), ("trailing", rows[:-1] + ["0xFE"])):
            with self.subTest(case=case):
                path.write_text("".join(body))
                self.failure("check the reference inventory and public slot maps")
        for field, value in ((5, ""), (5, "4"), (5, "495"), (5, "bad"), (5, "-1"), (4, ""), (3, "U+0000"),
                             (2, ""), (2, "space"), (1, "U+F001"), (0, "FE")):
            with self.subTest(field=field, value=value):
                last = rows[-1].strip().split(",")
                last[field] = value
                path.write_text("".join(rows[:-1]) + ",".join(last))
                self.failure("check the reference inventory and public slot maps")
        path.write_text("".join(rows))
        self.assertEqual(len(m.slots_for("sulfur-symbol", "SulfurSymbol-Regular")), 188)

    def test_truncated_symbol_maps(self):
        rel = Path("families/tungsten-dings/source/data")
        dest = m.ROOT / rel
        dest.mkdir(parents=True)
        for source in (ROOT / rel).iterdir():
            (dest / source.name).write_bytes(source.read_bytes())
        for stem, name in (("wingdings", "TungstenDings"), ("wingdings2", "TungstenDings2"),
                           ("wingdings3", "TungstenDings3"), ("webdings", "RhodiumWeb")):
            slug = "rhodium-web" if stem == "webdings" else "tungsten-dings"
            key = name + "-Regular"
            path = dest / (stem + ".txt")
            path.write_text("20 0020")
            with self.subTest(stem=stem), self.assertRaises(ValueError):
                m.slots_for(slug, key)
            original = (ROOT / rel / path.name).read_bytes()
            path.write_bytes(original)
            candidate = dest / path.name
            for last in (b"1", b"1F54", b"0041", b"D800"):
                candidate.write_bytes(original.rstrip().rsplit(b" ", 1)[0] + b" " + last)
                with self.subTest(stem=stem, last=last, location=dest), self.assertRaises(ValueError):
                    m.slots_for(slug, key)
            candidate.write_bytes(original)
            self.assertIn(32, m.slots_for(slug, key))

    def test_inventory(self):
        with patch.object(m, "inventory", side_effect=ValueError("private details")):
            self.failure("check the reference inventory and public slot maps")
        self.retry()

    def test_disk_full(self):
        with patch.object(m.os, "fsync", side_effect=OSError(28, "private details")):
            self.failure("cannot publish snapshot, check storage and retry")
        self.retry()

    def test_link(self):
        with patch.object(m.os, "link", side_effect=OSError("private details")):
            self.failure("cannot publish snapshot, check storage and retry")
        self.retry()

    def test_directory_sync(self):
        with patch.object(m.os, "fsync", side_effect=[None, OSError("private details")]):
            self.failure("cannot publish snapshot, check storage and retry", published=True)
        inode = self.target.stat().st_ino
        self.retry()
        self.assertEqual(self.target.stat().st_ino, inode)

    def test_readback(self):
        original = Path.read_bytes
        def read(path):
            if path == self.target:
                raise OSError("private details")
            return original(path)
        with patch.object(Path, "read_bytes", read):
            result = self.command()
        self.assertEqual(result, (1, "", "measure: cannot verify snapshot, check private storage\n"))
        self.assertEqual(self.target.read_bytes(), self.expected)
        self.retry()

    def test_interrupted(self):
        with patch.object(m.os, "fsync", side_effect=KeyboardInterrupt()):
            self.failure("interrupted, retry measurement", status=130)
        self.retry()


    def test_unset(self):
        self.config.write_text("")
        self.failure("configure paths.metrics outside the repository")

    def test_wrong_font(self):
        original = self.font.read_bytes()
        for identity in ("Consolas Bold", "Iodine Regular"):
            with self.subTest(identity=identity), TTFont(ROOT / "system/Iodine-Regular.ttf") as font:
                font["name"].setName(identity, 4, 3, 1, 1033)
                font.save(self.font)
                self.failure("check reference sample.ttf face 0")
        self.font.write_bytes(original)
        self.retry()

    def test_borrowed_consumer(self):
        with TTFont(self.font) as font:
            font["name"].setName("Verdana", 4, 3, 1, 1033)
            font.save(self.font)
        m.inventory.return_value = {"vanadium": {
            "Vanadium-Regular": {"file": self.font.name},
            "Vanadium-ExtraLight": {"file": self.font.name, "borrowed_from": "Vanadium-Regular"}}}
        path = m.publish(self.out, m.encode(m.collect()))
        with patch.dict(m.os.environ, {"IMPOSSIBLE_METRICS": path.stem}):
            styles = m.selected("vanadium")
        self.assertEqual(styles["Vanadium-ExtraLight"], {**styles["Vanadium-Regular"], "borrowed": 1})

    def test_before_link(self):
        fdopen = m.os.fdopen
        for operation in ("write", "short", "flush"):
            @contextlib.contextmanager
            def faulty(*args):
                with fdopen(*args) as stream:
                    def write(data):
                        if operation == "short":
                            return stream.write(data[:-1])
                        if operation == "write":
                            raise OSError("private details")
                        return stream.write(data)

                    def flush():
                        if operation == "flush":
                            raise OSError("private details")
                        stream.flush()
                    yield SimpleNamespace(write=write, flush=flush)
            with self.subTest(operation=operation):
                with patch.object(m.os, "fdopen", faulty):
                    self.failure("cannot publish snapshot, check storage and retry")
                self.retry()
                self.target.unlink()


class CommitCheck(unittest.TestCase):
    def test_book_label(self):
        private = runpy.run_path(str(ROOT / "scripts/private_fonts.py"))["private"]
        with TTFont(ROOT / "system/Francium-Medium.ttf") as font:
            for family in ("Francium Book", "Francium Book Extra"):
                font["name"].setName(family, 1, 3, 1, 1033)
                data = io.BytesIO()
                font.save(data)
                self.assertEqual(private(data.getvalue()), family != "Francium Book")

    def test_open_variable_labels(self):
        private = runpy.run_path(str(ROOT / "scripts/private_fonts.py"))["private"]
        names = ["Argon", "Germanium", "Gold", "Tellurium Mono"]
        names.extend(f"{family} {region}" for family in ("Neodymium", "Neodymium UI")
                     for region in ("JP", "KR", "SC", "TC", "HK"))
        with TTFont(ROOT / "system/Iodine-Regular.ttf") as font:
            for family in names:
                for suffix in (" Variable", " Variable Extra"):
                    with self.subTest(family=family, suffix=suffix):
                        font["name"].setName(family + suffix, 1, 3, 1, 1033)
                        buffer = io.BytesIO()
                        font.save(buffer)
                        self.assertEqual(private(buffer.getvalue()), suffix != " Variable")

    def test_open_menu_references(self):
        private = runpy.run_path(str(ROOT / "scripts/private_fonts.py"))["private"]
        for name in ("selawk.ttf", "selawksb.ttf", "selawkb.ttf"):
            data = (ROOT / "tests/fixtures/selawik" / name).read_bytes()
            self.assertFalse(private(data), name)
            self.assertTrue(private(data.replace("Selawik".encode("utf-16-be"), "Unknown".encode("utf-16-be"))))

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
            self.assertEqual(hook("--commit", "HEAD").returncode, 0)
            git("commit", "--allow-empty", "-qm", "clean range")
            self.assertEqual(hook("--commit-range", base, "HEAD").returncode, 0)
            bitmap = (ROOT / "families/bismuth/fonts/fon/Bismuth.fon").read_bytes()
            path.write_bytes(bitmap)
            git("add", ".")
            self.assertEqual(hook().returncode, 0)
            git("commit", "-qm", "open bitmap")
            for kind in ("bitmap", "partial", "Agency FB", "Algerian", "Book Antiqua", "Ink Free", "Lucida Sans Unicode", "Arial", "Candara", "Corbel", "Constantia", "collection", "snapshot", "legacy"):
                with self.subTest(kind=kind):
                    base = git("rev-parse", "HEAD")
                    if kind == "bitmap":
                        path.write_bytes(bitmap.replace(b"Bismuth\0", b"Courier\0"))
                    elif kind == "partial":
                        snapshot = m.encode({"private_metrics": 1, "families": {"argon": {"Argon-Regular":
                            {"avg": 1, "hhea": [7, -2, 0], "upm": 10, "widths": {"32": 1}}}}})
                        path.write_bytes(snapshot.split(b'"widths"')[0])
                    elif kind == "snapshot":
                        path.write_text('{"private_metrics":1,"families":{}}')
                    elif kind == "legacy":
                        path.write_text('{"upm":1,"widths":{"32":1},"vert":{}}')
                    elif kind == "collection":
                        coll = TTCollection()
                        coll.fonts = [TTFont(seed), TTFont(seed)]
                        coll.fonts[1]["name"].setName("Candara", 16, 3, 1, 1033)
                        coll.save(path)
                        coll.close()
                    else:
                        with TTFont(seed) as font:
                            font["name"].setName(kind, 1, 3, 1, 1033)
                            font.save(path)
                    git("add", ".")
                    staged = hook()
                    git("commit", "-qm", kind)
                    single = hook("--commit", "HEAD")
                    path.write_bytes(seed.read_bytes())
                    git("add", ".")
                    git("commit", "-qm", "clean")
                    span = hook("--commit-range", base, "HEAD")
                    self.assertEqual(hook("--commit", "HEAD").returncode, 0)
                    for mode, result in (("staged", staged), ("single", single), ("range", span)):
                        with self.subTest(mode=mode):
                            self.assertNotEqual(result.returncode, 0)
                            self.assertIn("renamed.bin", result.stderr)
