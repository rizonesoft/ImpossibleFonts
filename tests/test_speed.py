"""The budgets of size, work and time hold for the published fonts, and each planted fault breaks its own."""
import contextlib
import collections
import io
import json
import math
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fontTools import unicodedata
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTCollection, TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import rebuild
import speed

RECORD = json.loads((ROOT / speed.BUDGET).read_bytes())
SAMPLE = ROOT / "system/Iridium-Regular.ttf"


def heavy_glyph(font, name, count=30000):
    """A valid zigzag with as many points as asked for."""
    glyph = Glyph()
    glyph.numberOfContours = 1
    glyph.coordinates = GlyphCoordinates([(i % 1000, i // 60) for i in range(count)])
    glyph.flags = bytearray([1] * count)
    glyph.endPtsOfContours = [count - 1]
    glyph.program = ttProgram.Program()
    glyph.program.fromBytecode(b"")
    font["glyf"][name] = glyph


def many_lookups(font, count=2000):
    """Each lookup moves the letters A to Z by one unit more. HarfBuzz ignores a table with much longer lists."""
    letters = " ".join(font.getBestCmap()[c] for c in range(ord("A"), ord("Z") + 1))
    rules = "".join(f"lookup k{i} {{ pos @l <0 0 1 0>; }} k{i};" for i in range(count))
    addOpenTypeFeaturesFromString(font, f"@l = [{letters}]; feature kern {{ {rules} }} kern;", tables=["GPOS"])


class Speed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def saved(self, font, name="Faulty.ttf"):
        path = self.tmp / name
        font.save(path)
        return [path]

    def test_published_fonts(self):
        result = subprocess.run([sys.executable, "tools/speed.py", "check"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, "speed: every family is within its budget\n", ""))

    def checkout(self, *slugs):
        """A small checkout with the real files of some families, their own catalogue and their own budget."""
        root = self.tmp / "checkout"
        for name in ("pack/families.json", "system/manifest.json"):
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            record = json.loads((ROOT / name).read_bytes())
            for key in record.keys() & {"families", "fonts"}:
                record[key] = [item for item in record[key] if item["slug"] in slugs]
            (root / name).write_text(json.dumps(record))
            for font in record.get("fonts", ()):
                shutil.copyfile(ROOT / "system" / font["file"], root / "system" / font["file"])
        for slug in slugs:
            shutil.copytree(ROOT / "families" / slug / "fonts", root / "families" / slug / "fonts")
        budget = root / speed.BUDGET
        budget.parent.mkdir(parents=True)
        budget.write_text(json.dumps({"families": {slug: RECORD["families"][slug] for slug in slugs}}))
        patcher = patch.object(speed, "ROOT", root)
        patcher.start()
        self.addCleanup(patcher.stop)
        return root, budget

    def test_measurement_is_a_budget(self):
        """What the command prints is what the check reads, and a font holds its own measurement."""
        _, budget = self.checkout("iridium", "bismuth")
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(speed.main(["measure"]), 0)
        budget.write_text(printed.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(speed.main(["check"]), 0)
        record = json.loads(printed.getvalue())
        record["families"]["iridium"].update(glyphs=1, points=1)
        budget.write_text(json.dumps(record))
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(speed.main(["check"]), 1)
        self.assertRegex(said.getvalue(), r"^iridium: glyphs \d+ is over 2\niridium: points \d+ is over 2\nspeed: 2 over")

    def test_every_script_is_shaped(self):
        for slug, (installed, _) in speed.files(ROOT).items():
            for path in installed:
                if path.suffix == ".fon":
                    continue
                data, fonts = speed.faces(path)
                for index, font in enumerate(fonts):
                    with self.subTest(font=path.name, face=index):
                        self.shaped(slug, data, index, font)

    def shaped(self, slug, data, index, font):
        cmap = speed.mapped(font)
        samples = speed.texts(cmap)
        # Counted anew from the character data: marks and letters of a script.
        count = collections.Counter(unicodedata.script(chr(cp)) for cp in cmap if unicodedata.category(chr(cp))[0] in "LMNPS")
        wanted = {k for k, n in count.items() if n >= 20 and k not in ("Zyyy", "Zinh", "Zzzz")}
        self.assertEqual({k for k in samples if k != "Zyyy"}, wanted)
        self.assertTrue(samples)
        self.assertTrue(all(len(t) == speed.LETTERS and {ord(c) for c in t} <= cmap.keys() for t in samples.values()))
        if slug in ("argon", "calcium", "terbium"):
            self.assertLessEqual({"Latn", "Grek", "Cyrl"}, samples.keys())
        if "GPOS" in font and any(r.FeatureTag == "kern" for r in font["GPOS"].table.FeatureList.FeatureRecord):
            face = speed.hb.Font(speed.hb.Face(data, index))

            def width(script, on):
                shaped = speed.shape(face, script, samples[script], {"kern": on})
                return sum(p.x_advance for p in shaped.glyph_positions)

            self.assertTrue(any(width(k, True) != width(k, False) for k in samples))

    def test_damaged_budget(self):
        root, path = self.checkout("iridium", "molybdenum")
        good = path.read_text()
        speed.budget(root, speed.files(root))

        def changed(edit):
            record = json.loads(good)
            edit(record["families"])
            return json.dumps(record)

        faults = [changed(lambda f: f.pop("iridium")), changed(lambda f: f.update(other=f["iridium"])),
                  changed(lambda f: f["iridium"].pop("load")), changed(lambda f: f["iridium"].update(more=1)),
                  changed(lambda f: f["iridium"]["files"].pop()), changed(lambda f: f["iridium"].pop("files")),
                  good.replace('"glyphs"', '"glyphs": 1, "glyphs"', 1), good[:-9], "[]", "{}"]
        faults += [changed(lambda f, v=v: f["iridium"].update(glyphs=v)) for v in (True, -1, 1.5, "9", None)]
        faults += [changed(lambda f, v=v: f["iridium"].update(load=v)) for v in (True, -1, 0, math.inf, math.nan, "9", None)]
        for text in faults:
            path.write_text(text)
            self.refused()
        intact = self.tmp / "intact.json"
        intact.write_text(good)
        path.unlink()
        self.refused()
        path.symlink_to(intact)
        self.refused("unsafe")
        path.unlink()
        path.write_text(good)
        for name in ("tests/fixtures", "families/iridium", "system", "pack"):  # A linked folder with intact files.
            with self.subTest(linked=name):
                (root / name).rename(self.tmp / "moved")
                (root / name).symlink_to(self.tmp / "moved")
                self.refused("unsafe")
                (root / name).unlink()
                (self.tmp / "moved").rename(root / name)
        speed.budget(root, speed.files(root))

    def refused(self, why="."):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(speed.main(["check"]), 2)
        self.assertEqual(out.getvalue(), "")
        self.assertRegex(err.getvalue(), rf"\Aspeed: cannot measure: .*{why}.*\n\Z")

    def test_damaged_font(self):
        root, _ = self.checkout("bismuth", "molybdenum")
        web = "families/molybdenum/fonts/woff2/Molybdenum-Regular.woff2"
        for name in ("system/Bismuth8x8-Regular.ttf", "system/Bismuth.fon", "system/Molybdenum-Regular.ttf", web):
            path = root / name
            good = path.read_bytes()
            (self.tmp / "intact").write_bytes(good)
            with self.subTest(font=name):
                path.unlink()
                self.refused("exactly")
                path.symlink_to(self.tmp / "intact")
                self.refused("unsafe")
                path.unlink()
                for bad in (good[:len(good) // 2], bytes(len(good)), b""):
                    path.write_bytes(bad)
                    self.refused()
                path.write_bytes(good)
        shutil.copyfile(SAMPLE, root / "system/Another.ttf")
        self.refused("exactly")

    def test_bitmap_font_of_old_windows(self):
        """The one installed file without tables counts its bytes and glyphs, and loads at its own size."""
        path = ROOT / "system/Bismuth.fon"
        self.assertIn(path, speed.files(ROOT)["bismuth"][0])
        found = speed.counted([path], [])
        self.assertEqual((found["installed_bytes"], found["lookups"], found["points"]), (path.stat().st_size, 0, 0))
        self.assertEqual(found["glyphs"], 257)  # 256 characters and the empty glyph that FreeType puts first.
        prepared = speed.jobs([path])
        self.assertGreater(len(prepared), 1)
        for job in prepared:
            self.assertEqual(job.keys(), {"load"})
            job["load"]()

    def test_each_count(self):
        def padded(font):
            font["zzzz"] = DefaultTable("zzzz")
            font["zzzz"].data = bytes(SAMPLE.stat().st_size // 5)

        def glyphs(font):
            for i in range(200):
                font["glyf"][f"extra{i}"] = Glyph()
                font["hmtx"][f"extra{i}"] = (500, 0)

        def lookups(font):
            font["GPOS"].table.LookupList.Lookup *= 2

        def instructions(font):
            font["prep"] = newTable("prep")
            font["prep"].program = ttProgram.Program()
            font["prep"].program.fromBytecode(b"\x00" * 60000)

        released = speed.counted([SAMPLE], [])
        for key, plant in (("installed_bytes", padded), ("glyphs", glyphs), ("lookups", lookups),
                           ("points", lambda f: heavy_glyph(f, "A")), ("instructions", instructions)):
            font = TTFont(SAMPLE)
            plant(font)
            found = speed.counted(self.saved(font), [])
            with self.subTest(value=key):
                self.assertEqual([line.split()[1] for line in speed.over("demo", found, {**found, key: released[key]})], [key])
        released, font = speed.files(ROOT)["iridium"][1][:1], TTFont(SAMPLE)
        font["zzzz"] = DefaultTable("zzzz")
        font["zzzz"].data = random.Random(0).randbytes(released[0].stat().st_size // 2)
        font.flavor = "woff2"
        allowed = {**speed.counted([SAMPLE], released), "load": 1e9, "layout": 1e9}
        self.assertEqual(speed.judge("demo", [SAMPLE], released, allowed), [])
        problems = speed.judge("demo", [SAMPLE], self.saved(font, "Large.woff2"), allowed)
        self.assertEqual([line.split()[1] for line in problems], ["web_bytes"])

    def test_last_face_of_a_collection(self):
        faulty = TTFont(SAMPLE)
        heavy_glyph(faulty, "A")
        collection = TTCollection()
        collection.fonts = [TTFont(SAMPLE), TTFont(SAMPLE), faulty]
        path = self.tmp / "Three.ttc"
        collection.save(path)
        self.assertGreaterEqual(speed.counted([path], [])["points"], 30000)
        self.assertEqual(len(speed.jobs([path])), 3)

    def test_first_lookup(self):
        font = TTFont(ROOT / "system/Molybdenum-Regular.ttf")
        self.assertEqual(RECORD["families"]["molybdenum"]["lookups"], 0)
        first, second = font.getGlyphOrder()[1:3]
        addOpenTypeFeaturesFromString(font, f"feature liga {{ sub {first} by {second}; }} liga;")
        found = speed.counted(self.saved(font), [])
        self.assertIn("demo: lookups 1 is over 0", speed.over("demo", found, RECORD["families"]["molybdenum"]))

    def test_limits(self):
        allowed = {"glyphs": 11, "lookups": 0, "load": 3.0}
        self.assertEqual(speed.over("demo", {"glyphs": 13, "lookups": 0, "load": 6.5}, allowed), [])
        self.assertEqual(len(speed.over("demo", {"glyphs": 14, "lookups": 1, "load": 6.51}, allowed)), 3)

    def test_slow_fonts(self):
        """Each font keeps its own counts as the budget, so the time alone can refuse it."""
        def points(font):
            for code in sorted(font.getBestCmap())[:13]:
                heavy_glyph(font, font.getBestCmap()[code], 9000)

        def width(path):
            font = speed.hb.Font(speed.hb.Face(path.read_bytes()))
            return speed.shape(font, "Latn", "H").glyph_positions[0].x_advance

        font = TTFont(SAMPLE)
        many_lookups(font)
        self.assertEqual(width(self.saved(font)[0]), width(SAMPLE) + 2000)
        usual = speed.slowest(speed.jobs([SAMPLE]))
        for key, plant in (("load", points), ("layout", many_lookups)):
            font = TTFont(SAMPLE)
            plant(font)
            path = self.saved(font)
            problems = speed.judge("demo", path, [], {**speed.counted(path, []), "load": 1e9, "layout": 1e9, key: usual[key]})
            with self.subTest(time=key):
                self.assertEqual([line.split()[1] for line in problems], [key])

    def test_rounds(self):
        """One or two slow rounds are the computer's. Three are the font's."""
        allowed = {**speed.counted([SAMPLE], []), "load": 1.0, "layout": 1.0}
        for slow, verdict in ((0, []), (1, []), (2, []), (3, ["load"])):
            calls = iter([1.0, 9.0, 1.0, 1.0] * slow + [1.0] * 12)
            problems = speed.judge("demo", [SAMPLE], [], allowed, lambda work: next(calls))
            self.assertEqual([line.split()[1] for line in problems], verdict)
        clock = iter([0, 5, 10, 11, 20, 28, 30, 33, 40, 44, 50, 57, 60, 66])
        with patch.object(speed.time, "process_time", lambda: next(clock)):
            self.assertEqual(speed.least(lambda: None), 1)


class BuildTimes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "tests/fixtures").mkdir(parents=True)
        (self.root / "tests/fixtures/speed.json").write_text('{"builds": {"one": 10, "two": 30}}')

    def times(self, spent, whole=True):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            slow = rebuild.build_times(self.root, spent, 0.5, whole=whole)
        return slow, said.getvalue()

    def test_limits(self):
        self.assertEqual(self.times({"one": 10, "two": 20})[0], [])
        self.assertEqual(self.times({"one": 10.1, "two": 5})[0], ["one"])
        # Each family is within double its time, and all of them together are over half more.
        self.assertEqual(self.times({"one": 9, "two": 22})[0], ["all families"])
        self.assertEqual(self.times({"one": 9, "two": 22}, whole=False)[0], [])
        # A family that nobody measured, and a record that is gone, are no way round the limit.
        self.assertEqual(self.times({"one": 1, "other": 99}, whole=False),
                         (["other"], "one: build time 2.0 of 20.0\nother: build time 198.0 without a budget\n"))
        self.assertEqual(self.times({"one": 4, "other": 5})[0], ["other", "all families"])
        (self.root / "tests/fixtures/speed.json").unlink()
        self.assertEqual(self.times({"one": 1}, whole=False)[0], ["one"])

    def run_batch(self, build, args=("one", "two")):
        recipes = rebuild.Recipes()
        recipes.update({slug: [["true"]] for slug in ("one", "two")})
        recipes.after = {"one": [], "two": []}
        with patch.object(rebuild, "catalogue", return_value=(recipes, {"one": [], "two": []})), patch.object(rebuild, "rebuild", build), \
                patch.object(rebuild, "yardstick", return_value=0.001), contextlib.redirect_stdout(io.StringIO()):
            rebuild.run(self.root, list(args))

    def test_slow_recipe(self):
        built = []

        def slow(root, slug, *_):
            built.append(slug)
            if slug == "one":  # A child process works, as a recipe does.
                subprocess.run([sys.executable, "-c", "sum(range(10**7))"], check=True)

        with self.assertRaisesRegex(ValueError, "over the build time: one$"):
            self.run_batch(slow)
        self.assertEqual(built, ["one", "two"])

        def wrong(root, slug, *_):
            slow(root, slug)
            if slug == "two":
                raise ValueError("outline differs")

        with self.assertRaisesRegex(ValueError, "two: outline differs"):
            self.run_batch(wrong)

    def test_every_family_has_a_budget(self):
        self.assertEqual(RECORD["builds"].keys(), RECORD["families"].keys())
        self.assertTrue(all(speed.number(v, False) for v in RECORD["builds"].values()))
        self.assertAlmostEqual(RECORD["all_builds"], sum(RECORD["builds"].values()), places=1)


class Workflow(unittest.TestCase):
    def problems(self, text):
        found = []
        jobs = yaml.safe_load(text)["jobs"]
        if jobs.keys() != RECORD["jobs"].keys():
            found.append("the recorded jobs are not those of the workflow")
        for name, job in jobs.items():
            matrix = job.get("strategy", {}).get("matrix", {})
            parts = {f"{name} ({value})" for values in matrix.values() for value in values} or {name}
            record = RECORD["jobs"].get(name, {})
            if name in RECORD["jobs"] and record.keys() != parts:
                found.append(f"{name}: a part without a record")
            allowed, longest = job.get("timeout-minutes"), max((part["minutes"] for part in record.values()), default=0)
            if type(allowed) is not int or not longest < allowed <= math.ceil(2 * longest / 5) * 5:
                found.append(name)
        return found

    def test_time_limit_of_each_job(self):
        text = (ROOT / ".github/workflows/pack.yml").read_text()
        self.assertEqual(self.problems(text), [])
        for name, job in yaml.safe_load(text)["jobs"].items():
            line = f"timeout-minutes: {job['timeout-minutes']}"
            place = re.search(rf"^  {name}:\n(?:    .*\n|\n)*?    {line}\n", text, re.M)
            for other in ("", "    timeout-minutes: 360\n", "    timeout-minutes: 0\n", "    timeout-minutes: true\n"):
                damaged = text[:place.start()] + place[0].replace(f"    {line}\n", other) + text[place.end():]
                self.assertEqual(self.problems(damaged), [name])
        self.assertEqual(self.problems(text.replace("shard: [0, 1, 2, 3, 4, 5]", "shard: [0, 1, 2, 3, 4, 5, 6]")),
                         ["quality: a part without a record"])
        # Each record is the longest of the last ten green runs, and names its run.
        self.assertEqual(len(set(RECORD["job_runs"])), 10)
        self.assertLessEqual({part["run"] for job in RECORD["jobs"].values() for part in job.values()}, set(RECORD["job_runs"]))
        self.assertTrue(self.problems(text + "\n  another:\n    timeout-minutes: 5\n"))


if __name__ == "__main__":
    unittest.main()
