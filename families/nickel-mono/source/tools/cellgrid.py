"""cellgrid.py FONT OUT.png SCALE BOTTOM TOP -- lines from stdin
Draws each character's outline straight from the font into a grid of cells, one cell per advance,
rows exactly TOP-BOTTOM units tall (the terminal line), so joins between cells and rows are visible.
No text shaping or fallback is involved."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from PIL import Image, ImageDraw

fp, out, sc, B, T = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
f = TTFont(fp); cm = f.getBestCmap(); gs = f.getGlyphSet(); hm = f["hmtx"]
lines = sys.stdin.read().rstrip("\n").split("\n")
cw = max(hm[g][0] for g in gs.keys() if hm[g][0] < 1500)
W = int(max(len(l) for l in lines) * cw * sc) + 20; H = int(len(lines) * (T - B) * sc) + 20
img = Image.new("L", (W, H), 255); d = ImageDraw.Draw(img)


class P(BasePen):
    def __init__(s, gs, ox, oy):
        super().__init__(gs); s.polys = []; s.cur = []; s.ox, s.oy = ox, oy
    def tr(s, p): return (s.ox + p[0] * sc, s.oy - p[1] * sc)
    def _moveTo(s, p): s.cur = [s.tr(p)]
    def _lineTo(s, p): s.cur.append(s.tr(p))
    def _curveToOne(s, a, b, c):
        p0 = s.cur[-1]; pts = [s.tr(a), s.tr(b), s.tr(c)]
        for i in range(1, 9):
            t = i / 8; mt = 1 - t
            s.cur.append(tuple(mt**3 * p0[k] + 3 * mt * mt * t * pts[0][k] + 3 * mt * t * t * pts[1][k] + t**3 * pts[2][k] for k in (0, 1)))
    def _closePath(s): s.polys.append(s.cur); s.cur = []
    _endPath = _closePath


for r, line in enumerate(lines):
    oy = 10 + (r * (T - B) + T) * sc
    for i, ch in enumerate(line):
        ox = 10 + i * cw * sc
        g = cm.get(ord(ch))
        if not g: continue
        # even-odd fill on a mask, then paste (matches nonzero for well-formed outlines)
        mask = Image.new("1", (W, H), 0); md = ImageDraw.Draw(mask)
        p = P(gs, ox, oy); gs[g].draw(p)
        for poly in p.polys:
            if len(poly) > 2:
                tmp = Image.new("1", (W, H), 0); ImageDraw.Draw(tmp).polygon(poly, fill=1)
                from PIL import ImageChops
                mask = ImageChops.logical_xor(mask, tmp)
        img.paste(0, mask=mask)
img.save(out); print(out, img.size)
