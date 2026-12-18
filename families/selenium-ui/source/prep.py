"""Prepare Selenium UI master UFOs from the Selawik (SIL OFL 1.1) Glyphs-derived masters.

usage: python3 prep.py SRC_MASTER_DIR OUT_DIR NOTO_SANS SOURCE_SANS [--italic]
Family name lives in FAMILY below so it is easy to change.
"""
import sys, os, math, copy, unicodedata, shutil
import numpy as np
import ufoLib2
from ufoLib2.objects import Component
import pyclipper
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.ttLib import TTFont
from fontTools.misc.transform import Transform

FAMILY = "Selenium UI"
VF_FAMILY = "Selenium UI Variable"
PS = "SeleniumUI"
VERSION = (1, 104)        # 1.100: widths matched to Segoe UI
SLANT = 10.0            # degrees, obliques
MASTERS = [("Light", 300), ("Regular", 400), ("Bold", 700)]
COPYRIGHT = ("Copyright 2015 Microsoft Corporation (www.microsoft.com), with Reserved Font Name Selawik. "
             "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic). "
             "Copyright 2010-2020 Adobe (http://www.adobe.com/), with Reserved Font Name Source. "
             "Modifications (c) 2026 Rizonetech / Impossible OS.")
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
DESCRIPTION = ("Selenium UI is an interface family for Impossible OS with Latin, monotonic Greek and Cyrillic, "
               "collision-checked kerning, drawn Latin and Cyrillic italics, a variable weight axis, extra figures and UI symbols.")

src, out = sys.argv[1], sys.argv[2]
ITALIC = "--italic" in sys.argv
TAN = math.tan(math.radians(SLANT))

# ---------------------------------------------------------------- geometry helpers
class Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.segs = []; self.cur = None; self.start = None
    def _moveTo(self, p): self.cur = self.start = p
    def _lineTo(self, p): self.segs.append((*self.cur, *p)); self.cur = p
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur; N = 10
        for i in range(1, N + 1):
            t = i / N; m = 1 - t
            q = (m**3*p0[0]+3*m*m*t*p1[0]+3*m*t*t*p2[0]+t**3*p3[0],
                 m**3*p0[1]+3*m*m*t*p1[1]+3*m*t*t*p2[1]+t**3*p3[1])
            self.segs.append((*self.cur, *q)); self.cur = q
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur
        self._curveToOne((p0[0]+2/3*(p1[0]-p0[0]), p0[1]+2/3*(p1[1]-p0[1])),
                         (p2[0]+2/3*(p1[0]-p2[0]), p2[1]+2/3*(p1[1]-p2[1])), p2)
    def _closePath(self):
        if self.cur and self.cur != self.start: self.segs.append((*self.cur, *self.start))
        self.cur = None
    _endPath = _closePath

def segs(font, name):
    p = Flat(font); font[name].draw(p)
    return np.array(p.segs, dtype=float).reshape(-1, 4)

def xs_at(font, name, y):
    s = segs(font, name)
    m = (s[:, 1] - y) * (s[:, 3] - y) < 0
    s = s[m]
    return np.sort(s[:, 0] + (y - s[:, 1]) * (s[:, 2] - s[:, 0]) / (s[:, 3] - s[:, 1]))

def ys_at(font, name, x):
    s = segs(font, name)
    m = (s[:, 0] - x) * (s[:, 2] - x) < 0
    s = s[m]
    return np.sort(s[:, 1] + (x - s[:, 0]) * (s[:, 3] - s[:, 1]) / (s[:, 2] - s[:, 0]))

def bounds(font, name):
    return font[name].getBounds(font)

def add_glyph(font, name, width, unicode=None):
    if name in font: del font[name]
    g = font.newGlyph(name); g.width = int(round(width))
    if unicode is not None: g.unicodes = [unicode]
    order = font.lib.setdefault("public.glyphOrder", [])
    if name not in order: order.append(name)
    return g

def draw_poly(pen, pts):
    """pts: list of (x,y); written counter-clockwise (PostScript outer direction)."""
    a = sum(pts[i-1][0]*pts[i][1] - pts[i][0]*pts[i-1][1] for i in range(len(pts))) / 2
    if a < 0: pts = pts[::-1]
    pen.moveTo((int(round(pts[0][0])), int(round(pts[0][1]))))
    for p in pts[1:]: pen.lineTo((int(round(p[0])), int(round(p[1]))))
    pen.closePath()

SC = 8.0
def stroke(paths, t, closed=False):
    """Union of stroked open polylines (miter joins, butt ends) -> list of polygons, normalised."""
    co = pyclipper.PyclipperOffset(miter_limit=6)
    for path in paths:
        co.AddPath([(round(x*SC), round(y*SC)) for x, y in path], pyclipper.JT_MITER,
                   pyclipper.ET_CLOSEDLINE if closed else pyclipper.ET_OPENBUTT)
    polys = co.Execute(t * SC / 2)
    if len(polys) > 1:
        pc = pyclipper.Pyclipper(); pc.AddPaths(polys, pyclipper.PT_SUBJECT, True)
        polys = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    res = []
    for poly in polys:
        pts = [(x/SC, y/SC) for x, y in poly]
        # drop near-duplicate / collinear points so all masters get the same structure
        clean = []
        for p in pts:
            if clean and math.hypot(p[0]-clean[-1][0], p[1]-clean[-1][1]) < 2: continue
            clean.append(p)
        if math.hypot(clean[0][0]-clean[-1][0], clean[0][1]-clean[-1][1]) < 2: clean.pop()
        pts = clean
        changed = True
        while changed:
            changed = False
            for i in range(len(pts)):
                a, b, c = pts[i-1], pts[i], pts[(i+1) % len(pts)]
                cr = (b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0])
                if abs(cr) < 1e-3 * (math.hypot(b[0]-a[0], b[1]-a[1]) * math.hypot(c[0]-b[0], c[1]-b[1]) + 1):
                    pts.pop(i); changed = True; break
        # orientation CCW and start at lowest-then-leftmost point for stable structure
        a = sum(pts[i-1][0]*pts[i][1] - pts[i][0]*pts[i-1][1] for i in range(len(pts)))
        if a < 0: pts = pts[::-1]
        k = min(range(len(pts)), key=lambda i: (round(pts[i][1]), round(pts[i][0])))
        res.append(pts[k:] + pts[:k])
    res.sort(key=lambda p: (min(q[0] for q in p), min(q[1] for q in p)))
    return res

def circle(pen, cx, cy, r, ccw=True):
    k = 0.5523 * r
    pts = [(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)]
    if not ccw: pts = pts[::-1]
    pts = [(float(x), float(y)) for x, y in pts]
    pen.moveTo(tuple(map(round, pts[0])))
    for i in range(4):
        p0, p1 = pts[i], pts[(i+1) % 4]
        # tangent directions
        def tan(p):
            dx, dy = p[0]-cx, p[1]-cy
            return (-dy, dx) if ccw else (dy, -dx)
        t0, t1 = tan(p0), tan(p1)
        c1 = (p0[0] + t0[0]/r*k, p0[1] + t0[1]/r*k)
        c2 = (p1[0] - t1[0]/r*k, p1[1] - t1[1]/r*k)
        pen.curveTo(tuple(int(round(v)) for v in c1), tuple(int(round(v)) for v in c2), tuple(int(round(v)) for v in p1))
    pen.closePath()

def lerp_contours(gA, gB, t):
    out = []
    for ca, cb in zip(gA.contours, gB.contours):
        assert len(ca.points) == len(cb.points)
        out.append([(pa.x + (pb.x - pa.x)*t, pa.y + (pb.y - pa.y)*t, pa.type, pa.smooth)
                    for pa, pb in zip(ca.points, cb.points)])
    return out, gA.width + (gB.width - gA.width) * t

