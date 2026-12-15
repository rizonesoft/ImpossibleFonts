"""Final clean-up of the glyphs added after the base glyph count.
usage: python3 -I finish_new.py BASE.ttf FONT.ttf [--fit LIMIT]   (FONT rewritten in place)
1. flattens nested components (one level only, as fontbakery asks)
2. with --fit, keeps stacked marks over capitals below LIMIT units, so Windows
   does not clip them at usWinAscent: closes the gaps a little, then scales the
   top mark down (never below 0.75)
3. turns any added glyph that uses a scaled, rotated or flipped component into
   plain outlines, so every rasteriser draws it the same way
Base glyphs are never touched."""
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

base = TTFont(sys.argv[1]); n0 = len(base.getGlyphOrder())
f = TTFont(sys.argv[2]); g = f['glyf']; order = f.getGlyphOrder(); new = order[n0:]
limit = int(sys.argv[sys.argv.index('--fit') + 1]) if '--fit' in sys.argv else None
cap = f['OS/2'].sCapHeight

def mat(c):
    t = getattr(c, 'transform', None)
    return [[1, 0], [0, 1]] if t is None else [list(map(float, r)) for r in t]

def mul(A, B):
    return [[A[0][0]*B[0][0]+A[0][1]*B[1][0], A[0][0]*B[0][1]+A[0][1]*B[1][1]],
            [A[1][0]*B[0][0]+A[1][1]*B[1][0], A[1][0]*B[0][1]+A[1][1]*B[1][1]]]

def flat(name, M, off):
    G = g[name]
    if not G.isComposite():
        return [(name, M, off)]
    out = []
    for c in G.components:
        o = (c.x*M[0][0] + c.y*M[1][0] + off[0], c.x*M[0][1] + c.y*M[1][1] + off[1])
        out += flat(c.glyphName, mul(mat(c), M), o)
    return out

def comp(gn, M, o):
    c = GlyphComponent(); c.glyphName = gn; c.x = round(o[0]); c.y = round(o[1]); c.flags = 0x4
    if M != [[1, 0], [0, 1]]:
        c.transform = M
    return c

log = {'flattened': [], 'fitted': [], 'outlined': []}
for name in new:
    G = g[name]
    if G.isComposite() and any(g[c.glyphName].isComposite() for c in G.components):
        comps = []
        for c in G.components:
            comps += flat(c.glyphName, mat(c), (c.x, c.y))
        G.components = [comp(*t) for t in comps]
        G.recalcBounds(g); log['flattened'].append(name)

def box(c):
    cg = g[c.glyphName]
    if not hasattr(cg, 'yMax') or getattr(c, 'transform', None) is not None:
        return None
    return (cg.xMin + c.x, cg.yMin + c.y, cg.xMax + c.x, cg.yMax + c.y)

if limit:
    for name in new:
        G = g[name]
        if not G.isComposite():
            continue
        G.recalcBounds(g)
        if G.yMax <= limit:
            continue
        marks = [c for c in G.components if box(c) and box(c)[1] > cap - 5]
        if len(marks) < 2:
            continue
        marks.sort(key=lambda c: box(c)[1])
        low, top = marks[0], marks[-1]
        # 1. lower mark: keep at least 38 units above the cap height
        lb = box(low); dl = max(0, min(12, lb[1] - (cap + 38))); low.y -= dl
        lb = box(low)
        # 2. top mark: gap of 14 above the lower mark
        tb = box(top); top.y -= tb[1] - (lb[3] + 14); tb = box(top)
        if tb[3] > limit:
            s = max(0.75, (limit - tb[1]) / (tb[3] - tb[1]))
            cx = (tb[0] + tb[2]) / 2
            cg = g[top.glyphName]
            # scale about the mark's own bottom centre
            ox = cx - s * ((cg.xMin + cg.xMax) / 2)
            oy = tb[1] - s * cg.yMin
            top.transform = [[s, 0], [0, s]]; top.x = round(ox); top.y = round(oy)
        G.recalcBounds(g); log['fitted'].append((name, G.yMax))

gs = f.getGlyphSet()
for name in new:
    G = g[name]
    if G.isComposite() and any(getattr(c, 'transform', None) is not None for c in G.components):
        rec = DecomposingRecordingPen(gs)
        gs[name].draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(Cu2QuPen(pen, 1.0, reverse_direction=False))
        ng = pen.glyph()
        assert not ng.isComposite(); ng.recalcBounds(g); g[name] = ng
        log['outlined'].append(name)

f['maxp'].recalc(f)
f.save(sys.argv[2])
for k, v in log.items():
    print(k, len(v), v[:14])
