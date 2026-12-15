"""Offline proofs of input integrity, isolation and comparison."""

import csv
import hashlib
import io
import os
import re
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET
import zipfile
from contextlib import redirect_stderr
from functools import partial
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import unquote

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

    def test_post_recipe_tree(self):
        recipes = self.fixture()
        step = recipes["molybdenum"][0]
        original = step[-1]
        target = self.root / "outside"
        target.write_text("preserved")
        leaf = self.root / "build/rebuild/molybdenum/build/unsafe"
        for make in (f"os.symlink({str(target)!r}, 'build/unsafe')", "os.mkfifo('build/unsafe')"):
            step[-1] = original + ";import os;" + make
            with self.assertRaisesRegex(ValueError, "molybdenum: unsafe entry.*build/unsafe"):
                rb.run(self.root, ["molybdenum"])
            self.assertEqual(target.read_text(), "preserved")
            leaf.unlink()
            step[-1] = original
            rb.run(self.root, ["molybdenum"])

    def test_bad_base_names_family(self):
        import json
        folder = self.root / "pack"
        folder.mkdir()
        (folder / "families.json").write_text(json.dumps({"families": [{"slug": "second"}]}))
        (folder / "bases.json").write_text(json.dumps({"second": [dict(self.item, sha256="invalid")]}))
        with patch.object(rb, "ROOT", self.root), redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(rb.main(["second"]), 1)
        self.assertIn("second:", errors.getvalue())
        self.assertIn("invalid sha256", errors.getvalue())

        for invalid, cause in [
            ('{"second":[{"name":"a","name":"b"}]}', "second: duplicate name"),
            ('{"other":[]}', "missing.*second.*unexpected.*other"),
        ]:
            (folder / "bases.json").write_text(invalid)
            with patch.object(rb, "ROOT", self.root), redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(rb.main(["second"]), 1)
            self.assertRegex(errors.getvalue(), cause)

    def test_bad_recipe_names_family(self):
        folder = self.root / "pack"
        folder.mkdir()
        for fields, cause in [
            ('"build":[],"build":[],"slug":"iodine"', "iodine: duplicate build"),
            ('"slug":"iodine","extra":{"id":1,"id":2}', "iodine: duplicate id"),
            ('"slug":"iodine","slug":"other"', "iodine.*other.*duplicate slug"),
            ('"build":[]', "families.*0.*slug"),
            ('"slug":42', "families.*0.*slug"),
        ]:
            (folder / "families.json").write_text('{"families":[{' + fields + '}]}')
            with self.subTest(fields=fields), patch.object(rb, "ROOT", self.root), redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(rb.main(["iodine"]), 1)
                self.assertRegex(errors.getvalue(), cause)

    def test_open_recipes(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in "iodine neon neodymium cobalt-mono tellurium-mono carbon titanium".split():
            with self.subTest(slug=slug):
                self.assertTrue(recipes[slug])
                source = ROOT / "families" / slug / "source"
                self.assertIn("python tools/rebuild.py " + slug, (source / "README.md").read_text())
                for path in source.parent.rglob("*"):
                    if path.is_file():
                        data = path.read_bytes()
                        for prefix in (b"/home/user", b"/mnt/project-files", b"/tmp"):
                            self.assertFalse(prefix in data, f"{path}: fixed path {prefix!r}")

    def test_iodine_cells(self):
        with TTFont(ROOT / "system/Iodine-Regular.ttf") as font:
            em = font["head"].unitsPerEm
            cmap = font.getBestCmap()
            with (ROOT / "families/iodine/docs/codepoints.csv").open(newline="") as stream:
                expected = {int(row["codepoint"], 16): row["iodine_glyph"]
                            for row in csv.DictReader(stream) if row["iodine_glyph"]}
            self.assertEqual(len(expected), 1017)
            self.assertEqual(cmap, {**expected, 32: "space", 160: "space"})
            for cp, name in cmap.items():
                advance, margin = font["hmtx"][name]
                glyph = font["glyf"][name]
                if cp in (32, 160):
                    self.assertEqual(advance, 512)
                    continue
                self.assertEqual(advance, em)
                self.assertTrue(glyph.numberOfContours, name)
                self.assertEqual(margin, glyph.xMin, name)
                self.assertTrue(0 < glyph.xMin < glyph.xMax < em, name)
                self.assertTrue(0 < glyph.yMin < glyph.yMax < em, name)

    def test_iodine_rendered_cells(self):
        import freetype
        face = freetype.Face(str(ROOT / "system/Iodine-Regular.ttf"))
        for size in [*range(9, 17), 20, 24, 32, 64]:
            face.set_pixel_sizes(0, size)
            for code, index in face.get_chars():
                if code in (32, 160):
                    continue
                face.load_glyph(index, freetype.FT_LOAD_RENDER)
                slot = face.glyph
                self.assertEqual(slot.advance.x, size * 64)
                self.assertTrue(0 <= slot.bitmap_left and slot.bitmap_left + slot.bitmap.width <= size,
                                f"U+{code:04X} crosses its {size}px cell")

    def test_tellurium_style_links(self):
        for path in (ROOT / "families/tellurium-mono/fonts/ttf").glob("*.ttf"):
            with TTFont(path) as font:
                regular = font["name"].getDebugName(2) == "Regular"
                self.assertEqual(bool(font["OS/2"].fsSelection & 0x40), regular, path.name)

    def test_replacement_names(self):
        aliases = ET.parse(ROOT / "substitution/45-impossible-os-fonts.conf")
        targets = ("Iodine", "Cobalt Mono", "Titanium", "Carbon", "Neon", "Tellurium Mono", "Neodymium")
        forbidden = {alias.findtext("family") for alias in aliases.findall("alias")
                     if alias.findtext("accept/family", "").startswith(targets)}
        self.assertTrue({"Times", "Courier", "NSimSun", "MingLiU", "MingLiU_HKSCS", "GulimChe"} <= forbidden)
        forbidden.update({"Segoe", "DengXian", "JhengHei"})
        pattern = re.compile("|".join(map(re.escape, sorted(forbidden))), re.I)
        for slug in ("iodine", "cobalt-mono", "titanium", "carbon", "neon", "tellurium-mono", "neodymium"):
            for path in (ROOT / "families" / slug / "fonts").rglob("*"):
                if not path.is_file():
                    continue
                with (TTCollection(path, lazy=True) if path.suffix == ".ttc" else TTFont(path, lazy=True)) as data:
                    for font in getattr(data, "fonts", [data]):
                        for record in font["name"].names:
                            self.assertNotRegex(record.toUnicode(), pattern, path.name)
                            # Terminal maps to Bismuth first. Lowercase terminal describes the device.
                            self.assertNotIn("Terminal", record.toUnicode(), path.name)

    def test_inventory(self):
        recipes, bases = rb.catalogue(ROOT)
        self.assertEqual(len(recipes), 35)
        self.assertEqual(set(bases), set(recipes))
        self.assertEqual([k for k, v in bases.items() if not v], ["molybdenum"])
        self.assertTrue(
            all(step[:2] == ["python3", "-I"] for step in recipes["molybdenum"])
        )
        symbols = {
            "NotoSansSymbols2-Regular.ttf",
            "NotoSansSymbols[wght].ttf",
            "NotoSansMath-Regular.ttf",
            "NotoEmoji[wght].ttf",
        }
        expected = {
            "rhodium-web": symbols,
            "tungsten-dings": symbols | {"NotoSans[wdth,wght].ttf"},
            "selenium-ui": {"selawik.glyphs"},
            "neon": {"NotoEmoji[wght].ttf", "NotoColorEmoji.ttf", "Noto-COLRv1.ttf"},
            "neodymium": {
                "NotoSansCJK-" + s + ".ttc"
                for s in ("Light", "Regular", "Bold", "VF.otf")
            }
            | {"NotoSans" + r + "-VF.otf" for r in ["HK", "JP", "KR", "SC", "TC"]},
            "manganese-math": {"STIXTwoMath-Regular.ttf"},
            "sulfur-symbol": {"STIXTwoMath_400Regular.ttf"},
            "iodine": {"FluentSystemIcons-Regular.ttf", "FluentSystemIcons-Filled.ttf"},
            "indium": {"InterVariable.ttf", "InterVariable-Italic.ttf"}
            | {
                f"{family}-{style}.ttf"
                for family in ("Inter", "InterDisplay")
                for weight in [
                    "Thin",
                    "ExtraLight",
                    "Light",
                    "Regular",
                    "Medium",
                    "SemiBold",
                    "Bold",
                    "ExtraBold",
                    "Black",
                ]
                for style in (
                    weight,
                    "Italic" if weight == "Regular" else weight + "Italic",
                )
            },
            "vanadium": {
                family + style + ".ttf"
                for family in ("DejaVuSans", "DejaVuSansCondensed")
                for style in ("", "-Bold", "-Oblique", "-BoldOblique")
            }
            | {"DejaVuSans-ExtraLight.ttf"},
        }
        for key, family in [
            ("argon", "Arimo"),
            ("tellurium-mono", "CascadiaCode"),
            ("germanium", "Gelasio"),
        ]:
            expected[key] = {family + s + "[wght].ttf" for s in ("", "-Italic")}
        for key, family in [
            ("titanium", "Tinos"),
            ("carbon", "Carlito"),
            ("calcium", "Caladea"),
            ("cobalt-mono", "Cousine"),
        ]:
            expected[key] = {
                family + "-" + s + ".ttf"
                for s in ("Regular", "Italic", "Bold", "BoldItalic")
            }
        for slug, entries in bases.items():
            local = {
                p.name
                for p in (ROOT / "families" / slug / "source").rglob("*")
                if p.suffix in {".ttf", ".otf", ".bdf", ".sfd"}
            }
            self.assertEqual(
                {i["name"] for i in entries}, expected.get(slug, local), slug
            )
            for item in entries:
                self.assertEqual(
                    item["name"],
                    unquote(Path(item.get("member", item["address"])).name),
                )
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
        g = TTFont(src, recalcTimestamp=False)
        g.flavor = "woff"
        g.save(b / "x.ttf")
        self.assertIn("container", str(rb.compare(a, b)))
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

    def test_cff_collection_diagnostic(self):
        from fontTools.ttLib.tables.DefaultTable import DefaultTable

        src = ROOT / "system/Iodine-Regular.ttf"
        for tag in ("CFF ", "CFF2"):
            # Opaque table bytes exercise the comparator without parsing an outline.
            for folder in ("expected", "actual"):
                dest = self.root / folder
                dest.mkdir(exist_ok=True)
                collection = TTCollection()
                collection.fonts = [TTFont(src, recalcBBoxes=False) for _ in range(2)]
                table = DefaultTable(tag)
                table.data = folder.encode()
                collection.fonts[1][tag] = table
                collection.save(dest / "faces.ttc")
                collection.close()
            self.assertEqual(rb.compare(self.root / "expected", self.root / "actual"),
                             [f"faces.ttc face 1: {tag}"])

    def test_timeout(self):
        code = """import subprocess,sys,time,os
p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(8)'])
open('ids','w').write(f'{os.getpid()} {p.pid}')
time.sleep(8)"""
        recipes = self.fixture()
        work = self.root / "build/rebuild/molybdenum"
        clean = recipes["molybdenum"]
        recipes["molybdenum"] = [
            ["python3", "-c", "open('fonts/partial','w').close()\n" + code]
        ]
        with (
            patch.object(rb, "command", partial(rb.command, seconds=1)),
            self.assertRaisesRegex(ValueError, "timed out"),
        ):
            rb.run(self.root, ["molybdenum"])
        self.assertTrue((work / "fonts/partial").exists())
        for pid in (work / "ids").read_text().split():
            stat = Path("/proc", pid, "stat")
            for _ in range(100):
                try:
                    if stat.read_text().split()[2] == "Z":
                        break
                except FileNotFoundError:
                    break
                time.sleep(0.01)
            else:
                self.fail(f"process {pid} survived teardown")
        recipes["molybdenum"] = clean
        rb.run(self.root, ["molybdenum"])
        self.assertFalse((work / "fonts/partial").exists())
        self.assertEqual((work / "fonts/a.psf").read_bytes(), b"a")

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

    def test_redirect(self):
        body = io.BytesIO(b"ignored")
        redirect = HTTPError(
            self.item["address"], 302, "redirect", {"Location": "/next"}, body
        )
        with (
            patch.object(
                rb.OPENER, "open", side_effect=[redirect, io.BytesIO(self.data)]
            ) as opened,
            patch.object(body, "read", side_effect=AssertionError),
        ):
            self.assertEqual(
                rb.base(self.root, self.item, ROOT).read_bytes(), self.data
            )
            self.assertTrue(body.closed)
            self.assertEqual(opened.call_count, 2)

    def test_slow_stream_and_expansion(self):
        with (
            patch.object(rb.time, "monotonic", side_effect=[0, 301]),
            self.assertRaises(TimeoutError),
        ):
            self.fetch(self.data)
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("base.ttf", b"x" * 2000)
        data = stream.getvalue()
        item = self.item | {
            "member": "base.ttf",
            "archive_sha256": hashlib.sha256(data).hexdigest(),
            "sha256": hashlib.sha256(b"x" * 2000).hexdigest(),
        }
        with (
            patch.object(rb, "LIMIT", 1000),
            self.assertRaisesRegex(ValueError, "size limit"),
        ):
            self.fetch(data, item)
        with (
            patch.object(rb, "verify", wraps=rb.verify) as verify,
            rb.Archives() as opened,
        ):
            for _ in range(2):
                rb.base(self.root, item, ROOT, opened).unlink()
            self.assertEqual(
                sum(c.args[1] == item["archive_sha256"] for c in verify.call_args_list),
                1,
            )

    def test_second_output(self):
        recipes = self.fixture()
        home = self.root / "families/molybdenum/fonts"
        (home / "variable").mkdir()
        web = next((ROOT / "families/molybdenum/fonts/woff2").glob("*.woff2"))
        (home / "variable/test.woff2").write_bytes(web.read_bytes())
        with self.assertRaisesRegex(ValueError, "test.woff2: missing"):
            rb.run(self.root, ["molybdenum"])
        recipes["molybdenum"][0][-1] += (
            ";Path('fonts/variable/test.woff2').write_bytes(b'bad')"
        )
        with self.assertRaisesRegex(ValueError, "test.woff2: invalid"):
            rb.run(self.root, ["molybdenum"])

    def test_cancellation(self):
        # Exercise the real signal handler inside a disposable runner.
        pid = os.fork()
        if pid == 0:
            try:
                rb.command(
                    [
                        sys.executable,
                        "-c",
                        "import os,signal,time;open('child','w').write(str(os.getpid()));os.kill(os.getppid(),signal.SIGTERM);time.sleep(2)",
                    ],
                    self.root,
                    4,
                )
            except InterruptedError:
                os._exit(0)
            os._exit(1)
        self.assertEqual(os.waitpid(pid, 0)[1], 0)
        child = int((self.root / "child").read_text())
        with self.assertRaises(ProcessLookupError):
            os.kill(child, 0)

    def test_unsafe_leaves(self):
        recipes = self.fixture()
        outside = self.root / "outside"
        outside.write_bytes(self.data)
        cache = self.root / "build/bases" / self.item["sha256"]
        work = self.root / "build/rebuild/second"

        def refuse(name):
            errors = io.StringIO()
            with patch.object(rb, "ROOT", self.root), redirect_stderr(errors):
                self.assertEqual(rb.main(["second"]), 1)
            self.assertIn("unsafe entry", errors.getvalue())
            self.assertIn(str(name), errors.getvalue())
            self.assertEqual(outside.read_bytes(), self.data)

        for path in (cache, work / "partial", self.root / "families/second/fonts/bad"):
            path.parent.mkdir(parents=True, exist_ok=True)
            for make in (lambda p: p.symlink_to(outside), os.mkfifo):
                make(path)
                refuse(path)
                path.unlink()
        cache.write_bytes(self.data)
        for create in (
            "os.mkfifo('fonts/bad')",
            f"os.symlink({str(outside)!r},'fonts/bad')",
        ):
            recipes["second"] = [["python3", "-c", "import os;" + create]]
            refuse(work / "fonts/bad")
            (work / "fonts/bad").unlink()

    def test_interrupted_publication(self):
        self.fixture()
        cache = self.root / "build/bases"
        cache.mkdir(parents=True)
        valid = cache / hashlib.sha256(b"previous").hexdigest()
        valid.write_bytes(b"previous")
        pid = os.fork()
        if pid == 0:
            # Simulate losing power at the atomic rename, bypassing finally.
            try:
                with (
                    patch.object(rb.os, "replace", side_effect=lambda *_: os._exit(23)),
                    patch.object(rb, "urlopen", return_value=io.BytesIO(self.data)),
                ):
                    rb.run(self.root, ["second"])
            finally:
                os._exit(1)
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 23)
        self.assertEqual(len(list(cache.glob(".rebuild-*"))), 1)
        with patch.object(rb, "urlopen", return_value=io.BytesIO(self.data)):
            rb.run(self.root, ["second"])
        self.assertEqual(list(cache.glob(".rebuild-*")), [])
        self.assertEqual(valid.read_bytes(), b"previous")
        self.assertEqual((cache / self.item["sha256"]).read_bytes(), self.data)
