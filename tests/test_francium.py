"""Francium Book compared with the pack released at e2df789."""
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
HOME = ROOT / "families/francium"
STYLES = ("Book", "Medium", "Demi", "Heavy", "Medium Cond", "Demi Cond")
RELEASES = {"nickel": ("8551e2c9def1c0af20b71482cb2640a878339730", "45028dfbe943438c0cc61972036fa4ba9cac28b6"),
            "serif": ("b32a5da04c4544e8f286d1f215efb3ceb7a6559d", "8dcc2bdc6df826ba95225f7c86efcef52e94270b"),
            "cesium": ("c260456ece9ccf7113a2e753d846d0ac16a9003f", "8566ffe181d36df5afef758756e63fc7a16425d8"),
            "display": ("61cf14b860d38899ea4bab78914fc1453fda1610", "694988f295aaa7601e5669ee13d8ba1e7fa21726"),
            "limits": ("ac78465f6e7ec19c49272dba60899d493998b3b8", "abe1d2343dd69ef59283e8be192758b5457766a3")}
# Commit 75f63fd changed files and left the record of limits as it was. The two commits that put it right have no true prior,
# so no amendment can start there. Commit 2c3ed71 did the same with docs/rebuild.md, and b04ae88 put it right. So did c004e29, and 7b0c2d8 put it right. Since then
# scripts/records.py refuses such a commit. Every other commit must replay, and test_the_records_of_today keeps it possible.
WITHOUT_PRIOR = {("limits", "6053ef40788f64e4db65c7c13954b83b48e932df"), ("limits", "1ed945ffb3f0b5c678f82fa721b30efacfea594b"),
                 *((name, "b04ae88f3705e7acf2446db2690dd659860a513b") for name in ("nickel", "serif", "display")),
                 *((name, "7b0c2d8ffddb911cd56a2c3a4c1c0c3aea8720ae") for name in ("nickel", "serif", "display"))}
BEFORE_GREEK = "8551e2c9def1c0af20b71482cb2640a878339730"


def registered(path):
    if path.suffix == ".reg":
        rows = re.findall(r'^"(Franklin Gothic [^"]+)"="([^"]+)"$', path.read_text(), re.M)
    else:
        rows = [(a.findtext("family"), a.findtext("accept/family"))
                for a in ElementTree.parse(path).findall("alias")
                if a.findtext("family", "").startswith("Franklin Gothic ")]
    return sorted(rows)