def put_contours(g, contours, scale=1.0, dx=0.0, dy=0.0):
    pp = g.getPointPen()
    for c in contours:
        pp.beginPath()
        for x, y, typ, sm in c:
            pp.addPoint((int(round(x*scale + dx)), int(round(y*scale + dy))), segmentType=typ, smooth=sm)
        pp.endPath()

# ---------------------------------------------------------------- load
fonts = {m: ufoLib2.Font.open(os.path.join(src, f"Selawik-{m}.ufo")) for m, _ in MASTERS}
F = {m: fonts[m] for m, _ in MASTERS}
DIG = "zero one two three four five six seven eight nine".split()

def digit_source(m):
    """Heavier digits for scaled figures, so scaled strokes match Selawik's drawn superiors."""
    order = [x for x, _ in MASTERS]
    if m == "Light": a, b, t = "Light", "Regular", 0.66
    elif m == "Regular": a, b, t = "Regular", "Bold", 0.62
    else: a, b, t = "Regular", "Bold", 1.55   # mild extrapolation past Bold
    return {d: lerp_contours(F[a][d], F[b][d], t) for d in DIG}

S = 0.592   # same scale as Selawik's own superiors (onesuperior height / one height)

class DonorPen(BasePen):
    """Decompose the donor and convert quadratic segments exactly to UFO cubics."""
    def __init__(self, source, target, scale):
        super().__init__(source)
        self.pen = ReverseContourPen(target.getPen())
        self.scale = scale

    def point(self, pt):
        return tuple(round(x * self.scale) for x in pt)

    def _moveTo(self, pt):
        self.pen.moveTo(self.point(pt))

    def _lineTo(self, pt):
        self.pen.lineTo(self.point(pt))

    def _curveToOne(self, a, b, c):
        self.pen.curveTo(self.point(a), self.point(b), self.point(c))

    def _closePath(self):
        self.pen.closePath()


class LatinPen(DonorPen):
    """Undo the common master shear here so it is applied only once."""
    def __init__(self, source, target, scale, center):
        super().__init__(source, target, scale)
        self.center = center

    def point(self, pt):
        x, y = super().point(pt)
        return round(x - (y - self.center) * TAN), y


def draw_italic(font, source, mapping):
    sample = BoundsPen(source)
    source[mapping[ord("x")]].draw(sample)
    scale = bounds(font, "x").yMax / sample.bounds[3]
    targets = {g.unicode: g for g in font if g.unicode is not None}
    for char in "efkvwxyzæœę":
        target = targets[ord(char)]
        original = source[mapping[ord(char)]]
        prior = bounds(font, target.name)
        target.clearComponents()
        target.clearContours()
        original.draw(LatinPen(source, target, scale, font.info.xHeight / 2))
        # Centre the de-slanted shape in the original ink box. Leave component
        # attachment points in Selawik coordinates for the spacing pass.
        ink = bounds(font, target.name)
        dx = round((prior.xMin + prior.xMax - ink.xMin - ink.xMax) / 2)
        for contour in target.contours:
            contour.move((dx, 0))


if ITALIC:
    with TTFont(sys.argv[4]) as donor:
        # Closest f stem at 30% of x-height, sampled in five-unit weight
        # steps. The two families have different thickness at equal wght.
        for master, weight in (("Light", 315), ("Regular", 435), ("Bold", 900)):
            draw_italic(F[master], donor.getGlyphSet(location={"wght": weight}), donor.getBestCmap())


# ---------------- 1.000: .notdef box (was empty) and cursive a for the italics
for m, wv in MASTERS:
    f = F[m]
    # Selawik's Aogonek and uogonek carry a stray "_ogonek" anchor, which made ufo2ft class them as
    # combining marks in GDEF; HarfBuzz then gave them zero width and the next letter overprinted them.
    for g in f:
        if g.unicodes and unicodedata.category(chr(g.unicodes[0])) not in ("Mn", "Me"):
            g.anchors = [an for an in g.anchors if not an.name.startswith("_")]
    nd = f[".notdef"]; nd.clearContours(); nd.clearComponents(); nd.width = 1100
    t = {"Light": 70, "Regular": 100, "Bold": 160}[m]
    pen = nd.getPen()
    draw_poly(pen, [(120, 0), (980, 0), (980, 1434), (120, 1434)])
    inner = [(120 + t, t), (120 + t, 1434 - t), (980 - t, 1434 - t), (980 - t, t)]   # clockwise hole
    pen.moveTo(inner[0]); [pen.lineTo(q) for q in inner[1:]]; pen.closePath()
    if ITALIC:
        # single-storey italic a, drawn from Selawik's own d: the stem is cut at the x-height,
        # keeping d's bowl and exit stroke, so weight and curves match the rest of the face.
        d, a = f["d"], f["a"]
        xh = f.info.xHeight
        # '@' keeps its upright a: decompose it before the a is redrawn
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        at = f["at"]; rp = DecomposingRecordingPen(f); at.draw(rp)
        at.clearContours(); at.clearComponents(); rp.replay(at.getPen())
        a.clearContours()
        pp = a.getPointPen()
        for c in d.contours:
            pp.beginPath()
            for q in c.points:
                y = xh if q.y > xh + 60 else q.y
                pp.addPoint((q.x, y), segmentType=q.type, smooth=q.smooth)
            pp.endPath()
        stem_r = max(q.x for q in d.contours[2].points)
        a.width = d.width
        top = [an for an in d.anchors if an.name == "top"][0]
        a.anchors = []
        a.appendAnchor({"name": "top", "x": top.x, "y": xh})
        a.appendAnchor({"name": "bottom", "x": top.x, "y": 0})
        a.appendAnchor({"name": "ogonek", "x": stem_r - 40, "y": 10})
        # accented a: new advance width, marks re-placed on the new anchors
        aanch = {an.name: (an.x, an.y) for an in a.anchors}
        ag = f["aogonek"]; ag.clearContours(); ag.clearComponents()
        ag.components.append(Component("a")); ag.components.append(Component("ogonekcomb"))
        for g in f:
            if not g.components or g.components[0].baseGlyph != "a" or g.name == "a": continue
            g.width = a.width
            for c in g.components[1:]:
                mk = {an.name: (an.x, an.y) for an in f[c.baseGlyph].anchors}
                for nm, (mx, my) in mk.items():
                    if nm.startswith("_") and nm[1:] in aanch:
                        bx, by = aanch[nm[1:]]
                        c.transformation = Transform(1, 0, 0, 1, bx - mx, by - my)
                        break
            g.anchors = [an for an in g.anchors if an.name not in ("top", "bottom", "ogonek")] + \
                        [type(a.anchors[0])(name=an.name, x=an.x, y=an.y) for an in a.anchors if an.name in ("bottom", "ogonek")]

