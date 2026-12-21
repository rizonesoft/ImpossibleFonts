"""Installed identities and behavior relative to 390e1d6cc880dd0383d09d7482c78c98cc4613f3."""
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont, TTCollection

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = {"argon": "1.102", "germanium": "1.102", "gold": "1.002",
            "tellurium-mono": "1.001", "neodymium": "1.001"}
BASELINE = Path(__file__).with_name("variable_baseline.json")


def faces(slugs):
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import rebuild
    for slug in sorted(slugs):
        for path in sorted(rebuild.tree(rebuild.child(ROOT, f"families/{slug}/fonts"))):
            if path.suffix not in {".ttc", ".ttf", ".otf", ".woff2", ".otb"}:
                if slug == "bismuth" and path.name.endswith((".psfu.gz", ".pcf.gz", ".bdf", ".fon")):
                    continue
                raise ValueError(f"unexpected font input {path}")
            collection = path.suffix == ".ttc"
            with closing((TTCollection if collection else TTFont)(path, lazy=True)) as source:
                for index, font in enumerate(source.fonts if collection else [source]):
                    yield slug, str(path.relative_to(ROOT)) + "#" + str(index), font


def instance_ids(font):
    if "fvar" not in font:
        return set()
    return {i.postscriptNameID for i in font["fvar"].instances} - {65535}


def fingerprint(font):
    # Read original table bytes without recompiling, including all variation and shaping data.
    digest = sha256()
    for tag in sorted(font.reader.keys()):
        data = font.reader[tag]
        if tag == "head":
            data = data[:4] + data[12:28] + data[36:]  # revision, checksum adjustment, modified
        if tag == "name":
            allowed = {3, 5}
            if "fvar" in font:
                allowed |= {1, 4, 6, 16, 25} | instance_ids(font)
            data = json.dumps(sorted((n.nameID, n.platformID, n.platEncID, n.langID, n.toUnicode())
                                     for n in font["name"].names if n.nameID not in allowed)).encode()
        digest.update(tag.encode("ascii") + len(data).to_bytes(4, "big") + data)
    return digest.hexdigest()


def identities(font):
    names = font["name"]
    def name(i):
        return names.getDebugName(i)
    keys = {1, 3, 4, 6, 16, 21, 25} | instance_ids(font)
    result = set()
    for record in names.names:
        key = record.nameID
        if key in keys:
            group = "family" if key in (1, 16, 21) else "ps" if key == 6 or key >= 256 else str(key)
            result.add((group, record.toUnicode().casefold()))
    if "fvar" in font:
        for instance in font["fvar"].instances:
            if instance.postscriptNameID == 65535:
                prefix = name(25) or (name(16) or name(1)).replace(" ", "")
                style = name(instance.subfamilyNameID).replace(" ", "")
                result.add(("ps", (prefix + "-" + style).casefold()))
    return result


