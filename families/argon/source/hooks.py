"""Capitals that Arimo pairs with lowercase it already has: Ꞔ (A7C4), Ᶎ (A7C6), Ↄ (2183)."""
import pathops
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
from fontlib import contours_of, draw_contours, glyph_from, bounds, skew

def _path(font, name, tf=None):
    gs = font.getGlyphSet(); p = pathops.Path(); pen = p.getPen(glyphSet=gs)
    gs[name].draw(TransformPen(pen, tf) if tf else pen); return p

def hook_of(font, with_hook, plain):
    a, b = _path(font, with_hook), _path(font, plain)
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE, fix_winding=True)

def _sig(path):
    rp = RecordingPen(); path.draw(rp); return [(op, len(args)) for op, args in rp.value]

def palatal(font, cap, with_hook, plain, slant):
    """Capital + a palatal hook drawn to match the one on the lowercase letter (same stem width, depth and
    relative place). Built from rectangles and arcs so both masters share one point structure."""
    from fontlib import xs_at, ring_sector, rect, contour, arc
    un = Transform(1, 0, -slant, 1, 0, 0)
    ys = -60.3
    hx = xs_at(font, with_hook, ys, un)[-2:]
    t = hx[1] - hx[0]
    lb = bounds(font, plain, un); cb = bounds(font, cap, un); hb = bounds(font, with_hook, un)
    depth = hb[1]
    if cap == 'Z': xr = cb[2] - (lb[2] - hx[1])
    else: xr = cb[0] + (hx[1] - lb[0]) * (cb[2] - cb[0]) / (lb[2] - lb[0])
    R = 1.55 * t; cx = xr - R; cy = depth + R
    top = 60
    cs = contours_of(font, cap, un)
    def d(pen):
        for c in cs: contour(pen, skew(c, slant))
        contour(pen, skew([(xr - t, cy), (xr, cy), (xr, top), (xr - t, top)], slant))
        o = arc(cx, cy, R, 0, -125); i_ = arc(cx, cy, R - t, -125, 0)
        contour(pen, skew(o + i_, slant))
    g = glyph_from(d); g.flags[0] |= 0x40
    return g, font['hmtx'][cap][0]

def to_glyph(path):
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    pen = TTGlyphPen(None); path.draw(Cu2QuPen(pen, 1.0, reverse_direction=True)); return pen.glyph()

def mirrored(font, name, slant):
    """Mirror a letter left-right (in unslanted space) inside its own advance."""
    adv = font['hmtx'][name][0]
    un = Transform(1, 0, -slant, 1, 0, 0)
    cs = contours_of(font, name, un)
    cs = [[(adv - x, y, on) for x, y, on in c] for c in cs]
    def d(pen):
        for c in cs:
            from fontlib import contour
            contour(pen, skew([(x, y, on) for x, y, on in c], slant) if slant else c)
    return glyph_from(d), adv