for m, wv in MASTERS:
    f = F[m]
    capH, xH = f.info.capHeight, f.info.xHeight
    # ---------------- names / info
    i = f.info
    style = m if not ITALIC else ("Italic" if m == "Regular" else m + " Italic")
    i.familyName = VF_FAMILY
    i.styleName = style
    i.styleMapFamilyName = None
    i.openTypeNamePreferredFamilyName = None
    i.openTypeNamePreferredSubfamilyName = None
    i.copyright = COPYRIGHT
    i.trademark = None
    i.openTypeNameLicense = LICENSE
    i.openTypeNameLicenseURL = "https://openfontlicense.org"
    i.openTypeNameManufacturer = "Rizonetech / Impossible OS"
    i.openTypeNameManufacturerURL = None
    i.openTypeNameDescription = DESCRIPTION
    i.openTypeNameDesigner = "Aaron Bell, The Noto Project Authors and Rizonetech / Impossible OS"
    i.openTypeOS2VendorID = "RZNT"      # 1.100: collection vendor ID in the build itself
    i.openTypeOS2Type = []
    i.versionMajor, i.versionMinor = VERSION
    i.openTypeNameVersion = None
    i.openTypeNameUniqueID = None
    i.postscriptFontName = None
    i.postscriptFullName = None
    i.openTypeOS2WeightClass = wv
    if ITALIC:
        i.italicAngle = -SLANT
    for k in [k for k in f.lib if k.startswith("com.schriftgestaltung.customParameter.GSFont.DisplayStrings")]:
        del f.lib[k]

    # ---------------- measurements
    pb = bounds(f, "plus")
    pcx, pcy = (pb.xMin + pb.xMax) / 2, (pb.yMin + pb.yMax) / 2
    ys = ys_at(f, "plus", pb.xMin + 15)
    bar = ys[-1] - ys[0]                       # horizontal bar thickness of plus
    nx = xs_at(f, "n", 500); stem = nx[1] - nx[0]
    eb = bounds(f, "equal")
    eys = ys_at(f, "equal", eb.xMin + 15)
    eq_gap = eys[2] - eys[1]
    adv_math = f["plus"].width
    sb_math = pb.xMin

    # ---------------- spaces
    add_glyph(f, "uni00A0", f["space"].width, 0x00A0)
    add_glyph(f, "figurespace", f["zero"].width, 0x2007)
    add_glyph(f, "punctuationspace", f["period"].width, 0x2008)
    add_glyph(f, "thinspace", round(f.info.unitsPerEm / 6), 0x2009)
    add_glyph(f, "uni202F", round(f.info.unitsPerEm / 6), 0x202F)
    add_glyph(f, "hairspace", round(f.info.unitsPerEm / 12), 0x200A)
    add_glyph(f, "uni200B", 0, 0x200B)
    add_glyph(f, "uni2060", 0, 0x2060)
    add_glyph(f, "uniFEFF", 0, 0xFEFF)

    # ---------------- minus and math
    g = add_glyph(f, "minus", adv_math, 0x2212)
    draw_poly(g.getPen(), [(pb.xMin, pcy - bar/2), (pb.xMax, pcy - bar/2), (pb.xMax, pcy + bar/2), (pb.xMin, pcy + bar/2)])

    # <= and >=
    lb = bounds(f, "less")
    top, bot = pb.yMax + 40, pb.yMin - 40
    chev_bot = bot + bar + max(eq_gap * 0.75, bar * 0.85)
    for name, cp, left in (("lessequal", 0x2264, True), ("greaterequal", 0x2265, False)):
        g = add_glyph(f, name, f["less"].width)
        g.unicodes = [cp]
        pen = g.getPen()
        lw, lh = lb.xMax - lb.xMin, lb.yMax - lb.yMin
        hx = xs_at(f, "less", lb.yMin + lh * 0.80)
        theta = math.atan2(lh / 2, lw)
        tpp = (hx[-1] - hx[0]) * math.sin(theta)          # stroke thickness of Selawik's own < >
        h2 = 0.78 * (lh - tpp)
        gap_ = max(eq_gap * 0.75, bar * 0.85)
        total = bar + gap_ + h2 + tpp
        bot = pcy - total / 2
        chev_bot = bot + bar + gap_
        w2 = (h2 / 2) / math.tan(theta)
        cx_ = (lb.xMin + lb.xMax) / 2
        x0, x1 = cx_ - w2 / 2, cx_ + w2 / 2
        ymid = chev_bot + tpp / 2 + h2 / 2
        if left: path = [(x1, ymid + h2 / 2), (x0, ymid), (x1, ymid - h2 / 2)]
        else:    path = [(x0, ymid + h2 / 2), (x1, ymid), (x0, ymid - h2 / 2)]
        for poly in stroke([path], tpp): draw_poly(pen, poly)
        draw_poly(pen, [(lb.xMin, bot), (lb.xMax, bot), (lb.xMax, bot + bar), (lb.xMin, bot + bar)])

    # not equal: equal + slash
    g = add_glyph(f, "notequal", f["equal"].width, 0x2260)
    pen = g.getPen(); pen.addComponent("equal", (1, 0, 0, 1, 0, 0))
    ecx, ecy = (eb.xMin + eb.xMax) / 2, (eb.yMin + eb.yMax) / 2
    h = (pb.yMax - pb.yMin) * 0.62
    for poly in stroke([[(ecx - h*0.42, ecy - h), (ecx + h*0.42, ecy + h)]], bar):
        draw_poly(pen, poly)

    # almost equal: two tildes
    tb = bounds(f, "asciitilde")
    th = tb.yMax - tb.yMin
    off = max(th * 0.55, (eq_gap + bar) / 2)
    tcy = (tb.yMin + tb.yMax) / 2
    g = add_glyph(f, "approxequal", f["asciitilde"].width, 0x2248)
    pen = g.getPen()
    pen.addComponent("asciitilde", (1, 0, 0, 1, 0, int(round(pcy - tcy + off))))
    pen.addComponent("asciitilde", (1, 0, 0, 1, 0, int(round(pcy - tcy - off))))

    # ---------------- arrows
    L = capH * 0.94
    sb = sb_math * 0.8
    head = L * 0.36
    def arrow_paths(double):
        x0, x1 = 0.0, L
        paths = [[(x0 + (bar*0.9 if double else 0), 0), (x1 - bar*0.9, 0)],
                 [(x1 - head, head), (x1, 0), (x1 - head, -head)]]
        if double: paths.append([(x0 + head, head), (x0, 0), (x0 + head, -head)])
        return paths
    for name, cp, double, rot in (("arrowright", 0x2192, False, 0), ("arrowleft", 0x2190, False, 180),
                                  ("arrowup", 0x2191, False, 90), ("arrowdown", 0x2193, False, 270),
                                  ("arrowboth", 0x2194, True, 0), ("arrowupdn", 0x2195, True, 90)):
        polys = stroke(arrow_paths(double), bar)
        horiz = rot in (0, 180)
        adv = L + 2 * sb if horiz else L * 0.8 + 2 * sb
        g = add_glyph(f, name, adv, cp)
        pen = g.getPen()
        for poly in polys:
            pts = []
            for x, y in poly:
                x -= L / 2
                a = math.radians(rot)
                rx, ry = x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a)
                pts.append((rx + adv / 2, ry + (pcy if horiz else capH / 2)))
            draw_poly(pen, pts)

    # ---------------- check mark, ballot x
    W = capH * 0.95
    g = add_glyph(f, "checkmark", W + 2 * sb, 0x2713)
    pen = g.getPen()
    base = 0
    path = [(sb + W*0.04, base + capH*0.50), (sb + W*0.36, base + capH*0.10), (sb + W*0.96, base + capH*0.92)]
    for poly in stroke([path], bar * 1.05): draw_poly(pen, poly)
    g = add_glyph(f, "ballotx", W*0.85 + 2 * sb, 0x2717)
    pen = g.getPen()
    a0, a1 = sb + W*0.05, sb + W*0.80
    for poly in stroke([[(a0, capH*0.08), (a1, capH*0.92)], [(a0, capH*0.92), (a1, capH*0.08)]], bar * 1.05):
        draw_poly(pen, poly)

    # ---------------- triangles and circles (UI shapes)
    T = capH * 0.80
    tcx_adv = T + 2 * sb
    cyc = capH / 2
    for name, cp, rot in (("triagup", 0x25B2, 90), ("triagrt", 0x25B6, 0), ("triagdn", 0x25BC, 270), ("triaglf", 0x25C0, 180)):
        g = add_glyph(f, name, tcx_adv, cp)
        base_pts = [(-T*0.43, -T/2), (T*0.43, 0), (-T*0.43, T/2)]
        a = math.radians(rot)
        pts = [(x*math.cos(a) - y*math.sin(a) + tcx_adv/2, x*math.sin(a) + y*math.cos(a) + cyc) for x, y in base_pts]
        draw_poly(g.getPen(), pts)
    R = capH * 0.40
    g = add_glyph(f, "blackcircle", 2*R + 2*sb, 0x25CF)
    circle(g.getPen(), R + sb, cyc, R)
    g = add_glyph(f, "whitecircle", 2*R + 2*sb, 0x25CB)
    pen = g.getPen(); circle(pen, R + sb, cyc, R); circle(pen, R + sb, cyc, R - min(stem * 0.9, bar * 1.05), ccw=False)

    # ---------------- figures: superiors, inferiors, numerators, denominators, proportional
    dsrc = digit_source(m)
    supw = round(f["zero"].width * S + 64)
    names_sup = ["zerosuperior", "onesuperior", "twosuperior", "threesuperior", "foursuperior",
                 "fivesuperior", "sixsuperior", "sevensuperior", "eightsuperior", "ninesuperior"]
    cps_sup = [0x2070, 0xB9, 0xB2, 0xB3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079]
    for k, d in enumerate(DIG):
        cont, w = dsrc[d]
        # centre the scaled digit in the figure box
        xs_ = [p[0] for c in cont for p in c]
        ink_c = (min(xs_) + max(xs_)) / 2 * S
        dx = supw / 2 - ink_c
        for nm, dy, cp in ((d + ".numr", capH - 1458 * S, None), (d + ".dnom", 0, None),
                           (names_sup[k] if k not in (1, 2, 3) else d + ".sups", 885, cps_sup[k] if k not in (1, 2, 3) else None),
                           (d + "inferior", -275, 0x2080 + k)):
            g = add_glyph(f, nm, supw, cp)
            put_contours(g, cont, S, dx, dy)
        # proportional figure (component of the tabular one, new spacing)
        ob = bounds(f, "o"); osb = (ob.xMin + (f["o"].width - ob.xMax)) / 2
        db = bounds(f, d)
        psb = osb * 0.95
        g = add_glyph(f, d + ".pnum", (db.xMax - db.xMin) + 2 * psb)
        g.getPen().addComponent(d, (1, 0, 0, 1, int(round(psb - db.xMin)), 0))

    # fraction slash (U+2044), taken from Selawik's own onehalf construction
    oh = f["onehalf"]
    comps = {c.baseGlyph: c.transformation for c in oh.components}
    one_end = comps["onesuperior"][4] + f["onesuperior"].width
    dnom_start = comps["twosuperior"][4]
    fs_dx = comps["fractslash"][4]
    g = add_glyph(f, "fraction", dnom_start - one_end, 0x2044)
    fsg = f["fractslash"]
    pp = g.getPointPen()
    for c in fsg.contours:
        pp.beginPath()
        for p in c.points:
            pp.addPoint((int(round(p.x + fs_dx - one_end)), int(p.y)), segmentType=p.type, smooth=p.smooth)
        pp.endPath()

    # ordinal indicators ª º (scaled a / o from heavier source + underline)
    for nm, base, cp in (("ordfeminine", "a", 0xAA), ("ordmasculine", "o", 0xBA)):
        order = {"Light": ("Light", "Regular", 0.66), "Regular": ("Regular", "Bold", 0.62), "Bold": ("Regular", "Bold", 1.35)}[m]
        cont, w = lerp_contours(F[order[0]][base], F[order[1]][base], order[2])
        xs_ = [p[0] for c in cont for p in c]
        adv = round((max(xs_) - min(xs_)) * S + 2 * 70)
        g = add_glyph(f, nm, adv, cp)
        ub = round(bar * 0.8)
        # 1.000: keep a clear gap between the letter and its underline in every weight
        ys_ = [p[1] for c in cont for p in c]
        gapv = max(70, ub * 0.75)
        put_contours(g, cont, S, 70 - min(xs_) * S, 885 + ub + gapv - min(ys_) * S)
        draw_poly(g.getPen(), [(70, 885), (adv - 70, 885), (adv - 70, 885 + ub), (70, 885 + ub)])

    # slashed zero: a bar through the counter, not touching the ring
    zb = bounds(f, "zero")
    zx = xs_at(f, "zero", (zb.yMin + zb.yMax) / 2)
    zy = ys_at(f, "zero", (zb.xMin + zb.xMax) / 2)
    ia, ib = (zx[2] - zx[1]) / 2, (zy[2] - zy[1]) / 2
    cx, cy = (zx[1] + zx[2]) / 2, (zy[1] + zy[2]) / 2
    zs = min((zx[1] - zx[0]) * 0.80, ia * 0.62)
    ang = math.atan2(ib, ia * 0.9)
    gap = min(zs * 0.9, ia * 0.20)
    r = 1 / math.sqrt((math.cos(ang) / ia) ** 2 + (math.sin(ang) / ib) ** 2) - gap - zs / 2
    ux, uy = math.cos(ang), math.sin(ang)
    g = add_glyph(f, "zero.zero", f["zero"].width)
    pen = g.getPen(); pen.addComponent("zero", (1, 0, 0, 1, 0, 0))
    for poly in stroke([[(cx - ux*r, cy - uy*r), (cx + ux*r, cy + uy*r)]], zs): draw_poly(pen, poly)

    # case-sensitive forms: centre punctuation on capitals
    capc = capH / 2
    gl_names = set(f.keys())
    for nm in ["hyphen", "endash", "emdash", "parenleft", "parenright", "bracketleft", "bracketright",
               "braceleft", "braceright", "guillemetleft", "guillemetright", "guilsinglleft", "guilsinglright",
               "bullet", "periodcentered", "at", "colon", "exclamdown", "questiondown"]:
        if nm not in gl_names: continue
        b = bounds(f, nm)
        if nm in ("colon",):
            dy = capc - (b.yMin + b.yMax) / 2
            dy = min(dy, 0) if dy < 0 else dy * 0.0  # colon: keep (used in times 10:30)
            continue
        if nm in ("exclamdown", "questiondown"):
            dy = capH - b.yMax
        elif nm in ("parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright"):
            dy = (capc - (b.yMin + b.yMax) / 2)
        else:
            dy = capc - (b.yMin + b.yMax) / 2
        g = add_glyph(f, nm + ".case", f[nm].width)
        g.getPen().addComponent(nm, (1, 0, 0, 1, 0, int(round(dy))))

    # ---------------- 1.000: common UI characters that were missing (found in text proofs)
    for nm, src, cp in (("uni2010", "hyphen", 0x2010), ("uni2011", "hyphen", 0x2011), ("uni2015", "emdash", 0x2015),
                        ("uni2215", "fraction", 0x2215), ("uni2219", "periodcentered", 0x2219),   # 1.100: uni2215 drawn as the fraction slash, as in Segoe UI
                        ("uni2714", "checkmark", 0x2714), ("uni2718", "ballotx", 0x2718)):
        g = add_glyph(f, nm, f[src].width, cp)
        g.getPen().addComponent(src, (1, 0, 0, 1, 0, 0))
    add_glyph(f, "uni200C", 0, 0x200C)
    add_glyph(f, "uni200D", 0, 0x200D)
    hb_ = bounds(f, "endash")
    fw = f["zero"].width
    g = add_glyph(f, "figuredash", fw, 0x2012)
    draw_poly(g.getPen(), [(fw*0.06, hb_.yMin), (fw*0.94, hb_.yMin), (fw*0.94, hb_.yMax), (fw*0.06, hb_.yMax)])
    bb = bounds(f, "bullet")
    Rb = (bb.xMax - bb.xMin) / 2
    g = add_glyph(f, "uni25E6", f["bullet"].width, 0x25E6)
    pen = g.getPen(); bcx, bcy = (bb.xMin + bb.xMax) / 2, (bb.yMin + bb.yMax) / 2
    circle(pen, bcx, bcy, Rb); circle(pen, bcx, bcy, Rb - min(Rb * 0.38, bar), ccw=False)
    g = add_glyph(f, "numero", f["N"].width + f["ordmasculine"].width - 40, 0x2116)
    pen = g.getPen(); pen.addComponent("N", (1, 0, 0, 1, 0, 0))
    pen.addComponent("ordmasculine", (1, 0, 0, 1, f["N"].width - 40, 0))

