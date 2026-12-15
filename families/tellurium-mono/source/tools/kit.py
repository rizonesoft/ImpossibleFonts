"""Small outline kit for procedurally drawn terminal glyphs.

A contour is a list of (x, y, on_curve) tuples, closed implicitly, TrueType quadratic.
All primitives return a list of contours. Fill contours are clockwise (TrueType rule,
y axis pointing up); holes are counter-clockwise.
"""
import math
import pathops
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen


def _area(c):
    a = 0.0
    for i in range(len(c)):
        x0, y0 = c[i][0], c[i][1]
        x1, y1 = c[(i + 1) % len(c)][0], c[(i + 1) % len(c)][1]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def orient(c, hole=False):
    """Clockwise (negative area) for fills, counter-clockwise for holes."""
    a = _area(c)
    if (a > 0 and not hole) or (a < 0 and hole):
        c = list(reversed(c))
    return c


def rect(x0, y0, x1, y1, hole=False):
    if x0 > x1: x0, x1 = x1, x0
    if y0 > y1: y0, y1 = y1, y0
    return [orient([(x0, y0, 1), (x0, y1, 1), (x1, y1, 1), (x1, y0, 1)], hole)]


def poly(pts, hole=False):
    return [orient([(x, y, 1) for x, y in pts], hole)]


def ellipse(cx, cy, rx, ry, hole=False, n=8):
    k = 1.0 / math.cos(math.pi / n)
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), 0))
    return [orient(pts, hole)]


def ring(cx, cy, r, w):
    return ellipse(cx, cy, r + w / 2, r + w / 2) + ellipse(cx, cy, r - w / 2, r - w / 2, hole=True)


def _arc_pts(cx, cy, r, a0, a1):
    """quadratic arc from angle a0 to a1 (degrees), returns points incl. both ends (on)."""
    n = max(1, int(math.ceil(abs(a1 - a0) / 45.0 - 1e-9)))
    step = (a1 - a0) / n
    pts = [(cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)), 1)]
    for i in range(n):
        am = a0 + step * (i + 0.5)
        ae = a0 + step * (i + 1)
        k = 1.0 / math.cos(math.radians(step / 2))
        pts.append((cx + r * k * math.cos(math.radians(am)), cy + r * k * math.sin(math.radians(am)), 0))
        pts.append((cx + r * math.cos(math.radians(ae)), cy + r * math.sin(math.radians(ae)), 1))
    return pts


def arcband(cx, cy, r, w, a0, a1):
    outer = _arc_pts(cx, cy, r + w / 2, a0, a1)
    inner = _arc_pts(cx, cy, r - w / 2, a1, a0)
    return [orient(outer + inner)]


def sector(cx, cy, r, a0, a1):
    """filled pie slice / half disc"""
    return [orient(_arc_pts(cx, cy, r, a0, a1) + [(cx, cy, 1)])]


def _norm(dx, dy):
    l = math.hypot(dx, dy)
    return dx / l, dy / l


