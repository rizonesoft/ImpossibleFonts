"""Small geometry kit for drawing new glyphs as clean TrueType outlines (Boron and Cerium).

Shapes are built as skia-pathops paths, combined with boolean operations, and written to a TrueType glyph with
clockwise outer contours. Coordinates are font units."""
import math
import pathops
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

K = 0.5522847498  # cubic circle constant


def P():
    return pathops.Path()


def rect(x0, y0, x1, y1):
    p = P(); pen = p.getPen()
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
    return p


def poly(pts):
    p = P(); pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.closePath()
    return fix(p)


def ellipse(cx, cy, rx, ry):
    p = P(); pen = p.getPen()
    pen.moveTo((cx + rx, cy))
    pen.curveTo((cx + rx, cy + K * ry), (cx + K * rx, cy + ry), (cx, cy + ry))
    pen.curveTo((cx - K * rx, cy + ry), (cx - rx, cy + K * ry), (cx - rx, cy))
    pen.curveTo((cx - rx, cy - K * ry), (cx - K * rx, cy - ry), (cx, cy - ry))
    pen.curveTo((cx + K * rx, cy - ry), (cx + rx, cy - K * ry), (cx + rx, cy))
    pen.closePath()
    return p


def circle(cx, cy, r):
    return ellipse(cx, cy, r, r)


def ring(cx, cy, r, w):
    return diff(circle(cx, cy, r), circle(cx, cy, r - w))


def fix(p):
    q = pathops.Path(p)
    q.simplify(fix_winding=True, keep_starting_points=False)
    return q


def union(*ps):
    out = P()
    for p in ps:
        out = pathops.op(out, p, pathops.PathOp.UNION, fix_winding=True)
    return out


def diff(a, *bs):
    out = a
    for b in bs:
        out = pathops.op(out, b, pathops.PathOp.DIFFERENCE, fix_winding=True)
    return out


def inter(a, b):
    return pathops.op(a, b, pathops.PathOp.INTERSECTION, fix_winding=True)


def xor(a, b):
    return pathops.op(a, b, pathops.PathOp.XOR, fix_winding=True)


def transform(p, a=1, b=0, c=0, d=1, e=0, f=0):
    return p.transform(a, b, c, d, e, f)


def stroke(points, width, widths=None):
    """polygon around a polyline; widths (optional) gives a width per point"""
    n = len(points)
    left, right = [], []
    for i, (x, y) in enumerate(points):
        if i == 0:
            dx, dy = points[1][0] - x, points[1][1] - y
        elif i == n - 1:
            dx, dy = x - points[i - 1][0], y - points[i - 1][1]
        else:
            dx, dy = points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        h = (widths[i] if widths else width) / 2
        left.append((x + nx * h, y + ny * h)); right.append((x - nx * h, y - ny * h))
    return poly(left + right[::-1])


def line(a, b, w):
    return stroke([a, b], w)


def to_glyph(p, glyphset=None, max_err=1.0):
    """pathops path -> TrueType glyph (outer contours clockwise)"""
    q = fix(p)
    pen = TTGlyphPen(glyphset)
    q.draw(Cu2QuPen(pen, max_err, reverse_direction=True))
    g = pen.glyph()
    if g.numberOfContours:
        g.coordinates.toInt()
    return g


def from_glyph(glyphset, name, t=(1, 0, 0, 1, 0, 0)):
    """outline of an existing glyph as a pathops path"""
    from fontTools.pens.transformPen import TransformPen
    p = P()
    glyphset[name].draw(TransformPen(p.getPen(), t))
    return fix(p)


def bounds(p):
    return p.bounds