# ---------------------------------------------------------------- 1.100: comma below fits Segoe UI's descent
# Shorten the comma below about its top, leaving eight units of clearance.
COMMA_FLOOR = 8 - min(record["win"][1] for record in METRICS.values())
COMMA_CASE_GAP = -100   # the capital form sits under a flat base, so it may come a little closer
COMMA_SRC = {"Light": ("Light", "Regular", 0.45), "Regular": ("Regular", "Bold", 0.35), "Bold": ("Regular", "Bold", 1.35)}
def _fit_below(cts, top):
    """cts: list of contours of (x, y, type, smooth). Scale about (centre x, top) so the curve's bottom is COMMA_FLOOR."""
    bp = BoundsPen(None)
    from ufoLib2.objects import Glyph as _G
    tmp = _G(); pp = tmp.getPointPen()
    for ct in cts:
        pp.beginPath()
        for x, y, typ, sm in ct: pp.addPoint((x, y), segmentType=typ, smooth=sm)
        pp.endPath()
    tmp.draw(bp)
    x0, y0, x1, y1 = bp.bounds
    k = min(1.0, (top - COMMA_FLOOR) / (top - y0))
    cx = (x0 + x1) / 2
    return [[(round(cx + (x - cx) * k), round(top + (y - top) * k), typ, sm) for x, y, typ, sm in ct] for ct in cts], k