def stroke(points, w, closed=False, cap=0.0):
    """Miter-joined stroke of a polyline. cap: extend open ends by this distance."""
    pts = [tuple(p) for p in points]
    if not closed and cap:
        d = _norm(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
        pts[0] = (pts[0][0] - d[0] * cap, pts[0][1] - d[1] * cap)
        d = _norm(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
        pts[-1] = (pts[-1][0] + d[0] * cap, pts[-1][1] + d[1] * cap)
    n = len(pts)
    h = w / 2.0

    def normal(i):  # normal of segment i -> i+1 (left side)
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = _norm(b[0] - a[0], b[1] - a[1])
        return -dy, dx

    def offs(i, side):
        if closed:
            n1, n2 = normal((i - 1) % n), normal(i)
        else:
            if i == 0:
                n1 = n2 = normal(0)
            elif i == n - 1:
                n1 = n2 = normal(n - 2)
            else:
                n1, n2 = normal(i - 1), normal(i)
        sx, sy = n1[0] + n2[0], n1[1] + n2[1]
        dot = n1[0] * n2[0] + n1[1] * n2[1]
        f = h / (1 + dot) * side
        return (pts[i][0] + sx * f, pts[i][1] + sy * f)

    left = [offs(i, 1) for i in range(n)]
    right = [offs(i, -1) for i in range(n)]
    if closed:
        return [orient([(x, y, 1) for x, y in left]), orient([(x, y, 1) for x, y in right], hole=True)] \
            if _area([(x, y, 1) for x, y in left]) and abs(_area([(x, y, 1) for x, y in left])) > abs(_area([(x, y, 1) for x, y in right])) \
            else [orient([(x, y, 1) for x, y in right]), orient([(x, y, 1) for x, y in left], hole=True)]
    return [orient([(x, y, 1) for x, y in left + list(reversed(right))])]


# ---------- pens / booleans ----------

def draw_contours(contours, pen):
    for c in contours:
        ons = [i for i, p in enumerate(c) if p[2]]
        if not ons:
            pen.qCurveTo(*[(p[0], p[1]) for p in c], None)
            pen.closePath()
            continue
        s = ons[0]
        c = c[s:] + c[:s]
        pen.moveTo((c[0][0], c[0][1]))
        offs = []
        for p in c[1:] + [c[0]]:
            if p[2]:
                if offs:
                    pen.qCurveTo(*offs, (p[0], p[1]))
                    offs = []
                else:
                    pen.lineTo((p[0], p[1]))
            else:
                offs.append((p[0], p[1]))
        pen.closePath()


def to_path(contours):
    p = pathops.Path()
    draw_contours(contours, p.getPen())
    return p


def from_path(path):
    rec = RecordingPen()
    path.draw(Cu2QuPen(rec, 1.0, reverse_direction=False))
    out, cur = [], None
    for op, args in rec.value:
        if op == "moveTo":
            cur = [(args[0][0], args[0][1], 1)]
        elif op == "lineTo":
            cur.append((args[0][0], args[0][1], 1))
        elif op == "qCurveTo":
            if cur is None: cur = []   # all-off-curve contour (e.g. a circle) has no moveTo
            for a in args[:-1]:
                cur.append((a[0], a[1], 0))
            if args[-1] is not None:
                cur.append((args[-1][0], args[-1][1], 1))
        elif op in ("closePath", "endPath"):
            if cur:
                if len(cur) > 1 and cur[-1][:2] == cur[0][:2]:
                    cur.pop()
                out.append(cur)
            cur = None
        else:
            raise ValueError(op)
    return out


def union(contours):
    return from_path(pathops.simplify(to_path(contours), clockwise=True))


def op(a, b, kind):
    k = {"union": pathops.PathOp.UNION, "diff": pathops.PathOp.DIFFERENCE,
         "and": pathops.PathOp.INTERSECTION, "xor": pathops.PathOp.XOR}[kind]
    return from_path(pathops.op(to_path(a), to_path(b), k, clockwise=True))


def fix_orientation(contours):
    """After pathops, make outer contours clockwise for TrueType by checking total area."""
    tot = sum(_area(c) for c in contours)
    if tot > 0:
        return [list(reversed(c)) for c in contours]
    return contours


def glyph_from(contours):
    pen = TTGlyphPen(None)
    draw_contours(contours, pen)
    return pen.glyph()


def contours_from_glyphset(gs, name, transform=(1, 0, 0, 1, 0, 0)):
    rec = RecordingPen()
    gs[name].draw(TransformPen(Cu2QuPen(rec, 1.0), transform))
    out, cur = [], None
    for op_, args in rec.value:
        if op_ == "moveTo":
            cur = [(args[0][0], args[0][1], 1)]
        elif op_ == "lineTo":
            cur.append((args[0][0], args[0][1], 1))
        elif op_ == "qCurveTo":
            for a in args[:-1]:
                cur.append((a[0], a[1], 0))
            if args[-1] is not None:
                cur.append((args[-1][0], args[-1][1], 1))
        elif op_ in ("closePath", "endPath"):
            if cur:
                if len(cur) > 1 and cur[-1][:2] == cur[0][:2]:
                    cur.pop()
                out.append(cur)
            cur = None
    return out
