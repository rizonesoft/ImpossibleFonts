"""The pack's rules, on two small real families in a scratch copy."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pack  # noqa: E402

KEPT = ("sulfur-symbol", "molybdenum")


class Pack(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        for slug in KEPT:
            shutil.copytree(ROOT / "families" / slug, self.root / "families" / slug)
        listed = json.loads((ROOT / "pack/families.json").read_text(encoding="utf-8"))
        listed["families"] = [family for family in listed["families"] if family["slug"] in KEPT]
        (self.root / "pack").mkdir()
        (self.root / "pack/families.json").write_text(json.dumps(listed), encoding="utf-8")
        (self.root / "substitution").mkdir()
        self.registry = self.root / "substitution" / pack.REGISTRY
        self.registry.write_text('"Symbol"="Sulfur Symbol"\n', encoding="utf-8")
        defaults, pack.DEFAULTS = pack.DEFAULTS, {"cjk": {}}
        self.addCleanup(setattr, pack, "DEFAULTS", defaults)

    def run_pack(self, command):
        pack.main([command], self.root)

    def refused(self, words, command="build"):
        with self.assertRaisesRegex(pack.PackError, words):
            self.run_pack(command)

    def edit(self, slug, change):
        path = next((self.root / "families" / slug / "fonts/ttf").glob("*.ttf"))
        font = TTFont(path)
        change(font)
        font.save(path)

    def test_build_then_check(self):
        self.run_pack("build")
        self.run_pack("check")
        manifest = json.loads((self.root / "system/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual([family["slug"] for family in manifest["families"]], sorted(KEPT))
        self.assertTrue((self.root / "system/licences/molybdenum/OFL.txt").is_file())

    def test_a_changed_removed_or_extra_file_is_stale(self):
        for spoil in (lambda s: (s / "manifest.json").write_text("{}"), lambda s: next(s.glob("*.ttf")).unlink(),
                      lambda s: (s / "Extra.ttf").write_bytes(b"x")):
            self.run_pack("build")
            spoil(self.root / "system")
            self.refused("is not what its sources build", "check")

    def test_restricted_embedding_is_refused(self):  # Bismuth 1.000 was delivered so, against its own licence
        self.edit("molybdenum", lambda font: setattr(font["OS/2"], "fsType", 4))
        self.refused("fsType 4")

    def test_a_substitute_without_a_font_is_refused(self):
        self.registry.write_text('"Symbol"="Sulphur Symbol"\n', encoding="utf-8")
        self.refused("Sulphur Symbol")

    def test_a_missing_licence_is_refused(self):
        (self.root / "families/molybdenum/OFL.txt").unlink()
        self.refused("licence file OFL.txt is missing")

    def test_an_unlisted_family_is_refused(self):
        (self.root / "families/unobtainium").mkdir()
        self.refused("unobtainium")


if __name__ == "__main__":
    unittest.main()