class Substitutions(unittest.TestCase):
    def test_rules(self):
        expected = sorted(("Franklin Gothic " + style, "Francium " + style) for style in STYLES)
        for path in (ROOT / "substitution/impossible-os-font-substitutes.reg",
                     ROOT / "system/impossible-os-font-substitutes.reg",
                     HOME / "substitution/francium-font-substitutes.reg",
                     ROOT / "substitution/45-impossible-os-fonts.conf",
                     HOME / "substitution/46-impossible-os-francium.conf"):
            with self.subTest(path=path):
                self.assertEqual(registered(path), expected)

    def test_fontconfig(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            config = base / "test.conf"
            # A second open family stands in for an installed original, in this process only.
            for original in (False, True):
                if original:
                    for suffix in ("", "Italic"):
                        with TTFont(HOME / f"fonts/ttf/Francium-Medium{suffix}.ttf") as font:
                            for key in (1, 16):
                                font["name"].setName("Franklin Gothic Book", key, 3, 1, 0x409)
                            font.save(base / f"original{suffix}.ttf")
                for folder in (ROOT, HOME):
                    rule, = (folder / "substitution").glob("*.conf")
                    config.write_text(f'<fontconfig><dir>{escape(str(HOME / "fonts/ttf"))}</dir>'
                                      f'<dir>{escape(tmp)}</dir><cachedir>{escape(tmp)}/cache</cachedir>'
                                      f'<include>{escape(str(rule))}</include></fontconfig>')
                    for suffix, slant in (("", "roman"), ("Italic", "italic")):
                        result = subprocess.check_output(
                            ["fc-match", "-f", "%{file}", "Franklin Gothic Book:slant=" + slant],
                            env=dict(os.environ, FONTCONFIG_FILE=str(config)), text=True)
                        expected = base / f"original{suffix}.ttf" if original else HOME / f"fonts/ttf/Francium-Book{suffix}.ttf"
                        self.assertEqual(Path(result), expected)


class Publication(unittest.TestCase):
    def test_kill_before_install(self):
        import molybdenum as tx
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "system").mkdir()
            (root / "build").mkdir()
            name = "system/Book.ttf"
            (root / name).write_bytes(b"old")
            journal = "build/test-recovery.json"
            pid = os.fork()
            if not pid:
                sync = os.fsync

                def stop(fd):
                    sync(fd)
                    if (root / journal).exists() and os.path.isfile(f"/proc/self/fd/{fd}"):
                        os._exit(42)

                try:
                    with patch.object(os, "fsync", stop):
                        tx.publish(root, {name: b"old"}, {name: b"new"}, journal, {name})
                finally:
                    os._exit(1)
            self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 42)
            tx.recover(root, journal, {name})
            self.assertEqual({p.name: p.read_bytes() for p in (root / "system").iterdir()}, {"Book.ttf": b"old"})

    def test_recovery(self):
        import cesium
        import display
        import francium
        import germanium
        import limits
        import nickel
        import serif
        for publisher in (cesium, display, francium, germanium, limits, nickel, serif):
            with self.subTest(publisher=publisher.__name__):
                self.exercise_publisher(publisher)

    def test_published_releases(self):
        """Each reviewed inventory replays from the release before it and gives exactly the committed files."""
        for name, (before, after) in RELEASES.items():
            f = importlib.import_module(name)
            reviewed = subprocess.check_output(["git", "cat-file", "blob", f"{after}:{f.PROOF}"], cwd=ROOT)
            proof = json.loads(reviewed)
            with self.subTest(publisher=name), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(proof.keys(), f.OUTPUTS)
                changed = subprocess.check_output(["git", "diff", "-z", "--name-only", before, after], cwd=ROOT, text=True)
                work = ("tests/", "tools/", "scripts/", "todo/", "docs/phase-runs/", "docs/reviews/")
                release = {key for key in changed.split("\0")[:-1] if key in f.OUTPUTS or not key.startswith(work)}
                self.assertEqual(release - f.OUTPUTS, set(), "released outside the inventory")
                live, prior, stage = (Path(tmp) / part for part in ("live", "prior", "stage"))
                for folder, revision in ((live, before), (prior, before), (stage, after)):
                    for key, digests in proof.items():
                        (folder / key).parent.mkdir(parents=True, exist_ok=True)
                        if revision == after or digests[0] is not None:
                            (folder / key).write_bytes(subprocess.check_output(
                                ["git", "cat-file", "blob", f"{revision}:{key}"], cwd=ROOT))
                (live / f.PROOF).parent.mkdir(parents=True, exist_ok=True)
                (live / f.PROOF).write_bytes(reviewed)
                f.run(live, prior, stage)
                for key, (_, digest) in proof.items():
                    self.assertEqual(hashlib.sha256((live / key).read_bytes()).hexdigest(), digest, key)

    def test_the_records_of_today(self):
        """A commit that changes a listed file refreshes each record of it. The replay below needs a true prior."""
        for name in (*RELEASES, "calcium", "francium", "germanium"):
            f = importlib.import_module(name)
            with self.subTest(publisher=name):
                record = json.loads((ROOT / f.PROOF).read_text())
                record = {key: said if isinstance(said, str) else said[1] for key, said in record.items()}
                self.assertEqual({key: hashlib.sha256((ROOT / key).read_bytes()).hexdigest() for key in record}, record)

    def test_published_corrections(self):
        """Every commit that changed an inventory after its release replays as an amendment, up to the newest one."""
        for name, (_, release) in RELEASES.items():
            f = importlib.import_module(name)

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=ROOT)

            commits = git("rev-list", "--reverse", f"{release}..HEAD", "--", f.PROOF).decode().split()
            for commit in commits:
                proofs = [json.loads(git("cat-file", "blob", f"{commit}{parent}:{f.PROOF}")) for parent in ("^", "")]
                self.assertEqual(proofs[0].keys(), proofs[1].keys())
                changed = [key for key in proofs[0] if proofs[0][key][1] != proofs[1][key][1]]
                with self.subTest(publisher=name, commit=commit), tempfile.TemporaryDirectory() as tmp:
                    self.assertTrue(changed)
                    live, prior, stage = (Path(tmp) / part for part in ("live", "prior", "stage"))
                    for folder, parent in ((live, "^"), (prior, "^"), (stage, "")):
                        for key in (*(proofs[0] if folder == live else changed), f.PROOF):
                            (folder / key).parent.mkdir(parents=True, exist_ok=True)
                            (folder / key).write_bytes(git("cat-file", "blob", f"{commit}{parent}:{key}"))
                    if (name, commit) in WITHOUT_PRIOR:
                        with self.assertRaisesRegex(ValueError, "changed since publication"):
                            f.revise(live, prior, stage)
                        continue
                    f.revise(live, prior, stage)
                    for key, (_, digest) in proofs[1].items():
                        self.assertEqual(hashlib.sha256((live / key).read_bytes()).hexdigest(), digest, key)

    def exercise_publisher(self, f):
        import molybdenum as tx
        from test_molybdenum_publication import dying_rollback
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prior, stage = root / "prior", root / "stage"
            keys = ["a/new.ttf", "b.ttf", "c.ttf"]
            proof = {}
            for i, key in enumerate(keys):
                for folder in (root, prior, stage):
                    folder.mkdir(exist_ok=True)
                    if folder == stage or i:
                        (folder / key).parent.mkdir(exist_ok=True)
                        (folder / key).write_bytes(b"after" if folder == stage else b"prior")
                proof[key] = [tx.fingerprint(tx.optional(folder, key)) for folder in (prior, stage)]
            (root / f.PROOF).parent.mkdir(parents=True)
            (root / f.PROOF).write_text(json.dumps(proof))

            def publish():
                f.run(root, prior, stage)

            def original():
                self.assertEqual([tx.optional(root, key) for key in keys], [None, b"prior", b"prior"])

            replace = tx.replace
            def fail(path, data):
                if path == root / "c.ttf" and data == b"after":
                    raise OSError(28, "disk full")
                replace(path, data)

            def full(path, data):
                raise OSError(28, "disk full")

            with patch.object(f, "OUTPUTS", set(keys)):
                from calcium import locked
                with locked(root), self.assertRaises(BlockingIOError):
                    publish()
                for folder in (root, prior, stage):
                    p = folder / "b.ttf"
                    saved = p.read_bytes()
                    p.write_bytes(b"edited")
                    with self.assertRaisesRegex(ValueError, "unreviewed|changed"):
                        publish()
                    p.write_bytes(saved)
                # An edit of the last destination stops the publisher before it moves or writes anything.
                (root / "c.ttf").write_bytes(b"edited")
                with patch.object(tx, "replace", side_effect=AssertionError("replaced")), \
                        self.assertRaisesRegex(ValueError, "changed"):
                    publish()
                self.assertEqual([tx.optional(root, key) for key in keys], [None, b"prior", b"edited"])
                self.assertFalse((root / f.JOURNAL).exists())
                (root / "c.ttf").write_bytes(b"prior")
                temporary = os.fdopen

                def short(*args, **kwargs):
                    stream = temporary(*args, **kwargs)
                    if "w" not in args[1]:
                        return stream
                    write = stream.write
                    stream.write = lambda data: write(data[:-1] if data == b"after" else data)
                    return stream

                with patch.object(os, "fdopen", short), self.assertRaises(OSError):
                    publish()
                original()
                def failed_readback(*args, **kwargs):
                    stream = temporary(*args, **kwargs)
                    if "w" in args[1]:
                        read = stream.read
                        def corrupt(size):
                            data = read(size)
                            return b"wrong" if data == b"after" else data
                        stream.read = corrupt
                    return stream

                with patch.object(os, "fdopen", failed_readback), self.assertRaisesRegex(OSError, "readback failed"):
                    publish()
                original()
                with patch.object(tx, "replace", fail), self.assertRaises(OSError):
                    publish()
                original()

                # The disk fills at the last file and stays full to the end of the rollback.
                room, folder = [True], tx.tempfile.mkdtemp

                def filling(path, data):
                    room[0] = room[0] and path != root / "c.ttf"
                    (replace if room[0] else full)(path, data)

                def directory(**options):
                    return folder(**options) if room[0] else full(None, None)
                with patch.object(tx, "replace", filling), patch.object(tx.tempfile, "mkdtemp", directory), \
                        self.assertRaisesRegex(OSError, "disk full"):
                    publish()
                self.assertFalse(room[0])
                original()
                self.assertFalse((root / f.JOURNAL).exists())

                # The system refuses the moves of the rollback too. Nothing is lost, and recovery works afterwards.
                move = tx.move_new
                for every in (False, True):
                    room[0] = True

                    def refused(src, dest):
                        if not room[0] and (every or dest.parent == root and not src.name.endswith("-candidate")):
                            raise OSError(28, "no room for the name")
                        move(src, dest)
                    with patch.object(tx, "replace", filling), patch.object(tx.tempfile, "mkdtemp", directory), \
                            patch.object(tx, "move_new", refused), self.assertRaisesRegex(OSError, "no room for the name"):
                        publish()
                    records = json.loads((root / f.JOURNAL).read_bytes())
                    self.assertEqual(records.keys(), set(keys))
                    self.assertEqual({tx.base64.b64decode(r[3]) for r in records.values()}, {b"after"})
                    for key in keys[1:]:
                        kept = [tx.optional(root, key), tx.optional(root, records[key][4])]
                        self.assertIn(b"prior", kept)
                    with self.assertRaisesRegex(ValueError, "recovery pending"):
                        tx.publish(root, {}, {}, f.JOURNAL, set(keys))
                    f.run(root)
                    original()
                    self.assertFalse((root / f.JOURNAL).exists())
                journal = root / f.JOURNAL
                with journal.open("wb") as stream:
                    stream.truncate(4097)
                with patch.object(tx, "JOURNAL_LIMIT", 4096, create=True), self.assertRaisesRegex(ValueError, "oversized"):
                    f.run(root)
                journal.unlink()
                with patch.object(tx, "replace", fail), dying_rollback(), self.assertRaises(KeyboardInterrupt):
                    publish()
                p = root / keys[0]
                p.write_bytes(b"editor")
                with self.assertRaisesRegex(ValueError, "intervening"):
                    f.run(root)
                self.assertEqual(p.read_bytes(), b"editor")
                p.unlink()
                with patch.object(tx, "read", wraps=tx.read) as reads, patch.object(tx, "replace", full):
                    f.run(root)
                self.assertEqual(sum(call.args[1] == f.JOURNAL for call in reads.call_args_list), 1)
                original()
                publish()
                self.assertEqual([(root / key).read_bytes() for key in keys], [b"after"] * 3)


