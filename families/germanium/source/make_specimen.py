"""Render Germanium with the current release character coverage."""
import json
from pathlib import Path
import sys
import unicodedata
from fontTools.ttLib import TTFont

with TTFont(sys.argv[1]) as font:
    cps = sorted(font.getBestCmap())
    version = font["name"].getDebugName(5).removeprefix("Version ")
    import uharfbuzz as hb
    import io
    data = io.BytesIO()
    font.flavor = None
    font.save(data)
    shaper = hb.Font(hb.Face(data.getvalue()))


def glyphs(cp, enabled):
    buf = hb.Buffer()
    buf.add_codepoints([cp])
    buf.guess_segment_properties()
    hb.shape(shaper, buf, {"smcp": enabled})
    return [item.codepoint for item in buf.glyph_infos]


lower = [cp for cp in cps if unicodedata.category(chr(cp)) == "Ll" and glyphs(cp, True) != glyphs(cp, False)]
page = Path(__file__).with_name("template.html").read_text()
for name, value in (("%CPS%", json.dumps(cps)), ("%LOW%", json.dumps(lower)), ("%VERSION%", version),
                    ("%TOTAL%", str(len(cps))), ("%SMALL%", str(len(lower)))):
    page = page.replace(name, value)
Path(sys.argv[2], "index.html").write_text(page)