def _put(g, cts):
    g.clearComponents(); g.clearContours(); pp = g.getPointPen()
    for ct in cts:
        pp.beginPath()
        for x, y, typ, sm in ct: pp.addPoint((x, y), segmentType=typ, smooth=sm)
        pp.endPath()
for m, _ in MASTERS:
    f = F[m]
    for nm in ("commaaccentcomb", "commaaccentcomb.case"):
        if nm not in f: continue
        g = f[nm]
        b = bounds(f, nm)
        if b.yMin >= COMMA_FLOOR: continue
        comps = [cm for cm in g.components if cm.baseGlyph == "comma"]
        if len(comps) == 1 and not g.contours:
            ox, oy = comps[0].transformation[4], comps[0].transformation[5]
            a_, b_, t_ = COMMA_SRC[m]
            cs, _ = lerp_contours(F[a_]["comma"], F[b_]["comma"], t_)
            cs = [[(x + ox, y + oy, typ, sm) for x, y, typ, sm in ct] for ct in cs]
            # keep the top where the drawn comma below has it, so the gap to the letter stays
            ys = [y for ct in cs for _, y, *_ in ct]
            dy = b.yMax - max(ys)
            cs = [[(x, y + dy, typ, sm) for x, y, typ, sm in ct] for ct in cs]
            top = b.yMax
        elif not g.components:
            cs = [[(p.x, p.y, p.type, p.smooth) for p in c.points] for c in g.contours]
            dy = max(0, COMMA_CASE_GAP - b.yMax)
            cs = [[(x, y + dy, typ, sm) for x, y, typ, sm in ct] for ct in cs]
            top = b.yMax + dy
        else:
            raise SystemExit(f"comma below {m} {nm}: unexpected structure")
        cs, k = _fit_below(cs, top)
        _put(g, cs)
        nb = bounds(f, nm)
        assert nb.yMin >= COMMA_FLOOR - 1, (m, nm, nb)
        print(f"comma below {m} {nm}: top {nb.yMax}, bottom {nb.yMin}, scaled {k:.2f}")

# ---------------------------------------------------------------- 1.000: contour order across masters
# Selawik Light has the two marks of “ and ” in the opposite order to Regular and Bold, so in-between
# weights (Semilight, the variable font) swapped them over. Match each master's contours to Regular's.
fixed_order = []
for name in F["Regular"].keys():
    rg = F["Regular"][name]
    if len(rg.contours) < 2: continue
    def sig(c): return tuple(p.type for p in c.points)
    def ctr(c):
        b = c.getBounds(); return ((b.xMin + b.xMax) / 2, (b.yMin + b.yMax) / 2)
    for m, _ in MASTERS:
        if m == "Regular" or name not in F[m]: continue
        g = F[m][name]
        if len(g.contours) != len(rg.contours): continue
        avail = list(range(len(g.contours))); order = []
        for rc in rg.contours:
            cand = [i for i in avail if sig(g.contours[i]) == sig(rc)]
            if not cand: order = None; break
            rb = rc.getBounds()
            def dist(i):
                b = g.contours[i].getBounds()
                return sum((u - v) ** 2 for u, v in zip(b, rb))   # all four box edges: concentric rings differ
            i = min(cand, key=dist)
            order.append(i); avail.remove(i)
        if order and order != sorted(order):
            cs = [g.contours[i] for i in order]
            g.contours.clear()
            for c in cs: g.contours.append(c)
            fixed_order.append((m, name))
print("contour order fixed:", fixed_order)


# Match case heights before interpolation, oblique construction and measured spacing.
alphabet = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψω"
greek = alphabet + "ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ;΄΅·"
with TTFont(sys.argv[3]) as donor:
    mapping = donor.getBestCmap()
    for master, weight in MASTERS:
        font = F[master]
        source = donor.getGlyphSet(location={"wght": weight})
        scales = {}
        for key in ("x", "H"):
            sample = source[mapping[ord(key)]]
            pen = BoundsPen(source)
            sample.draw(pen)
            scales[key] = bounds(font, key)[3] / pen.bounds[3]
        for char in greek:
            scale = scales["x" if char.islower() else "H"]
            original = source[mapping[ord(char)]]
            glyph = add_glyph(font, f"uni{ord(char):04X}", original.width * scale, ord(char))
            original.draw(DonorPen(source, glyph, scale))


# Source Sans 3 supplies separate upright and drawn italic outlines.
upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
cyrillic = upper + upper.lower()
bulgarian = "ДЛФвджзклфю" if ITALIC else "ДЛФвгджзийклптфцшщюѝ"
serbian = "бгдпт" if ITALIC else "б"
locales = {"BGR": bulgarian, "SRB": serbian, "MKD": serbian + ("ѓ" if ITALIC else "")}


def cyrl_name(char, tag=""):
    return f"uni{ord(char):04X}" + (".locl" + ("BGR" if tag == "BGR" else "SRB") if tag else "")


regional = {}
for language, chars in locales.items():
    for char in chars:
        variant = ("b" if char in "жк" else "a") if language == "BGR" else ("c" if char in "дѓ" else "a")
        regional[cyrl_name(char, language)] = char, cyrl_name(char) + "." + variant

CYR = [cyrl_name(c) for c in cyrillic] + list(regional)
with TTFont(sys.argv[4]) as donor:
    mapping = donor.getBestCmap()
    for master, weight in MASTERS:
        font = F[master]
        source = donor.getGlyphSet(location={"wght": weight})
        scales = {}
        for key in ("x", "H"):
            pen = BoundsPen(source)
            source[mapping[ord(key)]].draw(pen)
            scales[key] = bounds(font, key)[3] / pen.bounds[3]
        for name in CYR + ["uni02BC"]:
            if name in regional:
                char, drawing = regional[name]
            else:
                char = chr(int(name[3:], 16))
                drawing = mapping[ord(char)]
            scale = scales["x" if char.islower() else "H"]
            original = source[drawing]
            glyph = add_glyph(font, name, original.width * scale, None if name in regional else ord(char))
            original.draw(DonorPen(source, glyph, scale))


