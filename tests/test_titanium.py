"""Windows style selection depends on compatible PANOSE values."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Titanium(unittest.TestCase):
    def test_shared_gdi_classification(self):
        from fontTools.ttLib import TTFont
        paths = list((ROOT / "families/titanium/fonts").glob("*/*.*"))
        self.assertEqual(len(paths), 8)
        for path in paths:
            with TTFont(path) as font:
                p = font["OS/2"].panose
                self.assertEqual((p.bFamilyType, p.bSerifStyle, p.bProportion), (2, 2, 3), path)
