"""Render Germanium with the current release character coverage."""
import json
from pathlib import Path
import sys
import unicodedata
from fontTools.ttLib import TTFont

with TTFont(sys.argv[1]) as font:
    cps = sorted(font.getBestCmap())
    version = font["name"].getDebugName(5).removeprefix("Version ")
lower = [c for c in cps if unicodedata.category(chr(c)) == "Ll"
         and not 0x370 <= c < 0x400 and c not in (0xb5, 0x138, 0x149, 0x1f0)]
page = Path(__file__).with_name("template.html").read_text()
for name, value in (("%CPS%", json.dumps(cps)), ("%LOW%", json.dumps(lower)), ("%VERSION%", version)):
    page = page.replace(name, value)
Path(sys.argv[2], "index.html").write_text(page)