# ---------------------------------------------------------------- check compatibility of new glyphs
ref = F["Regular"]
bad = []
for name in ref.keys():
    sig = None
    for m, _ in MASTERS:
        g = F[m][name] if name in F[m] else None
        if g is None: bad.append((name, m, "missing")); continue
        s = ([len(c.points) for c in g.contours], [c.baseGlyph for c in g.components],
             [[p.type for p in c.points] for c in g.contours])
        if sig is None: sig = s
        elif s != sig: bad.append((name, m, s[0], sig[0]))
if bad:
    print("INCOMPATIBLE:", bad[:20]); sys.exit(1)

# ---------------------------------------------------------------- features
CASE = [n for n in ref.keys() if n.endswith(".case") and "comb" not in n]
fea_old = ref.features.text
keep = fea_old.split("feature aalt")[0] + "\nlanguagesystem grek dflt;\n"
import re
blocks = {}
for tag in ("ccmp", "locl"):
    mm = re.search(r"feature %s \{(.*?)\} %s;" % (tag, tag), fea_old, re.S)
    blocks[tag] = mm.group(0)
keep += "languagesystem cyrl dflt;\n"
regional_rules = ["feature locl {", "  script cyrl;"]
for tag, chars in locales.items():
    keep += f"languagesystem cyrl {tag};\n"
    regional_rules.append(f"  language {tag} exclude_dflt;")
    for char in chars:
        regional_rules.append(f"  sub {cyrl_name(char)} by {cyrl_name(char, tag)};")
regional_rules.append("} locl;")
blocks["locl"] += "\n" + "\n".join(regional_rules)
fig = " ".join(DIG)
supn = " ".join(["zerosuperior", "onesuperior", "twosuperior", "threesuperior", "foursuperior", "fivesuperior",
                 "sixsuperior", "sevensuperior", "eightsuperior", "ninesuperior"])
fea = keep + "\n" + blocks["ccmp"] + "\n\n" + blocks["locl"] + f"""

@fig = [{fig}];
@fig_tnum = [{' '.join(d + '.tnum' for d in DIG)}];
@fig_pnum = [{' '.join(d + '.pnum' for d in DIG)}];
@fig_sups = [{supn}];
@fig_sinf = [{' '.join(d + 'inferior' for d in DIG)}];
@fig_numr = [{' '.join(d + '.numr' for d in DIG)}];
@fig_dnom = [{' '.join(d + '.dnom' for d in DIG)}];
@case_off = [{' '.join(n[:-5] for n in CASE)}];
@case_on = [{' '.join(CASE)}];

feature pnum {{ sub @fig by @fig_pnum; }} pnum;
feature sups {{ sub @fig by @fig_sups; }} sups;
feature subs {{ sub @fig by @fig_sinf; }} subs;
feature sinf {{ sub @fig by @fig_sinf; }} sinf;
feature numr {{ sub @fig by @fig_numr; }} numr;
feature dnom {{ sub @fig by @fig_dnom; }} dnom;
feature frac {{
    lookup FRAC_SLASH {{ sub slash by fraction; }} FRAC_SLASH;
    lookup FRAC_NUMR {{ sub @fig by @fig_numr; }} FRAC_NUMR;
    lookup FRAC_DNOM {{ sub [fraction @fig_dnom] @fig_numr' by @fig_dnom; }} FRAC_DNOM;
}} frac;
feature ordn {{ sub a by ordfeminine; sub o by ordmasculine; }} ordn;
feature tnum {{ sub @fig by @fig_tnum; sub @fig_pnum by @fig_tnum; }} tnum;
feature zero {{ sub zero by zero.zero; sub zero.tnum by zero.zero.tnum; }} zero;
feature case {{ sub @case_off by @case_on; }} case;
"""
for m, _ in MASTERS:
    F[m].features.text = fea

# ---------------------------------------------------------------- obliques
if ITALIC:
    for m, _ in MASTERS:
        f = F[m]
        c = f.info.xHeight / 2
        A = Transform(1, 0, TAN, 1, 0, 0)          # x' = x + y*tan
        b = (-c * TAN, 0)
        # decompose components that are not plain shifts
        for g in f:
            if any(tuple(cm.transformation[:4]) != (1, 0, 0, 1) for cm in g.components):
                from fontTools.pens.pointPen import SegmentToPointPen
                from fontTools.pens.recordingPen import DecomposingRecordingPen
                rp = DecomposingRecordingPen(f); g.draw(rp)
                g.clearContours(); g.clearComponents()
                rp.replay(g.getPen())
        UPRIGHT = {"arrowright", "arrowleft", "arrowup", "arrowdown", "arrowboth", "arrowupdn", "checkmark",
                   "ballotx", "triagup", "triagrt", "triagdn", "triaglf", "blackcircle", "whitecircle", ".notdef"}
        for g in f:
            if g.name in UPRIGHT or g.name in CYR or g.name == "uni02BC": continue      # 1.000: icons stay upright (a slanted circle reads as an oval)
            for ct in g.contours:
                for p in ct.points:
                    p.x = round(p.x + (p.y - c) * TAN)
            for cm in g.components:
                t = cm.transformation
                cm.transformation = Transform(1, 0, 0, 1, round(t[4] + t[5] * TAN), t[5])
            for an in g.anchors:
                an.x = round(an.x + (an.y - c) * TAN)

# ---------------------------------------------------------------- 1.100: widths matched to Segoe UI
# Two more masters (Semilight 350, Semibold 600) so every named weight can carry its own widths; their
# outlines are exactly the interpolation of the three drawn masters, so no shape changes. Then every
# glyph is fitted to the target widths (see respace.py) before kerning is generated.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import respace
F["Semilight"] = respace.interpolate_master(F, "Light", "Regular", 0.5, "Semilight")
F["Semibold"] = respace.interpolate_master(F, "Regular", "Bold", 2 / 3, "Semibold")
MASTERS[:] = [("Light", 300), ("Semilight", 350), ("Regular", 400), ("Semibold", 600), ("Bold", 700)]
respace.respace(F, [m for m, _ in MASTERS], METRICS, ITALIC, TAN)
if ITALIC:
    # The underline sits below the slant centre of the miniature letter.
    # Balance it against the actual curves after fitting each named style.
    for master, _ in MASTERS:
        for name in ("ordfeminine", "ordmasculine"):
            glyph = F[master][name]
            line = min(glyph.contours, key=lambda c: c.bounds.yMin)
            body = [c.bounds for c in glyph.contours if c is not line]
            center = (min(b.xMin for b in body) + max(b.xMax for b in body)) / 2
            line.move((round(center - (line.bounds.xMin + line.bounds.xMax) / 2), 0))
bad = respace.check(F, [m for m, _ in MASTERS], METRICS, ITALIC)
if bad:
    raise ValueError("width mismatch after fitting")

# ---------------------------------------------------------------- kerning
# The default digit advances are part of the measured layout. Give explicit
# tabular figures their own components after fitting the default outlines.
for master, _ in MASTERS:
    font = F[master]
    cell = max(font[d].width for d in DIG)
    for digit in [*DIG, "zero.zero"]:
        # Centre the fitted ink, including the overhang of the drawn italic.
        ink = bounds(font, digit)
        forms = [(".tnum", cell)]
        if digit != "zero.zero":
            forms.append((".pnum", font[digit + ".pnum"].width))
        for suffix, width in forms:
            glyph = add_glyph(font, digit + suffix, width)
            dx = round((width - ink.xMin - ink.xMax) / 2)
            glyph.getPen().addComponent(digit, (1, 0, 0, 1, dx, 0))

