"""Offline proofs of input integrity, isolation and comparison."""

import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET
import zipfile
from contextlib import nullcontext, redirect_stderr
from functools import partial
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import unquote

from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import rebuild as rb

SANS = "argon argon-rounded vanadium thallium terbium barium francium iridium selenium-ui".split()


SERIF = "calcium germanium platinum boron cerium cesium copper gold silicon".split()


REMAINING = "manganese-math sulfur-symbol nickel-mono lutetium-mono indium tungsten-dings rhodium-web".split()


def remaining_manifest(paths):
    data = "".join(p + "\n" for p in sorted(paths))
    return hashlib.sha256(data.encode()).hexdigest() == (
        "6861a6a4d5b5c6c2685506814e760e19408e8ab63833bee361c5036ecda36de7"
    )


def published(folder):
    """The files of FOLDER that Git holds or would add: compiled bytecode of another test is neither."""
    names = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "."], cwd=folder)
    return [folder / name for name in names.decode().split("\0") if name]


class Rebuild(unittest.TestCase):
    def test_fontforge_inputs(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in ("argon-narrow", "bismuth"):
            with self.subTest(slug=slug):
                self.assertEqual(recipes[slug], [["python3", "-I", "/recipe.py", slug]])
                self.assertIn(slug, rb.ISOLATED)
                self.assertEqual(slug in rb.MEASURED, slug == "argon-narrow")

    def test_fontforge_inventory(self):
        paths = sorted(str(p.relative_to(ROOT)) for slug in ("argon-narrow", "bismuth")
                       for p in rb.tree(ROOT / "families" / slug / "fonts"))

        def matches(names):
            return hashlib.sha256("".join(f"{name}\n" for name in sorted(names)).encode()).hexdigest() == (
                "01d81a74ac3c3f6e07cc31de0bbc17db01bf325dee6cc43898eade7059b1cda5"
            )

        self.assertTrue(matches(paths))
        for wrong in (paths[1:], paths + ["extra"], paths[1:] + ["renamed"]):
            self.assertFalse(matches(wrong))

    def test_bismuth_grave_letters(self):
        for width in (6, 8, 16):
            for ext in ("ttf", "woff2"):
                name = f"Bismuth{width}x8-Regular.{ext}"
                with self.subTest(name=name), TTFont(ROOT / "families/bismuth/fonts" / ext / name) as font:
                    cmap = font.getBestCmap()
                    for grave, plain in ((0x040D, 0x0418), (0x045D, 0x0438)):
                        glyph = font["glyf"][cmap[grave]]
                        self.assertGreater(glyph.numberOfContours, 0)
                        self.assertNotEqual(glyph.coordinates, font["glyf"][cmap[plain]].coordinates)
                    self.assertFalse(any(n.platformID == 1 for n in font["name"].names))

    def test_bismuth_sample_border(self):
        sample = ROOT / "families/bismuth/samples/bismuth-sample.txt"
        lines = sample.read_text(encoding="utf-8").splitlines()
        box = lines[:8]
        self.assertEqual([len(line) for line in box], [32] * 8)
        self.assertEqual("".join(line[-1] for line in box), "╗║╢║║║║╝")

    def test_fontforge_names(self):
        for slug in ("argon-narrow", "bismuth"):
            for path in rb.tree(ROOT / "families" / slug / "fonts"):
                if path.suffix not in (".ttf", ".woff2", ".otb"):
                    continue
                with self.subTest(path=path.name), TTFont(path, lazy=True) as font:
                    for record in font["name"].names:
                        self.assertNotRegex(record.toUnicode(), r"Arial Narrow|Windows Terminal")
                    self.assertNotIn("FFTM", font)
                    version = "1.002" if slug == "bismuth" else "1.001"
                    self.assertEqual(font["name"].getDebugName(5), "Version " + version)
                    self.assertAlmostEqual(font["head"].fontRevision, float(version), places=4)

    def test_symbol_registration_names(self):
        for path in (ROOT / "system").glob("*.ttf"):
            with TTFont(path, lazy=True) as font:
                if not font["cmap"].getcmap(3, 0):
                    continue
                with self.subTest(path=path.name):
                    names = font["name"]
                    for record in names.names:
                        if (record.platformID, record.platEncID) == (3, 1):
                            other = names.getName(record.nameID, 3, 0, record.langID)
                            self.assertIsNotNone(other)
                            self.assertEqual(record.toUnicode(), other.toUnicode())

    def test_lutetium_modifier_ou(self):
        with TTFont(ROOT / "system/LutetiumMono-Oblique.ttf") as f:
            glyph = f["glyf"][f.getBestCmap()[0x1D3D]]
            self.assertEqual(glyph.numberOfContours, 2)
            neighbor = f["glyf"][f.getBestCmap()[0x1D3C]]
            self.assertEqual((glyph.yMin, glyph.yMax), (neighbor.yMin, neighbor.yMax))

    def test_terbium_style_and_hint_flags(self):
        for path in (ROOT / "system").glob("Terbium-*.ttf"):
            with self.subTest(name=path.name), TTFont(path) as font:
                self.assertTrue(font["head"].flags & 8)
                self.assertEqual(bool(font["OS/2"].fsSelection & 64), font["name"].getDebugName(2) == "Regular")

    def test_remaining_inputs(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in REMAINING:
            with self.subTest(slug=slug):
                self.assertEqual(recipes[slug], [["python3", "-I", "/recipe.py", slug]])
                self.assertEqual(slug in rb.MEASURED, slug != "indium")
        self.assertFalse((ROOT / "families/rhodium-web/source/build_dings.py").exists())
        self.assertFalse((ROOT / "families/rhodium-web/source/data").exists())

    def test_remaining_publication(self):
        files = [p for slug in REMAINING for p in rb.tree(ROOT / "families" / slug / "fonts")]
        paths = {p.relative_to(ROOT).as_posix() for p in files}
        self.assertTrue(remaining_manifest(paths))
        missing = paths - {min(paths)}
        for altered in (missing, paths | {"extra.ttf"}, missing | {"renamed.ttf"}):
            self.assertFalse(remaining_manifest(altered))
        for path in files:
            with self.subTest(path=path.name), TTFont(path, lazy=True) as font:
                self.assertEqual(font["OS/2"].achVendID, "RZNT")
                for rec in font["name"].names:
                    self.assertNotEqual(rec.nameID, 7)
                    self.assertNotRegex(rec.toUnicode(), re.compile(
                        r"Cambria|Consolas|Lucida Console|Wingdings|Webdings|standing in for Symbol", re.I))

    def test_manganese_equation(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as api:
            browser = api.chromium.launch()
            try:
                tab = browser.new_page()
                for base in ("families/manganese-math/specimen", "site/manganese-math"):
                    tab.goto((ROOT / base / "index.html").as_uri())
                    tab.evaluate("document.fonts.ready")
                    pi = tab.locator(".big math mi", has_text="π")
                    self.assertIn("Manganese Math", pi.evaluate("el => getComputedStyle(el).fontFamily"), base)
            finally:
                browser.close()

    def test_shared_symbol_examples(self):
        for slug, drawing in (("rhodium-web", "desert island"), ("tungsten-dings", "white smiling face")):
            for page in (ROOT / "families" / slug / "specimen/index.html", ROOT / "site" / slug / "index.html"):
                self.assertTrue("J shows " + drawing in page.read_text(), str(page))

    def test_terminal_cells(self):
        for slug in ("nickel-mono", "lutetium-mono"):
            for path in (ROOT / "families" / slug / "fonts/ttf").glob("*.ttf"):
                with self.subTest(font=path.name), TTFont(path) as font:
                    cm, o = font.getBestCmap(), font["OS/2"]
                    width = font["hmtx"][cm[32]][0]
                    for cp in (0x2500, 0x2502, 0x253C, 0x2588):
                        g = font["glyf"][cm[cp]]
                        g.recalcBounds(font["glyf"])
                        if cp != 0x2502:
                            self.assertTrue(g.xMin <= 0 and g.xMax >= width, hex(cp))
                        if cp != 0x2500:
                            self.assertTrue(g.yMin <= -o.usWinDescent and g.yMax >= o.usWinAscent, hex(cp))
                    exceptions = set()
                    if slug == "lutetium-mono":
                        exceptions.add(96)
                        if "Bold" in path.name:
                            exceptions.update([105, 106])
                    for cp in range(33, 127):
                        g = font["glyf"][cm[cp]]
                        self.assertTrue(g.yMin >= -o.usWinDescent, chr(cp))
                        self.assertTrue(g.yMax <= o.usWinAscent or cp in exceptions, chr(cp))

    def test_remaining_private_inputs(self):
        for slug in REMAINING:
            folder = ROOT / "families" / slug
            for p in rb.tree(folder):
                if p.suffix in (".py", ".md", ".txt", ".html"):
                    with self.subTest(path=p):
                        text = p.read_text()
                        self.assertFalse(any(token in text for token in (
                            "LUCON.json", "msmetrics.py", "dict(params=", "/home/user",
                            "/mnt/project-files", "/tmp/", "REF.json", "slot_metrics.json")))
                self.assertNotEqual(p.name, "msmetrics.py")

    def test_remaining_mapping_privacy(self):
        files = [p for slug in ("tungsten-dings", "rhodium-web")
                 for p in (ROOT / "families" / slug / "docs").glob("*-mapping.csv")]
        self.assertEqual(len(files), 4)
        for path in files:
            with self.subTest(path=path.name), path.open(encoding="utf-8-sig") as stream:
                reader = csv.reader(stream)
                self.assertEqual(next(reader), ["slot", "symbol_code_point", "unicode", "unicode_name",
                                                "glyph", "source_font", "source_glyph", "status"])
                self.assertTrue(all(len(row) == 8 for row in reader))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "with spaces"
        (self.root / "tests/fixtures").mkdir(parents=True)
        budgets = dict.fromkeys(("molybdenum", "second", "third", "iridium", "barium", "argon"), 10**9)
        (self.root / "tests/fixtures/speed.json").write_text(json.dumps({"builds": budgets}))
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

    def test_open_variable_recipes_are_isolated(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in ("neodymium", "tellurium-mono"):
            with self.subTest(slug=slug):
                self.assertNotIn(slug, rb.MEASURED)
                with self.assertRaisesRegex(ValueError, slug):
                    rb.validate_recipe(slug, [["python3", "-I", "source/build.py"]])
                self.assertEqual(recipes[slug], [["python3", "-I", "/recipe.py", slug]])

    def test_published_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            subprocess.run(["git", "init", "-q", tmp], check=True)
            (home / ".gitignore").write_text("__pycache__/\n")
            (home / "source/__pycache__").mkdir(parents=True)
            for name in ("source/new.py", "source/__pycache__/new.pyc"):
                (home / name).write_text("/tmp")
            self.assertEqual({p.relative_to(home).as_posix() for p in published(home)}, {".gitignore", "source/new.py"})

    def test_open_recipes(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in "iodine neon neodymium cobalt-mono tellurium-mono carbon titanium".split():
            with self.subTest(slug=slug):
                self.assertTrue(recipes[slug])
                source = ROOT / "families" / slug / "source"
                self.assertIn("python tools/rebuild.py " + slug, (source / "README.md").read_text())
                for path in published(source.parent):
                    if path.is_file():
                        data = path.read_bytes()
                        for prefix in (b"/home/user", b"/mnt/project-files", b"/tmp"):
                            self.assertFalse(prefix in data, f"{path}: fixed path {prefix!r}")

    def test_sans_recipes(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in SANS + SERIF:
            with self.subTest(slug=slug):
                self.assertTrue(recipes[slug])
                home = ROOT / "families" / slug
                self.assertIn("command -p python3 -I tools/rebuild.py " + slug, (home / "source/README.md").read_text())
                for path in published(home):
                    if path.is_file():
                        data = path.read_bytes()
                        for token in [b"/home/user", b"/mnt/project-files", b"/tmp", b"/root/"]:
                            self.assertNotIn(token, data, str(path))
                        self.assertNotIn(path.name, ["msmetrics.py", "measure_targets.py"])

    def test_measured_scale_inputs(self):
        # The donor symbols must follow the same cap line as the letters.
        source = ROOT / "families/francium/source/build_francium.py"
        self.assertNotRegex(source.read_text(), r"\bs = [0-9]+ / glyph_bounds\(src_ar")
        iridium = ROOT / "families/iridium/source/build_iridium.py"
        self.assertNotRegex(iridium.read_text(), r"\bCAP = [0-9]+")

    def test_composite_alternate_width_cycle(self):
        import runpy

        # The dotted i uses the dotless outline, which inherits its advance from i.
        for slug in SERIF:
            if slug in ("gold", "silicon"):
                continue
            with self.subTest(slug=slug), TTFont(ROOT / "families/calcium/fonts/ttf/Calcium-Regular.ttf") as font:
                plan = runpy.run_path(str(ROOT / "families" / slug / "source/respace.py"))["make_plan"]
                target = font["hmtx"]["i"][0] + 20
                changes = plan(font, {"i": target})
                self.assertEqual(changes["newadv"]["dotlessi"], target)
                self.assertEqual(changes["dx"]["i"], changes["dx"]["dotlessi"])

    def test_serif_fixture_staging(self):
        import rebuild_serif as fixture

        source = self.root / "cache"
        source.mkdir()
        dest = self.root / "copy"
        (source / "base").symlink_to(ROOT / "tools")
        with self.assertRaisesRegex(ValueError, "unsafe entry"):
            fixture.copy_inputs(self.root, "cache", dest)
        self.assertFalse((dest / "cache/base/rebuild.py").exists())

    def test_serif_web_response(self):
        import rebuild_serif as fixture

        fonts = ROOT / "families/germanium/fonts"
        desktop = fonts / "variable/Germanium[wght].ttf"
        web = fonts / "woff2/Germanium[wght].woff2"
        fixture.check_web(desktop, web)
        with TTFont(desktop) as font:
            font["hhea"].lineGap += 1
            font.save(self.root / "changed.ttf")
        with self.assertRaisesRegex(AssertionError, "hhea"):
            fixture.check_web(self.root / "changed.ttf", web)

    def test_serif_fixture_batches(self):
        import rebuild_serif as fixture

        with patch.object(fixture, "sample", return_value={"families": {}}) as make, \
                patch.object(fixture, "exercise") as exercise:
            fixture.batch(self.root, 11)
            make.assert_called_once_with(11)
            self.assertEqual(exercise.call_count, len(SERIF))

    def test_serif_disclosures(self):
        for slug in SERIF:
            home = ROOT / "families" / slug
            for folder in (home, ROOT / "site" / slug):
                for path in rb.tree(folder):
                    if path.suffix not in (".py", ".html", ".md", ".txt"):
                        continue
                    with self.subTest(path=str(path)):
                        content = path.read_text()
                        unsafe = re.search(
                            r"(?i)(?:\d+\.\d+ em apart|line pitch \{|\bPALA\.json|"
                            r"\bhhea(?: and typo)? +\d{3,} /|\bwin[: ]+\d{3,} /|"
                            r"\bascender \d{3,}, descender|changed: (?:\S+ \d+->\d+ ){2}|"
                            r"\bSitka sets its lines \d|Palatino Linotype: \{pal|\bmsmetrics\.py)", content)
                        self.assertIsNone(unsafe and unsafe.start() + 1, str(path))
                        if path.name == "index.html":
                            if path == ROOT / "site" / slug / "index.html":
                                url = f"https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/{slug}.zip"
                                self.assertIn(f'href="{url}"', content)
                                self.assertEqual(content.lower().count(".zip"), 1)
                            else:
                                self.assertNotIn(".zip", content.lower())
                        if path.name.startswith("fontbakery"):
                            self.assertFalse(bool(re.search(
                                r"(?i)(?:typo(?:ascender|descender|linegap)|uswin(?:ascent|descent)|"
                                r"hhea (?:ascent|descent)|xAvgCharWidth|most common width)"
                                r"[^\n]{0,90}\d+", content)), str(path))

    def test_serif_manifest(self):
        # Sorted paths from git ls-tree -r --name-only v2.005 for these nine font trees.
        paths = {p.relative_to(ROOT).as_posix() for slug in SERIF
                 for p in rb.tree(ROOT / "families" / slug / "fonts")}

        def matches(items):
            payload = "".join(p + "\n" for p in sorted(items))
            return hashlib.sha256(payload.encode()).hexdigest() == (
                "fca3d68eaa0b2dbf7003ff1ab5c28f02c8d9efa141b8f3589fd3aa40fe23eca5"
            )

        self.assertTrue(matches(paths))
        missing = paths - {min(paths)}
        self.assertFalse(matches(missing))
        self.assertFalse(matches(paths | {"unexpected.ttf"}))
        self.assertFalse(matches(missing | {"renamed.ttf"}))

    def test_serif_names(self):
        replaced = re.compile(r"Cambria|Georgia|Palatino|Book Antiqua|Bookman Old Style|Century Schoolbook|"
                              r"Century Gothic|Comic Sans|(?<!EB )(?<!EB)Garamond|Sitka", re.I)
        paths = [p for slug in SERIF for p in rb.tree(ROOT / "families" / slug / "fonts")]
        self.assertEqual(len(paths), 172)
        for path in paths:
            with self.subTest(path=path.name), TTFont(path, lazy=True) as font:
                self.assertNotRegex(path.name, replaced)
                self.assertEqual(font["OS/2"].achVendID, "RZNT")
                for rec in font["name"].names:
                    self.assertNotEqual(rec.nameID, 7)
                    self.assertNotRegex(rec.toUnicode(), replaced)

    def test_serif_recipes(self):
        recipes, _ = rb.catalogue(ROOT)
        for slug in SERIF:
            with self.subTest(slug=slug):
                self.assertEqual(recipes[slug], [["python3", "-I", "/recipe.py", slug]])
                self.assertIn(slug, rb.MEASURED)

    def test_sans_names(self):
        replaced = re.compile(r"Arial|Helvetica|Verdana|Tahoma|Trebuchet|Bahnschrift|Franklin Gothic|Impact|Segoe", re.I)
        paths = [p for slug in SANS for p in (ROOT / "families" / slug / "fonts").rglob("*") if p.is_file()]
        self.assertEqual(len(paths), 170)
        for path in paths:
            with self.subTest(path=path.name), TTFont(path, lazy=True) as font:
                self.assertEqual(font["OS/2"].achVendID, "RZNT")
                for rec in font["name"].names:
                    self.assertNotEqual(rec.nameID, 7)
                    self.assertNotRegex(rec.toUnicode(), replaced)
                    if path.name.startswith(("Vanadium", "Thallium")) and rec.nameID not in (0, 13):
                        self.assertNotRegex(rec.toUnicode(), r"(?i)Bitstream|Vera|Arev|DejaVu")

    def test_standalone_specimens(self):
        import shutil
        import subprocess

        for slug in ("argon", "vanadium"):
            source = ROOT / "families" / slug
            target = self.root / slug
            shutil.copytree(source / "specimen/f", target / "web")
            for name in ("specimen_gen.py", "specimen.html"):
                shutil.copyfile(source / "source" / name, target / name)
            if slug == "argon":
                shutil.copytree(source / "fonts/woff2", target / "fonts/woff2")
                for name in ("Argon-VF", "Argon-Italic-VF"):
                    path = target / "web" / (name + ".woff2")
                    with TTFont(path) as stale:
                        stale["head"].fontRevision = 1.0
                        stale.save(path)
            rb.command([sys.executable, "-I", "specimen_gen.py", "web", "index.html"], target, seconds=60)
            self.assertTrue((target / "index.html").read_bytes() == (source / "specimen/index.html").read_bytes())

    def test_sans_inventory_and_versions(self):
        import json
        from collections import Counter

        expected = {
            "argon": (8, 2), "argon-rounded": (4, 0), "vanadium": (9, 0),
            "thallium": (4, 0), "terbium": (18, 0), "barium": (15, 0),
            "francium": (10, 2), "iridium": (1, 0), "selenium-ui": (10, 2),
        }
        catalogue = json.loads((ROOT / "pack/families.json").read_text())["families"]
        self.assertEqual(set(SANS), set(expected))
        for slug, (static, variable) in expected.items():
            family = next(f for f in catalogue if f["slug"] == slug)
            root = ROOT / "families" / slug / "fonts"
            files = [p for p in root.rglob("*") if p.is_file()]
            self.assertEqual(Counter(p.parent.name for p in files),
                             Counter(ttf=static, variable=variable, woff2=static + variable))
            self.assertEqual({p.stem for p in files if p.suffix == ".ttf"}, set(family["measured_from"]))
            for p in files:
                with self.subTest(path=p.name), TTFont(p, lazy=True) as font:
                    self.assertEqual(f"{font['head'].fontRevision:.3f}", family["version"])
                    self.assertIn(family["version"], font["name"].getDebugName(5))
                    self.assertIn(family["version"], font["name"].getDebugName(3))

    def donor_layout(self):
        import widths
        with TTFont(ROOT / "families/argon/fonts/ttf/Argon-Bold.ttf") as font:
            digest = widths.fingerprint({"Argon-Bold": widths.layout(font)})
        return dict(measured_from={"Argon-Bold": None}, layout_sha256=digest, version="1.102")

    def letters(self):
        """The launcher stages the letter module of Barium for Iridium."""
        path = self.root / "families/barium/source/display_scripts.py"
        path.parent.mkdir(parents=True)
        path.write_text("# recipe")

    def test_interrupted_donor_and_retry(self):
        import json
        import shutil
        recipes = rb.Recipes()
        recipes.update({slug: [["python3", "-I", "/recipe.py", slug]] for slug in ("argon", "iridium")})
        recipes.after = {"argon": [], "iridium": ["argon"]}
        families = self.root / "families"
        font = Path("fonts/ttf/Argon-Bold.ttf")
        original = (ROOT / "families/argon" / font).read_bytes()
        web = Path("fonts/woff2/Argon-Bold.woff2")
        compressed = (ROOT / "families/argon" / web).read_bytes()
        shutil.copytree(ROOT / "tools", self.root / "tools", ignore=shutil.ignore_patterns("node_modules"))
        (self.root / "pack").mkdir()
        manifest = [dict(slug=s, **self.donor_layout()) for s in recipes]
        (self.root / "pack/families.json").write_text(json.dumps({"families": manifest}))
        for slug in recipes:
            home = families / slug
            (home / "source").mkdir(parents=True)
            (home / "source/recipe.py").write_text("# recipe")
            (home / font).parent.mkdir(parents=True)
            (home / font).write_bytes(original)
            (home / web).parent.mkdir()
            (home / web).write_bytes(compressed)
        self.letters()
        calls = []

        def build(root, slug, work, step):
            calls.append(slug)
            if slug == "iridium":
                self.assertTrue((work / "base/Argon-Bold.ttf").read_bytes() == original)
            (work / font).write_bytes(original)
            (work / web).write_bytes(compressed)

        copying = shutil.copyfile
        with (patch.object(rb, "catalogue", return_value=(recipes, {"argon": [], "iridium": []})),
              patch.object(rb, "measured", build)):
            for folder, step in [("source", "source"), ("base", "donor")]:
                for failure in [OSError("disk full"), InterruptedError(), None]:
                    def interrupt(src, dst):
                        if dst.parent.name == folder:
                            dst.write_bytes(b"short")
                            if failure is not None:
                                raise failure
                            return dst
                        return copying(src, dst)
                    calls.clear()
                    with self.subTest(step=step, failure=failure), patch.object(shutil, "copyfile", interrupt):
                        with self.assertRaisesRegex(ValueError, ("argon" if folder == "source" else "iridium") + ": .*" + step):
                            rb.run(self.root, ["iridium"])
                    self.assertNotIn("iridium", calls)
                    calls.clear()
                    rb.run(self.root, ["iridium"])
                    self.assertEqual(calls, ["argon", "iridium"])
                    for slug in recipes:
                        self.assertTrue((families / slug / font).read_bytes() == original)

    def test_dependencies(self):
        import shutil
        shutil.copytree(ROOT / "pack", self.root / "pack")
        args = ["iridium", "barium", "argon"]
        with patch.object(rb, "rebuild") as build:
            rb.run(self.root, args)
            self.assertEqual([c.args[1] for c in build.call_args_list], ["argon", "iridium", "barium"])
            build.reset_mock()
            build.side_effect = ValueError("predecessor mismatch")
            with self.assertRaisesRegex(ValueError, "argon: predecessor mismatch"):
                rb.run(self.root, ["barium"])
            self.assertEqual([c.args[1] for c in build.call_args_list], ["argon"])
            build.side_effect = None
            build.reset_mock()
            rb.run(self.root, ["barium"])
            self.assertEqual([c.args[1] for c in build.call_args_list], ["argon", "barium"])

    def test_invalid_command_before_donor(self):
        import json
        import shutil
        shutil.copytree(ROOT / "pack", self.root / "pack")
        path = self.root / "pack/families.json"
        families = json.loads(path.read_text())
        barium = next(f for f in families["families"] if f["slug"] == "barium")
        with patch.object(rb, "rebuild") as recipe:
            for bad in [[None], [[]], [[False]], [["python3", "-I"]], [["python3", "-I", "/recipe.py", "iridium"]]]:
                barium["build"] = bad
                path.write_text(json.dumps(families))
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "barium: invalid"):
                    rb.run(self.root, ["barium"])
                recipe.assert_not_called()

    def test_truncated_container(self):
        for name in ["variable/Argon-Italic[wght].ttf", "woff2/Argon-Italic[wght].woff2"]:
            p = ROOT / "families/argon/fonts" / name
            from fontTools.ttLib import TTLibError
            with self.subTest(path=name), self.assertRaisesRegex((ValueError, TTLibError), "truncated|length"):
                with TTFont(p) as f, TTFont(io.BytesIO(p.read_bytes()[:-1])) as g:
                    list(rb.differences(f, g))

    def test_runtime_overlap(self):
        with self.assertRaisesRegex(ValueError, "runtime"):
            rb.check_mounts([Path("/usr")], Path("/usr/local/share/fixtures"))
        rb.check_mounts([Path("/usr")], Path("/usr-local/fixtures"))

    def test_comparison_interrupt(self):
        import signal
        self.fixture()
        def interrupt(*args, **kwargs):
            os.kill(os.getpid(), signal.SIGINT)
        work = self.root / "build/rebuild/molybdenum/fonts"
        work.mkdir(parents=True)
        (work / "a.psf").write_bytes(b"a")
        with patch.object(rb, "compare", interrupt):
            try:
                with self.assertRaisesRegex(ValueError, "molybdenum: .*compar.*cancel"):
                    rb.run(self.root, ["--compare-only", "molybdenum"])
            except KeyboardInterrupt:
                self.fail("lost comparison cancellation")
        rb.run(self.root, ["--compare-only", "molybdenum"])

    def test_invalid_graph(self):
        import json
        pack = self.root / "pack"
        pack.mkdir()
        families = json.loads((ROOT / "pack/families.json").read_text())
        bases = json.loads((ROOT / "pack/bases.json").read_text())
        (pack / "bases.json").write_text(json.dumps(bases))
        by_slug = {f["slug"]: f for f in families["families"]}
        with patch.object(rb, "rebuild") as recipe:
            for slug, after in [("argon", ["missing"]), ("argon", ["argon"]), ("argon", ["barium"]),
                                ("barium", ["argon", "argon"]), ("barium", "argon"), ("barium", [None]),
                                ("barium", []), ("barium", ["vanadium"])]:
                with self.subTest(slug=slug, after=after), patch.dict(by_slug[slug], after=after):
                    (pack / "families.json").write_text(json.dumps(families))
                    with self.assertRaisesRegex(ValueError, "after"):
                        rb.run(self.root, ["barium"])
            (pack / "families.json").write_text(json.dumps(families))
            bases["barium"].append(dict(self.item, name="Argon-Bold.ttf"))
            (pack / "bases.json").write_text(json.dumps(bases))
            with self.assertRaisesRegex(ValueError, "donor"):
                rb.run(self.root, ["barium"])
            recipe.assert_not_called()

    def test_open_ci(self):
        workflow = (ROOT / ".github/workflows/pack.yml").read_text()
        self.assertIn("python tests/rebuild_sans.py", workflow)
        self.assertIn("python tests/rebuild_serif.py", workflow)
        self.assertIn("delta: [11, 42]", workflow)
        self.assertIn("OPEN_LAYOUT_DELTA: ${{ matrix.delta }}", workflow)
        self.assertRegex(workflow, r"bubblewrap=[0-9]")

    def test_distinct_style_fixtures(self):
        from rebuild_sans import fixture, expected_changes
        items = fixture(11)["families"]["selenium-ui"]
        self.assertEqual(len({row["hhea"][2] for row in items.values()}), len(items))
        self.assertFalse(expected_changes("argon", "ttf/test.ttf: hhea\nttf/test.ttf: name"))

    def test_measured_launcher(self):
        import json
        import subprocess
        import shutil

        tools = self.root / "tools"
        tools.mkdir()
        for name in ["rebuild.py", "widths.py", "requirements-build.txt"]:
            shutil.copyfile(ROOT / "tools" / name, tools / name)
        import measure

        snapshots = self.root.parent / "snapshots"
        snapshots.mkdir(mode=0o700)
        # Substitute only the input inventory. Use the real snapshot verifier and reader.
        script = (ROOT / "tools/measure.py").read_text()
        script += f"""
def directory():
    return Path({str(snapshots)!r})

def collect():
    return json.loads((ROOT / "fixture").read_bytes())
"""
        (tools / "measure.py").write_text(script)

        def publish(width):
            raw = measure.encode({"families": {slug: {"fixture": {"upm": 1234567, "advance": width}} for slug in ["argon", "iridium"]}})
            (self.root / "fixture").write_bytes(raw)
            return measure.publish(snapshots, raw).stem

        first = publish(711)
        (self.root / "pack").mkdir()
        self.letters()
        home = self.root / "families/argon"
        (home / "source").mkdir(parents=True)
        (home / "fonts").mkdir()
        (home / "fonts/item.psf").write_bytes(b"verified")
        (home / "source/base.ttf").write_bytes(self.data)
        base = dict(self.item, address="families/argon/source/base.ttf")
        paired = []
        for kind in ("ttf", "woff2"):
            name = "Argon-Bold." + kind
            path = ROOT / "families/argon/fonts" / kind / name
            shutil.copyfile(path, home / "source" / name)
            shutil.copyfile(path, home / "fonts" / name)
            paired.append(dict(base, name=name, address="families/argon/source/" + name,
                               sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        (self.root / "pack/bases.json").write_text(json.dumps({"argon": [base, *paired]}))
        recipe = {"slug": "argon", "build": [["python3", "-I", "/recipe.py", "argon"]], **self.donor_layout()}
        (self.root / "pack/families.json").write_text(json.dumps({"families": [recipe]}))
        for name in ["snapshot.json", "licensed.ttf", "unrelated", "old"]:
            (self.root / name).write_text("private fixture")
        probe = f"""import sys, os, json, socket
from pathlib import Path
assert sys.version_info[:2] == (3, 13)
assert not os.getenv('IMPOSSIBLE_METRICS')
assert not os.getenv('PYTHONPATH')
assert not Path({str(self.root)!r}).exists()
assert not Path('build/old').exists()
assert not Path("source/base.ttf").exists()
for name in ["snapshot.json", "licensed.ttf", "unrelated", "old", "families/argon/fonts/item.psf"]:
    assert not (Path({str(self.root)!r}) / name).exists()
assert not Path({str(snapshots)!r}).exists()
assert not Path('/proc/1/root{self.root}').exists()
assert not any(n != 'lo' for _, n in socket.if_nameindex())
record = json.load(sys.stdin)["fixture"]
assert record["upm"] == 1234 * 1000 + 567
for name in ("Argon-Bold.ttf", "Argon-Bold.woff2"):
    (Path("fonts") / name).write_bytes((Path("base") / name).read_bytes())
Path('fonts/item.psf').write_bytes(Path('base/base.ttf').read_bytes() + record["advance"].to_bytes(2))
"""
        source = tools / "sans.py"
        (home / "source/probe.py").write_text("# open source")
        source.write_text(probe)
        fake = self.root / "uv"
        fake.write_text("#!/bin/sh\nexit 41\n")
        fake.chmod(0o755)
        shutil.copy2(fake, self.root / "python3")
        env = dict(os.environ, PYTHONHOME=str(self.root), PYTHONPATH=str(self.root),
                   IMPOSSIBLE_METRICS=first, UV_PROJECT=str(self.root), UV_PYTHON="3.6",
                   UV_CONSTRAINT="missing", PATH=str(self.root) + ":" + os.environ["PATH"])
        staged = self.root / "build/rebuild/argon"
        (staged / "build").mkdir(parents=True)
        (staged / "build/old").touch()

        import fcntl
        import stat

        documented = (ROOT / "docs/rebuild.md").read_text().split("~~~sh\n")[1].splitlines()[0]
        launcher = documented.split("tools/rebuild.py")[0] + "tools/rebuild.py"
        retained = {}

        def inventory(path):
            info = path.lstat()
            yield path, info
            if stat.S_ISDIR(info.st_mode):
                if not info.st_mode & 0o444 or not info.st_mode & 0o111:
                    raise PermissionError(f"cannot inspect directory {path.name}")
                with os.scandir(path) as entries:
                    for entry in entries:
                        yield from inventory(Path(entry.path))

        def inspect_tree():
            result = {}
            for p, info in inventory(self.root.parent):
                payload = None
                if stat.S_ISREG(info.st_mode):
                    if p in retained:
                        handle = retained[p]
                        self.assertTrue(os.path.samestat(info, os.fstat(handle.fileno())))
                        payload = os.pread(handle.fileno(), info.st_size, 0)
                        self.assertEqual(len(payload), info.st_size)
                    elif not info.st_mode & 0o444:
                        self.fail(f"cannot inspect surviving file {p.name}")
                    else:
                        payload = p.read_bytes()
                    if p.is_relative_to(staged.parent):
                        self.assertNotIn(b"1234567", payload)
                        self.assertNotIn(env["IMPOSSIBLE_METRICS"].encode(), payload)
                elif stat.S_ISLNK(info.st_mode):
                    payload = p.readlink()
                result[p.relative_to(self.root.parent)] = (info.st_mode, info.st_ino, info.st_nlink,
                                                         info.st_mtime_ns, info.st_ctime_ns, payload)
            return result

        with patch("os.scandir", side_effect=OSError(5, "inventory error")):
            with self.assertRaisesRegex(OSError, "inventory error"):
                inspect_tree()
        restricted = staged / "build/restricted"
        restricted.mkdir()
        survivor = restricted / "measurement"
        survivor.write_bytes(b"1234567")
        restricted.chmod(0)
        try:
            with self.assertRaisesRegex(PermissionError, "restricted"):
                inspect_tree()
        finally:
            restricted.chmod(0o700)
        with self.assertRaises(AssertionError):
            inspect_tree()
        survivor.unlink()
        restricted.rmdir()

        def invoke(args, code, expected):
            checking = args[0] == "--compare-only"
            if checking:
                before = inspect_tree()
            result = subprocess.run(["/bin/sh", "-c", launcher + ' "$@"', "rebuild", *args],
                                    cwd=self.root, env=env, capture_output=True)
            self.assertEqual(result.returncode, code, result.stderr[:500])
            self.assertIn(expected, result.stdout + result.stderr)
            for content in (result.stdout, result.stderr):
                self.assertNotIn(b"1234567", content)
                self.assertNotIn(env["IMPOSSIBLE_METRICS"].encode(), content)
            after = inspect_tree()
            if checking:
                self.assertTrue(before == after, "comparison modified the fixture")
        reference = home / "fonts/item.psf"
        reference.write_bytes(self.data + (711).to_bytes(2))
        invoke(["argon"], 0, b"argon: equal")
        second = publish(843)
        invoke(["argon"], 1, b"stale snapshot")
        env["IMPOSSIBLE_METRICS"] = second
        invoke(["argon"], 1, b"item.psf: bytes differ")
        reference.write_bytes(self.data + (843).to_bytes(2))
        invoke(["argon"], 0, b"argon: equal")
        output = staged / "fonts/item.psf"
        check = ["--compare-only", "argon"]
        extra = output.with_name("extra.psf")
        extra.touch()
        invoke(check, 1, b"extra.psf: unexpected output")
        extra.unlink()
        invoke(check, 0, b"argon: equal")
        output.unlink()
        invoke(check, 1, b"item.psf: missing output")
        output.write_bytes(reference.read_bytes())
        invoke(check, 0, b"argon: equal")
        with output.open("rb") as handle:
            output.chmod(0)
            with self.assertRaisesRegex(AssertionError, "cannot inspect surviving file item.psf"):
                inspect_tree()
            retained[output] = handle
            invoke(check, 1, b"unreadable")
            output.chmod(0o644)
            del retained[output]
        invoke(check, 0, b"argon: equal")
        link = staged / "base/link"
        link.symlink_to(reference)
        invoke(check, 1, b"unsafe entry")
        link.unlink()
        invoke(check, 0, b"argon: equal")
        with (self.root / "build/rebuild.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            invoke(check, 1, b"another rebuild holds build/rebuild.lock")
        invoke(check, 0, b"argon: equal")
        invoke(["--compare-only", "unknown"], 1, b"unknown family")
        invoke(check, 0, b"argon: equal")
        output.write_bytes(b"broken")
        invoke(check, 1, b"item.psf: bytes differ")
        output.write_bytes(reference.read_bytes())
        invoke(check, 0, b"argon: equal")
        source.write_text("import json,sys\nraise RuntimeError(json.load(sys.stdin))")
        invoke(["argon"], 1, b"argon")
        source.write_text(probe)
        invoke(["argon"], 0, b"argon: equal")
        invoke(["--compare-only", "argon"], 0, b"argon: equal")

        # Exercise the final-copy path in the real isolated driver. The fixture
        # generator uses a released open font instead of running a full build.
        shutil.copyfile(ROOT / "tools/sans.py", tools / "sans.py")
        dependent = {"slug": "iridium", "after": ["argon"], "build": [["python3", "-I", "/recipe.py", "iridium"]]}
        dependent.update(self.donor_layout())
        for item in paired:
            (home / "fonts" / item["name"]).unlink()
        (self.root / "pack/families.json").write_text(json.dumps({"families": [dependent, recipe]}))
        reference.unlink()
        font = ROOT / "families/argon/fonts/ttf/Argon-Bold.ttf"
        for folder, suffix in (("ttf", ".ttf"), ("woff2", ".woff2")):
            target = home / "fonts" / folder / (font.stem + suffix)
            target.parent.mkdir()
            shutil.copyfile(font.parent.parent / folder / target.name, target)
        shutil.copyfile(font, home / "source/base.ttf")
        base["sha256"] = hashlib.sha256(font.read_bytes()).hexdigest()
        (self.root / "pack/bases.json").write_text(json.dumps({"argon": [base], "iridium": [dict(base, address="families/iridium/source/base.ttf")]}))
        other = self.root / "families/iridium"
        shutil.copytree(home / "fonts", other / "fonts")
        (other / "source").mkdir()
        shutil.copyfile(font, other / "source/base.ttf")
        (other / "source/build_iridium.py").write_text("""from pathlib import Path
import shutil
Path("build/ttf").mkdir()
shutil.copyfile("base/Argon-Bold.ttf", "build/ttf/Argon-Bold.ttf")
""")
        (home / "source/build_argon.py").write_text("pass")
        finish = home / "source/build_argon_1100.py"
        prepare = """from pathlib import Path
import os, shutil, signal
Path('build/ttf').mkdir()
shutil.copyfile('base/base.ttf', 'build/ttf/Argon-Bold.ttf')
"""
        for fault in ["raise OSError('full')", "os.kill(os.getpid(), signal.SIGTERM)", "return dst"]:
            finish.write_text(prepare + f"""
def fail(src, dst):
    Path(dst).write_bytes(b'partial')
    {fault}
shutil.copyfile = fail
""")
            invoke(["iridium"], 1, b"argon: desktop transfer")
            self.assertTrue((home / "fonts/ttf" / font.name).read_bytes() == font.read_bytes())
            self.assertEqual((staged / "fonts/ttf" / font.name).read_bytes(), b"partial")
            finish.write_text(prepare)
            invoke(["iridium"], 0, b"argon: equal\niridium: equal")
            self.assertTrue((staged.parent / "iridium/base/Argon-Bold.ttf").read_bytes() == font.read_bytes())

        desktop = staged / "fonts/ttf/Argon-Bold.ttf"
        full = desktop.read_bytes()
        desktop.write_bytes(full[:-1])
        invoke(check, 1, b"Argon-Bold.ttf: invalid font: truncated")
        desktop.write_bytes(full)
        invoke(check, 0, b"argon: equal")
        desktop.write_bytes(b"broken")
        invoke(check, 1, b"Argon-Bold.ttf: invalid font")
        desktop.write_bytes(full)
        invoke(check, 0, b"argon: equal")

    def test_compare_only(self):
        import fcntl
        self.fixture()
        work = self.root / "build/rebuild/molybdenum/fonts"
        work.mkdir(parents=True)
        output = work / "a.psf"
        args = ["--compare-only", "molybdenum"]

        def refuse(reason):
            with self.assertRaisesRegex(ValueError, reason):
                rb.run(self.root, args)

        refuse("missing")
        output.write_bytes(b"")
        refuse("bytes differ")
        self.assertEqual(output.read_bytes(), b"")
        output.write_bytes(b"a")
        outside_fonts = work.parent / "base"
        outside_fonts.symlink_to(self.root)
        refuse("unsafe")
        outside_fonts.unlink()
        other = work / "extra"
        other.touch()
        refuse("unexpected")
        other.unlink()
        other.symlink_to(output)
        refuse("unsafe")
        other.unlink()
        output.chmod(0)
        refuse("unreadable|Permission denied")
        output.chmod(0o600)
        with (self.root / "build/rebuild.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            refuse("another rebuild")
        rb.run(self.root, args)
        self.assertEqual(output.read_bytes(), b"a")

    def test_iodine_cells(self):
        with TTFont(ROOT / "system/Iodine-Regular.ttf") as font:
            em = font["head"].unitsPerEm
            cmap = font.getBestCmap()
            with (ROOT / "families/iodine/docs/codepoints.csv").open(newline="") as stream:
                expected = {int(row["codepoint"], 16): row["iodine_glyph"]
                            for row in csv.DictReader(stream) if row["iodine_glyph"]}
            with TTFont(ROOT / "tests/fixtures/symbols/Iodine-Regular.ttf") as old:
                self.assertEqual(len(old.getBestCmap()) - 2, 1017)
            aliases = json.loads((ROOT / "families/iodine/source/sdk/icons/legacy-aliases.json").read_text())
            approvals = json.loads((ROOT / "families/iodine/source/approvals.json").read_text())
            expected.update({int(cp[2:], 16): "sdk." + name for cp, name in aliases.items()
                             if approvals[name]["verdict"] == "approve"})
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

    def test_greek_donor(self):
        _, bases = rb.catalogue(ROOT)
        donor, = [item for item in bases["selenium-ui"] if item["name"].startswith("NotoSans")]
        self.assertIn(donor, bases["tungsten-dings"])
        sample = b"public donor fixture"
        item = dict(donor, sha256=hashlib.sha256(sample).hexdigest())
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            dest = cache / item["sha256"]
            with patch.object(rb, "urlopen", side_effect=FileNotFoundError("offline")), self.assertRaises(FileNotFoundError):
                rb.base(cache, item, ROOT)
            self.assertFalse(dest.exists())
            dest.symlink_to(cache / "absent")
            with self.assertRaisesRegex(ValueError, "unsafe entry"):
                rb.base(cache, item, ROOT)
            dest.unlink()
            os.mkfifo(dest)
            with self.assertRaisesRegex(ValueError, "unsafe entry"):
                rb.base(cache, item, ROOT)
            dest.unlink()
            dest.write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "wrong sha256"):
                rb.base(cache, item, ROOT)
            dest.unlink()
            with patch.object(rb, "urlopen", return_value=io.BytesIO(sample)):
                self.assertEqual(rb.base(cache, item, ROOT).read_bytes(), sample)
            self.assertEqual(rb.base(cache, item, ROOT), dest)

    def test_inventory(self):
        recipes, bases = rb.catalogue(ROOT)
        self.assertEqual(len(recipes), 35)
        self.assertEqual(set(bases), set(recipes))
        self.assertEqual([k for k, v in bases.items() if not v], ["molybdenum", "argon-rounded"])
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
            "selenium-ui": {"selawik.glyphs", "NotoSans[wdth,wght].ttf", "SourceSans3[wght].ttf", "SourceSans3-Italic[wght].ttf"},
            "thallium": {"DejaVuSans.ttf"} | {"DejaVuSansCondensed" + s + ".ttf" for s in ("", "-Bold", "-Oblique", "-BoldOblique")},
            "neon": {"NotoEmoji[wght].ttf", "NotoColorEmoji.ttf", "Noto-COLRv1.ttf"},
            "neodymium": {
                "NotoSansCJK-" + s + ".ttc"
                for s in ("Light", "Regular", "Bold", "VF.otf")
            }
            | {"NotoSans" + r + "-VF.otf" for r in ["HK", "JP", "KR", "SC", "TC"]},
            "manganese-math": {"STIXTwoMath_400Regular.ttf"},
            "lutetium-mono": {"DejaVuSans.ttf"} | {
                "DejaVuSansMono" + style + ".ttf" for style in ("", "-Bold", "-Oblique", "-BoldOblique")
            },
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
        for slug in ("calcium", "germanium"):
            expected[slug].update({"SourceSerif4[opsz,wght].ttf", "SourceSerif4-Italic[opsz,wght].ttf"})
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
            self.assertEqual([p.name for p in self.root.iterdir()], ["tests"])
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

    def test_slow_machine(self):
        """A recipe that waits 50 minutes for its turn on a busy machine may finish. One without an end is stopped."""
        for minutes, stopped in ((50, False), (61, True)):
            clock = iter([0, *[minutes * 60] * 99])
            with self.subTest(minutes=minutes), patch.object(rb.time, "monotonic", lambda: next(clock)):
                with self.assertRaisesRegex(ValueError, "timed out") if stopped else nullcontext():
                    rb.command([sys.executable, "-I", "-c", ""], ROOT)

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
                except (FileNotFoundError, ProcessLookupError):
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
        recipes = rb.Recipes()
        recipes.update(molybdenum=[script], second=[script])
        recipes.after = {slug: [] for slug in recipes}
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

    def test_direct_rebuild_without_cache(self):
        recipes = self.fixture()
        self.assertFalse((self.root / "build").exists())
        with patch.object(rb, "urlopen", return_value=io.BytesIO(self.data)):
            rb.rebuild(self.root, "second", recipes["second"], [self.item])
        self.assertEqual((self.root / "build/bases" / self.item["sha256"]).read_bytes(), self.data)
        self.assertEqual((self.root / "build/rebuild/second/fonts/a.psf").read_bytes(), b"a")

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

            def contend(*args, original=original, **kwargs):
                with self.assertRaisesRegex(ValueError, "lock"):
                    rb.run(self.root, ["second"])
                return original(*args, **kwargs)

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

    def test_a_busy_server_is_asked_again(self):
        """GitHub answers 429 when too many jobs fetch at once. A few waits are allowed, and another error ends at once."""
        def busy(code, **headers):
            return HTTPError(self.item["address"], code, "busy", headers, io.BytesIO())

        for answers, waited in (([busy(429), busy(503), io.BytesIO(self.data)], [5, 20]),
                                ([busy(429, **{"Retry-After": "30"}), io.BytesIO(self.data)], [30]),
                                ([busy(429, **{"Retry-After": "99999"}), io.BytesIO(self.data)], [120]),
                                ([busy(429, **{"Retry-After": "Thu, 24 Dec 2026"}), io.BytesIO(self.data)], [5]),
                                ([busy(429) for _ in range(9)], [5, 20, 60]), ([busy(404)], [])):
            with (self.subTest(waited=waited), patch.object(rb.OPENER, "open", side_effect=answers) as opened,
                  patch.object(rb.time, "sleep") as sleep):
                if isinstance(answers[-1], HTTPError):
                    with self.assertRaises(HTTPError):
                        rb.urlopen(self.item["address"], 30)
                else:
                    self.assertEqual(rb.urlopen(self.item["address"], 30).read(), self.data)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], waited)
                self.assertEqual(opened.call_count, len(waited) + 1)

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
