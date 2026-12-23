"""Offline checks for reviewed SDK drawings and the historical comparison face."""
import contextlib
from contextlib import redirect_stderr
import functools
import io
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from tools import symbols as s

FIX = ROOT / "tests/fixtures/symbols"


class Symbols(unittest.TestCase):
    def setUp(self):
        self.pin = s.decode(s.input_file(s.SOURCE / "symbols.json"))
        self.records = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        self.receipts = s.decode(s.input_file(s.RECEIPTS))
        self.rows = {n: r["entry"].copy() for n, r in self.records.items()}
        self.artists = {n: r["artist"] for n, r in self.records.items()}
        self.svg = (s.SOURCE / "sdk" / s.drawing("Settings")).read_bytes()
        self.face = s.ft.Face(str(FIX / "Iodine-Regular.ttf"))

    def approved(self):
        return s.decisions(self.pin, self.rows, self.artists, self.records, self.receipts)

    def refuse(self, name, reason):
        """Turn an approval of the fixture into a delivered refusal."""
        record = self.records[name]
        self.assertEqual(record["verdict"], "approve")
        ident = f"{len(self.receipts):016}-abcdef"
        record.update(answers=dict(record["answers"], sharp16=False), judgment="refuse", runner="refuse",
                      verdict="refuse", reason=reason, message=ident)
        self.receipts.append({"id": ident, "key": f"iodine:{name}:{record['sha256']}", "kind": "finding",
                              "from": "impossible/fonts", "to": "impossible/apps", "body": s.finding(name, record)})
        return name

    def test_pinned_population(self):
        hashes = self.pin["files"]
        # SDK writes these two inputs with one space of indentation and a final LF.
        for path, value in (("manifest.json", list(self.rows.values())), ("review/artists.json", self.artists)):
            raw = (s.SOURCE / "sdk/icons" / path).read_bytes()
            self.assertEqual(s.decode(raw), value)
            self.assertEqual(s.digest(raw), hashes["icons/" + path])
        self.assertEqual(len(self.approved()) + len(self.receipts), len(self.rows))
        self.assertEqual(len(set(r["reason"] for r in self.records.values())), len(self.rows))
        svg_paths = {f"icons/{style}/{n}{suffix}.svg" for n, row in self.rows.items()
                     for style in row["styles"] for suffix in ("", ".20")}
        self.assertEqual(set(hashes), svg_paths | s.METADATA)
        self.assertEqual(s.digest((FIX / "LICENSE-SDK.txt").read_bytes()), hashes["LICENSE"])
        self.assertEqual(s.digest((s.SOURCE / "sdk" / s.drawing("Settings")).read_bytes()), hashes[s.drawing("Settings")])
        self.assertEqual(s.digest((FIX / "Iodine-Regular.ttf").read_bytes()), self.pin["baseline"]["sha256"])

    def test_binding(self):
        for key, value in (("name", "Other"), ("meaning", "other action"), ("codepoint", "U+E700")):
            with patch.dict(self.rows["Settings"], {key: value}), self.assertRaisesRegex(ValueError, "stale"):
                self.approved()
        with patch.dict(self.artists, Settings="Codex"), self.assertRaisesRegex(ValueError, "artist"):
            self.approved()
        with patch.dict(self.pin["files"], {s.drawing("Settings"): "0"*64}), self.assertRaisesRegex(ValueError, "stale"):
            self.approved()
        self.records.pop("Settings")
        with self.assertRaisesRegex(ValueError, "missing"):
            self.approved()

    def test_vetoes(self):
        item = self.records["Settings"]
        for key, value in (("judge", "Claude Opus"), ("artist", "Codex"), ("runner", "refuse"),
                           ("judgment", "refuse"), ("verdict", "perhaps"), ("reopened", "group veto")):
            with patch.dict(item, {key: value}), self.assertRaises(ValueError):
                self.approved()
        for key in s.QUESTIONS:
            for answer in (False, 1, "yes"):
                with patch.dict(item["answers"], {key: answer}), self.assertRaisesRegex(ValueError, "override|answers"):
                    self.approved()
        name = self.refuse("Settings", "The bore closes at 16 px and needs more room")
        self.assertNotIn(name, self.approved())
        with patch.dict(self.records[name], runner="approve", verdict="approve"), self.assertRaises(ValueError):
            self.approved()

    def test_refusals(self):
        name = self.refuse("Settings", "The bore closes at 16 px and needs more room")
        other = self.refuse("Add", "The arms end at different lengths and must match")
        record = self.records[name]
        msg = s.reconcile(self.receipts, name, record)
        self.assertEqual(msg["id"], record["message"])
        self.assertEqual(msg["key"], f"iodine:{name}:{record['sha256']}")
        self.assertIsNone(s.reconcile([dict(msg, key="wrong")], name, record))
        for key, value in (("body", "unrelated"), ("to", "impossible/main"), ("id", "unknown"), ("key", "wrong")):
            with patch.dict(self.receipts[self.receipts.index(msg)], {key: value}), self.assertRaises(ValueError):
                self.approved()
        with patch.dict(record, message=self.records[other]["message"]), self.assertRaises(ValueError):
            self.approved()
        with patch.dict(record, message=None), self.assertRaises(ValueError):
            self.approved()
        # The service accepted the finding but the writer stopped before saving its id.
        log = []
        for attempt in range(2):
            if s.reconcile(log, name, record) is None:
                log.append(msg)
                continue
            self.assertEqual(s.reconcile(log, name, record), msg)
        self.assertEqual(log, [msg])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            s.reconcile(log * 2, name, record)

    def test_delivery_key_fits(self):
        key = s.delivery_key("DuplexPortraitTwoSidedShortEdgeMirrored", {"sha256": "ab" * 32})
        self.assertEqual(len(key), 100)
        self.assertTrue(key.startswith("iodine:DuplexPortraitTwoSidedShortEdgeMirrored:abab"))
        record = self.records["Settings"]
        self.assertEqual(s.delivery_key("Settings", record), f"iodine:Settings:{record['sha256']}")

    def test_settings_and_empty_cells(self):
        missing = {n for n, row in self.rows.items() if not self.face.get_char_index(int(row["codepoint"][2:], 16))}
        # Four of the many slots that were empty show that the card says so.
        sample = {"DashKey", "PlaybackRate1x", "SubtitlesAudio", "StatusCircleOuter"}
        self.assertLessEqual(sample, missing)
        for name in sorted(sample):
            svg = (s.SOURCE / "sdk" / s.drawing(name)).read_bytes()
            self.assertEqual(s.digest(svg), self.pin["files"][s.drawing(name)])
            with patch.object(s.ImageDraw.ImageDraw, "text", autospec=True,
                              side_effect=s.ImageDraw.ImageDraw.text) as draw:
                generated = s.card(self.rows[name], svg, self.face)
            self.assertEqual(s.digest(generated), self.records[name]["card_sha256"])
            labels = [call.args[1] for call in draw.call_args_list if call.args[2] == "Iodine: empty slot"]
            self.assertEqual(labels, [(135, 219), (447, 219)])
            for px in s.SIZES:
                self.assertIsNone(s.comparison(self.face, self.rows[name]["codepoint"], px))
        row = self.rows["Settings"]
        with patch.object(s, "svg_mask", wraps=s.svg_mask) as raster:
            data = s.card(row, self.svg, self.face)
        self.assertEqual(raster.call_count, len(s.SIZES))
        self.assertEqual(s.digest(data), self.records["Settings"]["card_sha256"])
        image = Image.open(io.BytesIO(data))
        for offset in (0, 312):
            for x, px in zip((54, 78, 105, 138, 184, 264), (16, 20, 24, 32, 48, 80)):
                for y in (138, 219):
                    left, top = offset + x - px // 2, y - px // 2
                    low, high = image.crop((left, top, left + px, top + px)).convert("L").getextrema()
                    self.assertGreater(high - low, 90)
        for key in ("name", "codepoint", "meaning"):
            self.assertNotEqual(s.card(dict(row, **{key: self.rows["Add"][key]}), self.svg, self.face), data)
        with patch.object(s.ImageDraw, "Draw", side_effect=AssertionError("label in blind view")):
            blind = s.grid([self.svg])
        self.assertFalse(Image.open(io.BytesIO(blind)).info)

    def test_matching_forged_baselines(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            draft = root / "build/draft"
            draft.mkdir(parents=True)
            source = root / "installed"
            source.mkdir()
            bad = dict(self.pin["baseline"], commit="a"*40,
                       sha256=s.digest((ROOT / "system/Iodine-Regular.ttf").read_bytes()))
            data = json.dumps(dict(self.pin, baseline=bad)).encode()
            for directory in (draft, source):
                (directory / "symbols.json").write_bytes(data)
            with (patch.multiple(s, ROOT=root, SOURCE=source),
                  patch.object(s.sdk_history, "compare", side_effect=AssertionError("unexpected Git access")),
                  patch.object(s.rebuild, "base", side_effect=AssertionError("unexpected download"))):
                for action in ("draft-pin", "draft-cards", "draft-sheets", "card"):
                    name = self.pin["sdk"] if action == "draft-pin" else "all" if action == "card" else str(draft)
                    errors = io.StringIO()
                    with self.subTest(action=action), redirect_stderr(errors):
                        self.assertEqual(s.main([action, name, "--output", str(root / "build/out")]), 1)
                        self.assertIn("wrong historical baseline", errors.getvalue())
                        self.assertFalse((root / "build/out").exists())

    def test_draft_baseline_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            draft = root / "build/draft"
            draft.mkdir(parents=True)
            pin = dict(self.pin, files={s.drawing("Settings"): s.digest(self.svg), "icons/legacy-aliases.json": s.digest(b"{}")})
            archive = root / "build/source.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr(f"ImpossibleSDK-{pin['sdk']}/{s.drawing('Settings')}", self.svg)
                z.writestr(f"ImpossibleSDK-{pin['sdk']}/icons/legacy-aliases.json", b"{}")
            pin["archive_sha256"] = s.digest(archive.read_bytes())
            (draft / "symbols.json").write_text(json.dumps(pin))
            baseline = root / "build/history.ttf"
            historical = (FIX / "Iodine-Regular.ttf").read_bytes()
            baseline.write_bytes(historical)
            row = self.rows["Settings"]
            expected = s.card(row, self.svg, self.face)
            files = {s.drawing("Settings"): self.svg, "icons/legacy-aliases.json": b"{}"}
            read = s.sources

            def replace_baseline(*args):
                baseline.write_bytes(b"replaced after verification")
                return read(*args)

            with (patch.multiple(s, ROOT=root, SOURCE=draft),
                  patch.object(s.ramp, "ROOT", root),
                  patch.object(s.rebuild, "base", side_effect=[archive, baseline]),
                  patch.object(s.sdk_history, "compare", return_value=(files, files, pin["sdk"])),
                  patch.object(s, "sources", replace_baseline), patch.object(s, "population"),
                  patch.object(s, "inventory", return_value=({"Settings": row}, {})),
                  patch.object(s, "check_slots")):
                args = ["draft-cards", str(draft), "--output", str(root / "build/cards")]
                self.assertEqual(s.main(args), 0)
                self.assertEqual((root / "build/cards/Settings.png").read_bytes(), expected)
            with (patch.multiple(s, ROOT=root, SOURCE=draft),
                  patch.object(s.rebuild, "base", side_effect=[archive, baseline]),
                  self.assertRaisesRegex(ValueError, "Iodine.*hash")):
                s.fetch(pin)

    def test_changed_drawing_cli(self):
        path = s.drawing("Settings")
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "sdk.zip"
            pin = dict(self.pin, files={path: s.digest(self.svg)})
            for data in (self.svg, self.svg + b" "):
                with zipfile.ZipFile(archive, "w") as z:
                    z.writestr(f"ImpossibleSDK-{pin['sdk']}/{path}", data)
                if data == self.svg:
                    self.assertEqual(s.sources(pin, archive)[path], data)
                    continue
                err = io.StringIO()
                with patch.object(s, "fetch", return_value=(archive, None)), patch.object(
                        s, "input_file", return_value=json.dumps(pin).encode()), redirect_stderr(err):
                    self.assertEqual(s.main(["approvals"]), 1)
                self.assertIn("wrong hash", err.getvalue())

    def test_file_and_paint_constraints(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            s.decode(b'{"Add":1,"Add":2}')
        for damage in (b'<script/>', b'<g mask="url(https://example.org/)"/>', b'<image href="file:///"/>'):
            with self.assertRaises(ValueError):
                s.svg_mask(self.svg.replace(b"</svg>", damage + b"</svg>"), 16)

    def test_staging_failures(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(s.ramp, "ROOT", Path(folder)):
            build = Path(folder) / "build"
            build.mkdir()
            output = build / "cards"
            for error in (OSError("disk full"), KeyboardInterrupt()):
                with patch.object(s.ramp, "write_result", side_effect=error), self.assertRaises(type(error)):
                    s.ramp.publish(output, {"Settings.png": b"partial"})
                self.assertFalse(output.exists())
            s.ramp.publish(output, {"Settings.png": s.card(self.rows["Settings"], self.svg, self.face)})
            with self.assertRaises(FileExistsError):
                s.ramp.publish(output, {})
            self.assertEqual(s.digest((output / "Settings.png").read_bytes()), self.records["Settings"]["card_sha256"])

    def test_review_replacement(self):
        import shutil
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "build").mkdir()
            src = root / "families/iodine/source"
            review = root / "docs/reviews/02-fonts/iodine"
            shutil.copytree(s.SOURCE / "sdk", src / "sdk")
            shutil.copytree(s.REVIEW, review)
            for name in ("symbols.json", "approvals.json"):
                shutil.copyfile(s.SOURCE / name, src / name)
            # The pictures of the finished font, named here and not taken from the tool.
            pictures = {name: f"picture {name}".encode() for name in
                        ("icons16.png", "icons20.png", "icons32.png", "icons48.png", "changed.png", "houses.png")}
            for name, data in pictures.items():
                (review / name).write_bytes(data)

            def kept():
                return {name: (review / name).read_bytes() for name in pictures if (review / name).exists()}

            with patch.object(s, "ROOT", root), patch.object(s, "SOURCE", src), patch.object(s, "REVIEW", review):
                before = s.installed()
                self.assertFalse({Path(p).name for p in before} & pictures.keys())
                proposed = dict(before)
                extra = "families/iodine/source/sdk/icons/regular/Example.20.svg"
                proposed[extra] = self.svg
                removed = "families/iodine/source/sdk/icons/regular/Settings.20.svg"
                del proposed[removed]
                for path in ("families/iodine/source/approvals.json", "families/iodine/source/symbols.json",
                             "docs/reviews/02-fonts/iodine/receipts.json"):
                    proposed[path] += b"\n"
                put = s.transaction.replace

                def stop(path, data):
                    if path.name == "symbols.json" and data == proposed["families/iodine/source/symbols.json"]:
                        raise KeyboardInterrupt()
                    put(path, data)

                with patch.object(s.transaction, "replace", side_effect=OSError("disk full")), self.assertRaises(OSError):
                    s.publish(before, proposed)
                self.assertEqual(before, s.installed())
                with patch.object(s.transaction, "replace", stop), self.assertRaises(KeyboardInterrupt):
                    s.publish(before, proposed)
                self.assertEqual(before, s.installed())
                import os
                pid = os.fork()
                if pid == 0:
                    def kill(path, data):
                        if path.name == "symbols.json":
                            os._exit(42)
                        put(path, data)
                    try:
                        with patch.object(s.transaction, "replace", kill):
                            s.publish(before, proposed)
                    finally:
                        os._exit(1)
                self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 42)
                self.assertFalse((src / "symbols.json").exists())
                current = src / "approvals.json"
                saved = current.read_bytes()
                current.write_bytes(b"editor")
                with self.assertRaisesRegex(ValueError, "intervening"):
                    s.recover()
                self.assertEqual(current.read_bytes(), b"editor")
                current.write_bytes(saved)
                s.recover()
                self.assertEqual(before, s.installed())
                self.assertEqual(kept(), pictures)
                def full(path, data):
                    if path.name == "symbols.json" and data == proposed["families/iodine/source/symbols.json"]:
                        self.assertTrue((root / s.JOURNAL).exists())
                        self.assertNotEqual((src / "approvals.json").read_bytes(), before["families/iodine/source/approvals.json"])
                        raise OSError("disk full")
                    put(path, data)

                with patch.object(s.transaction, "replace", full), self.assertRaisesRegex(OSError, "disk full"):
                    s.publish(before, proposed)
                self.assertEqual(before, s.installed())
                fixed = src / "sdk/icons/regular/Add.20.svg"
                def intervene(path, data):
                    put(path, data)
                    if path.name == "symbols.json" and data == proposed["families/iodine/source/symbols.json"]:
                        fixed.write_bytes(b"editor")

                with patch.object(s.transaction, "replace", intervene), self.assertRaisesRegex(ValueError, "changed"):
                    s.publish(before, proposed)
                self.assertEqual(fixed.read_bytes(), b"editor")
                fixed.write_bytes(before[fixed.relative_to(root).as_posix()])
                self.assertEqual(before, s.installed())
                s.publish(before, proposed)
                self.assertEqual(proposed, s.installed())
                self.assertEqual(kept(), pictures)
                with self.assertRaisesRegex(ValueError, "changed"):
                    s.publish(before, proposed)
                s.publish(proposed, before)  # A second set over the first.
                self.assertEqual(before, s.installed())
                self.assertEqual(kept(), pictures)

    def test_pin_dispositions(self):
        old = {"Add": self.records["Add"]}
        new = dict(old, Add=dict(old["Add"], verdict="refuse"))
        for proposed in (new, {}, {"Add": {}}):
            with self.assertRaises(ValueError):
                s.dispositions(old, proposed, self.pin)
        receipt = dict(name="Add", previous=old["Add"]["sha256"], sdk=self.pin["sdk"],
                       judge="Codex", reason="Removed in fixture", verdict="remove")
        s.dispositions(old, {}, dict(self.pin, removals=[receipt]))
        for key in receipt:
            with self.assertRaises(ValueError):
                s.dispositions(old, {}, dict(self.pin, removals=[dict(receipt, **{key: ""})]))
        s.dispositions(old, old, self.pin)
        # A new drawing that is refused ends the approval of the old one, with a decision on record.
        redrawn = dict(old, Add=dict(old["Add"], verdict="refuse", sha256="0" * 64))
        s.dispositions(old, redrawn, dict(self.pin, removals=[receipt]))
        with self.assertRaisesRegex(ValueError, "removal"):
            s.dispositions(old, redrawn, self.pin)
        with self.assertRaisesRegex(ValueError, "retain"):
            s.dispositions(old, new, dict(self.pin, removals=[receipt]))


class JudgedSymbols(unittest.TestCase):
    """The reviewer's answers: refused when faulty, kept over a restart, dropped when the card changed."""

    def setUp(self):
        self.review = s.symbol_review
        self.names = [f"N{i}" for i in range(30)]
        self.cards = {n: n.encode() for n in self.names}
        self.subjects = {n: s.digest(card) for n, card in self.cards.items()}
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name) / "answers"
        self.asked = []

    def answer(self, pinned, names, cards, notes):
        self.asked += names
        return {"verdicts": [dict(name=n, **{q: True for q in s.QUESTIONS}, judgment="approve",
                                  reason=f"The drawing of {n} is clear and even") for n in names]}

    def run_judge(self, ask=None, **options):
        return self.review.judge(ROOT, self.folder, self.cards, self.subjects, ask=ask or self.answer, workers=1, **options)

    def test_faulty_batches(self):
        names = self.names[:3]
        def faults(v):
            yield v[:2]
            yield [v[0], v[0], v[2]]
            yield [v[1], v[0], v[2]]
            yield [v[0], dict(v[1], reason=v[0]["reason"]), v[2]]
            yield [dict(v[0], meaning=False), *v[1:]]
            yield [dict(v[0], judgment="refuse"), *v[1:]]
            yield [dict(v[0], sharp16="yes"), *v[1:]]
            yield [dict(v[0], reason="Good"), *v[1:]]
        good = self.answer(None, names, None, "")["verdicts"]
        self.review.check(names, {"verdicts": good})
        for bad in faults(good):
            with self.assertRaises(ValueError):
                self.review.check(names, {"verdicts": bad})

    def test_restart(self):
        def stop(pinned, names, cards, notes):
            if "N12" in names:
                raise KeyboardInterrupt
            return self.answer(pinned, names, cards, notes)
        with self.assertRaises(KeyboardInterrupt):
            self.run_judge(stop)
        kept = list(self.asked)
        self.assertIn("N0", kept)
        self.assertNotIn("N12", kept)
        (self.folder / "half.json.partial").write_bytes(b'{"verdicts": [')
        self.assertEqual(self.run_judge().keys(), set(self.names))
        self.assertEqual(sorted(self.asked), sorted(self.names))
        self.subjects["N3"] = s.digest(b"redrawn")
        del self.asked[:]
        self.run_judge()
        self.assertEqual(self.asked, ["N3"])

    def test_disk_full_while_saving(self):
        """The system itself cuts the write of a batch short, whatever way the file is written."""
        soft, hard = resource.getrlimit(resource.RLIMIT_FSIZE)
        resource.setrlimit(resource.RLIMIT_FSIZE, (1000, hard))
        try:
            with self.assertRaises(OSError):
                self.run_judge()
        finally:
            resource.setrlimit(resource.RLIMIT_FSIZE, (soft, hard))
        self.assertTrue(self.asked)
        self.assertEqual(list(self.folder.glob("*.json")), [])
        self.assertEqual(self.run_judge().keys(), set(self.names))

    def test_links_and_doubled_fields_are_refused(self):
        outside = self.folder.with_name("outside")
        outside.mkdir()
        self.folder.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.run_judge()
        self.assertEqual((list(outside.iterdir()), self.asked), ([], []))
        self.folder.unlink()
        target = outside / "kept"
        target.write_bytes(b"kept")
        for name in ("approvals.json", "approvals.json.partial"):
            link = outside / name
            link.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                self.review.save(outside / "approvals.json", b"new")
            link.unlink()
        self.assertEqual(target.read_bytes(), b"kept")
        self.run_judge()
        saved = min(self.folder.glob("*.json"))
        data = saved.read_bytes()
        saved.write_bytes(data.replace(b'"judgment": "approve"', b'"judgment": "refuse", "judgment": "approve"', 1))
        with self.assertRaisesRegex(ValueError, "duplicate judgment"):
            self.run_judge()
        target.write_bytes(data)
        saved.unlink()
        saved.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.run_judge()

    def test_subject(self):
        row, svg = {"name": "Add", "codepoint": "U+E710"}, b"<svg/>"
        full = (row, "Claude Opus", {}, svg, b"card")
        self.assertEqual(self.review.subject(*full), self.review.subject(*full))
        for i, other in enumerate((dict(row, codepoint="U+E711"), "Claude", {"U+E70C": "Add"}, svg + b" ", b"other")):
            self.assertNotEqual(self.review.subject(*full), self.review.subject(*full[:i], other, *full[i + 1:]))
        self.assertEqual(self.review.subject(*full), self.review.subject(row, "Claude Opus", {"U+E70C": "Back"}, svg, b"card"))

    def test_repeated_reason_is_asked_again(self):
        def repeat(pinned, names, cards, notes):
            result = self.answer(pinned, names, cards, notes)
            if len(self.asked) <= len(self.names):
                result["verdicts"][0]["reason"] = "The same words for each of the batches"
            return result
        found = self.run_judge(repeat)
        self.assertEqual(len({v["reason"] for v in found.values()}), len(self.names))
        self.assertGreater(len(self.asked), len(self.names))

    def test_failure_names_the_batch(self):
        def broken(*args):
            raise OSError("offline")
        with self.assertRaisesRegex(ValueError, "N0: offline"):
            self.run_judge(broken)

    def test_failure_tells_what_the_reviewer_said(self):
        def broken(*args):
            raise subprocess.CalledProcessError(1, ["codex", "exec"], stderr="helper servers failed to initialize\n")
        with self.assertRaisesRegex(ValueError, "no answer: N0: helper servers failed to initialize;"):
            self.run_judge(broken)

    def test_reviewer_runs_outside_the_own_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "pyvenv.cfg").touch()
            path = os.pathsep.join([str(Path(tmp) / "bin"), str(Path(tmp) / "base/bin"), "/usr/bin"])
            with patch.dict(os.environ, {"PATH": path, "VIRTUAL_ENV": tmp, "PYTHONPATH": "tools"}), \
                    patch.object(sys, "base_prefix", str(Path(tmp) / "base")):
                env = s.symbol_review.outside()
        self.assertEqual(env["PATH"], "/usr/bin")
        self.assertFalse({"VIRTUAL_ENV", "PYTHONPATH"} & env.keys())

    def test_records(self):
        rows = {n: {"name": n} for n in "ABC"}
        pin = {"files": {s.drawing(n): n * 64 for n in rows}}
        artists = dict.fromkeys(rows, "Claude Opus")
        old = {"A": dict(entry=rows["A"], artist="Claude Opus", sha256="A" * 64, reason="kept")}
        fresh = self.review.worklist(pin, rows, artists, old, {}, {})
        self.assertEqual(fresh, ["B", "C"])
        for now, then in (({"U+E70C": "A"}, {}), ({}, {"U+E70C": "A"}), ({"U+E70C": "A"}, {"U+E70D": "A"})):
            self.assertEqual(self.review.worklist(pin, rows, artists, old, now, then), ["A", "B", "C"])
        found = {v["name"]: v for v in self.answer(None, ["B", "C"], None, "")["verdicts"]}
        cards = {"B": b"b", "C": b"c"}
        def join(vetoes):
            return self.review.records(pin, rows, artists, old, fresh, found, cards, vetoes, [], "2026-12-22",
                                       lambda *a: {"id": "sent"})
        result = join({"C": "Reads as the letter D"})
        self.assertIs(result["A"], old["A"])
        self.assertEqual([result[n]["verdict"] for n in "BC"], ["approve", "refuse"])
        self.assertEqual((result["C"]["judgment"], result["C"]["message"]), ("approve", "sent"))
        with self.assertRaisesRegex(ValueError, "veto"):
            join({"A": "unchanged"})
        for reason in (None, "", " ", 0, False, []):
            with self.assertRaisesRegex(ValueError, "veto of C without a reason"):
                join({"C": reason})

    def test_draft_with_two_artists_passes_the_installer(self):
        """A fresh draft goes through with the files that the command writes itself, and nobody judges own work."""
        names = ("Add", "Cancel", "Settings")
        vendored = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        rows = {n: vendored[n]["entry"] for n in names}
        artists = {"Add": "Claude Opus", "Cancel": "Claude Opus", "Settings": "Codex"}
        files = {s.drawing(n): s.input_file(s.SOURCE / "sdk" / s.drawing(n)) for n in names}
        files |= {"icons/README.md": b"", "icons/legacy-aliases.json": b'{"U+E70C": "Add"}'}
        pin = {"sdk": "0" * 40, "files": {k: s.digest(v) for k, v in files.items()}}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            draft, source = root / "build/draft", root / "families/iodine/source"
            draft.mkdir(parents=True)
            (source / "sdk/icons").mkdir(parents=True)
            (root / ".conclave").mkdir()
            (root / ".conclave/reviewers.toml").write_bytes((ROOT / ".conclave/reviewers.toml").read_bytes())
            (source / "sdk/icons/legacy-aliases.json").write_text("{}")
            old = {n: dict(vendored[n], artist="Claude Opus") for n in ("Add", "Cancel")}
            (source / "approvals.json").write_text(json.dumps(old))
            (draft / "symbols.json").write_text(json.dumps(pin))
            baseline = (FIX / "Iodine-Regular.ttf").read_bytes()
            with patch.object(s, "ROOT", root), patch.object(s, "SOURCE", source), \
                    patch.object(s, "historical_baseline"), \
                    patch.object(s, "proposed_inputs", return_value=(files, rows, artists, baseline)), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, "Claude's verdicts on Settings"):
                    s.judge_draft(draft, self.answer)
                self.assertEqual(self.asked, [])
                own = self.answer(None, ["Settings"], None, "")
                (draft / "claude.json").write_text(json.dumps(own))
                del self.asked[:]
                s.judge_draft(draft, self.answer)
                self.assertEqual(self.asked, ["Add"])
                records, receipts = (s.decode(s.input_file(draft / n)) for n in ("approvals.json", "receipts.json"))
                self.assertEqual({n: r["judge"] for n, r in records.items()},
                                 {"Add": "Codex", "Cancel": "Codex", "Settings": "Claude"})
                self.assertEqual(s.decisions(pin, rows, artists, records, receipts), list(names))