class Designs(unittest.TestCase):
    def test_prior_faces(self):
        """The faces before Greek hold the recorded tables, and today's faces keep each of their characters."""
        from test_names import faces, fingerprint
        baseline = json.loads(Path(__file__).with_name("francium_baseline.json").read_text())
        observed = {}
        for slug, name, font in faces(["francium"]):
            key = name.split("/fonts/")[1].split("#")[0]
            self.assertEqual(font["head"].modified, 3880569600, key)
            self.assertEqual(font["name"].getDebugName(5), "Version 1.003")
            if Path(key).stem.startswith("Francium-Book"):
                continue
            blob = subprocess.check_output(["git", "cat-file", "blob", f"{BEFORE_GREEK}:families/francium/fonts/{key}"],
                                           cwd=ROOT)
            with self.subTest(key=key), TTFont(io.BytesIO(blob)) as old:
                self.assertEqual(old["name"].getDebugName(5), "Version 1.002")
                labels = {str(i): font["name"].getDebugName(i) for i in (1, 2, 4, 6, 16, 17)}
                observed[key] = [fingerprint(old), labels]
                before, after = old.getBestCmap(), font.getBestCmap()
                self.assertEqual(before.items() - after.items(), set())
                for c, glyph in before.items():
                    for x, y in zip(old["glyf"][glyph].getCoordinates(old["glyf"]), font["glyf"][glyph].getCoordinates(font["glyf"])):
                        self.assertEqual(list(x), list(y), (key, c))
                    self.assertEqual(old["hmtx"][glyph], font["hmtx"][glyph], (key, c))
        self.assertEqual(len(observed), 20)
        self.assertEqual(observed, baseline)

    def coverage(self, actual, prior):
        expected = prior.getBestCmap()
        self.assertEqual(len(expected), 1085)
        self.assertEqual(actual, expected)

    def test_book(self):
        import runpy
        stem = runpy.run_path(str(HOME / "source/geom.py"))["stroke_estimate"]
        for suffix in ("", "Italic"):
            ps = "Francium-Book" + suffix
            for folder, ext in (("ttf", "ttf"), ("woff2", "woff2")):
                base = HOME / "fonts" / folder
                with self.subTest(ps=ps, ext=ext), TTFont(base / f"{ps}.{ext}") as font, \
                        TTFont(base / f"Francium-Medium{suffix}.{ext}") as medium:
                    name = font["name"].getDebugName
                    style = "Book Italic" if suffix else "Book"
                    self.assertEqual([name(i) for i in (1, 2, 3, 4, 6, 16, 17)],
                                     ["Francium Book", suffix or "Regular", "1.003;RZNT;" + ps,
                                      "Francium " + style, ps, "Francium", style])
                    self.assertEqual(font["head"].created, 3880569600)
                    stat = font["STAT"].table
                    labels = {stat.DesignAxisRecord.Axis[v.AxisIndex].AxisTag:
                              (v.Value, name(v.ValueNameID), v.Flags, getattr(v, "LinkedValue", None))
                              for v in stat.AxisValueArray.AxisValue}
                    self.assertEqual(labels, {"wght": (400, "Regular", 2, None), "wdth": (100, "Normal", 2, None),
                                              "BKST": (1, "Book", 0, None),
                                              "ital": (1, "Italic", 0, None) if suffix else (0, "Roman", 2, 1)})
                    self.assertEqual(font["OS/2"].usWeightClass, 400)
                    self.assertEqual(font["OS/2"].fsSelection & 97, 1 if suffix else 64)
                    self.assertEqual(font["head"].macStyle, 2 if suffix else 0)
                    for letter in "lH":
                        self.assertLess(stem(font, letter), stem(medium, letter))
                    mapping = font.getBestCmap()
                    self.coverage(mapping, medium)
                    with self.assertRaises(AssertionError):
                        self.coverage({k: v for k, v in mapping.items() if k != 65}, medium)
                    with self.assertRaises(AssertionError):
                        self.coverage({**mapping, 65: mapping[66], 66: mapping[65]}, medium)

    def test_compression_only(self):
        import brotli
        import rebuild
        from functools import partial
        with tempfile.TemporaryDirectory() as tmp:
            home, work = Path(tmp) / "family", Path(tmp) / "work"
            key = "fonts/Francium-Book.woff2"
            for folder, quality in ((home, 11), (work, 3)):
                (folder / "fonts").mkdir(parents=True)
                with TTFont(HOME / "fonts/ttf/Francium-Book.ttf", recalcTimestamp=False) as font:
                    font.flavor = "woff2"
                    with patch.object(brotli, "compress", partial(brotli.compress, quality=quality)):
                        font.save(folder / key)
            with TTFont(home / key) as a, TTFont(work / key) as b:
                self.assertEqual({k: a.reader[k] for k in a.reader.keys()}, {k: b.reader[k] for k in b.reader.keys()})
            self.assertNotEqual((home / key).read_bytes(), (work / key).read_bytes())
            with self.assertRaisesRegex(ValueError, "bytes differ"):
                rebuild.compare_family(home, work, "francium")

    def test_timestamp_only_changes(self):
        import rebuild
        with tempfile.TemporaryDirectory() as tmp:
            home, work = Path(tmp) / "family", Path(tmp) / "work"
            for folder in (home, work):
                (folder / "fonts").mkdir(parents=True)
            for ext in ("ttf", "woff2"):
                key = f"fonts/Francium-Medium.{ext}"
                path = HOME / "fonts" / ext / Path(key).name
                (home / key).write_bytes(path.read_bytes())
                with TTFont(path, recalcTimestamp=False) as font:
                    font["head"].modified += 1
                    font.save(work / key)
                with self.assertRaisesRegex(ValueError, "bytes differ"):
                    rebuild.compare_family(home, work, "francium")
                (work / key).write_bytes(path.read_bytes())


