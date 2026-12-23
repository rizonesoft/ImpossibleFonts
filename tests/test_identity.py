"""The README banners: what they show is written down, a changed input makes them old, and they are drawn without the icons."""
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import identity  # noqa: E402

# A picture of one white point, in place of the wallpaper.
POINT = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c49444154789c63f8ffff3f0005fe02fe0def46b8"
                      "0000000049454e44ae426082")


class Identity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "identity", self.root / "identity")
        for name in ("pack/families.json", "system/manifest.json", "site/elements.json", "site/family.json"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        for name in identity.shown()["files"]:
            if name.startswith("system/"):
                shutil.copyfile(ROOT / name, self.root / name)
        for slug in json.loads((ROOT / "site/elements.json").read_text())["families"]:
            (self.root / f"families/{slug}/fonts").mkdir(parents=True)
            (self.root / f"families/{slug}/fonts/woff2").symlink_to(ROOT / f"families/{slug}/fonts/woff2")
        self.here = self.root / "identity/impossible-fonts"
        for name, value in {"ROOT": self.root, "HERE": self.here, "INPUTS": self.here / "inputs.json"}.items():
            patcher = patch.object(identity, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        # The table is not part of the banner, and its fonts are links here.
        patcher = patch("showcase.table", return_value="")
        patcher.start()
        self.addCleanup(patcher.stop)

    def main(self, *args):
        with patch("sys.stdout", io.StringIO()) as out, patch("sys.stderr", out):
            return identity.main(list(args)), out.getvalue()

    def stand_ins(self):
        """Inputs from this computer, with their digests in inputs.json."""
        font = (ROOT / "system/Carbon-Bold.ttf").read_bytes()
        known = json.loads(identity.INPUTS.read_text())
        for source, data in (("brand", POINT), ("wordmark", font)):
            known[source]["files"] = {name: hashlib.sha256(data).hexdigest() for name in known[source]["files"]}
        identity.INPUTS.write_text(json.dumps(known))
        return lambda url, *_: font if "PlusJakarta" in url else POINT

    def test_the_banners_are_of_today(self):
        self.assertEqual(self.main("check"), (0, "the banners show the fonts of today\n"))
        for source in ("brand", "wordmark"):
            self.assertRegex(json.loads(identity.INPUTS.read_text())[source]["commit"], "^[0-9a-f]{40}$")

    def test_each_change_makes_them_old(self):
        for name in [*identity.shown()["files"], *(f"identity/impossible-fonts/{name}" for name in identity.BANNERS)]:
            with self.subTest(name=name):
                path = self.root / name
                before = path.read_bytes()
                path.write_bytes(before + b" ")
                code, out = self.main("check")
                self.assertEqual((code, len(out.splitlines())), (1, 1))
                self.assertIn(name, out)
                path.write_bytes(before)
        with patch.object(identity, "sentence", return_value="Thirty-six"):
            self.assertIn("text of the banners", self.main("check")[1])

    def test_drawn_alone(self):
        icons = {path: path.read_bytes() for path in self.here.rglob("*") if path.is_file() and path.name not in (*identity.BANNERS, "inputs.json")}
        (self.root / "system/Argon-Regular.ttf").write_bytes((ROOT / "system/Argon-Bold.ttf").read_bytes())
        with patch.object(identity.web, "read", self.stand_ins()):
            before = [(self.here / name).read_bytes() for name in identity.BANNERS]
            self.assertEqual(self.main("banner"), (0, ""))
        self.assertEqual(self.main("check")[0], 0)
        self.assertNotIn((self.here / "banner-light.png").read_bytes(), before)
        self.assertEqual({path: path.read_bytes() for path in icons}, icons)

    def test_faults_leave_the_old_banners(self):
        before = {path: path.read_bytes() for path in self.here.rglob("*") if path.is_file()}
        with patch.object(identity.web, "read", return_value=b"another file"):
            code, out = self.main("banner")
        self.assertEqual(code, 2)
        self.assertRegex(out, "silk-light.jpg: not the file that inputs.json names")
        with patch.object(identity.web, "read", side_effect=OSError("no network")):
            self.assertEqual(self.main("banner"), (2, "identity: no network\n"))
        self.assertEqual({path: path.read_bytes() for path in self.here.rglob("*") if path.is_file()}, before)
        # A full disk after the first picture: check names the pair, and the next run finishes it.
        read, real, calls = self.stand_ins(), identity.os.replace, []

        def replace(*args):
            calls.append(args)
            if len(calls) == 2:
                raise OSError("disk full")
            return real(*args)

        with patch.object(identity.web, "read", read), patch.object(identity.os, "replace", replace):
            code, out = self.main("banner")
            self.assertEqual(code, 2)
            self.assertIn("banner-dark.png: disk full", out)
            self.assertEqual(self.main("check")[0], 1)
            self.assertEqual([path.name for path in self.here.iterdir() if path.name.endswith(".tmp")], [])
            self.assertEqual(self.main("banner")[0], 0)
        self.assertEqual(self.main("check")[0], 0)


if __name__ == "__main__":
    unittest.main()