class ImportedSymbols(unittest.TestCase):
    def test_sdk_pixels_and_outlines(self):
        self.check_ink(s.ft.Face(str(ROOT / "system/Iodine-Regular.ttf")))

    def test_changed_scalable_outline_under_correct_bitmap(self):
        from fontTools.ttLib import TTFont
        font = TTFont(ROOT / "system/Iodine-Regular.ttf")
        font["glyf"]["sdk.Add"] = font["glyf"]["sdk.Cancel"]
        data = io.BytesIO()
        font.save(data)
        data.seek(0)
        with self.assertRaisesRegex(ValueError, "Add"):
            self.check_ink(s.ft.Face(data))

    def check_ink(self, face):
        records = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        for name, record in records.items():
            if record["verdict"] == "approve":
                svg = s.input_file(s.SOURCE / "sdk" / s.drawing(name))
                s.check_ink(face, name, int(record["entry"]["codepoint"][2:], 16), svg)

    def test_all_assignments_and_copies(self):
        import csv
        from fontTools.ttLib import TTFont
        home = s.SOURCE.parent
        old = TTFont(FIX / "Iodine-Regular.ttf")
        approved = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        mappings = {int(r["entry"]["codepoint"][2:], 16): "sdk." + name for name, r in approved.items()
                    if r["verdict"] == "approve"}
        aliases = s.decode(s.input_file(s.SOURCE / "sdk/icons/legacy-aliases.json"))
        second = {int(k[2:], 16): "sdk." + v for k, v in aliases.items() if approved[v]["verdict"] == "approve"}
        self.assertEqual(mappings[0xE94F], "sdk.CalculatorBackspace")
        self.assertEqual([p for p, n in (mappings | second).items() if n == "sdk.CalculatorBackspace"], [0xE94F])
        # Refused and missing drawings leave the slot as the historical face has it: Fluent or empty.
        expected = old.getBestCmap() | mappings | second
        with (home / "docs/sources.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        points = set()
        for path in (s.SOURCE / "data").glob("segoe-*.csv"):
            with path.open() as stream:
                points.update(int(r["codepoint"], 16) for r in csv.DictReader(stream))
        self.assertEqual(len(points), 1578)
        legacy = {p: n for p, n in second.items() if p not in points}
        self.assertEqual(second.keys() & points, {0xF08A})
        self.assertEqual(len(rows), 1578 + len(legacy))
        self.assertEqual({int(r["codepoint"], 16) for r in rows}, points | legacy.keys())
        for r in rows:
            cp = int(r["codepoint"], 16)
            name = expected.get(cp, "")
            self.assertEqual(r["iodine_glyph"], name)
            self.assertEqual(r["inventory"], "alias" if cp in legacy else "base")
            self.assertEqual(r["source"], "SDK" if name.startswith("sdk.") else "Fluent" if name else "empty")
            if name.startswith("sdk."):
                self.assertEqual(r["drawing"], name[4:])
        desktop = home / "fonts/ttf/Iodine-Regular.ttf"
        web = home / "fonts/woff2/Iodine-Regular.woff2"
        for copy in (ROOT / "system/Iodine-Regular.ttf", home / "specimen/f/Iodine-Regular.woff2",
                     ROOT / "site/iodine/f/Iodine-Regular.woff2", ROOT / "site/assets/fonts/Iodine-Regular.woff2"):
            self.assertEqual(copy.read_bytes(), (desktop if copy.suffix == ".ttf" else web).read_bytes(), copy)
        base = TTFont(desktop)
        for font in (base, TTFont(web)):
            self.assertEqual(font.getBestCmap(), expected)
            self.assertEqual(font["name"].getDebugName(5), "Version 1.004")
            for notice in ("Copyright (c) 2020 Microsoft Corporation", "Copyright (c) 2026 Rizonesoft"):
                for field in (0, 13):
                    self.assertIn(notice, font["name"].getDebugName(field))
                for copy in (home / "LICENSE.txt", ROOT / "system/licences/iodine/LICENSE.txt",
                             ROOT / "site/iodine/LICENSE.txt", ROOT / "site/assets/fonts/licences/Iodine-LICENSE.txt",
                             home / "specimen/f/LICENSE-Iodine.txt", ROOT / "site/iodine/f/LICENSE-Iodine.txt"):
                    self.assertIn(notice, copy.read_text(), copy)
            for cp, name in expected.items():
                source = base if name.startswith("sdk.") else old
                self.assertEqual(font["hmtx"][name], source["hmtx"][name], name)
                self.assertEqual(font["glyf"][name].getCoordinates(font["glyf"]),
                                 source["glyf"][name].getCoordinates(source["glyf"]), name)
                if cp in old.getBestCmap():
                    self.assertEqual(font["hmtx"][name][0], old["hmtx"][old.getBestCmap()[cp]][0])
            for name in mappings.values():
                self.assertEqual(font["EBDT"].strikeData[0][name].imageData,
                                 base["EBDT"].strikeData[0][name].imageData)

    COPIES = {"desktop": "families/iodine/fonts/ttf/Iodine-Regular.ttf", "web": "families/iodine/fonts/woff2/Iodine-Regular.woff2",
              "specimen": "families/iodine/specimen/f/Iodine-Regular.woff2", "site": "site/iodine/f/Iodine-Regular.woff2",
              "pack": "system/Iodine-Regular.ttf"}
    RELEASED = "025a9fb4ff2f683a32141d9376eb4b6365b0971c"  # Iodine 1.003.

    @staticmethod
    def released(path):
        return subprocess.run(["git", "show", f"{ImportedSymbols.RELEASED}:{path}"], cwd=ROOT, check=True, capture_output=True).stdout

    def check_copies(self, read):
        """Every copy that is given out, against the drawings of the SDK, its verdicts and the table of the points."""
        from fontTools.ttLib import TTFont
        folder = s.SOURCE / "sdk"
        files = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        records = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        approved = [n for n, r in records.items() if r["verdict"] == "approve"]
        table = (s.SOURCE.parent / "docs/sources.csv").read_bytes()
        for label, path in self.COPIES.items():
            plain, data = io.BytesIO(), read(path)
            if data in self.passed:
                continue  # The same bytes as a copy that passed.
            with TTFont(io.BytesIO(data)) as font:
                font.flavor = None
                font.save(plain)
            try:
                s.verify_assignments(files, {n: r["entry"] for n, r in records.items()}, approved, table, plain.getvalue())
            except ValueError as fault:
                raise ValueError(f"{label}: {fault}") from fault
            self.passed.add(data)

    def test_the_drawing_before_is_refused_in_each_copy(self):
        """One copy at a time gets the released drawing of a house. Its version and its points stay as they are."""
        from fontTools.ttLib import TTFont

        self.passed = set()

        def now(path):
            return (ROOT / path).read_bytes()
        # The pictures of the SDK are drawn once and compared with every copy.
        for tool in ("svg_mask", "outline"):
            patcher = patch.object(s, tool, functools.cache(getattr(s, tool)))
            patcher.start()
            self.addCleanup(patcher.stop)
        self.check_copies(now)
        for label, path in self.COPIES.items():
            with self.subTest(copy=label), TTFont(io.BytesIO(now(path))) as font, TTFont(io.BytesIO(self.released(path))) as old:
                points, version = font.getBestCmap(), font["name"].getDebugName(5)
                glyph = "sdk.HomeGroup"
                font["glyf"][glyph], font["hmtx"][glyph] = old["glyf"][glyph], old["hmtx"][glyph]
                font["EBDT"].strikeData[0][glyph].imageData = old["EBDT"].strikeData[0][glyph].imageData
                changed = io.BytesIO()
                font.save(changed)
                with TTFont(io.BytesIO(changed.getvalue())) as again:
                    self.assertEqual((again.getBestCmap(), again["name"].getDebugName(5)), (points, version))
                with self.assertRaisesRegex(ValueError, f"^{label}: changed outline HomeGroup"):
                    self.check_copies(lambda name: changed.getvalue() if name == path else now(name))

    def test_houses_have_a_point_and_a_full_width(self):
        from fontTools.ttLib import TTFont

        def faults(font, name, press=1):
            glyph, table = font["glyf"]["sdk." + name], font["glyf"]
            points = [(x, y * press) for x, y in glyph.getCoordinates(table)[0]]
            xs, ys = zip(*points)
            wide, high = max(xs) - min(xs), max(ys) - min(ys)
            top = [x for x, y in points if y > max(ys) - high * 0.03]
            found = []
            if max(top) - min(top) > wide * 0.08 or abs(sum(top) / len(top) - (max(xs) + min(xs)) / 2) > wide * 0.02:
                found.append("no point in the middle")
            if not 1.04 < wide / high < 1.2:
                found.append(f"width {wide / high:.2f} of the height")
            return found

        font, old = TTFont(ROOT / self.COPIES["desktop"]), TTFont(io.BytesIO(self.released(self.COPIES["desktop"])))
        for name in ("Home", "HomeSolid"):
            with self.subTest(name=name):
                self.assertEqual(faults(font, name), [])
                self.assertTrue(faults(old, name))
                self.assertTrue(faults(font, name, 0.85))
                self.assertTrue(faults(font, name, 1.15))

    def test_specimen_coverage(self):
        import csv
        home = s.SOURCE.parent
        with (home / "docs/codepoints.csv").open() as f:
            slots = {r["codepoint"]: r for r in csv.DictReader(f)}
        with (home / "docs/gaps.csv").open() as f:
            gaps = {r["codepoint"] for r in csv.DictReader(f)}
        self.assertEqual(len(slots), 1578)
        # From the lists of Windows, the verdicts and the historical face, not from another generated table.
        approved = {n for n, r in s.decode(s.input_file(s.SOURCE / "approvals.json")).items() if r["verdict"] == "approve"}
        manifest = s.decode(s.input_file(s.SOURCE / "sdk/icons/manifest.json"))
        aliases = s.decode(s.input_file(s.SOURCE / "sdk/icons/legacy-aliases.json"))
        filled = {r["codepoint"][2:] for r in manifest if r["name"] in approved}
        filled |= {p[2:] for p, n in aliases.items() if n in approved}
        face = s.ft.Face(str(FIX / "Iodine-Regular.ttf"))
        self.assertEqual(gaps, {f"{p:04X}" for p in s.slots if f"{p:04X}" not in filled and not face.get_char_index(p)})
        manifest_names = {r["codepoint"][2:]: r["name"] for r in manifest}
        orientations = {"F614": "DoublePortrait", "F615": "DoubleLandscape", "F616": "SinglePortrait", "F617": "SingleLandscape"}
        for point, name in orientations.items():
            self.assertEqual((manifest_names[point], slots[point]["mdl2_name"]), (name, name))
            self.assertEqual(slots[point]["iodine_glyph"], "sdk." + name if name in approved else "")
        self.assertEqual(gaps, {k for k, v in slots.items() if not v["iodine_glyph"]})
        with (home / "docs/sources.csv").open() as f:
            rows = {int(r["codepoint"], 16): r for r in csv.DictReader(f)}
        mapping = json.loads((home / "docs/iodine-map.json").read_text())
        self.assertEqual(set(mapping), {r["codepoint"] for r in rows.values() if r["source"] != "empty"})
        for r in rows.values():
            code = r["codepoint"]
            if code in slots:
                self.assertEqual(slots[code]["iodine_glyph"], r["iodine_glyph"])
            if code in mapping:
                self.assertEqual(mapping[code]["source"], r["drawing"])
                self.assertEqual(mapping[code]["glyph"], r["iodine_glyph"])
        for page in (home / "specimen/index.html", ROOT / "site/iodine/index.html"):
            text = page.read_text()
            self.assertIn(f"{len(slots) - len(gaps):,}", text)
            self.assertIn("1,578", text)
            data, _ = json.JSONDecoder().raw_decode(text.split("const D=", 1)[1])
            self.assertEqual(len(data), len(rows))
            self.assertEqual({r[0] for r in data}, rows.keys())
            for cp, _, _, present, _, label in data:
                self.assertEqual(bool(present), bool(rows[cp]["iodine_glyph"]))
                if present:
                    self.assertIn(rows[cp]["source"], label)
                    self.assertIn(rows[cp]["drawing"], label)

    def test_specimen_search(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as api:
            browser = api.chromium.launch(args=["--allow-file-access-from-files"])
            try:
                for path in (s.SOURCE.parent / "specimen/index.html", ROOT / "site/iodine/index.html"):
                    page = browser.new_page(viewport={"width": 360, "height": 800}, offline=True)
                    page.goto(path.as_uri())
                    page.evaluate("document.fonts.ready")
                    self.assertTrue(page.locator("nav .scroll").evaluate("e=>e.scrollWidth<=e.clientWidth"))
                    for query, label in (("CalculatorBackspace", "SDK CalculatorBackspace"),
                                         ("E001", "SDK legacy alias CheckMark"), ("E750", "SDK BackSpaceQWERTY")):
                        page.fill("#q", query)
                        self.assertEqual(page.locator("#count").inner_text(), "1 code point")
                        self.assertIn(label, page.locator("#tiles .tile").get_attribute("title"))
                    page.close()
            finally:
                browser.close()

    def test_return_to_empty_slot(self):
        import csv
        import runpy
        import shutil
        mapping = json.loads((s.SOURCE.parent / "docs/iodine-map.json").read_text())
        returned = {"E9AE", "EC57", "ED1F", "F136", "F616"}  # The build with a refused F616 is in tests/rebuild_remaining.py.
        with (s.SOURCE.parent / "docs/codepoints.csv").open() as stream:
            s_points = {int(r["codepoint"], 16) for r in csv.DictReader(stream)}
        for cp in returned:
            del mapping[cp]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("gaps.csv", "iodine.css"):
                shutil.copyfile(s.SOURCE.parent / "docs" / name, folder / name)
            runpy.run_path(str(s.SOURCE / "icon_coverage.py"))["generate"](folder, mapping)
            with (folder / "gaps.csv").open() as stream:
                gaps = {r["codepoint"]: r["group"] for r in csv.DictReader(stream)}
            self.assertEqual(len(gaps), 1578 - sum(int(code, 16) in s_points for code in mapping))
            self.assertEqual(gaps["E9AE"], "IME and keyboard keys")
            self.assertEqual(gaps["F136"], "Status overlays and badges")
            self.assertEqual(gaps["ED1F"], gaps["EC57"])
            self.assertIn("F616", gaps)
            self.assertNotIn("F617", gaps)

class Sync(unittest.TestCase):
    def test_status_and_real_history(self):
        import sdk_history as sdk
        import subprocess
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def git(*args):
                return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                                                *args], cwd=root).decode().strip()

            git("init", "-q", "-b", "main")
            git("config", "uploadpack.allowFilter", "true")
            git("config", "uploadpack.allowAnySHA1InWant", "true")
            for path in s.METADATA | {"icons/regular/Add.svg", "icons/regular/Add.20.svg"}:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"{}")
            git("add", ".")
            git("commit", "-qm", "old")
            pin = git("rev-parse", "HEAD")
            git("commit", "--allow-empty", "-qm", "same")
            with patch.object(sdk, "REMOTE", root.as_uri()), patch.object(sdk, "newest", lambda: git("rev-parse", "main")):
                # A commit advertised as held during a filtered fetch can
                # cause the server to omit the very blobs requested.
                command = sdk.rebuild.command
                trace = root / "negotiation.log"

                def observe(argv, *args, **kwargs):
                    if "fetch" in argv:
                        kwargs["env"]["GIT_TRACE_PACKET"] = str(trace)
                    return command(argv, *args, **kwargs)

                with patch.object(sdk.rebuild, "command", observe):
                    old, main, tip = sdk.compare(pin)
                packets = trace.read_text()
                self.assertIn("want ", packets)
                self.assertNotIn("have ", packets)
                self.assertEqual(old, main)
                self.assertNotEqual(tip, pin)
                for bad in ("main", "a"*40):
                    with self.assertRaisesRegex(ValueError, "SDK main"):
                        sdk.compare(bad)
                (root / "icons/regular/Add.20.svg").write_bytes(b"new")
                git("commit", "-qam", "change")
                old, main, tip = sdk.compare(pin)
                self.assertEqual(main["icons/regular/Add.20.svg"], b"new")
                self.assertEqual(old["icons/regular/Add.20.svg"], b"{}")
                (root / "icons/regular/Add.svg").unlink()
                (root / "icons/regular/Add.svg").symlink_to("Add.20.svg")
                git("commit", "-qam", "link")
                with self.assertRaisesRegex(sdk.Unavailable, "unsafe"):
                    sdk.compare(pin)


    def test_scheduled_drift(self):
        import os
        import shutil
        import subprocess
        import yaml
        workflow = yaml.load((ROOT / ".github/workflows/pack.yml").read_text(), Loader=yaml.BaseLoader)
        self.assertIn({"cron": "17 4 * * *"}, workflow["on"]["schedule"])
        steps = workflow["jobs"]["check"]["steps"]
        step, = [item for item in steps if "tools/symbols.py status" in item.get("run", "")]
        self.assertEqual(step, {"if": "github.event_name != 'pull_request'", "env": {"GH_TOKEN": "${{ github.token }}"},
                                "run": "python3 tools/symbols.py status"})
        self.assertLess(steps.index(step), next(i for i, item in enumerate(steps) if "unittest" in item.get("run", "")))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "tools", root / "tools", ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
            for name in ("families/iodine", "docs/reviews/02-fonts/iodine"):
                shutil.copytree(ROOT / name, root / name)
            for name in ("system/Iodine-Regular.ttf", "pack/family-rows.json"):
                (root / name).parent.mkdir()
                shutil.copyfile(ROOT / name, root / name)
            pin = root / "families/iodine/source/symbols.json"
            pin.write_text('{"sdk":"main"}')
            result = subprocess.run(["bash", "-e", "-c", step["run"]], cwd=root,
                                    env=dict(os.environ, GITHUB_EVENT_NAME="schedule"), capture_output=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(b"drift: 'expected full commit on SDK main'", result.stderr)

    def test_assignment_drift(self):
        from fontTools.ttLib import TTFont
        pin = s.decode((s.SOURCE / "symbols.json").read_bytes())
        records = s.decode((s.SOURCE / "approvals.json").read_bytes())
        files = {path: (s.SOURCE / "sdk" / path).read_bytes() for path in pin["files"]
                 if (s.SOURCE / "sdk" / path).is_file()}
        rows, artists = s.inventory(files, offline=True)
        approved = s.decisions(pin, rows, artists, records, s.decode(s.RECEIPTS.read_bytes()))
        table = (s.SOURCE.parent / "docs/sources.csv").read_bytes()
        ttf = (ROOT / "system/Iodine-Regular.ttf").read_bytes()
        line, = [r for r in table.splitlines(keepends=True) if r.startswith(b"E94F,")]
        for bad in (table.replace(line, b""), table.replace(line, line.replace(b"SDK", b"Fluent")),
                    table.replace(b"E001,SDK,", b"E001,empty,"), table+b"0000,SDK,sdk.Add,Add,alias\n"):
            with self.assertRaisesRegex(ValueError, "SDK row"):
                s.verify_assignments(files, rows, approved, bad, ttf)
        with self.assertRaises(Exception):
            s.verify_assignments(files, rows, approved, table, b"bad")
        for fault in ("alias", "extra", "both", "bitmap", "outline"):
            font = TTFont(io.BytesIO(ttf))
            if fault == "bitmap":
                self.assertTrue(any(font["EBDT"].strikeData[0]["sdk.Add"].imageData))
                font["EBDT"].strikeData[0]["sdk.Add"].imageData = bytes(400)
            elif fault == "outline":
                font["glyf"]["sdk.Add"].coordinates[0] = (1, 1)
            else:
                for sub in font["cmap"].tables:
                    if sub.isUnicode():
                        if fault == "extra":
                            sub.cmap[0x0101] = "sdk.Add"
                        else:
                            sub.cmap.pop(0xE001 if fault == "alias" else 0xE94F, None)
            stream = io.BytesIO()
            font.save(stream)
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                s.verify_assignments(files, rows, approved, table.replace(line, b"") if fault == "both" else table,
                                     stream.getvalue())

    def test_drawing_changes_and_transport(self):
        import os
        sdk = s.sdk_history
        files = {name: (s.SOURCE / "sdk" / name).read_bytes() for name in s.METADATA - {"icons/README.md"}}
        row = dict(s.decode(files["icons/manifest.json"])[0], styles=["regular"])
        key = "icons/review/artists.json"
        files.update({"icons/README.md": b"", "icons/manifest.json": json.dumps([row]).encode(),
                      key: b'{"Add":"Claude Opus"}', "icons/legacy-aliases.json": b"{}"})
        svg = (s.SOURCE / "sdk" / s.drawing("Add")).read_bytes()
        files["icons/regular/Add.svg"] = svg.replace(b"0 0 20 20", b"0 0 16 16")
        files[s.drawing("Add")] = svg
        for path, data in ((key, b'{"Add":"Other"}'), ("icons/legacy-aliases.json", b'{"U+E001":"Add"}'),
                           ("icons/regular/Add.svg", files["icons/regular/Add.svg"]+b" ")):
            self.assertEqual(s.changes(files, dict(files, **{path: data})),
                             {"changed": ["Add"], "new": [], "removed": []})
        for path, data in ((key, b'{"Add":"a","Add":"b"}'), (key, b"\xff"),
                           (s.drawing("Add"), b"<!DOCTYPE svg>" + svg)):
            with self.assertRaises(ValueError):
                s.changes(files, dict(files, **{path: data}))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with patch.dict(os.environ, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="alias.untrusted",
                            GIT_CONFIG_VALUE_0="!touch seen"):
                with self.assertRaises(sdk.Unavailable):
                    sdk.git(folder, "untrusted")
                self.assertFalse((folder / "seen").exists())
                self.assertEqual(sdk.git(folder, "config", "--get", "core.hooksPath"), b"/dev/null\n")
                self.assertEqual(sdk.git(folder, "config", "--get", "credential.helper"), b"\n")
            import select
            for cancel in (False, True):
                import threading
                import signal
                handler = threading.Timer(0.5, os.kill, args=(os.getpid(), signal.SIGTERM))
                if cancel:
                    handler.start()
                try:
                    with self.assertRaisesRegex(sdk.Unavailable, "cancelled" if cancel else "timed out"):
                        sdk.git(folder, "-c", "alias.stall=!sleep 15 & echo $! > pid; wait", "stall",
                                seconds=3 if cancel else 0.5)
                finally:
                    handler.cancel()
                pid = int((folder / "pid").read_text())
                (folder / "pid").unlink()
                try:
                    fd = os.pidfd_open(pid)
                except ProcessLookupError:
                    continue
                try:
                    self.assertTrue(select.select([fd], [], [], 1)[0])
                finally:
                    os.close(fd)
            with patch.object(sdk, "LIMIT", 8), self.assertRaises(sdk.Unavailable):
                sdk.git(folder, "version")
            self.assertIn(b"git version", sdk.git(folder, "version"))
            self.assertFalse(list(folder.iterdir()))
        stream = io.StringIO()
        with redirect_stderr(stream), patch.object(sdk, "compare", side_effect=sdk.Unavailable("test")):
            self.assertEqual(s.main(["status"]), 2)
        self.assertIn("unavailable", stream.getvalue())

    def test_snapshot_change_and_retry(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "families/iodine/source"
            shutil.copytree(s.SOURCE / "sdk", src / "sdk")
            for name in ("symbols.json", "approvals.json"):
                shutil.copyfile(s.SOURCE / name, src / name)
            (root / "system").mkdir()
            (src.parent / "docs").mkdir()
            shutil.copyfile(s.SOURCE.parent / "docs/sources.csv", src.parent / "docs/sources.csv")
            shutil.copyfile(ROOT / "system/Iodine-Regular.ttf", root / "system/Iodine-Regular.ttf")
            receipts = root / "receipts.json"
            shutil.copyfile(s.RECEIPTS, receipts)
            pin = s.decode((src / "symbols.json").read_bytes())
            files = {}
            for path in pin["files"]:
                local = src / "sdk" / path
                if local.exists():
                    files[path] = local.read_bytes()
                elif path.endswith(".svg"):
                    data = (src / "sdk" / s.drawing(Path(path).name.split(".")[0])).read_bytes()
                    files[path] = data if ".20." in path else data.replace(b"0 0 20 20", b"0 0 16 16")
                else:
                    files[path] = b"fixture"
            pin["files"] = {k: s.digest(v) for k, v in files.items()}
            (src / "symbols.json").write_text(json.dumps(pin))
            artists = "icons/review/artists.json"
            main = dict(files)
            main[artists] = json.dumps(dict(s.decode(files[artists]), Add="Other")).encode()

            def compete(commit):
                path = src / "approvals.json"
                path.rename(src / "saved")
                (src / "saved").rename(path)
                return files, main, commit

            from contextlib import redirect_stdout
            stream = io.StringIO()
            with patch.multiple(s, ROOT=root, SOURCE=src, RECEIPTS=receipts), redirect_stderr(stream), \
                    redirect_stdout(stream), patch.object(s, "archive_digest", return_value=pin["archive_sha256"]):
                with patch.object(s.sdk_history, "compare", side_effect=compete):
                    self.assertEqual(s.main(["status"]), 1)
                self.assertIn("changed during publication", stream.getvalue())
                with patch.object(s.sdk_history, "compare", return_value=(files, main, pin["sdk"])):
                    # New records beside a font that was not published yet are refused until it is.
                    desktop = root / "system/Iodine-Regular.ttf"
                    desktop.write_bytes((FIX / "Iodine-Regular.ttf").read_bytes())
                    self.assertEqual(s.main(["status"]), 1)
                    shutil.copyfile(ROOT / "system/Iodine-Regular.ttf", desktop)
                    self.assertEqual(s.main(["status"]), 0)
                    self.assertIn("changed (1): Add", stream.getvalue())
                    records = s.decode((src / "approvals.json").read_bytes())
                    records.pop("Add")
                    (src / "approvals.json").write_text(json.dumps(records))
                    self.assertEqual(s.main(["status"]), 1)
                    self.assertIn("missing or unexpected verdict", stream.getvalue())

    def test_large_population_and_provenance(self):
        import resource
        sdk = s.sdk_history
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        with s.descriptors(1204):
            self.assertGreater(resource.getrlimit(resource.RLIMIT_NOFILE)[0], 1204)
        self.assertEqual(resource.getrlimit(resource.RLIMIT_NOFILE), (soft, hard))
        pin = s.decode((s.SOURCE / "symbols.json").read_bytes())
        path = "icons/manifest.json"
        data = b" " * 195596
        self.assertGreaterEqual(sdk.maximum(path), len(data))
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "test.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr(f"ImpossibleSDK-{pin['sdk']}/{path}", data)
            self.assertEqual(s.sources(dict(pin, files={path: s.digest(data)}), archive)[path], data)
        with patch.object(s, "archive_digest", return_value=pin["archive_sha256"]):
            for changed in (dict(pin, archive_sha256="0"*64), dict(pin, baseline=dict(pin["baseline"], sha256="0"*64))):
                with self.assertRaises(ValueError):
                    s.provenance(changed)
        with patch.object(sdk, "git", return_value=b"100644 blob abcd\ticons/\xff.svg\0"):
            with self.assertRaisesRegex(sdk.Unavailable, "encoding"):
                sdk.tree(ROOT, "main")

    def test_standalone_with_installed_dependencies(self):
        import runpy
        from unittest.mock import Mock
        # Hosted Python already has the pinned imports in its base environment.
        with patch.object(sys, "prefix", sys.base_prefix), patch.object(sys, "argv", ["symbols.py", "status"]), \
                patch("os.execvp", side_effect=AssertionError("recursive launch")), \
                patch.object(s.sdk_history, "compare", side_effect=s.sdk_history.Unavailable("fixture")), \
                redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
            runpy.run_path(str(ROOT / "tools/symbols.py"), run_name="__main__")
        self.assertEqual(result.exception.code, 2)
        with patch.dict(sys.modules, {"symbols": Mock()}):
            module = runpy.run_path(str(ROOT / "tests/symbol_update.py"))
            self.assertEqual(Path(module["s"].__file__), ROOT / "tools/symbols.py")