class Layout(unittest.TestCase):
    @staticmethod
    def shape(font, text, kern=True):
        import uharfbuzz as hb
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(font, buffer, {"kern": kern})
        return [(g.codepoint, p.x_advance, p.x_offset, p.y_offset)
                for g, p in zip(buffer.glyph_infos, buffer.glyph_positions)]

    def check_layout(self, font, kern=True):
        def length(text):
            return sum(g[1] for g in self.shape(font, text, kern))
        for pair in ("AV", "To"):
            self.assertLess(length(pair), sum(map(length, pair)))
        self.assertEqual(self.shape(font, "a\u0308"), self.shape(font, "ä"))
        for base in "bdfkpqvxBFPQVX":
            for accent in "\u0301\u0308":
                left, mark = self.shape(font, base + accent)
                self.assertTrue(left[0] and mark[0])
                self.assertEqual(mark[1], 0)
                self.assertLess(mark[2], 0, base + accent)
                body = font.get_glyph_extents(left[0])
                ink = font.get_glyph_extents(mark[0])
                self.assertGreater(mark[3] + ink.y_bearing + ink.height, body.y_bearing, base + accent)
                centre = left[1] + mark[2] + ink.x_bearing + ink.width / 2
                self.assertTrue(0.25 * left[1] < centre < 0.85 * left[1], base + accent)
        # With word wrapping, the second word must move below this boundary.
        whole = length("Annual Report")
        self.assertTrue(12_000 < whole < 12_500, "wrap boundary")
        self.assertLess(max(length("Annual"), length("Report")), 12_000)

    def test_layout(self):
        import uharfbuzz as hb
        for suffix in ("", "Italic"):
            path = HOME / f"fonts/ttf/Francium-Book{suffix}.ttf"
            with self.subTest(path=path):
                font = hb.Font(hb.Face(path.read_bytes()))
                self.check_layout(font)
                with self.assertRaises(AssertionError):
                    self.check_layout(font, kern=False)

    def test_bad_marks_and_changed_wrap(self):
        import io
        import uharfbuzz as hb
        for suffix in ("", "Italic"):
            path = HOME / f"fonts/ttf/Francium-Book{suffix}.ttf"
            for change in ("marks", "wrap"):
                with TTFont(path) as font:
                    if change == "marks":
                        for record in font["GPOS"].table.FeatureList.FeatureRecord:
                            if record.FeatureTag == "mark":
                                record.Feature.LookupListIndex = []
                    else:
                        width, bearing = font["hmtx"]["n"]
                        font["hmtx"]["n"] = width + 512, bearing
                    data = io.BytesIO()
                    font.save(data)
                with self.subTest(suffix=suffix, change=change), self.assertRaisesRegex(
                        AssertionError, "b" if change == "marks" else "wrap boundary"):
                    self.check_layout(hb.Font(hb.Face(data.getvalue())))

    def test_clipping(self):
        from PIL import ImageFont
        for suffix in ("", "Italic"):
            path = HOME / f"fonts/ttf/Francium-Book{suffix}.ttf"
            with TTFont(path) as source:
                head, os2 = source["head"], source["OS/2"]
                for size in (12, 16, 24, 48):
                    font = ImageFont.truetype(str(path), size)
                    top = -round(size * os2.usWinAscent / head.unitsPerEm)
                    bottom = round(size * os2.usWinDescent / head.unitsPerEm)

                    def fits(sample, limit):
                        _, y0, _, y1 = font.getbbox(sample, anchor="ls")
                        return limit <= y0 < y1 <= bottom

                    sample = "Annual Report 2026 AV To Q\u0301 q\u0308"
                    self.assertTrue(fits(sample, top), (suffix, size, top, bottom))
                    self.assertFalse(fits(sample, -size // 2))
                # Stacked capitals exceed the matching Windows line box.
                self.assertFalse(fits("Ắ", top))
