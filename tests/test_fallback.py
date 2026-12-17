"""Read the shipped manifest independently and exercise the consumer's lookup order."""
from collections import defaultdict
from functools import cache
import json
from pathlib import Path
import string
import struct
import sys
import unittest

from fontTools import unicodedata as unicode_data
from fontTools.ttLib import TTFont
import uharfbuzz as hb
import unicodedata2 as ucd

ROOT = Path(__file__).resolve().parents[1]
SYSTEM = ROOT / "system"
sys.path.insert(0, str(ROOT / "tools"))
import pack

WORDS = {"Latn": "Hello", "Arab": "سلام", "Hebr": "שלום", "Armn": "Հայ", "Grek": "κόσμος",
         "Cyrl": "мир", "Geor": "ენა", "Cans": "ᐃᓄᒃ", "Copt": "ϣϥ", "Ital": "𐌑𐌉", "Nkoo": "ߒߞߏ",
         "Ogam": "᚛ᚋᚐᚊᚔ᚜", "Tfng": "ⴰⵎⴰⵏ", "Laoo": "ລາວ", "Lisu": "ꓡꓲꓢꓴ",
         "Hani": "中文", "Bopo": "ㄓㄨ", "Hira": "さくら", "Kana": "カナ", "Hang": "한글"}
REGIONS = {"ja": "JP", "ko": "KR", "zh-Hans": "SC", "zh-Hant-TW": "TC", "zh-Hant-HK": "HK"}
CJK = {"Hani": "SC", "Bopo": "TC", "Hira": "JP", "Kana": "JP", "Hang": "KR"}


@cache
def font_data(file):
    return (SYSTEM / file).read_bytes()


