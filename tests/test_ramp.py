"""Cross-check the installed interface faces against the OS menu and role geometry."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from fontTools.ttLib import TTFont
import freetype as ft
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ramp
import widths

EVIDENCE = ROOT / "docs/reviews/02-fonts/selenium-ui"
REFERENCES = ROOT / "tests/fixtures/selawik"
SYSTEM = ROOT / "system"


class Ramp(unittest.TestCase):
    def test_title(self):
        face = ramp.Face((SYSTEM / "SeleniumUI-Semibold.ttf").read_bytes())
        metrics, _ = face.draw("Help", 28)
        self.assertEqual(ramp.placement(face.face, 28, 36, metrics[2], metrics[4]), (30, 0, 1))
        self.assertEqual(ramp.fit_baseline(30, 36, -21, 7), 29)
        with self.assertRaisesRegex(ValueError, "cannot fit"):
            ramp.fit_baseline(30, 26, -21, 7)

    def test_report(self):
        result = ramp.render(SYSTEM, REFERENCES)
        self.assertEqual(set(result), {"Regular.png", "Semibold.png", "Bold.png",
                                       "labels.csv", "roles.csv", "stems.csv"})
        for name, data in result.items():
            reference = (EVIDENCE / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).digest(), hashlib.sha256(reference).digest(), name)

    def test_runtime(self):
        with patch.object(ft, "version", return_value=(2, 12, 1)), self.assertRaisesRegex(ValueError, "FreeType"):
            ramp.runtime()
        with patch.object(ft, "FT_Property_Get", return_value=1), self.assertRaisesRegex(ValueError, "interpreter"):
            ramp.runtime()
        with patch.object(hb, "version_string", return_value="0"), self.assertRaisesRegex(ValueError, "HarfBuzz"):
            ramp.runtime()

    def test_output_boundary(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            build = root / "build"
            outside = root / "OS"
            outside.mkdir()
            build.symlink_to(outside)
            with patch.object(ramp, "ROOT", root):
                for path in (outside / "sheet", build / "sheet", build / ".." / "sheet"):
                    with self.assertRaisesRegex(ValueError, "build"):
                        ramp.publish(path, {})
            self.assertEqual(list(outside.iterdir()), [])
            link = root / "link"
            link.symlink_to(REFERENCES)
            with self.assertRaisesRegex(ValueError, "selawk.ttf"):
                ramp.font_bytes(link / "selawk.ttf")

    def test_swapped_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            path.write_bytes(b"first")
            initial = path.lstat()
            original = Path.lstat

            def swap(p):
                seen = original(p)
                if p == path and seen.st_ino == initial.st_ino:
                    p.unlink()
                    p.symlink_to(SYSTEM / "manifest.json")
                return seen

            with patch.object(Path, "lstat", swap), self.assertRaises(ValueError):
                ramp.font_bytes(path)

    def test_manifest_change(self):
        with tempfile.TemporaryDirectory() as folder:
            system = Path(folder) / "system"
            system.mkdir()
            manifest = system / "manifest.json"
            manifest.write_bytes((SYSTEM / manifest.name).read_bytes())
            read = ramp.font_bytes

            def replace(path, digest=None):
                if path == manifest:
                    return read(path)
                manifest.write_bytes(b"{}")
                return read(SYSTEM / path.name, digest)

            with patch.object(ramp, "font_bytes", replace), self.assertRaisesRegex(ValueError, "manifest"):
                ramp.selenium_faces(system)

    def test_publish_directory_replacement(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(ramp, "ROOT", Path(folder)):
            root = Path(folder)
            build, saved, outside = (root / name for name in ("build", "saved", "outside"))
            outside.mkdir()
            build.mkdir()
            create = tempfile.TemporaryDirectory
            install = ramp.install_directory

            def swap():
                build.rename(saved)
                build.symlink_to(outside, target_is_directory=True)

            def stage(*args, **kwargs):
                swap()
                return create(*args, **kwargs)

            def commit(*args, **kwargs):
                swap()
                return install(*args, **kwargs)

            for owner, name, callback in ((tempfile, "TemporaryDirectory", stage),
                                           (ramp, "install_directory", commit)):
                with self.subTest(step=name), patch.object(owner, name, callback):
                    with self.assertRaises((ValueError, OSError)):
                        ramp.publish(build / "proposal", {"symbols.json": b"draft"})
                    self.assertFalse(list(outside.iterdir()))
                    build.unlink()
                    saved.rename(build)
            self.assertEqual((build / "proposal/symbols.json").read_bytes(), b"draft")

    def test_partial_delivery(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(ramp, "ROOT", Path(folder)):
            folder = Path(folder) / "build"
            folder.mkdir()
            root = Path(folder)
            prior = root / "prior"
            target = root / "next"
            files = {"first": b"one", "second": b"two"}
            ramp.publish(prior, files)
            with self.assertRaises(FileExistsError):
                ramp.publish(prior, files)
            write = ramp.write_result
            for error in (OSError("disk full"), KeyboardInterrupt()):
                def interrupt(directory, name, data):
                    if name == "second":
                        raise error
                    return write(directory, name, data)
                with patch.object(ramp, "write_result", interrupt), self.assertRaises(type(error)):
                    ramp.publish(target, files)
                self.assertEqual(list(root.iterdir()), [prior])
                self.assertEqual((prior / "second").read_bytes(), b"two")
            with patch.object(ramp, "install_directory", side_effect=KeyboardInterrupt()), self.assertRaises(KeyboardInterrupt):
                ramp.publish(target, files)
            self.assertFalse(target.exists())
            with tempfile.TemporaryDirectory(dir=root) as other:
                occupied = root / "occupied"
                occupied.mkdir()
                with self.assertRaises(FileExistsError):
                    fd = ramp.os.open(root, ramp.os.O_DIRECTORY)
                    try:
                        ramp.install_directory(Path(other).name, occupied.name, source_fd=fd, destination_fd=fd)
                    finally:
                        ramp.os.close(fd)
            ramp.publish(target, files)
            self.assertEqual((target / "second").read_bytes(), b"two")

    def test_references(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "selawk.ttf"):
                ramp.render(SYSTEM, root)
            (root / "selawk.ttf").write_bytes((REFERENCES / "selawkb.ttf").read_bytes())
            with self.assertRaisesRegex(ValueError, "wrong reference"):
                ramp.render(SYSTEM, root)

    def test_actual_stems(self):
        rows = read("stems.csv")
        self.assertEqual(len(rows), 195)
        for row in rows:
            coverage = [int(row[k]) for k in ("left", "middle", "right") if row[k]]
            self.assertLess(max(coverage) - min(coverage), 255 / 4, row)
        with TTFont(SYSTEM / "SeleniumUI-Regular.ttf") as font:
            glyph = font["glyf"]["H"]
            # Shift the inner left edge to widen only the left stem.
            inner = sorted(set(x for x, y in glyph.coordinates))[1]
            for i, (x, y) in enumerate(glyph.coordinates):
                if x == inner:
                    glyph.coordinates[i] = (x + 90, y)
            broken = io.BytesIO()
            font.save(broken)
            mask = ramp.Face(broken.getvalue()).draw("H", 28)[1]
            left, right = ramp.stems(mask, "H")
            self.assertGreater(abs(left - right), 255 / 4)

    def test_kerning_is_not_character_width(self):
        path = SYSTEM / "SeleniumUI-Regular.ttf"
        with TTFont(path) as font:
            original = widths.fingerprint(widths.layout(font))
            font["GPOS"].table.FeatureList.FeatureRecord[0].FeatureTag = "test"
            self.assertEqual(widths.fingerprint(widths.layout(font)), original)
            altered = io.BytesIO()
            font.save(altered)
        changed = ramp.Face(altered.getvalue())
        regular = ramp.Face(path.read_bytes())
        self.assertTrue(any(regular.draw(label, 14)[0][-1] != changed.draw(label, 14)[0][-1]
                            for label in MENU))

    def test_matrix(self):
        rows = read("labels.csv")
        expected = {}
        for style, ref in (("Regular", "selawk.ttf"), ("Semibold", "selawksb.ttf"), ("Bold", "selawkb.ttf")):
            inputs = (SYSTEM / f"SeleniumUI-{style}.ttf", REFERENCES / ref)
            faces = [(ft.Face(str(p)), hb.Font(hb.Face(p.read_bytes()))) for p in inputs]
            for size in (*range(9, 17), 18, 20, 28, 40, 68):
                for label in MENU:
                    new, old = [independent(face, font, size, label) for face, font in faces]
                    key = (style, str(size), label)
                    expected[key] = (*new, *old, new[0] - old[0], new[4] - new[2] - old[4] + old[2])

        def check(items):
            self.assertEqual(len(items), 429)
            self.assertEqual({tuple(r.values())[:3] for r in items}, set(expected))
            for row in items:
                values = tuple(row.values())
                self.assertEqual(values[3:], tuple(map(str, expected[values[:3]])), values[:3])

        check(rows)
        swapped = rows.copy()
        first_bold = next(i for i, row in enumerate(rows) if row["style"] == "Bold")
        swapped[0] = dict(rows[first_bold], style="Regular")
        swapped[first_bold] = dict(rows[0], style="Bold")
        self.assertEqual([tuple(r.values())[:3] for r in rows], [tuple(r.values())[:3] for r in swapped])
        for bad in (rows[:-1], swapped,
                    [dict(rows[0], delta64="999"), *rows[1:]]):
            with self.assertRaises(AssertionError):
                check(bad)

        boxes = read("roles.csv")
        self.assertEqual(len(boxes), 88)
        self.assertEqual({(r["role"], r["label"]) for r in boxes},
                         {(role, label) for role in GEOMETRY for label in MENU})
        metrics = (ROOT / "families/selenium-ui/docs/README.md").read_text()
        for style in ("Regular", "Semibold", "Bold"):
            with TTFont(SYSTEM / f"SeleniumUI-{style}.ttf") as font:
                h = font["hhea"]
                self.assertEqual((font["head"].unitsPerEm, h.ascent, h.descent, h.lineGap), (2048, 2210, -514, 0))
        for row in boxes:
            role = row["role"]
            size, line, style, fitted = GEOMETRY[role]
            rounded = round(line / 2 + size * 848 / 2048)
            _, _, top, _, bottom, *_ = expected[style, str(size), row["label"]]
            self.assertEqual(tuple(map(int, list(row.values())[2:])),
                             (line, rounded, max(0, -top - rounded), max(0, bottom + rounded - line), fitted))
            self.assertGreaterEqual(top + fitted, 0)
            self.assertLessEqual(bottom + fitted, line)
            self.assertIn(f"| {role} | {size} | {line} | {2210*size/2048:.3f} | {-514*size/2048:.3f} | 0 | {fitted} |",
                          metrics)


MENU = ("About", "All Programs", "Terminal", "Computer", "Documents", "Pictures", "Music",
        "Downloads", "Control Panel", "Help", "Search programs and files")
GEOMETRY = {
    "Caption": (12, 16, "Regular", 13), "Body": (14, 20, "Regular", 16),
    "Body Strong": (14, 20, "Semibold", 16), "Body Large": (18, 24, "Regular", 19),
    "Subtitle": (20, 28, "Semibold", 22), "Title": (28, 36, "Semibold", 29),
    "Title Large": (40, 52, "Semibold", 43), "Display": (68, 92, "Semibold", 74),
}


def read(name):
    with (EVIDENCE / name).open() as stream:
        return list(csv.DictReader(stream))


def independent(face, font, size, label):
    """Bound nonzero pixels directly, without the renderer's masks or placement code."""
    face.set_pixel_sizes(0, size)
    font.scale = (size * 64,) * 2
    buf = hb.Buffer()
    buf.add_str(label)
    buf.guess_segment_properties()
    buf.language = "en"
    hb.shape(font, buf)
    pen = 0
    points, positions = [], []
    for glyph, pos in zip(buf.glyph_infos, buf.glyph_positions):
        positions.append([glyph.codepoint, glyph.cluster, pos.x_advance, pos.y_advance, pos.x_offset, pos.y_offset])
        face.load_glyph(glyph.codepoint, ft.FT_LOAD_NO_AUTOHINT | ft.FT_LOAD_NO_BITMAP)
        slot = face.glyph
        slot.render(ft.FT_RENDER_MODE_NORMAL)
        bitmap = slot.bitmap
        x = round((pen + pos.x_offset) / 64) + slot.bitmap_left
        y = -slot.bitmap_top - round(pos.y_offset / 64)
        pitch = bitmap.pitch
        points.extend((x + j % pitch, y + j // pitch) for j, alpha in enumerate(bitmap.buffer) if alpha)
        pen += pos.x_advance
    xs, ys = zip(*points)
    return pen, min(xs), min(ys), max(xs) + 1, max(ys) + 1, hashlib.sha256(json.dumps(positions).encode()).hexdigest()