UC = [chr(c) for c in range(65, 91)]
LC = [chr(c) for c in range(97, 123)]
PUNCT = ["period", "comma", "colon", "semicolon", "hyphen", "endash", "emdash", "quotesingle", "quotedbl",
         "quoteleft", "quoteright", "quotedblleft", "quotedblright", "quotesinglbase", "quotedblbase",
         "parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright", "slash",
         "backslash", "question", "exclam", "guillemetleft", "guillemetright", "guilsinglleft", "guilsinglright",
         "asterisk", "ampersand", "AE", "OE", "ae", "oe", "germandbls", "Thorn", "thorn", "Eth", "eth"]
GREEK = [f"uni{ord(c):04X}" for c in alphabet]
KSET = [n for n in UC + LC + PUNCT + GREEK + CYR if n in ref]
LETTERS = set(UC + LC + GREEK + CYR + ["AE", "OE", "ae", "oe", "germandbls", "Thorn", "thorn", "Eth", "eth"])
cmap = {u: g.name for g in ref for u in g.unicodes}

def base_of(name):
    g = ref[name]
    if not g.unicodes: return None
    d = unicodedata.decomposition(chr(g.unicodes[0])).split()
    if not d or d[0].startswith("<"): return None
    b = cmap.get(int(d[0], 16))
    while b and b not in KSET:
        dd = unicodedata.decomposition(chr(ref[b].unicodes[0])).split() if ref[b].unicodes else []
        if not dd or dd[0].startswith("<"): return None
        b = cmap.get(int(dd[0], 16))
    return b
NO_LEFT = {"dcaron", "lcaron", "tcaron", "Lcaron", "ldot", "Ldot", "idieresis", "igrave", "icircumflex",
           "itilde", "imacron", "ibreve", "iogonek"}
NO_RIGHT = {"idieresis", "igrave", "icircumflex", "itilde", "imacron", "ibreve", "Idieresis", "Icircumflex",
            "Itilde", "Imacron", "Ibreve"}
group1 = {b: [b] for b in KSET}   # glyph on the left side of a pair
group2 = {b: [b] for b in KSET}
for name in ref.keys():
    if name in KSET: continue
    b = base_of(name)
    if b is None: continue
    if name not in NO_LEFT: group1[b].append(name)
    if name not in NO_RIGHT: group2[b].append(name)
# 1.000: aliases kern like their source
for b, extra in (("hyphen", "uni2010"), ("hyphen", "uni2011")):   # 1.100: uni2215 is a fraction slash now
    if extra in ref and b in group1: group1[b].append(extra); group2[b].append(extra)
# accents on i/j use dotless forms
for b, extra in (("i", "idotless"), ("j", "jdotless")):
    if extra in ref: group1[b].append(extra); group2[b].append(extra)

YS = np.arange(-600, 2000, 8.0)
def profiles(f):
    P = {}
    for n in KSET + ["H"]:
        s = segs(f, n)
        Y = YS[:, None]
        msk = (s[None, :, 1] - Y) * (s[None, :, 3] - Y) < 0
        with np.errstate(divide="ignore", invalid="ignore"):
            X = s[None, :, 0] + (Y - s[None, :, 1]) * (s[None, :, 2] - s[None, :, 0]) / (s[None, :, 3] - s[None, :, 1])
        Xmin = np.where(msk, X, np.inf).min(1); Xmax = np.where(msk, X, -np.inf).max(1)
        lg = np.where(np.isfinite(Xmin), Xmin, np.nan)
        rg = np.where(np.isfinite(Xmax), f[n].width - Xmax, np.nan)
        if ITALIC:   # measure gaps along the slant, not horizontally
            pass
        P[n] = (lg, rg)
    return P

CLIP = 300.0
STEP = 2  # use every 2nd scanline (16 units) for the 2-D distance
def edge(P, n, side):
    arr = P[n][0] if side == "L" else P[n][1]
    ok = ~np.isnan(arr)
    ys = YS[ok][::STEP]; g = arr[ok][::STEP]
    return ys, g

def eff(P, a, b):
    ya, ga = edge(P, a, "R"); yb, gb = edge(P, b, "L")
    if len(ya) < 2 or len(yb) < 2: return None
    gx = ga[:, None] + gb[None, :]
    dy = ya[:, None] - yb[None, :]
    d = np.sqrt(np.maximum(gx, 0) ** 2 + dy ** 2)
    d = np.where((gx < 0) & (np.abs(dy) < 1), gx, d)   # same height and overlapping = collision
    mn = d.min()
    na = np.minimum(d.min(1), mn + CLIP); nb = np.minimum(d.min(0), mn + CLIP)
    # weight each edge point equally per glyph so small glyphs count as much as tall ones
    chamfer = 0.5 * na.mean() + 0.5 * nb.mean()
    MINS[(a, b)] = mn
    return 0.5 * mn + 0.5 * chamfer
MINS = {}

def kern_values(f):
    P = profiles(f)
    HH = eff(P, "H", "H")
    effA = {a: eff(P, a, "H") for a in KSET}
    effB = {b: eff(P, "H", b) for b in KSET}
    res = {}
    for a in KSET:
        for b in KSET:
            if a not in LETTERS and b not in LETTERS: continue
            e = eff(P, a, b)
            if e is None or effA[a] is None or effB[b] is None: continue
            k = -KFACTOR * (e - effA[a] - effB[b] + HH)
            if k > 0:
                k = 0.0            # 1.000: positive values only come from the collision guard below
            res[(a, b)] = k
    return res

KFACTOR = 0.6
KV = {m: kern_values(F[m]) for m, _ in MASTERS}
pairs = set()
for m in KV:
    for p, k in KV[m].items():
        if abs(k) >= 30: pairs.add(p)
for m, _ in MASTERS:
    f = F[m]
    f.groups.clear(); f.kerning.clear()
    for b in KSET:
        f.groups[f"public.kern1.{b}"] = group1[b]
        f.groups[f"public.kern2.{b}"] = group2[b]
    for a, b in sorted(pairs):
        k = KV[m].get((a, b), 0.0)
        k = max(-320, min(0, k))
        f.kerning[(f"public.kern1.{a}", f"public.kern2.{b}")] = int(round(k / 2) * 2)

# ---------------------------------------------------------------- 1.000: hand-tuned class values
# (left group, right group) -> value in font units for all masters, set after looking at proofs.
MANUAL = {}
for (a, b), v in MANUAL.items():
    for m, _ in MASTERS:
        if v is None: F[m].kerning.pop((f"public.kern1.{a}", f"public.kern2.{b}"), None)
        else: F[m].kerning[(f"public.kern1.{a}", f"public.kern2.{b}")] = v

# ---------------------------------------------------------------- 1.000: collision guard
# Every pair of encoded glyphs covered by a kerning class (accented letters included) and every
# letter/punctuation pair is measured in 2-D after kerning. Where the outlines come closer than
# MINGAP (QUOTEGAP next to quotes), the value is raised just enough: at class level when the base
# pair itself is too close, otherwise as a glyph-to-glyph exception. Values are written to all
# masters so interpolation stays consistent.
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import translate
class PolyPen(BasePen):
    def __init__(s, gs): super().__init__(gs); s.c = []; s.cur = []
    def _moveTo(s, p): s.cur = [p]
    def _lineTo(s, p): s.cur.append(p)
    def _curveToOne(s, p1, p2, p3):
        p0 = s.cur[-1]
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            s.cur.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    def _qCurveToOne(s, p1, p2):
        p0 = s.cur[-1]; self_ = s
        s._curveToOne((p0[0]+2/3*(p1[0]-p0[0]), p0[1]+2/3*(p1[1]-p0[1])), (p2[0]+2/3*(p1[0]-p2[0]), p2[1]+2/3*(p1[1]-p2[1])), p2)
    def _closePath(s):
        if len(s.cur) > 2: s.c.append(s.cur)
        s.cur = []
    _endPath = _closePath
