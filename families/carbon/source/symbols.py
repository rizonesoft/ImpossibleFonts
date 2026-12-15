"""Geometric document symbols (bullets, boxes, ticks, triangles, stars) drawn to a font's own
proportions. Shared by the Carbon and Calcium builds."""
import math
from ttkit import PDraw

def star_points(cx, cy, R, r, n=5, rot=90):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180 / n)
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts[::-1]  # clockwise

def offset_polygon(pts, d):
    """Offset a simple polygon inward by d (miter joins). pts clockwise."""
    n = len(pts); lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L        # for clockwise polygon this points inward? check sign below
        lines.append(((x0 - nx * d, y0 - ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, v), (q, w) = lines[i - 1], lines[i]
        den = v[0] * w[1] - v[1] * w[0]
        t = ((q[0] - p[0]) * w[1] - (q[1] - p[1]) * w[0]) / den
        out.append((p[0] + v[0] * t, p[1] + v[1] * t))
    return out

def poly_area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2

def inward(pts, d):
    a = offset_polygon(pts, d); b = offset_polygon(pts, -d)
    return a if abs(poly_area(a)) < abs(poly_area(b)) else b

def tick_path(x0, y0, s):
    """check-mark centreline in a box of size s at (x0,y0)"""
    return [(x0 + 0.10 * s, y0 + 0.50 * s), (x0 + 0.38 * s, y0 + 0.18 * s), (x0 + 0.92 * s, y0 + 0.88 * s)]

def draw_polyline(d, pts, w):
    for a, b in zip(pts, pts[1:]):
        d.line(a, b, w)
    for p in pts[1:-1]:
        d.circle(p[0], p[1], w / 2)   # round inner join

class SymbolMaker:
    """box: (x0, y0, size) square used for boxes; disc: (cx, cy, diameter) used for circles,
    triangles and stars; sb: side bearing; ring: outline stroke; stem: font stem."""
    def __init__(self, fe, box, disc, sb, ring, stem, italic_slant=0.0, disc_adv=None):
        self.disc_adv = disc_adv or (disc[2] + 2 * sb)
        self.fe, self.box, self.disc, self.sb, self.ring, self.stem = fe, box, disc, sb, ring, stem
        self.slant = italic_slant   # geometric symbols stay upright (as in Calibri/Cambria)

    def _emit(self, name, d, adv, cp, subtract=()):
        parts = d.result(subtract=subtract)
        return self.fe.simple(name, parts, adv, [cp] if cp else [])

    # boxes ---------------------------------------------------------------
    def square(self, name, cp, filled=True, size=None, cy=None):
        x0, y0, s = self.box
        if size:
            cx = x0 + s / 2; ccy = cy if cy is not None else y0 + s / 2
            s = size; x0 = cx - s / 2; y0 = ccy - s / 2
        d = PDraw(); d.rect(x0, y0, x0 + s, y0 + s)
        sub = []
        if not filled:
            h = PDraw(); r = self.ring; h.rect(x0 + r, y0 + r, x0 + s - r, y0 + s - r); sub = [h]
        adv = self.box[2] + 2 * self.sb
        return self._emit(name, d, adv, cp, sub)

    def ballot(self, name, cp, mark=None):
        x0, y0, s = self.box; r = self.ring
        d = PDraw(); d.rect(x0, y0, x0 + s, y0 + s)
        h = PDraw(); h.rect(x0 + r, y0 + r, x0 + s - r, y0 + s - r)
        parts_sub = [h]
        res = d.result(subtract=parts_sub)
        m = PDraw(); m.parts_in(res)
        w = self.stem * 0.62
        if mark == "check":
            ins = s - 2 * r; ix, iy = x0 + r + ins * 0.12, y0 + r + ins * 0.12; s2 = ins * 0.76
            draw_polyline(m, tick_path(ix, iy, s2), w)
        elif mark == "x":
            pad = r + (s - 2 * r) * 0.22
            m.line((x0 + pad, y0 + pad), (x0 + s - pad, y0 + s - pad), w)
            m.line((x0 + pad, y0 + s - pad), (x0 + s - pad, y0 + pad), w)
        adv = s + 2 * self.sb
        return self.fe.simple(name, m.result(), adv, [cp])

    # ticks and crosses -----------------------------------------------------
    def tick(self, name, cp, heavy=False):
        x0, y0, s = self.box
        w = self.stem * (1.25 if heavy else 0.70)
        d = PDraw(); draw_polyline(d, tick_path(x0, y0 - 0.02 * s, s * 1.02), w)
        adv = s + 2 * self.sb
        return self._emit(name, d, adv, cp)

    def cross(self, name, cp, heavy=False):
        x0, y0, s = self.box
        w = self.stem * (1.25 if heavy else 0.70); p = s * 0.12
        d = PDraw()
        d.line((x0 + p, y0 + p), (x0 + s - p, y0 + s - p), w)
        d.line((x0 + p, y0 + s - p), (x0 + s - p, y0 + p), w)
        adv = s + 2 * self.sb
        return self._emit(name, d, adv, cp)

    # discs ------------------------------------------------------------------
    def circle(self, name, cp, filled=True, diameter=None, adv=None):
        cx, cy, D = self.disc
        D = diameter or D
        d = PDraw(); d.circle(cx, cy, D / 2); sub = []
        if not filled:
            h = PDraw(); h.circle(cx, cy, D / 2 - self.ring * (D / self.disc[2]) ** 0.35); sub = [h]
        return self._emit(name, d, adv or self.disc_adv, cp, sub)

    def triangle(self, name, cp, direction, scale=1.0, adv=None, cy=None, cx=None):
        cx0, ccy, D = self.disc
        if cx is None: cx = cx0
        if cy is not None: ccy = cy
        R = D / 2 * scale
        if direction in ("up", "down"):
            h = R * 1.75; w = R * 2.0
            yb, yt = ccy - h / 2, ccy + h / 2
            pts = [(cx - w / 2, yb), (cx, yt), (cx + w / 2, yb)] if direction == "up" else [(cx - w / 2, yt), (cx + w / 2, yt), (cx, yb)]
        else:
            w = R * 1.75; h = R * 2.0
            xl, xr = cx - w / 2, cx + w / 2
            pts = [(xl, ccy - h / 2), (xl, ccy + h / 2), (xr, ccy)] if direction == "right" else [(xr, ccy + h / 2), (xr, ccy - h / 2), (xl, ccy)]
        d = PDraw(); d.poly(pts)
        return self._emit(name, d, adv or self.disc_adv, cp)

    def star(self, name, cp, filled=True):
        cx, cy, D = self.disc
        R = D / 2 * 1.06; pts = star_points(cx, cy - R * 0.06, R, R * 0.40)
        d = PDraw(); d.poly(pts); sub = []
        if not filled:
            h = PDraw(); h.poly(inward(pts, min(self.ring * 0.72, R * 0.16))); sub = [h]
        return self._emit(name, d, self.disc_adv, cp, sub)
