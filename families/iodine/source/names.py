"""Read the documented Windows slot lists and Fluent drawing index."""
import csv
import json
from pathlib import Path

data = Path(__file__).resolve().parent / "data"
B = json.loads((data / "fluent_bases.json").read_text())


def slot_names(path):
    with path.open(encoding="utf-8") as stream:
        return {int(r["codepoint"], 16): r["name"] for r in csv.DictReader(stream)}


fd = slot_names(data / "segoe-fluent-icons.csv")
md = slot_names(data / "segoe-mdl2-assets.csv")
slots = {cp: (fd.get(cp), md.get(cp)) for cp in sorted(fd.keys() | md.keys())}