MINGAP, QUOTEGAP = 64, 110
QUOTES = {"quotesingle", "quotedbl", "quoteleft", "quoteright", "quotedblleft", "quotedblright", "asterisk"}
SHP = {}
def shp(m, n):
    k = (m, n)
    if k not in SHP:
        pp = PolyPen(F[m]); F[m][n].draw(pp)
        polys = [Polygon(c).buffer(0) for c in pp.c]
        SHP[k] = unary_union(polys) if polys else None
    return SHP[k]
encoded = {g.name for g in ref if g.unicodes}
def gap(m, g1, g2, k):
    s1, s2 = shp(m, g1), shp(m, g2)
    if s1 is None or s2 is None: return None
    b1, b2 = s1.bounds, s2.bounds
    off = F[m][g1].width + k
    if b2[0] + off - b1[2] > 400: return None          # far apart, skip the exact test
    return s1.distance(translate(s2, off, 0))
def kv(m, g1, a, g2, b):
    kd = F[m].kerning
    if (g1, g2) in kd: return kd[(g1, g2)]
    return kd.get((f"public.kern1.{a}", f"public.kern2.{b}"), 0)
raised_cls, raised_exc = 0, 0
for a in KSET:
    for b in KSET:
        if a not in LETTERS and b not in LETTERS: continue
        # class level: base glyphs. Target: never closer than MINGAP, unless the designer's own
        # unkerned spacing is already closer (then kerning may not tighten it further); real
        # collisions (unkerned gap under 24 units) are pushed out to MINGAP. f before quotes and
        # closing punctuation gets QUOTEGAP.
        need = 0; TGT = {}
        for m, _ in MASTERS:
            g0 = gap(m, a, b, 0)
            if g0 is None: continue
            if a == "f" and b in QUOTES | {"question", "exclam", "parenright", "bracketright", "braceright"}:
                t_ = QUOTEGAP
            elif g0 < 24: t_ = MINGAP
            else: t_ = min(MINGAP, g0)
            TGT[m] = t_
            k = kv(m, a, a, b, b); d_ = gap(m, a, b, k)
            if d_ is not None and d_ < t_ - 1: need = max(need, t_ - d_)
        if need:
            for m, _ in MASTERS:
                k = kv(m, a, a, b, b)
                target = TGT.get(m, MINGAP)
                for _ in range(4):
                    d_ = gap(m, a, b, k)
                    if d_ is None or d_ >= target - 1: break
                    k += target - d_ + 2
                F[m].kerning[(f"public.kern1.{a}", f"public.kern2.{b}")] = int(round(k / 2) * 2)
            # use the most open value in every master, so interpolated weights (Semilight, Semibold)
            # cannot dip back into a collision between two masters
            hi = max(F[m].kerning[(f"public.kern1.{a}", f"public.kern2.{b}")] for m, _ in MASTERS)
            if hi > 0:
                for m, _ in MASTERS: F[m].kerning[(f"public.kern1.{a}", f"public.kern2.{b}")] = hi
            raised_cls += 1
        # members (accented forms)
        for g1 in group1[a]:
            for g2 in group2[b]:
                if (g1 == a and g2 == b) or g1 not in encoded or g2 not in encoded: continue
                bad = False; MT = {}
                for m, _ in MASTERS:
                    g0 = gap(m, g1, g2, 0)
                    if g0 is None: continue
                    MT[m] = MINGAP if g0 < 24 else min(MINGAP, g0)
                    d_ = gap(m, g1, g2, kv(m, g1, a, g2, b))
                    if d_ is not None and d_ < MT[m] - 1: bad = True
                if not bad: continue
                for m, _ in MASTERS:
                    k = kv(m, g1, a, g2, b); t_ = MT.get(m, MINGAP)
                    for _ in range(4):
                        d_ = gap(m, g1, g2, k)
                        if d_ is None or d_ >= t_ - 1: break
                        k += t_ - d_ + 2
                    F[m].kerning[(g1, g2)] = int(round(k / 2) * 2)
                hi = max(F[m].kerning[(g1, g2)] for m, _ in MASTERS)
                if hi > 0:
                    for m, _ in MASTERS: F[m].kerning[(g1, g2)] = hi
                raised_exc += 1
print("collision guard: raised", raised_cls, "class pairs,", raised_exc, "glyph exceptions")
print("kern pairs:", len(pairs))
top = sorted(((KV["Regular"].get(p,0), p) for p in pairs), key=lambda x: x[0])
def show(lst): return [(f"{a}{b}" if len(a+b)==2 else f"{a}|{b}", round(KV["Regular"].get((a,b),0))) for a,b in lst]
print("sample:", show([("A","V"),("A","T"),("A","Y"),("A","W"),("A","O"),("T","o"),("T","a"),("T","e"),("T","comma"),("V","o"),("Y","o"),("L","T"),("L","V"),("F","a"),("F","comma"),("r","comma"),("r","period"),("y","period"),("v","period"),("f","quoteright"),("o","v"),("o","x"),("k","o"),("H","O"),("n","o"),("o","o"),("O","A"),("D","A"),("P","A"),("quoteleft","A"),("T","T"),("x","o"),("e","v"),("w","o"),("K","O"),("R","T"),("a","v")]))
print("most negative:", [(f"{a}{b}" if len(a+b) == 2 else f"{a}|{b}", round(k)) for k, (a, b) in top[:40]])
print("positive:", [(f"{a}|{b}", round(k)) for k, (a, b) in top[-15:]])

# ---------------------------------------------------------------- save
os.makedirs(out, exist_ok=True)
for m, _ in MASTERS:
    tag = m + ("Italic" if ITALIC else "")
    p = os.path.join(out, f"{PS}-{tag}.ufo")
    if os.path.exists(p): shutil.rmtree(p)
    # 1.000: overlay marks U+0335/U+0336 have no anchors, so mark them as marks explicitly
    # (setting categories turns off ufo2ft's inference, so classify every glyph the same way it would)
    cats = {}
    for g in F[m]:
        u = g.unicodes[0] if g.unicodes else None
        if any(a.name and a.name.startswith("_") for a in g.anchors) or \
           (u is not None and unicodedata.category(chr(u)) in ("Mn", "Me")):
            cats[g.name] = "mark"
        elif u is not None or g.anchors or g.components or g.contours:
            cats[g.name] = "base"
    cats.update({"uni0335": "mark", "uni0336": "mark"})
    for n in list(cats):      # .case and other variants of a mark are marks too
        if cats[n] == "base" and cats.get(n.split(".")[0]) == "mark": cats[n] = "mark"
    F[m].lib["public.openTypeCategories"] = cats
    # 1.000: drop zero-length segments (eogonek had one)
    for g in F[m]:
        for c in g.contours:
            pts = c.points
            i = 1
            while i < len(pts):
                a, b = pts[i - 1], pts[i]
                if a.type and b.type == "line" and (a.x, a.y) == (b.x, b.y):
                    del pts[i]
                else:
                    i += 1
    # 1.000: no nested or scaled/flipped components in the binaries (rendering and printing bugs)
    F[m].lib["com.github.googlei18n.ufo2ft.filters"] = [
        {"name": "decomposeTransformedComponents", "pre": True},
        {"name": "flattenComponents", "pre": True}]
    F[m].save(p)
print("saved", out)
