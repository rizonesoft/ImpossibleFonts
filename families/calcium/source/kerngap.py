"""Ink gap of kerned pairs (right edge of the first outline to left edge of the second), old vs new font."""
import sys
from collections import Counter
from fontTools.ttLib import TTFont
import uharfbuzz as hb
def load(p):
    t = TTFont(p); fo = hb.Font(hb.Face(hb.Blob.from_file_path(p))); return t, fo
def gap(t, fo, text, kern=True):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(fo, buf, {'kern': kern})
    names = t.getGlyphOrder(); x = 0; boxes = []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        g = t['glyf'][names[i.codepoint]]
        if g.numberOfContours == 0: return None
        g.recalcBounds(t['glyf']); boxes.append((x + p.x_offset + g.xMin, x + p.x_offset + g.xMax)); x += p.x_advance
    return boxes[1][0] - boxes[0][1] if len(boxes) == 2 else None
(to, fo), (tn, fn) = load(sys.argv[1]), load(sys.argv[2])
nc = tn.getBestCmap()
chars = [chr(c) for c in list(range(0x21, 0x7f)) + list(range(0xC0, 0x180)) + [0x2018, 0x2019, 0x201C, 0x201D, 0x201E] if c in nc]
c = Counter(); bad = []
for a in chars:
    for b in chars:
        go, gok = gap(to, fo, a + b), gap(to, fo, a + b, False)
        if go is None or go == gok: continue
        gn = gap(tn, fn, a + b); d = gn - go; c['checked'] += 1
        c['exact' if d == 0 else 'within 4' if abs(d) <= 4 else 'off'] += 1
        if abs(d) > 4: bad.append((a + b, go, gn))
print(dict(c)); print(bad[:60])
