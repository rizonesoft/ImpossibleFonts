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
        with self.assertRaisesRegex(AssertionError, "Add"):
            self.check_ink(s.ft.Face(data))

    def check_ink(self, face):
        from PIL import ImageChops
        records = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        for name, record in records.items():
            if record["verdict"] != "approve":
                continue
            svg = s.input_file(s.SOURCE / "sdk" / s.drawing(name))
            point = record["entry"]["codepoint"]
            face.set_pixel_sizes(0, 20)
            face.load_char(int(point[2:], 16), s.ft.FT_LOAD_RENDER)
            slot = face.glyph
            self.assertEqual((slot.bitmap_left, slot.bitmap_top, slot.bitmap.pitch, slot.bitmap.rows),
                             (0, 20, 20, 20), name)
            self.assertEqual(bytes(slot.bitmap.buffer), s.svg_mask(svg, 20).tobytes(), name)
            face.set_pixel_sizes(0, 200)
            face.load_char(int(point[2:], 16), s.ft.FT_LOAD_RENDER | s.ft.FT_LOAD_NO_BITMAP | s.ft.FT_LOAD_NO_HINTING)
            bitmap = slot.bitmap
            ink = Image.frombytes("L", (bitmap.width, bitmap.rows), bytes(bitmap.buffer), "raw", "L", bitmap.pitch)
            cell = Image.new("L", (200, 200))
            cell.paste(ink, (slot.bitmap_left, 200-slot.bitmap_top))
            self.assertEqual(sum(cell.tobytes()), sum(ink.tobytes()), name)
            target = s.svg_mask(svg, 200)
            difference = sum(ImageChops.difference(target, cell).tobytes()) / sum(target.tobytes())
            self.assertLess(difference, 0.025, name)

    def test_all_assignments_and_copies(self):
        import csv
        from fontTools.ttLib import TTFont
        home = s.SOURCE.parent
        old = TTFont(FIX / "Iodine-Regular.ttf")
        approved = s.decode(s.input_file(s.SOURCE / "approvals.json"))
        mappings = {int(r["entry"]["codepoint"][2:], 16): "sdk." + name for name, r in approved.items()
                    if r["verdict"] == "approve"}
        aliases = s.decode(s.input_file(s.SOURCE / "sdk/icons/legacy-aliases.json"))
        legacy = {int(k[2:], 16): "sdk." + v for k, v in aliases.items()}
        self.assertEqual(mappings[0xE94F], "sdk.CalculatorBackspace")
        self.assertFalse(mappings.keys() & {0xE750, 0xE925, 0xE926, 0xEB96})
        expected = old.getBestCmap() | mappings | legacy
        self.assertEqual(len(expected), 1036)
        with (home / "docs/sources.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        points = set()
        for path in (s.SOURCE / "data").glob("segoe-*.csv"):
            with path.open() as stream:
                points.update(int(r["codepoint"], 16) for r in csv.DictReader(stream))
        self.assertEqual(len(points), 1578)
        self.assertEqual(len(rows), 1591)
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
            self.assertEqual(font["name"].getDebugName(5), "Version 1.002")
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

    def test_specimen_coverage(self):
        import csv
        home = s.SOURCE.parent
        with (home / "docs/codepoints.csv").open() as f:
            slots = {r["codepoint"]: r for r in csv.DictReader(f)}
        with (home / "docs/gaps.csv").open() as f:
            gaps = {r["codepoint"] for r in csv.DictReader(f)}
        self.assertEqual(len(slots), 1578)
        self.assertEqual(len(gaps), 557)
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
            self.assertIn("1,021", text)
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
                                         ("E001", "SDK legacy alias CheckMark"), ("E750", "Fluent")):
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
        returned = {"E9AE", "EC57", "ED1F", "F136"}
        for cp in returned:
            del mapping[cp]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("gaps.csv", "iodine.css"):
                shutil.copyfile(s.SOURCE.parent / "docs" / name, folder / name)
            runpy.run_path(str(s.SOURCE / "icon_coverage.py"))["generate"](folder, mapping)
            with (folder / "gaps.csv").open() as stream:
                gaps = {r["codepoint"]: r["group"] for r in csv.DictReader(stream)}
            self.assertEqual(len(gaps), 561)
            self.assertEqual(gaps["E9AE"], "IME and keyboard keys")
            self.assertEqual(gaps["F136"], "Status overlays and badges")
            self.assertEqual(gaps["ED1F"], gaps["EC57"])