class VariableNames(unittest.TestCase):
    def test_coexistence(self):
        static, variable = set(), set()
        for _, _, font in faces(p.name for p in (ROOT / "families").iterdir() if p.is_dir()):
            (variable if "fvar" in font else static).update(identities(font))
        self.assertFalse(static & variable, sorted(static & variable)[:12])

    def test_behavior(self):
        expected = json.loads(BASELINE.read_text())
        for _, path, font in faces(VERSIONS):
            with self.subTest(path=path):
                self.assertEqual(expected.pop(path), fingerprint(font))
        self.assertFalse(expected)

    def test_variable_names(self):
        for slug, path, font in faces(VERSIONS):
            with self.subTest(path=path):
                names = font["name"]
                ps = names.getDebugName(6)
                if "fvar" in font:
                    family = names.getDebugName(1)
                    self.assertTrue(family.endswith(" Variable"), family)
                    prefix = family.replace(" ", "")
                    for record in names.names:
                        value = record.toUnicode()
                        if record.nameID in (1, 16, 21):
                            self.assertEqual(value, family)
                        if record.nameID == 4:
                            self.assertTrue(value == family or value.startswith(family + " "), value)
                        if record.nameID in {6, *instance_ids(font)}:
                            self.assertTrue(value.startswith(prefix + "-"), value)
                        if record.nameID == 25:
                            self.assertTrue(value.startswith(prefix), value)
                    self.assertTrue(names.getDebugName(25))
                    seen = {}
                    for item in font["fvar"].instances:
                        key = item.postscriptNameID
                        if key == 65535:
                            continue
                        instance = names.getDebugName(key)
                        self.assertTrue(instance)
                        self.assertTrue(all(r.toUnicode() == instance for r in names.names if r.nameID == key))
                        coords = tuple(sorted(item.coordinates.items()))
                        self.assertEqual(seen.setdefault(instance.casefold(), coords), coords)
                        if instance == ps:
                            self.assertEqual(dict(coords), {a.axisTag: a.defaultValue for a in font["fvar"].axes})
                    if slug == "neodymium":
                        vf = font["fvar"]
                        self.assertEqual(vf.axes[0].defaultValue, 100)
                        self.assertEqual(ps, prefix + "-Thin")
                        self.assertEqual({names.getDebugName(i.subfamilyNameID): i.coordinates["wght"]
                                          for i in vf.instances if i.coordinates["wght"] in (100, 400)},
                                         {"Thin": 100, "Regular": 400})
                self.assertEqual(names.getDebugName(3), f"{VERSIONS[slug]};RZNT;{ps}")
                self.assertEqual(names.getDebugName(5), "Version " + VERSIONS[slug])
                for record in names.names:
                    if record.nameID in (3, 5, 6):
                        self.assertEqual(record.toUnicode(), names.getDebugName(record.nameID))
                self.assertAlmostEqual(font["head"].fontRevision, float(VERSIONS[slug]), places=4)

    def test_legal_reuse(self):
        home = ROOT / "families"
        with TTFont(home / "neon/fonts/bitmap/Neon-Bitmap.ttf") as bitmap, \
                TTFont(home / "neon/fonts/ttf/Neon-Regular.ttf") as regular:
            self.assertIn(("family", "neon"), identities(bitmap) & identities(regular))
            self.assertNotIn("fvar", bitmap)
            self.assertNotIn("fvar", regular)
        with TTFont(home / "argon/fonts/variable/Argon[wght].ttf") as desktop, \
                TTFont(home / "argon/fonts/woff2/Argon[wght].woff2") as web:
            self.assertEqual(identities(desktop), identities(web))
            default = desktop["fvar"].instances[0]
            self.assertEqual(default.coordinates["wght"], desktop["fvar"].axes[0].defaultValue)
            name = desktop["name"].getDebugName
            self.assertEqual(name(default.postscriptNameID), name(6))

    def test_reversions(self):
        with TTFont(ROOT / "families/argon/fonts/variable/Argon[wght].ttf") as font, \
                TTFont(ROOT / "system/Argon-Regular.ttf") as static:
            fixed = identities(static)
            self.assertFalse(fixed & identities(font))
            for key in (1, 3, 4, 6, 16, 21, font["fvar"].instances[0].postscriptNameID):
                with self.subTest(key=key):
                    old = static["name"].getDebugName(1 if key in (16, 21) else 6 if key > 255 else key)
                    font["name"].setName(old, key, 3, 1, 0x407)
                    self.assertTrue(fixed & identities(font))
                    font["name"].removeNames(nameID=key, langID=0x407)
            self.assertFalse(fixed & identities(font))
            from io import BytesIO
            from fontTools.varLib.instancer import instantiateVariableFont

            def x_at_midpoint(source):
                mid = instantiateVariableFont(source, {"wght": 550}, inplace=False)
                return mid["glyf"]["A"].coordinates[0][0]

            before = fingerprint(font)
            x = x_at_midpoint(font)
            delta = font["gvar"].variations["A"][0].coordinates
            delta[0] = (delta[0][0] + 40, delta[0][1])
            blob = BytesIO()
            font.save(blob)
            with TTFont(blob) as altered:
                self.assertNotEqual(x_at_midpoint(altered), x)
                self.assertNotEqual(before, fingerprint(altered))
        with TTFont(ROOT / "families/germanium/fonts/variable/Germanium[wght].ttf") as font, \
                TTFont(ROOT / "system/Germanium-Regular.ttf") as static:
            self.assertFalse(identities(font) & identities(static))
            font["name"].setName("Germanium", 25, 3, 1, 1033)
            self.assertTrue(identities(font) & identities(static))

    def test_stale_records(self):
        from unittest.mock import patch
        for key, value in ((3, "1.001;RZNT;Gold-Regular"), (5, "Version 1.001"),
                           (260, "GoldVariable-Regular")):
            with TTFont(ROOT / "families/gold/fonts/variable/Gold[wght].ttf") as font:
                if key == 260:
                    key = font["fvar"].instances[1].postscriptNameID
                font["name"].setName(value, key, 3, 1, 1033 if key >= 256 else 1031)
                with patch(__name__ + ".faces", return_value=[("gold", "mutant", font)]):
                    with self.assertRaises(AssertionError):
                        VariableNames().test_variable_names()

    def test_invalid_inventory(self):
        from unittest.mock import patch
        import tempfile
        import sys
        sys.path.insert(0, str(ROOT / "tools"))
        import variable_windows as windows
        with tempfile.TemporaryDirectory() as folder, patch(__name__ + ".ROOT", Path(folder)):
            source = ROOT / "families/argon/fonts"
            source.mkdir(parents=True)
            linked = source / "link.ttf"
            from shutil import copyfile
            target = ROOT / "seed"
            copyfile(Path(__file__).resolve().parents[1] / "system/Argon-Regular.ttf", target)
            for link in (linked.symlink_to, linked.hardlink_to):
                link(target)
                with self.assertRaises(ValueError):
                    list(faces(["argon"]))
                with self.assertRaises(ValueError):
                    windows.read_input(linked)
                linked.unlink()
            (source / "unknown.woff").write_bytes(b"malformed")
            with self.assertRaises(ValueError):
                list(faces(["argon"]))

    def test_windows_input_access_time(self):
        import os
        import sys
        import tempfile
        sys.path.insert(0, str(ROOT / "tools"))
        import variable_windows as windows
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "new.ttf"
            path.write_bytes(b"fresh")
            os.utime(path, (1, 2))
            self.assertEqual(windows.read_input(path), b"fresh")

    def test_windows_selection(self):
        import sys
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / "tools"))
        import variable_windows as windows
        requests = list(windows.cases())
        self.assertEqual(len(set(requests)), 182)
        self.assertEqual(sum(weight is None for _, _, weight, *_ in requests), 10)
        for matched, default in ((100, 100), (400, 400), (400, None)):
            wrong = (Path("Neodymium-VF.ttc"), 0, True, matched, 0, default)
            with patch.object(windows, "select", return_value=wrong):
                with self.assertRaisesRegex(ValueError, "Neodymium JP Variable"):
                    windows.check_selection(None, Path("."), "Neodymium JP Variable", None, False, "Neodymium-VF.ttc", 0)


