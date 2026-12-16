"""Build this specimen using only the fonts shipped beside it."""
import json
from pathlib import Path
import sys
from fontTools.ttLib import TTFont

def ranges(cps):
    cps = sorted(c for c in cps if c > 0x20 and not (0xFE00 <= c <= 0xFE0F) and not (0xE000 <= c <= 0xF8FF))
    out, s, p = [], None, None
    for c in cps:
        if s is None: s = p = c
        elif c == p + 1: p = c
        else: out.append((s, p)); s = p = c
    if s is not None: out.append((s, p))
    return ",".join(f"{a:x}" if a == b else f"{a:x}-{b:x}" for a, b in out)

STYLES = {
    "regular": [
        "DejaVuSans-Regular",
        "Vanadium-Regular"
    ],
    "italic": [
        "DejaVuSans-Oblique",
        "Vanadium-Oblique"
    ],
    "extralight": [
        "DejaVuSans-ExtraLight",
        "Vanadium-ExtraLight"
    ]
}
folder, output = map(Path, sys.argv[1:])
coverage = {}
versions = set()
for style, (base, current) in STYLES.items():
    with TTFont(folder / (base + ".woff2")) as old, TTFont(folder / (current + ".woff2")) as new:
        a, b = set(old.getBestCmap()), set(new.getBestCmap())
        coverage[style] = {"b": ranges(a), "n": ranges(b), "new": ranges(b - a)}
        versions.add(f"{new['head'].fontRevision:.3f}")
version, = versions
template = Path(__file__).with_name("specimen.html").read_text()
output.write_text(template.replace("@VERSION@", version).replace("@COVERAGE@", json.dumps(coverage)))
