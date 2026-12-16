"""End-to-end Linux checks of both isolated FontForge recipes using only open inputs."""

import fcntl
import gzip
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont
from rebuild_sans import ROOT, m, rb
from rebuild_serif import check_web, copy_inputs


def sample(delta):
    records = {}
    for index, path in enumerate(sorted((ROOT / "families/argon-narrow/fonts/ttf").glob("*.ttf"))):
        r = m.read(path)
        change = delta + index
        for offset, field in enumerate(("hhea", "typo", "win", "underline", "strike")):
            for pos in range(len(r[field])):
                r[field][pos] += change + 3 * offset + pos
        for cp in (65, 160, 175, 183):
            r["widths"][str(cp)] += change
        r["avg"] += change
        if delta == 42:
            r["fsSel"] ^= 128
        records[path.stem] = r
    return records


def staged(root, slug):
    return root / "build/rebuild" / slug / "fonts"


def check_argon(root, records):
    folder = staged(root, "argon-narrow")
    assert len(list(rb.tree(folder))) == 8
    for name, record in records.items():
        desktop, web = folder / "ttf" / (name + ".ttf"), folder / "woff2" / (name + ".woff2")
        check_web(desktop, web)
        for path in (desktop, web):
            with TTFont(path) as font:
                cm = font.getBestCmap()
                assert cm[0x00B7] == "periodcentered" and cm[0x2219] == "uni2219"
                widths = {str(code): font["hmtx"][glyph][0] for code, glyph in cm.items()}
                assert widths == record["widths"], (path.name, [k for k in widths if widths[k] != record["widths"].get(k)])
                o, h, post = font["OS/2"], font["hhea"], font["post"]
                assert [h.ascent, h.descent, h.lineGap] == record["hhea"]
                assert [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap] == record["typo"]
                assert [o.usWinAscent, o.usWinDescent] == record["win"]
                assert [o.yStrikeoutPosition, o.yStrikeoutSize] == record["strike"]
                assert [post.underlinePosition, post.underlineThickness] == record["underline"]
                assert o.xAvgCharWidth == record["avg"]
                assert o.fsSelection & 128 == record["fsSel"] & 128
                assert post.italicAngle == (-12 if "Italic" in name else 0)


def checkout(root):
    for item in ("tools", "pack", "families/argon-narrow", "families/bismuth"):
        copy_inputs(ROOT, item, root)
    cache = ROOT / "build/tools" / rb.FONTFORGE["sha256"]
    (root / "build/tools").mkdir(parents=True)
    rb.stage(cache, root / "build/tools" / cache.name, "tool", cache.name)


class FontForgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Share a single verified cold download across disposable test roots.
        cache = rb.child(ROOT, "build/tools")
        cache.mkdir(parents=True, exist_ok=True)
        rb.base(cache, rb.FONTFORGE, ROOT)

    def test_mapping_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            checkout(root)
            source = root / "families/bismuth/source"
            mapping = source / "cp437.py"
            mapping.write_text(mapping.read_text() + "\nCP437[1], CP437[2] = CP437[2], CP437[1]\n")
            out = root / "regenerated"
            subprocess.run([sys.executable, "-I", source / "build_bismuth.py", out,
                            source / "inputs", "/usr/bin/bdftopcf"], check=True, capture_output=True)
            copy_inputs(root / "families/bismuth/fonts", "otb", out / "fonts")
            result = subprocess.run([sys.executable, "-I", source / "verify_bismuth.py", out],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("CP437 source", result.stdout)

    def test_bismuth_readback(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            copy_inputs(ROOT / "families/bismuth", "fonts", folder)
            verify = ROOT / "families/bismuth/source/verify_bismuth.py"

            def result():
                return subprocess.run([sys.executable, "-I", verify, folder], check=False,
                                      capture_output=True, text=True)

            clean = result()
            self.assertEqual(clean.returncode, 0, clean.stderr + clean.stdout[-400:])
            fon = folder / "fonts/fon/Bismuth.fon"
            original = fon.read_bytes()
            damaged = bytearray(original)
            ne = int.from_bytes(damaged[60:64], "little")
            table = ne + int.from_bytes(damaged[ne+36:ne+38], "little")
            shift = int.from_bytes(damaged[table:table+2], "little")
            entry = table + 2
            while int.from_bytes(damaged[entry:entry+2], "little") != 0x8008:
                assert any(damaged[entry:entry+2])
                entry += 8 + 12 * int.from_bytes(damaged[entry+2:entry+4], "little")
            start = int.from_bytes(damaged[entry+8:entry+10], "little") << shift
            self.assertEqual(damaged[start + 85], 255)
            damaged[start + 85] = 0
            fon.write_bytes(damaged)
            failed = result()
            self.assertEqual(failed.returncode, 1)
            self.assertIn("OEM", failed.stdout)
            fon.write_bytes(original)
            psf = folder / "fonts/psf/Bismuth-8x8.psfu.gz"
            original = psf.read_bytes()
            data = gzip.decompress(original)
            psf.write_bytes(gzip.compress(data[:-3] + b"\xff"))
            failed = result()
            self.assertEqual(failed.returncode, 1)
            self.assertIn("FAIL 8x8 PSF", failed.stdout)
            psf.write_bytes(original)
            path = folder / "fonts/woff2/Bismuth8x8-Regular.woff2"
            with TTFont(path) as font:
                font["glyf"][font.getBestCmap()[65]].coordinates.translate((0, 125))
                font.save(path)
            failed = result()
            self.assertEqual(failed.returncode, 1)
            self.assertIn("FAIL 8x8 WOFF2", failed.stdout)

    def test_tool_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / "build/tools"
            cache.mkdir(parents=True)
            item = rb.FONTFORGE
            path = cache / item["sha256"]
            with patch.object(rb, "urlopen", return_value=io.BytesIO(b"incomplete")), self.assertRaises(ValueError):
                rb.base(cache, item, root)
            self.assertFalse(list(cache.iterdir()))
            with patch.object(rb, "urlopen", side_effect=OSError(28, "disk full")), self.assertRaises(OSError):
                rb.base(cache, item, root)
            self.assertFalse(list(cache.iterdir()))
            path.write_bytes(b"changed")
            with patch.object(rb, "command") as execute, self.assertRaisesRegex(ValueError, "sha256"), rb.fontforge(root, "bwrap"):
                self.fail("bad tool accepted")
            execute.assert_not_called()
            path.unlink()
            source = ROOT / "build/tools" / path.name
            rb.stage(source, path, "tool", path.name)
            abandoned = cache / ".rebuild-interrupted"
            abandoned.write_bytes(b"partial")

            def partial(argv, folder, **kwargs):
                (folder / "extracted/squashfs-root").mkdir()

            with patch.object(rb, "command", partial), self.assertRaisesRegex(ValueError, "incomplete"), rb.fontforge(root, "bwrap"):
                self.fail("accepted incomplete runtime")
            stale = cache / "squashfs-root"
            stale.mkdir()
            (stale / "AppRun").write_text("stale")
            with rb.fontforge(root, "bwrap") as extracted:
                self.assertNotEqual(extracted, stale)
                self.assertTrue((extracted / "AppRun").is_file())
            self.assertFalse(abandoned.exists())
            self.assertFalse(extracted.exists())
            self.assertEqual((stale / "AppRun").read_text(), "stale")

    def test_launcher(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "open fixture"
            checkout(root)
            private = root.parent / "selection"
            private.mkdir(mode=0o700)
            argon = "argon-narrow"
            bitmap = "bismuth"
            records = sample(11)
            data = {"private_metrics": 1, "families": {argon: records, "unrelated": {"marker": 834712309}}}
            selection = m.publish(private, m.encode(data))
            (root / "fixture.json").write_bytes(m.encode(data))
            reader = root / "tools/measure.py"
            reader.write_text(reader.read_text() + """
def collect():
    return json.loads((ROOT / "fixture.json").read_bytes())

def directory():
    return ROOT.parent / "selection"
""")
            driver = root / "tools/sans.py"
            original = driver.read_text()
            probe = f"""
    import os
    assert sys.version_info[:2] == (3, 13)
    assert set(records) == (set({list(records)!r}) if slug == 'argon-narrow' else set())
    assert 'IMPOSSIBLE_METRICS' not in os.environ
    assert not Path({str(selection)!r}).exists()
    assert not Path({str(root / "families")!r}).exists()
    assert not list(Path("fonts").glob("*/*"))
    assert not list(Path("/usr/share/fonts").glob("*"))
    assert os.readlink("/proc/self/ns/net") != {os.readlink("/proc/self/ns/net")!r}
    print("open-marker-171279", file=sys.stderr)
    Path("build/probe-passed").touch()
"""
            source = original.replace('    phase("generation")', '    phase("generation")' + probe, 1)
            driver.write_text(source)

            def snapshot():
                return {p: hashlib.sha256(p.read_bytes()).digest() for slug in (argon, bitmap)
                        for p in rb.tree(root / "families" / slug)}

            before = snapshot()

            def run(slug, status, label, pick=""):
                result = subprocess.run(["/bin/sh", "-c", 'command -p python3 -I tools/rebuild.py "$1"', "rebuild", slug],
                                        env={**os.environ, "IMPOSSIBLE_METRICS": pick}, capture_output=True,
                                        text=True, check=False, cwd=root)
                output = result.stdout + result.stderr
                for marker in (str(private), selection.stem, "834712309", "open-marker-171279"):
                    self.assertNotIn(marker, output)
                self.assertEqual(result.returncode, status, output[:220])
                self.assertIn(label, output)
                self.assertEqual(snapshot(), before)

            run(argon, 1, "IMPOSSIBLE_METRICS")
            run(argon, 1, "stale", "0" * 64)
            selection.write_bytes(b"broken")
            run(argon, 1, "damaged", selection.stem)
            settings = root / ".conclave"
            settings.mkdir()
            config = settings / "local.toml"
            config.touch()
            saved = reader.read_text()
            reader.write_text(saved + "\ndef directory():\n    return Path(sys.prefix) / 'private-fixture'\n")
            with self.subTest("overlapping runtime"):
                run(bitmap, 1, "overlap a runtime mount")
            reader.write_text(saved)
            config.unlink()
            run(bitmap, 0, "bismuth: equal")
            self.assertTrue((staged(root, bitmap).parent / "build/probe-passed").is_file())
            selection.write_bytes(m.encode(data))
            run(argon, 1, "hhea", selection.stem)
            self.assertTrue((staged(root, argon).parent / "build/probe-passed").is_file())
            check_argon(root, records)
            verify = root / "families/argon-narrow/source/tools/verify_argon_narrow.py"
            regular = staged(root, argon) / "ttf/ArgonNarrow-Regular.ttf"

            def verify_style(status, label, path=regular):
                result = subprocess.run([sys.executable, "-I", verify, path, "Regular"],
                                        env={**os.environ, "IMPOSSIBLE_METRICS": selection.stem},
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertIn(label, result.stdout)

            verify_style(0, "width differences 0")
            for kind in ("ttf", "woff2"):
                path = staged(root, argon) / kind / ("ArgonNarrow-Regular." + kind)
                with self.subTest(kind=kind), TTFont(path) as font:
                    for table in font["cmap"].tables:
                        if table.isUnicode():
                            table.cmap.pop(65, None)
                    changed = root / ("missing." + kind)
                    font.save(changed)
                    verify_style(1, "coverage", changed)
                with self.subTest(kind=kind, mapping="equal width"), TTFont(path) as font:
                    cmap = font.getBestCmap()
                    self.assertEqual(font["hmtx"][cmap[33]][0], font["hmtx"][cmap[32]][0])
                    for table in font["cmap"].tables:
                        if table.isUnicode():
                            table.cmap[33] = table.cmap[32]
                    changed = root / ("wrong." + kind)
                    font.save(changed)
                    verify_style(1, "coverage", changed)
            with TTFont(regular) as font:
                width, left = font["hmtx"]["A"]
                font["hmtx"]["A"] = (width + 1, left)
                font.save(regular)
            verify_style(1, "width differences 1")
            converter = root / "families/bismuth/source/make_otb.py"
            clean = converter.read_text()
            # Interrupt the AppImage after it has written a strike. Its child holds
            # a lock inherited across fork until the worker namespace is torn down.
            probe = """
    import fcntl, time, signal
    lease = open('/work/build/converter-lock', 'w')
    fcntl.flock(lease, fcntl.LOCK_EX)
    if not os.fork():
        time.sleep(30)
        os._exit(0)
"""
            for failure, label in [
                ("raise OSError(28, 'disk full')", "bitmap conversion"),
                ("os._exit(12)", "bitmap conversion"),
                ("os.kill(os.getpid(), signal.SIGTERM)", "bitmap conversion"),
                ("os._exit(0)", "missing"),
            ]:
                converter.write_text(clean.replace("    f.close()", "    f.close()" + probe + "    " + failure))
                before = snapshot()
                run(bitmap, 1, label)
                work = staged(root, bitmap).parent / "build"
                self.assertEqual(len(list((work / "fonts/otb").glob("*.otb"))), 1)
                with (work / "converter-lock").open() as lease:
                    fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
            converter.write_text(clean)
            fake = root / "families/bismuth/source/build_bismuth.py"
            original_builder = fake.read_text()
            fake.write_text(original_builder.replace("def main(out, inputs, converter):", """
def main(out, inputs, converter):
    shim = os.path.abspath("build/other-pcf")
    with open(shim, "w") as output:
        output.write('#!/bin/sh\\nif [ "$1" = -version ]; then echo "bdftopcf 0.9"; exit; fi\\nexec /usr/bin/bdftopcf "$@"\\n')
    os.chmod(shim, 0o700)
    converter = shim"""))
            before = snapshot()
            with self.subTest("unsupported converter"):
                run(bitmap, 1, "generation")
            fake.write_text(original_builder)
            before = snapshot()
            driver.write_text(source.replace("    shutil.copyfile(source, destination)", '    destination.write_bytes(b"short")'))
            run(bitmap, 1, "desktop transfer")
            driver.write_text(source)
            launcher = root / "tools/rebuild.py"
            code = launcher.read_text()
            launcher.write_text(code.replace('shutil.which("bdftopcf", path="/usr/bin")', "None"))
            run(bitmap, 1, "install bdftopcf")
            launcher.write_text(code)
            run(bitmap, 0, "bismuth: equal")

    def test_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "isolated copy"
            checkout(root)
            private = root.parent / "private"
            private.mkdir(mode=0o700)
            recipes, bases = rb.catalogue(root)
            slug = "argon-narrow"
            for delta in (11, 42):
                records = sample(delta)
                data = {"private_metrics": 1, "families": {slug: records}}
                path = m.publish(private, m.encode(data))
                with (patch.object(m, "directory", return_value=private),
                      patch.object(m, "collect", return_value=data),
                      patch.dict(os.environ, IMPOSSIBLE_METRICS=path.stem),
                      patch.object(rb.runpy, "run_path", return_value=vars(m)),
                      self.assertRaisesRegex(ValueError, "hhea")):
                    rb.rebuild(root, slug, recipes[slug], bases[slug])
                check_argon(root, records)


if __name__ == "__main__":
    unittest.main()