class Publication(unittest.TestCase):
    def test_publication(self):
        import sys
        import tempfile
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / "tools"))
        import variable as v

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before, stage = root / "prior", root / "stage"
            keys = ["fonts/Variable.ttf", "site/index.html", "system/manifest.json"]
            proof = {}
            for name in keys:
                for directory, value in ((root, b"before"), (before, b"before"), (stage, b"after")):
                    path = directory / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(value)
                proof[name] = [v.transaction.digest(x) for x in (b"before", b"after")]
            (root / v.PROOF).parent.mkdir(parents=True)
            (root / v.PROOF).write_text(json.dumps(proof))

            def publish():
                v.run(root, before, stage)

            def check(data):
                self.assertEqual([v.read(root, k) for k in keys], [data] * len(keys))

            with patch.object(v, "inventory", return_value=set(keys)):
                with v.locked(root), self.assertRaises(BlockingIOError):
                    publish()
                for directory in (before, stage, root):
                    for key in keys:
                        path = directory / key
                        saved = path.read_bytes()
                        path.write_bytes(b"changed")
                        with self.assertRaisesRegex(ValueError, "unreviewed|changed"):
                            publish()
                        path.write_bytes(saved)
                        check(b"before")

                replace = v.transaction.replace
                def fail(path, data):
                    if path == root / keys[-1] and data == b"after":
                        raise OSError(28, "disk full")
                    replace(path, data)

                with patch.object(v.transaction, "replace", fail), self.assertRaises(OSError):
                    publish()
                check(b"before")

                def interrupt(path, data):
                    if data == b"before":
                        raise KeyboardInterrupt
                    fail(path, data)

                with patch.object(v.transaction, "replace", interrupt), self.assertRaises(KeyboardInterrupt):
                    publish()
                path = root / keys[0]
                path.write_bytes(b"editor")
                with self.assertRaisesRegex(ValueError, "intervening"):
                    v.run(root)
                self.assertEqual(path.read_bytes(), b"editor")
                path.write_bytes(b"after")
                v.run(root)
                check(b"before")
                publish()
                check(b"after")
                self.assertFalse((root / v.JOURNAL).exists())


class Specimen(unittest.TestCase):
    def test_linked_destination_and_timeout(self):
        import runpy
        import tempfile
        from unittest.mock import patch
        module = runpy.run_path(str(ROOT / "families/neodymium/source/make_specimen.py"))
        build = module["build"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            out = folder / "families/neodymium/specimen"
            (out / "f").mkdir(parents=True)
            sentinel = folder / "sentinel"
            sentinel.write_text("untouched")
            for key in ("f/_chars.txt", "index.html", "f/NeodymiumJP.woff2"):
                link = out / key
                link.symlink_to(sentinel)
                with self.assertRaisesRegex(ValueError, "unsafe"):
                    build(folder, folder, out)
                self.assertEqual(sentinel.read_text(), "untouched")
                link.unlink()
            for key in ("Neodymium-VF.ttc", "NotoSansCJK-VF.otf.ttc"):
                (folder / key).write_bytes(b"stand-in for interrupted transfer")
            (out / "index.html").write_text("previous")
            with patch.dict(build.__globals__, members=lambda _: ["Neodymium SC Variable"]), \
                    patch.object(module["rebuild"], "command", side_effect=ValueError("timed out")) as cmd:
                with self.assertRaisesRegex(ValueError, "timed out"):
                    build(folder, folder, out)
                self.assertEqual(cmd.call_args.kwargs["seconds"], 180)
                self.assertFalse(cmd.call_args.args[1].exists())
            self.assertEqual((out / "index.html").read_text(), "previous")
            self.assertEqual(list((out / "f").iterdir()), [])
