"""Offline checks for reviewed SDK drawings and the historical comparison face."""
from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import symbols as s

FIX = ROOT / "tests/fixtures/symbols"


class Symbols(unittest.TestCase):
    def setUp(self):
        self.pin = s.decode(s.input_file(s.SOURCE / "symbols.json"))
        self.records = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        self.receipts = s.decode(s.input_file(s.RECEIPTS))
        self.rows = {n: r["entry"].copy() for n, r in self.records.items()}
        self.artists = {n: r["artist"] for n, r in self.records.items()}
        self.svg = (FIX / "Settings.20.svg").read_bytes()
        self.face = s.ft.Face(str(FIX / "Iodine-Regular.ttf"))

    def approved(self):
        return s.decisions(self.pin, self.rows, self.artists, self.records, self.receipts)

    def test_pinned_population(self):
        hashes = self.pin["files"]
        # SDK writes these two inputs with one space of indentation and a final LF.
        for path, value in (("manifest.json", list(self.rows.values())), ("review/artists.json", self.artists)):
            self.assertEqual(s.digest((json.dumps(value, indent=1) + "\n").encode()), hashes["icons/" + path])
        self.assertEqual(len(self.rows), 204)
        self.assertEqual(len(self.approved()), 199)
        self.assertEqual(len(self.receipts), 5)
        self.assertEqual(len(set(r["reason"] for r in self.records.values())), 204)
        svg_paths = {f"icons/{style}/{n}{suffix}.svg" for n, row in self.rows.items()
                     for style in row["styles"] for suffix in ("", ".20")}
        self.assertEqual(set(hashes), svg_paths | s.METADATA)
        self.assertEqual(s.digest((FIX / "LICENSE-SDK.txt").read_bytes()), hashes["LICENSE"])
        self.assertEqual(s.digest(self.svg), hashes[s.drawing("Settings")])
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
        with patch.dict(self.records["Important"], runner="approve", verdict="approve"), self.assertRaises(ValueError):
            self.approved()

    def test_refusals(self):
        name = "SkipBack10"
        record = self.records[name]
        msg = s.reconcile(self.receipts, name, record)
        self.assertEqual(msg["id"], record["message"])
        self.assertEqual(msg["key"], f"iodine:{name}:{record['sha256']}")
        self.assertIsNone(s.reconcile([dict(msg, key="wrong")], name, record))
        for key, value in (("body", "unrelated"), ("to", "impossible/main"), ("id", "unknown"), ("key", "wrong")):
            with patch.dict(self.receipts[self.receipts.index(msg)], {key: value}), self.assertRaises(ValueError):
                self.approved()
        with patch.dict(record, message=self.records["Color"]["message"]), self.assertRaises(ValueError):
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

    def test_settings_and_empty_cells(self):
        missing = {n for n, row in self.rows.items() if not self.face.get_char_index(int(row["codepoint"][2:], 16))}
        self.assertEqual(missing, {"DashKey", "PlaybackRate1x", "SubtitlesAudio", "StatusCircleOuter"})
        for name in missing:
            svg = (FIX / f"{name}.20.svg").read_bytes()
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
                with patch.object(Path, "write_bytes", side_effect=error), self.assertRaises(type(error)):
                    s.ramp.publish(output, {"Settings.png": b"partial"})
                self.assertFalse(output.exists())
            s.ramp.publish(output, {"Settings.png": s.card(self.rows["Settings"], self.svg, self.face)})
            with self.assertRaises(FileExistsError):
                s.ramp.publish(output, {})
            self.assertEqual(s.digest((output / "Settings.png").read_bytes()), self.records["Settings"]["card_sha256"])

    def test_review_replacement(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(s, "ROOT", Path(folder)), patch.object(
                s, "SOURCE", Path(folder) / "source"):
            s.SOURCE.mkdir()
            draft = s.ROOT / "build" / "draft"
            draft.mkdir(parents=True)
            names = ("symbols.json", "approvals.json")
            for name, data in zip(names, (self.pin, self.records)):
                (s.SOURCE / name).write_bytes(b"{}")
                (draft / name).write_text(json.dumps(data))

            def unchanged():
                self.assertEqual(set(s.SOURCE.iterdir()), {s.SOURCE / n for n in names})
                for n in names:
                    self.assertEqual((s.SOURCE / n).read_bytes(), b"{}")

            with self.assertRaisesRegex(ValueError, "wrong hash"):
                with patch.object(s, "validate", side_effect=ValueError("wrong hash")):
                    s.install(draft)
            unchanged()

            def validate(pin, records):
                self.assertEqual(pin, self.pin)
                self.assertEqual(records, self.records)
                return s.decisions(pin, self.rows, self.artists, records, self.receipts)

            replace = Path.replace

            def interrupt(path, target):
                if path.name == "approvals.json":
                    raise KeyboardInterrupt()
                return replace(path, target)

            with patch.object(s, "validate", validate):
                with patch.object(Path, "write_bytes", side_effect=OSError("disk full")), self.assertRaises(OSError):
                    s.install(draft)
                unchanged()
                with patch.object(Path, "replace", interrupt), self.assertRaises(KeyboardInterrupt):
                    s.install(draft)
                unchanged()
                self.assertEqual(len(s.install(draft)), 199)
            for name in names:
                self.assertEqual((s.SOURCE / name).read_bytes(), (draft / name).read_bytes())