class Fallback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads((SYSTEM / "manifest.json").read_text())
        cls.fonts = data["fonts"]
        cls.routes = {(r["script"], r["locale"]): r["families"] for r in data["fallback"]}
        cls.regular = {a["family"]: (f["file"], a["index"]) for f in cls.fonts for a in f["faces"]
                       if a["style"] == "Regular" and a["encoding"] == "unicode"}

    def resolve(self, script, text, locale=None):
        order = self.routes.get((script, locale), self.routes.get((script, None), self.routes["default", None]))
        for name in order:
            if name not in self.regular:
                continue
            file, index = self.regular[name]
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(hb.Font(hb.Face(font_data(file), index)), buf)
            if buf.glyph_infos and all(g.codepoint for g in buf.glyph_infos):
                return name, index

    def test_first_winner(self):
        for script, text in WORDS.items():
            with self.subTest(script=script):
                if script in CJK:
                    for locale, region in {**REGIONS, "und": CJK[script]}.items():
                        index = list(REGIONS.values()).index(region)
                        self.assertEqual(self.resolve(script, text, locale), ("Neodymium " + region, index))
                else:
                    expected = "Selenium UI" if script in ("Latn", "Grek", "Cyrl") else (
                        "Argon" if script == "Hebr" else "Vanadium")
                    self.assertEqual(self.resolve(script, text), (expected, 0))
        self.assertEqual(self.resolve("Zyyy", "😀"), ("Neon", 0))
        self.assertEqual(self.resolve("Zyyy", "∀"), ("Manganese Math", 0))
        self.assertEqual(self.resolve("Zyyy", chr(0xe700)), ("Iodine", 0))
        self.assertIsNone(self.resolve("Zzzz", chr(0x10ffff)))

    def test_cyrillic_fallback(self):
        for lang, word in zip(("ru", "uk", "be", "bg", "sr", "mk"),
                              ("мир", "пʼять", "ўваход", "ѝ", "љубав", "ѓавол"), strict=True):
            self.assertEqual(self.resolve("Cyrl", word, lang), ("Selenium UI", 0))
        for clusters in (("Ж", "Қ"), ("и\u0306", "Қ"), ("г\u0301", "Қ")):
            self.assertEqual([self.resolve("Cyrl", c) for c in clusters], [("Selenium UI", 0), ("Argon", 0)])

    def test_polytonic_fallback(self):
        from unittest.mock import patch
        route = self.routes["Grek", None]
        self.assertEqual(self.resolve("Grek", "ἀ"), ("Argon", 0))
        with patch.dict(self.routes, {("Grek", None): [n for n in route if n != "Argon"]}):
            self.assertEqual(self.resolve("Grek", "ἀ"), ("Vanadium", 0))

    def test_symbol_slots(self):
        symbols = set()
        for f in self.fonts:
            if not f["file"].endswith(".ttf"):
                continue
            with TTFont(SYSTEM / f["file"]) as font:
                if font.getBestCmap():
                    continue
                face = f["faces"][0]
                self.assertEqual(face["encoding"], "symbol")
                symbols.add(face["family"])
                table = font["cmap"].getcmap(3, 0).cmap
                slot = 0x30 if face["family"] == "Molybdenum" else 0x21
                self.assertGreater(font.getGlyphID(table[0xf000 + slot]), 0)
        self.assertEqual(len(symbols), 6)
        for order in self.routes.values():
            self.assertEqual(order[0], "Selenium UI")
            self.assertEqual(order[-9:-6], ["Neon", "Manganese Math", "Iodine"])
            self.assertEqual(set(order[-6:]), symbols)

    def test_bad_preferences(self):
        import tempfile
        data = json.loads((SYSTEM / "manifest.json").read_text())
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "pack/fallback.json"
            path.parent.mkdir()
            for script, locale, change in (("Hani", None, "swap"), ("Hang", "ko", "swap"),
                                           ("Grek", None, "Barium"), ("Grek", None, "Vanadium"),
                                           ("Grek", None, "swap"), ("default", None, "Vanadium")):
                with self.subTest(script=script, locale=locale):
                    routes = json.loads((ROOT / "pack/fallback.json").read_text())
                    order = next(r["families"] for r in routes if (r["script"], r["locale"]) == (script, locale))
                    if change == "swap":
                        order[1], order[2] = order[2], order[1]
                    elif script == "Grek":
                        order[1:3] = [change]
                    else:
                        order.insert(1, change)
                    path.write_text(json.dumps(routes))
                    with self.assertRaisesRegex(pack.PackError, "fallback.json"):
                        pack.fallback(Path(scratch), data["fonts"], data["families"],
                                      {f["file"]: SYSTEM / f["file"] for f in data["fonts"]})

    def test_boundary(self):
        for n in (25, 26, 27):
            blocks = pack.coverage(map(ord, string.ascii_letters[:n]), "unicode")["blocks"]
            self.assertEqual(blocks, [] if n < 26 else [{"name": "Basic Latin", "mapped": n, "assigned": 52}])
        self.assertEqual(pack.coverage(range(0x2500, 0x2580), "unicode")["blocks"], [])

    def test_all_faces(self):
        letters = defaultdict(set)
        for cp in range(0x110000):
            if ucd.category(chr(cp))[0] == "L":
                letters[unicode_data.block(chr(cp))].add(cp)
        scripts = set()
        for f in self.fonts:
            for face in f["faces"]:
                file = f["file"]
                if file.endswith(".fon"):
                    data = font_data(file)
                    header = struct.unpack_from("<I", data, 60)[0]
                    table = header + struct.unpack_from("<H", data, header + 36)[0]
                    shift, kind, count = struct.unpack_from("<HHH", data, table)
                    self.assertEqual(kind, 0x8007)
                    table += 2 + 8 + count * 12
                    self.assertEqual(struct.unpack_from("<HH", data, table), (0x8008, 10))
                    offset = struct.unpack_from("<H", data, table + 8 + 12 * face["index"])[0] << shift
                    first, last = data[offset + 95:offset + 97]
                    self.assertEqual((first, last), (0, 255))
                    # Graphic aliases of the control bytes are not letters.
                    points = set(map(ord, bytes(range(first, last + 1)).decode("cp437")))
                    bits, encoding = 0, "cp437"
                else:
                    with TTFont(SYSTEM / file, fontNumber=face["index"]) as font:
                        points = set(font.getBestCmap() or {})
                        os2 = font["OS/2"]
                        bits = os2.ulCodePageRange1 + 2**32 * os2.ulCodePageRange2
                        encoding = "unicode" if points else "symbol"
                self.assertEqual(face["encoding"], encoding)
                self.assertEqual(face["code_page_bits"], [n for n in range(64) if bits >> n & 1])
                blocks, found = [], set()
                for name, assigned in sorted(letters.items()):
                    mapped = points & assigned
                    found.update(unicode_data.script(chr(cp)) for cp in mapped)
                    if len(mapped) * 2 >= len(assigned):
                        blocks.append(dict(name=name, mapped=len(mapped), assigned=len(assigned)))
                self.assertEqual(face["blocks"], blocks, file)
                self.assertEqual(face["scripts"], sorted(found - {"Zyyy", "Zinh", "Zzzz"}))
                scripts.update(face["scripts"])
        self.assertEqual(scripts, set(WORDS))
        self.assertEqual(set(self.routes), {(s, None) for s in scripts | {"default"}} |
                         {(s, locale) for s in CJK for locale in REGIONS})
