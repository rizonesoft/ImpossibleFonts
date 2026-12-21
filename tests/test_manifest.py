"""Independent read-back of the registry contract from the generated pack."""

import json
import re
import struct
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
PROTECTED = {"selenium-ui", "tellurium-mono", "neon", "iodine", "neodymium", "bismuth"}


def fields(value, prefix=""):
    if isinstance(value, dict):
        for key, item in value.items():
            name = prefix + "." + key if prefix else key
            if prefix == "substitutes":
                name = "substitutes.*"
            yield name
            yield from fields(item, name)
    elif isinstance(value, list) and value and isinstance(value[0], dict):
        for item in value:
            yield from fields(item, prefix + "[]")


class Manifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (ROOT / "system/manifest.json").read_text(encoding="utf8")
        )

    def test_protection(self):
        self.assertEqual(len(self.data["families"]), 35)
        for family in self.data["families"]:
            self.assertIs(family["protected"], family["slug"] in PROTECTED)

    def test_bitmap_indices(self):
        # Read the independent FONTDIR index built by Bismuth's writers.fon.
        data = (ROOT / "system/Bismuth.fon").read_bytes()
        header = struct.unpack_from("<I", data, 60)[0]
        table = header + struct.unpack_from("<H", data, header + 36)[0]
        shift, kind, count, offset = struct.unpack_from("<HHH4xH", data, table)
        self.assertEqual((kind, count), (0x8007, 1))
        start = offset << shift
        total = struct.unpack_from("<H", data, start)[0]
        faces = next(
            f["faces"] for f in self.data["fonts"] if f["file"] == "Bismuth.fon"
        )
        self.assertEqual(len(faces), total)
        cursor = start + 2
        for face in faces:
            ordinal = struct.unpack_from("<H", data, cursor)[0]
            cell = struct.unpack_from("<HH", data, cursor + 2 + 86)
            self.assertEqual((face["index"], face["cell"]), (ordinal - 1, list(cell)))
            cursor = data.index(b"\0", cursor + 2 + 0x71 + 1) + 1

    def test_registry(self):
        values = set()
        faces = {}
        for font in self.data["fonts"]:
            file = font["file"]
            key = font["registry_name"].casefold()
            self.assertNotIn(key, values)
            values.add(key)
            labels = []
            for index, face in enumerate(font["faces"]):
                self.assertEqual(face["index"], index)
                if file.endswith(".fon"):
                    w, h = face["cell"]
                    bdf = ROOT / f"families/bismuth/fonts/bdf/Bismuth-{w}x{h}.bdf"
                    asc = int(re.search(r"(?m)^FONT_ASCENT (\d+)", bdf.read_text())[1])
                    metrics = (asc, asc - h, 0, h)
                    label = f"Bismuth {w}x{h} (Raster)"
                else:
                    with TTFont(
                        ROOT / "system" / file, fontNumber=index, lazy=True
                    ) as source:
                        full = source["name"].getDebugName(4)
                        self.assertEqual(face["full_name"], full)
                        self.assertEqual(
                            face["postscript_name"], source["name"].getDebugName(6)
                        )
                        suffix = (
                            "OpenType" if source.sfntVersion == "OTTO" else "TrueType"
                        )
                        label = f"{full} ({suffix})"
                        labels.append(full)
                        header = source["hhea"]
                        metrics = (
                            header.ascent,
                            header.descent,
                            header.lineGap,
                            source["head"].unitsPerEm,
                        )
                self.assertEqual(
                    tuple(
                        face[k]
                        for k in ("ascent", "descent", "line_gap", "units_per_em")
                    ),
                    metrics,
                )
                self.assertEqual(face["registry_name"], label)
                self.assertNotIn(label.casefold(), faces)
                faces[label.casefold()] = (file, face["index"])
            if file.endswith(".ttc"):
                expected = (" & ".join(labels) + " (TrueType)")[:259]
                self.assertEqual(
                    len(expected), 233 if file == "Neodymium-Light.ttc" else 259
                )
            elif labels:
                expected = label
            else:
                expected = "Bismuth 4x6 6x8 8x8 16x8 5x12 7x12 8x12 16x12 12x16 10x18 (OEM 437)"
            self.assertEqual(font["registry_name"], expected)
        self.assertEqual((len(values), len(faces)), (264, 310))

    def test_docs(self):
        doc = (ROOT / "docs/manifest.md").read_text(encoding="utf8")
        rows = set(re.findall(r"(?m)^\| `([^`]+)` \| [^|]+ \|$", doc))
        self.assertEqual(set(fields(self.data)), rows)
