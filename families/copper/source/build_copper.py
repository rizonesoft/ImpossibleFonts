"""Copper: the Impossible OS stand-in for Comic Sans MS, built on Comic Neue 2.003 (SIL OFL 1.1).

Usage:  python3 build_copper.py <reference-json-dir or -> <out-ttf-dir> [style ...]

What it does, per style:
 1. loads Comic Neue, removes its hinting
 2. scales the outlines by 1.12 on top of the 1000 -> 2048 units change, so the x-height (about 1117)
    lands on Comic Sans MS's (1105) and the median letter width is within a few units of Comic Sans
 3. adds letters and symbols Comic Sans MS has and Comic Neue lacks (Latin Extended-A rest, Venda,
    superiors and inferiors 0-9, fractions, a few currency signs, math and box-drawing symbols)
 4. respaces every glyph to the Comic Sans MS advance width by moving side bearings only
    (respace.py); dashes get a longer or shorter middle; a glyph whose side bearing would go clearly
    below zero keeps the Comic Neue width
 5. corrects the kerning so every kerned pair keeps Comic Neue's visual gap; new letters copy their
    base letter's kerning
 6. OpenType additions: frac, numr, dnom, sups (0-9), subs, sinf, marks for the new combining marks
 7. names, Comic Sans MS's line spacing, OS/2, post, STAT, ttfautohint

The reference JSON files hold only advance widths per code point and vertical metrics; they are read
from Comic Sans MS on the build machine and never shipped. With '-' instead of a directory the build
keeps Comic Neue's (scaled) widths.
"""
import sys, os, io, json, math, copy, unicodedata
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pathops
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables import ttProgram
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
import respace
from fontlib import (load, comp_glyph, contours_of, draw_contours, set_names, contour, arc, stroke_line,
                     xs_at, merge_fea, copy_outline)

VERSION = "1.000"
SCALE_UPEM = 2294          # 1000 * 2.048 * 1.12; head.unitsPerEm is then set to 2048
STYLES = [  # base file, style, typographic style, ref, italic, weight
    ("Light", "Regular", "Light", "COMIC", False, 300),
    ("LightItalic", "Italic", "Light Italic", "COMICI", True, 300),
    ("Regular", "Regular", None, "COMIC", False, 400),
    ("Italic", "Italic", None, "COMICI", True, 400),
    ("Bold", "Bold", None, "COMICBD", False, 700),
    ("BoldItalic", "Bold Italic", None, "COMICZ", True, 700),
]
CHANGE_LOG = defaultdict(dict)
COPYRIGHT = ("Copyright 2014 The Comic Neue Project Authors (https://github.com/crozynski/comicneue). "
             "Modifications (c) 2026 Rizonetech / Impossible OS.")
LICENSE_DESC = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                "This license is available with a FAQ at: https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"
DESCRIPTION = ("Copper is the Impossible OS casual handwriting face for documents that ask for Comic Sans MS. "
               "Built on Comic Neue; it takes Comic Sans MS's character widths and line spacing where that keeps "
               "the design intact.")


# ------------------------------------------------------------------ small helpers
def empty_program():
    p = ttProgram.Program(); p.fromBytecode(b''); return p


def strip_hinting(f):
    for t in ('fpgm', 'prep', 'cvt ', 'gasp', 'PCLT', 'hdmx', 'LTSH', 'VDMX', 'DSIG'):
        if t in f:
            del f[t]
    for g in f.getGlyphOrder():
        gl = f['glyf'][g]
        if gl.numberOfContours != 0:
            gl.program = empty_program()


def bbox(font, g):
    gl = font['glyf'][g]
    if gl.numberOfContours == 0:
        return None
    gl.recalcBounds(font['glyf'])
    return gl.xMin, gl.yMin, gl.xMax, gl.yMax


def runs(font, g, y):
    xs = sorted(xs_at(font, g, y))
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


# ------------------------------------------------------------------ outline building with skia-pathops
def P(drawfn):
    p = pathops.Path(); drawfn(p.getPen()); return p


def glyph_path(font, g, tf=None):
    gs = font.getGlyphSet(); p = pathops.Path(); pen = p.getPen(glyphSet=gs)
    gs[g].draw(TransformPen(pen, tf) if tf else pen); return p


def union(paths):
    out = pathops.Path()
    for p in paths:
        out = pathops.op(out, p, pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False, clockwise=True)
    return out


def subtract(a, b):
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE, fix_winding=True, clockwise=True)


def intersect(a, b):
    return pathops.op(a, b, pathops.PathOp.INTERSECTION, fix_winding=True, clockwise=True)


def drop_slivers(path, minsize=8):
    out = pathops.Path()
    for c in path.contours:
        b = c.bounds
        if b[2] - b[0] >= minsize and b[3] - b[1] >= minsize:
            c.draw(out.getPen())
    return out


def fill_holes(path):
    parts = []
    for c in path.contours:
        p = pathops.Path(); c.draw(p.getPen()); parts.append(p)
    return union(parts)


def path_to_glyph(path, tf=None):
    path = drop_slivers(path)
    pen = TTGlyphPen(None)
    target = Cu2QuPen(pen, 1.0)
    path.draw(TransformPen(target, tf) if tf else target)
    g = pen.glyph(); g.program = empty_program()
    # remove repeated points (zero-length segments some rasterizers dislike)
    if g.numberOfContours > 0:
        coords, ends, flags = list(g.coordinates), list(g.endPtsOfContours), list(g.flags)
        nc, nf, ne, s0 = [], [], [], 0
        for e in ends:
            pts = list(zip(coords[s0:e + 1], flags[s0:e + 1])); s0 = e + 1
            out = []
            for p, fl in pts:
                if out and out[-1][0] == p and (out[-1][1] & 1) == (fl & 1):
                    continue
                out.append((p, fl))
            while len(out) > 1 and out[0][0] == out[-1][0] and (out[0][1] & 1) == (out[-1][1] & 1):
                out.pop()
            if len(out) >= 3:
                nc += [p for p, _ in out]; nf += [fl for _, fl in out]; ne.append(len(nc) - 1)
        g.coordinates = GlyphCoordinates(nc); g.flags = bytearray(nf); g.endPtsOfContours = ne
        g.numberOfContours = len(ne)
    return g


def tpath(path, tf):
    out = pathops.Path(); path.draw(TransformPen(out.getPen(), tf)); return out


def disc_p(cx, cy, r):
    return P(lambda pen: contour(pen, arc(cx, cy, r, 0, 360)[:-1]))


def rect_p(x0, y0, x1, y1):
    return P(lambda pen: contour(pen, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))


def capsule(p0, p1, t):
    """a straight stroke of width t with round ends"""
    if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1:
        return disc_p(p0[0], p0[1], t / 2)
    body = P(lambda pen: contour(pen, stroke_line([p0, p1], t)))
    return union([body, disc_p(p0[0], p0[1], t / 2), disc_p(p1[0], p1[1], t / 2)])


def polyline(pts, t):
    return union([capsule(pts[i], pts[i + 1], t) for i in range(len(pts) - 1)])


def ring_p(cx, cy, r_out, r_in, sx=1.0):
    def d(pen):
        contour(pen, [(cx + (x - cx) * sx, y, on) for x, y, on in arc(cx, cy, r_out, 0, 360)[:-1]])
        contour(pen, [(cx + (x - cx) * sx, y, on) for x, y, on in arc(cx, cy, r_in, 0, 360)[:-1]], hole=True)
    return P(d)


def embolden(path, r, n=16):
    """grow every stroke by r on each side: union of copies moved around a circle of radius r"""
    if r <= 0:
        return path
    copies = [path]
    for i in range(n):
        a = 2 * math.pi * i / n
        copies.append(tpath(path, Transform(1, 0, 0, 1, r * math.cos(a), r * math.sin(a))))
    return union(copies)


# ------------------------------------------------------------------ mark anchors from Comic Neue's GPOS
def mark_tables(f):
    """(base anchors: glyph -> {class: (x, y)}, mark anchors: mark -> (class, (x, y))) from the main mark lookup"""
    best = None
    for lk in f['GPOS'].table.LookupList.Lookup:
        if lk.LookupType != 4:
            continue
        for st in lk.SubTable:
            if best is None or len(st.BaseCoverage.glyphs) > len(best.BaseCoverage.glyphs):
                best = st
    base = {}
    for g, rec in zip(best.BaseCoverage.glyphs, best.BaseArray.BaseRecord):
        base[g] = {i: (a.XCoordinate, a.YCoordinate) for i, a in enumerate(rec.BaseAnchor) if a is not None}
    marks = {}
    for g, rec in zip(best.MarkCoverage.glyphs, best.MarkArray.MarkRecord):
        marks[g] = (rec.Class, (rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate))
    return base, marks


def flat_kerning(f):
    """(left, right) -> total kerning, following OpenType's first-subtable-wins rule inside each lookup"""
    total = defaultdict(int)
    feat = [fr for fr in f['GPOS'].table.FeatureList.FeatureRecord if fr.FeatureTag == 'kern']
    idx = sorted({i for fr in feat for i in fr.Feature.LookupListIndex})
    class0 = 0
    for li in idx:
        lk = f['GPOS'].table.LookupList.Lookup[li]
        vals, done = {}, set()
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t != 2:
                continue
            if st.Format == 1:
                for l, ps in zip(st.Coverage.glyphs, st.PairSet):
                    if l in done:
                        continue
                    for r in ps.PairValueRecord:
                        v = getattr(r.Value1, 'XAdvance', 0) if r.Value1 else 0
                        if (l, r.SecondGlyph) not in vals:
                            vals[(l, r.SecondGlyph)] = v or 0
            else:
                cd1, cd2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                by2 = defaultdict(list)
                for g, c in cd2.items():
                    by2[c].append(g)
                for l in st.Coverage.glyphs:
                    if l in done:
                        continue
                    row = st.Class1Record[cd1.get(l, 0)].Class2Record
                    if row and row[0].Value1 and getattr(row[0].Value1, 'XAdvance', 0):
                        class0 += 1
                    for c, gs in by2.items():
                        v = getattr(row[c].Value1, 'XAdvance', 0) if row[c].Value1 else 0
                        for r in gs:
                            if (l, r) not in vals:
                                vals[(l, r)] = v or 0
                    done.add(l)
        for k, v in vals.items():
            if v:
                total[k] += v
    return dict(total), class0


# ------------------------------------------------------------------ build one style
LATVIAN_COMMA = {0x122, 0x136, 0x137, 0x13B, 0x13C, 0x145, 0x146, 0x156, 0x157}   # drawn with a comma below
VENDA = [0x1E12, 0x1E13, 0x1E3C, 0x1E3D, 0x1E4A, 0x1E4B, 0x1E70, 0x1E71, 0x1E44, 0x1E45]
ACCENTED = (list(range(0x100, 0x180)) + list(range(0x1FA, 0x200)) + [0x218, 0x219] +
            list(range(0x1E80, 0x1E86)) + [0x1EF2, 0x1EF3] + VENDA)


def build(basefile, style, typo_style, refname, italic, weight, refdir, outdir):
    key = typo_style or style
    log = CHANGE_LOG[key]
    f = load(os.path.join(HERE, 'base', f'ComicNeue-{basefile}.ttf'))
    strip_hinting(f)
    scale_upem(f, SCALE_UPEM)
    f['head'].unitsPerEm = 2048
    K = SCALE_UPEM / 1000.0
    # Comic Neue's italic 3/4 is built with a superior one; use the superior three
    tq = f['glyf']['threequarters']
    if tq.isComposite() and tq.components[0].glyphName == 'uni00B9':
        def _iw(g):
            gg = f['glyf'][g]; gg.recalcBounds(f['glyf']); return gg.xMax - gg.xMin, gg.xMin
        w1, x1 = _iw('uni00B9'); w3, x3 = _iw('uni00B3')
        c = tq.components[0]; c.glyphName = 'uni00B3'; c.x = int(round(c.x + x1 - x3 - (w3 - w1)))
        CHANGE_LOG[typo_style or style]['fixed'] = '3/4 used a superior one in place of a superior three'
    angle = f['post'].italicAngle
    tan = math.tan(math.radians(-angle))
    glyf, hm = f['glyf'], f['hmtx'].metrics
    cmap = f.getBestCmap()
    names = set(f.getGlyphOrder())
    xh, cap = round(487 * K), round(670 * K)
    yc = xh / 2.0
    UN = Transform(1, 0, -tan, 1, tan * yc, 0)      # unslant about half the x-height
    SL = Transform(1, 0, tan, 1, -tan * yc, 0)      # slant back
    r0 = runs(f, 'l', xh * 0.5)[0]
    t = (r0[1] - r0[0]) * math.cos(math.radians(angle))   # stroke weight
    log['stroke'] = round(t)
    refw = {}
    if refdir != '-':
        refw = {int(k): v for k, v in json.load(open(os.path.join(refdir, refname + '.json')))['widths'].items()}
    gdef = f['GDEF'].table.GlyphClassDef.classDefs
    order = list(f.getGlyphOrder())
    f.setGlyphOrder(order)
    added = []

    def add(name, glyph, adv, cps=(), cls=1):
        assert name not in names, name
        names.add(name); order.append(name); f.setGlyphOrder(order); f['glyf'].glyphs[name] = glyph
        if glyph.numberOfContours:
            glyph.recalcBounds(glyf)
        hm[name] = (int(round(adv)), glyph.xMin if glyph.numberOfContours else 0)
        for tb in f['cmap'].tables:
            if tb.isUnicode() and tb.format in (4, 12):
                for cp in cps:
                    if cp <= 0xFFFF or tb.format == 12:
                        tb.cmap[cp] = name
        gdef[name] = cls
        added.append(name)
        return name

    def ub(g):     # unslanted bounds (xMin, yMin, xMax, yMax)
        p = glyph_path(f, g, UN); return p.bounds

    def unslanted_center(g):
        b = ub(g); return (b[0] + b[2]) / 2

    base_anc, mark_anc = mark_tables(f)
    TOP, BOT, OGO = mark_anc['acutecomb'][0], mark_anc['uni0326'][0], mark_anc['uni0328'][0]

    # ---- 1. new combining marks: dot below, circumflex below, turned comma above
    def moved_mark(src, newname, cp, below):
        cls, (mx, my) = mark_anc[src]
        b = bbox(f, src)
        cb = bbox(f, 'uni0326'); ccls, (cx, cy) = mark_anc['uni0326']
        gap_b = cy - cb[3]                      # space between baseline and the top of the comma below
        dy = (-gap_b - b[3]) if below else 0
        cs = [[(x + dy * tan, y + dy, on) for x, y, on in c] for c in contours_of(f, src)]
        pen = TTGlyphPen(None); draw_contours(pen, cs); gl = pen.glyph(); gl.program = empty_program()
        add(newname, gl, 0, [cp], cls=3)
        mark_anc[newname] = (BOT, (round(mx - my * tan), 0))
    moved_mark('uni0307', 'uni0323', 0x0323, True)
    moved_mark('uni0302', 'uni032D', 0x032D, True)
    # turned comma above: the comma below rotated half a turn (upright), lifted to the accent zone
    ccls, (cx, cy) = mark_anc['uni0326']
    tcls, (tx, ty) = mark_anc['acutecomb']
    g_top = bbox(f, 'acutecomb')[1] - ty
    pts = []
    for c in contours_of(f, 'uni0326'):
        cu = [(x - y * tan, y, on) for x, y, on in c]
        pts.append([(2 * (cx - cy * tan) - x, -y, on) for x, y, on in cu])
    lo = min(y for c in pts for x, y, on in c)
    lift = ty + g_top - lo
    pts = [[(x + (y + lift) * tan, y + lift, on) for x, y, on in c] for c in pts]
    pen = TTGlyphPen(None); draw_contours(pen, pts); gl = pen.glyph(); gl.program = empty_program()
    add('uni0312', gl, 0, [0x0312], cls=3)
    mark_anc['uni0312'] = (TOP, (round(cx - cy * tan + ty * tan), ty))

    # ---- 2. accented letters from Comic Neue's own marks and anchors
    def anchor(g, cls):
        a = base_anc.get(g, {}).get(cls) or (base_anc.get('dotlessi', {}).get(cls) if g == 'i' else None)
        if a:
            return a
        b = ub(g)
        if cls == BOT:
            y = 0
        else:
            ref = 'H' if unicodedata.category(chr(next((cp for cp, n in cmap.items() if n == g), 0x41)))[1] == 'u' else 'n'
            y = base_anc[ref][TOP][1]
        return ((b[0] + b[2]) / 2 + (y - yc) * tan, y)

    case_gap = bbox(f, 'acutecomb.case')[1] - base_anc['H'][TOP][1]
    lc_gap = bbox(f, 'acutecomb')[1] - base_anc['n'][TOP][1]
    made, skipped = [], []
    for cp in ACCENTED:
        if cp in cmap:
            continue
        d = unicodedata.decomposition(chr(cp))
        if not d or d.startswith('<'):
            continue
        bcp, mcp = [int(x, 16) for x in d.split()]
        base = cmap.get(bcp)
        if base is None:
            skipped.append(chr(cp)); continue
        upper = unicodedata.category(chr(bcp)) == 'Lu'
        if cp in LATVIAN_COMMA:
            mcp = 0x0326
        if cp == 0x123:
            mcp = 0x0312
        mark = cmap.get(mcp) or {0x0312: 'uni0312', 0x0323: 'uni0323', 0x032D: 'uni032D'}.get(mcp)
        if mark is None:
            skipped.append(chr(cp)); continue
        cls = mark_anc[mark][0]
        if cls == TOP and bcp in (0x69, 0x6A):
            base = 'dotlessi' if bcp == 0x69 else 'uni0237'
        if upper and mark + '.case' in names and mark_anc.get(mark + '.case'):
            mark = mark + '.case'
        cls, (mx, my) = mark_anc[mark]
        bx, by = anchor(base, cls)
        dx, dy = bx - mx, by - my
        if cls == TOP:
            # a base that already carries an accent (A ring, O slash): put the new mark above it
            mb = bbox(f, mark); bb = bbox(f, base)
            gapv = case_gap if upper else lc_gap
            need = bb[3] + gapv - (mb[1] + dy)
            if need > 0:
                dy += need; dx += need * tan
        gl = comp_glyph([(base, 0, 0), (mark, dx, dy)])
        gl.components[0].flags |= 0x200
        add('uni%04X' % cp, gl, hm[base][0], [cp])
        made.append(chr(cp))
    log['accented letters added'] = ''.join(made)
    log['accented letters skipped'] = ''.join(skipped)

    # ---- 3. letters drawn from Comic Neue parts (worked on upright, slanted back for the italics)
    def Up(g):
        return glyph_path(f, g, UN)

    def finish(path, extra=None):
        tf = SL if extra is None else SL.transform(extra)
        return path_to_glyph(path, tf)

    def uruns(g, y):
        xs = sorted(xs_at(f, g, y, UN))
        return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]

    BIG = 6000
    drawn = []

    def put(name, cps, path, like, extra=None):
        add(name, finish(path, extra), hm[like][0], cps); drawn.append(name)

    # kra: k with the ascender cut down to the height of the i stem, ending round
    ytop = ub('dotlessi')[3]
    s0, s1 = uruns('k', ytop - t)[0]
    yc_ = ytop - (s1 - s0) / 2
    p = subtract(Up('k'), rect_p(s0 - 200, yc_, s1 + 2, BIG))
    put('uni0138', [0x138], union([p, disc_p((s0 + s1) / 2, yc_, (s1 - s0) / 2)]), 'k')
    # H bar, h bar, T bar, t bar: a second bar at the stroke weight with round ends
    l0, l1 = uruns('H', cap * 0.8)[0]; r0_, r1_ = uruns('H', cap * 0.8)[-1]
    e = 0.6 * t
    put('uni0126', [0x126], union([Up('H'), capsule((l0 - e + t / 2, cap * 0.77), (r1_ + e - t / 2, cap * 0.77), t)]), 'H')
    asc = ub('h')[3]; s0, s1 = uruns('h', asc * 0.9)[0]; yb = xh + 0.45 * (asc - xh)
    put('uni0127', [0x127], union([Up('h'), capsule((s0 - 0.9 * t + t / 2, yb), (s1 + 0.9 * t - t / 2, yb), t)]), 'h')
    s0, s1 = uruns('T', cap * 0.4)[0]
    put('uni0166', [0x166], union([Up('T'), capsule((s0 - 1.3 * t + t / 2, cap * 0.45), (s1 + 1.3 * t - t / 2, cap * 0.45), t)]), 'T')
    s0, s1 = uruns('t', xh * 0.3)[0]
    put('uni0167', [0x167], union([Up('t'), capsule((s0 - 0.9 * t + t / 2, xh * 0.45), (s1 + 0.9 * t - t / 2, xh * 0.45), t)]), 't')
    # eng: n and N with the descender of the dotless j on the right stem
    jt = intersect(Up('uni0237'), rect_p(-BIG, -BIG, BIG, xh * 0.35))
    j0, j1 = uruns('uni0237', xh * 0.2)[0]
    for name, cp, base, yy in (('uni014B', 0x14B, 'n', xh * 0.2), ('uni014A', 0x14A, 'N', xh * 0.2)):
        n0, n1 = uruns(base, yy)[-1]
        put(name, [cp], union([Up(base), tpath(jt, Transform(1, 0, 0, 1, n1 - j1, 0))]), base)
    # long s: the f without its crossbar
    s0, s1 = uruns('f', xh * 0.3)[0]; sw = s1 - s0
    def ext(y):
        r = uruns('f', y); return r[-1][1] - r[0][0] if r else 0
    yp = max(range(int(xh * 0.7), int(xh * 1.2), 4), key=ext)
    y0 = yp
    while ext(y0 - 2) > sw * 1.6:
        y0 -= 2
    y1 = yp
    while ext(y1 + 2) > sw * 1.6:
        y1 += 2
    y0, y1 = y0 - 0.4 * sw, y1 + 0.8 * sw
    cut = union([rect_p(-BIG, y0, s0 - 1, y1), rect_p(s1 + 1, y0, BIG, y1)])
    longs = subtract(Up('f'), cut)
    # drop any sliver the cut leaves behind
    keep = pathops.Path()
    for c in longs.contours:
        cbx = c.bounds
        if min(cbx[2] - cbx[0], cbx[3] - cbx[1]) > 0.3 * sw:
            keep = union([keep, c])
    put('uni017F', [0x17F], keep, 'f')
    log['long s: crossbar rows removed'] = (y0, y1)
    # florin: the f with the j's descender on its stem, leaning forward in the upright styles
    ft = intersect(Up('f'), rect_p(-BIG, xh * 0.25, BIG, BIG))
    fl = union([ft, tpath(jt, Transform(1, 0, 0, 1, s1 - j1, 0))])
    put('florin', [0x192], fl, 'f', None if italic else Transform(1, 0, 0.21, 1, -0.21 * yc, 0))

    # ---- 4. superiors 0-9 and n, then numerators, denominators and inferiors as references to them
    def h_of(g):
        b = ub(g); return b[3] - b[1]
    s_sup = h_of('uni00B9') / h_of('one')
    dy_sup = ub('uni00B9')[1] - s_sup * ub('one')[1]
    a0, a1 = uruns('uni00B9', (ub('uni00B9')[1] + ub('uni00B9')[3]) / 2)[0]
    r_emb = max(0.0, ((a1 - a0) - s_sup * t) / 2)
    sbs = []
    for g in ('uni00B9', 'uni00B2', 'uni00B3', 'uni2074'):
        b = ub(g); sbs.append((hm[g][0] - (b[2] - b[0])) / 2)
    sb_sup = sum(sbs) / len(sbs)
    log['superior scale, emboldening'] = (round(s_sup, 3), round(r_emb, 1))

    def small(src, scale, ybottom, r):
        pth = tpath(Up(src), Transform(scale, 0, 0, scale, 0, 0))
        pth = embolden(pth, r)
        b = pth.bounds
        return tpath(pth, Transform(1, 0, 0, 1, sb_sup - b[0], ybottom - b[1])), (b[2] - b[0]) + 2 * sb_sup

    sup_bottom = ub('uni00B9')[1]
    SUPS = {0: 'uni2070', 1: 'uni00B9', 2: 'uni00B2', 3: 'uni00B3', 4: 'uni2074'}
    DIG = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    for d in (0, 5, 6, 7, 8, 9):
        SUPS[d] = 'uni%04X' % (0x2070 + d)
        pth, adv = small(DIG[d], s_sup, sup_bottom, r_emb)
        add(SUPS[d], finish(pth), adv, [0x2070 + d]); drawn.append(SUPS[d])
    for src, name, cps in (('n', 'uni207F', [0x207F]), ('c', 'c.sups', []), ('o', 'o.sups', [])):
        pth, adv = small(src, s_sup, sup_bottom, r_emb)
        add(name, finish(pth), adv, cps); drawn.append(name)
    sup_top = max(ub(SUPS[d])[3] for d in range(10))
    dy_numr = cap - sup_top
    dy_dnom = -sup_bottom
    dy_subs = -round(0.14 * cap) - sup_bottom
    NUMR, DNOM, SUBS = {}, {}, {}
    for d in range(10):
        sg = SUPS[d]
        for tbl, suffix, dy, cps in ((NUMR, '.numr', dy_numr, []), (DNOM, '.dnom', dy_dnom, []),
                                     (SUBS, None, dy_subs, [0x2080 + d])):
            name = DIG[d] + suffix if suffix else 'uni%04X' % (0x2080 + d)
            gl = comp_glyph([(sg, dy * tan, dy)]); gl.components[0].flags |= 0x200
            add(name, gl, hm[sg][0], cps); tbl[d] = name
    log['letters drawn'] = ' '.join(drawn)

    # ---- 5. respace to the Comic Sans MS widths (side bearings only)
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    orig = TTFont(buf)                    # snapshot before respacing: reference for the kerning correction
    glyf, hm = f['glyf'], f['hmtx'].metrics
    rc = {}
    for cp_, g_ in f.getBestCmap().items():
        rc.setdefault(g_, cp_)
    unmatched, reshaped = [], []
    ref = None
    if refw:
        targets, conflicts, ref = respace.load_targets(f, os.path.join(refdir, refname + '.json'))
        # dashes and the low line: a longer or shorter middle, side bearings kept
        for g in list(targets):
            cp = rc.get(g)
            gl = glyf[g]
            if cp is None or gl.isComposite() or gl.numberOfContours == 0:
                continue
            if unicodedata.category(chr(cp)) in ('Pd',) or cp == 0x5F:
                D = targets[g] - hm[g][0]
                if D:
                    b = bbox(f, g); c = (b[0] + b[2]) / 2
                    gl.coordinates = GlyphCoordinates([(x + D if x > c else x, y) for x, y in gl.coordinates])
                    gl.recalcBounds(glyf); hm[g] = (targets[g], gl.xMin)
                    reshaped.append(chr(cp))
                del targets[g]
        for g in list(targets):
            gl = glyf[g]
            if gl.isComposite() and gl.components[0].glyphName in ('hyphen', 'endash', 'emdash', 'underscore') \
                    and len(gl.components) == 1 and targets[g] == hm[gl.components[0].glyphName][0]:
                hm[g] = hm[gl.components[0].glyphName]; del targets[g]
        log['dashes lengthened or shortened'] = ''.join(reshaped)
        ubase = respace.unicode_bases(f)

        def xb_un(font, g):
            gl = font['glyf'][g]
            if gl.numberOfContours == 0:
                return None
            xs = [x - (y - yc) * tan for x, y in gl.getCoordinates(font['glyf'])[0]]
            return min(xs), max(xs)

        def bad_list(plan):
            out = []
            for g, new in plan['newadv'].items():
                b = xb_un(f, g)
                if b is None:
                    continue
                L, R = b[0], hm[g][0] - b[1]
                d = plan['dx'][g]
                L2, R2 = L + d, new - (b[1] + d)
                if L2 < min(L, 0) - 20 or R2 < min(R, 0) - 20:
                    out.append(g)
            return out

        keep_xb = respace.xbounds
        respace.xbounds = xb_un
        try:
            for _ in range(4):
                plan = respace.make_plan(f, targets)
                scaled = respace.plan_scaling(f, plan, cats=('So', 'Sm'), limit=-40) if _ == 3 else []
                bad = [g for g in bad_list(plan) if g not in plan.get('scaled', {})
                       and not (rc.get(g) and unicodedata.category(chr(rc[g])) in ('So', 'Sm'))]
                if not bad:
                    break
                drop = set(bad)
                for g in bad:   # accented forms follow their base letter
                    drop |= {a for a, b_ in ubase.items() if b_ == g and hm[a][0] == hm[g][0]}
                for g in drop:
                    if g in targets:
                        cp = rc.get(g)
                        unmatched.append((chr(cp) if cp else g, hm[g][0], targets[g]))
                        del targets[g]
            else:
                pass
            plan = respace.make_plan(f, targets)
            scaled = respace.plan_scaling(f, plan, cats=('So', 'Sm'), limit=-40)
        finally:
            respace.xbounds = keep_xb
        st = respace.apply_plan(f, plan)
        respace.apply_scaling(f, plan)
        respace.set_vertical(f, ref)
        log['respaced glyphs'] = len(plan['newadv'])
        log['symbols scaled to fit'] = [chr(rc[g]) if g in rc else g for g in scaled]
        log['kept at Comic Neue width'] = ' '.join(u[0] for u in unmatched)
    dL, dR = respace.side_changes(orig, f)
    kst = respace.rekern_exact(f, dL, dR)
    log['kerning'] = dict(kst)

    # ---- 6. symbols and letters Comic Sans MS has and Comic Neue lacks, built after respacing
    glyf, hm = f['glyf'], f['hmtx'].metrics
    def Wd(cp, fallback):
        return refw.get(cp, fallback)
    def ink(g):
        return ub(g)
    sym = []
    # numerators and denominators: their own snug widths (the superiors took Comic Sans MS's wide ones)
    sbf = round(0.35 * t + 20)
    for d in range(10):
        b = ink(SUPS[d])
        for nm, dy in ((NUMR[d], dy_numr), (DNOM[d], dy_dnom)):
            c = glyf[nm].components[0]
            c.x = int(round(dy * tan + sbf - b[0]))
            glyf[nm].recalcBounds(glyf)
            hm[nm] = (int(round(b[2] - b[0] + 2 * sbf)), glyf[nm].xMin)
    log['numerator/denominator side bearing'] = sbf
    # tabular figures: Comic Neue ships them unreachable; give them Comic Sans MS's figure width and a tnum feature
    fig_w = Wd(0x30, hm['zero'][0])
    for d in DIG:
        g = d + '.tf'; gl = glyf[g]; D = fig_w - hm[g][0]
        sh = int(round(D / 2))
        if gl.isComposite():
            for c in gl.components:
                c.x += sh
        elif gl.numberOfContours:
            gl.coordinates.translate((sh, 0))
        gl.recalcBounds(glyf); hm[g] = (fig_w, gl.xMin if gl.numberOfContours else 0)
    log['tabular figure width'] = fig_w

    def comp_centred(name, cps, parts, adv, keep=False, replace=False):
        """parts: (glyph, dx, dy) in upright space; the assembly is centred in adv unless keep"""
        xs = []
        for g, dx, dy in parts:
            b = ink(g); xs += [b[0] + dx, b[2] + dx]
        sh = 0 if keep else adv / 2 - (min(xs) + max(xs)) / 2
        gl = comp_glyph([(g, dx + sh + dy * tan, dy) for g, dx, dy in parts])
        if replace:
            glyf[name] = gl; gl.recalcBounds(glyf); hm[name] = (int(round(adv)), gl.xMin)
        else:
            add(name, gl, adv, cps); sym.append(name)

    def path_centred(name, cps, path, adv, slant=True, extra=None):
        b = path.bounds
        pth = tpath(path, Transform(1, 0, 0, 1, adv / 2 - (b[0] + b[2]) / 2, 0))
        gl = finish(pth, extra) if slant else path_to_glyph(pth)
        add(name, gl, adv, cps); sym.append(name)

    def same(name, cps, base):
        gl = comp_glyph([(base, 0, 0)]); gl.components[0].flags |= 0x200
        add(name, gl, hm[base][0], cps); sym.append(name)

    def stretched(name, cps, base, adv):
        gl = copy.deepcopy(glyf[base]); b = bbox(f, base); c = (b[0] + b[2]) / 2
        D = adv - hm[base][0]
        gl.coordinates = GlyphCoordinates([(x + D if x > c else x, y) for x, y in gl.coordinates])
        add(name, gl, adv, cps); sym.append(name)

    # simple copies
    comp_centred('uni02C9', [0x2C9], [('macron', 0, 0)], Wd(0x2C9, hm['macron'][0]))
    for nm, cp, base in (('uni037E', 0x37E, 'semicolon'), ('uni0387', 0x387, 'periodcentered')):
        if Wd(cp, hm[base][0]) == hm[base][0]:
            same(nm, [cp], base)
        else:
            comp_centred(nm, [cp], [(base, 0, 0)], Wd(cp, 0))
    if Wd(0x2010, hm['hyphen'][0]) == hm['hyphen'][0]:
        same('uni2010', [0x2010], 'hyphen')
    else:
        comp_centred('uni2010', [0x2010], [('hyphen', 0, 0)], Wd(0x2010, 0))
    comp_centred('uni2024', [0x2024], [('period', 0, 0)], Wd(0x2024, hm['period'][0]))
    comp_centred('uni2219', [0x2219], [('periodcentered', 0, 0)], Wd(0x2219, hm['periodcentered'][0]))
    stretched('uni2015', [0x2015], 'emdash', Wd(0x2015, hm['emdash'][0]))
    # double low line, overline
    ub_ = ink('underscore'); th = ub_[3] - ub_[1]
    comp_centred('uni2017', [0x2017], [('underscore', 0, 0), ('underscore', 0, -(th + 0.8 * th))], Wd(0x2017, hm['underscore'][0]))
    comp_centred('uni203E', [0x203E], [('underscore', 0, cap * 1.1 - ub_[3])], Wd(0x203E, hm['underscore'][0]))
    # double exclamation
    eb = ink('exclam')
    comp_centred('uni203C', [0x203C], [('exclam', 0, 0), ('exclam', (eb[2] - eb[0]) + 1.1 * t, 0)], Wd(0x203C, 2 * hm['exclam'][0]))
    # almost equal: two tildes
    comp_centred('uni2248', [0x2248], [('asciitilde', 0, 0.11 * cap), ('asciitilde', 0, -0.11 * cap)], Wd(0x2248, hm['asciitilde'][0]))
    # numero: N and the masculine ordinal
    nb, ob = ink('N'), ink('ordmasculine')
    comp_centred('uni2116', [0x2116], [('N', 0, 0), ('ordmasculine', nb[2] + 0.7 * t - ob[0], 0)], Wd(0x2116, 0))
    # fractions: numerator, a tight fraction slash, denominator
    fb = ink('fraction'); fw = fb[2] - fb[0]
    gl = comp_glyph([('fraction', -fb[0] + 0.1 * t + 0 * tan, 0)])
    add('fraction.frac', gl, fw + 0.2 * t, []); sym.append('fraction.frac')
    FR = ink('fraction.frac')
    NUM_IN, DEN_IN = 0.2, 0.68         # where Comic Neue's own 1/2 puts its figures against the slash

    def frac_parts(top, bot, dyt=0, dyb=0):
        tb, bb_ = ink(top), ink(bot)
        fc = (FR[0] + FR[2]) / 2
        return [(top, FR[0] + NUM_IN * fw - tb[2], dyt), ('fraction.frac', 0, 0), (bot, FR[0] + DEN_IN * fw - bb_[0], dyb)]
    for cp, top in ((0x215B, 'one'), (0x215C, 'three'), (0x215D, 'five'), (0x215E, 'seven')):
        comp_centred('uni%04X' % cp, [cp], frac_parts(top + '.numr', 'eight.dnom'), Wd(cp, Wd(0x215B, hm['onehalf'][0])))
    # 1/2, 1/4, 3/4 rebuilt the same way, so all fractions match and take Comic Sans MS's widths
    for nm, cp, top, bot in (('onehalf', 0xBD, 'one', 'two'), ('onequarter', 0xBC, 'one', 'four'),
                             ('threequarters', 0xBE, 'three', 'four')):
        comp_centred(nm, [cp], frac_parts(top + '.numr', bot + '.dnom'), Wd(cp, hm[nm][0]), replace=True)
    comp_centred('uni2105', [0x2105], frac_parts('c.sups', 'o.sups', dy_numr, dy_dnom), Wd(0x2105, hm['percent'][0]))
    # f-ligatures, IJ, ij, n preceded by apostrophe: two letters side by side
    for name, cp, a, b_ in (('fi', 0xFB01, 'f', 'i'), ('fl', 0xFB02, 'f', 'l'), ('uni0132', 0x132, 'I', 'J'),
                            ('uni0133', 0x133, 'i', 'j'), ('uni0149', 0x149, 'quoteright', 'n')):
        tot = hm[a][0] + hm[b_][0]
        adv = Wd(cp, tot)
        sh = (adv - tot) / 2
        gl = comp_glyph([(a, sh, 0), (b_, hm[a][0] + sh, 0)])
        add(name, gl, adv, [cp]); sym.append(name)
    # L and l with a middle dot
    lb = ink('L'); s0, s1 = uruns('L', cap * 0.6)[0]; pb = ink('periodcentered')
    pcx, pcy = (pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2
    dotx = s1 + 0.42 * (lb[2] - s1)
    comp_centred('uni013F', [0x13F], [('L', 0, 0), ('periodcentered', dotx - pcx, cap * 0.5 - pcy)], Wd(0x13F, hm['L'][0]), keep=True)
    lb2 = ink('l')
    comp_centred('uni0140', [0x140], [('l', 0, 0), ('periodcentered', lb2[2] + 0.9 * t - pb[0], 0)], Wd(0x140, hm['l'][0] + hm['periodcentered'][0] // 2))

    # ---- drawn symbols (upright space, slanted with the style)
    def W(cp, fb):
        return Wd(cp, fb)
    # reversed comma quotation mark
    path_centred('uni201B', [0x201B], tpath(Up('quoteright'), Transform(-1, 0, 0, 1, 0, 0)), W(0x201B, hm['quoteright'][0]))
    # dagger, double dagger
    dw = 0.30 * cap
    st_ = capsule((0, -0.12 * cap + t / 2), (0, cap * 1.02 - t / 2), t)
    path_centred('dagger', [0x2020], union([st_, capsule((-dw, cap * 0.70), (dw, cap * 0.70), t)]), W(0x2020, 1222))
    path_centred('daggerdbl', [0x2021], union([st_, capsule((-dw, cap * 0.74), (dw, cap * 0.74), t),
                                               capsule((-dw, cap * 0.22), (dw, cap * 0.22), t)]), W(0x2021, 1222))
    # prime, double prime
    pr = capsule((0.10 * cap, cap * 1.02 - t / 2), (-0.02 * cap, cap * 0.66), t)
    path_centred('uni2032', [0x2032], pr, W(0x2032, hm['quotesingle'][0]))
    path_centred('uni2033', [0x2033], union([pr, tpath(pr, Transform(1, 0, 0, 1, 1.9 * t, 0))]), W(0x2033, hm['quotedbl'][0]))
    # per mille: the percent sign with its lower ring repeated
    pc = contours_of(f, 'percent', UN)
    def cb(c):
        xs = [p[0] for p in c]; ys = [p[1] for p in c]; return min(xs), min(ys), max(xs), max(ys)
    lowy = min(cb(c)[1] for c in pc)
    pmid_y = (ink('percent')[1] + ink('percent')[3]) / 2
    ring = [c for c in pc if cb(c)[1] < lowy + 0.2 * cap and cb(c)[3] < pmid_y]
    assert ring, 'percent: no lower ring found'
    rx0 = min(cb(c)[0] for c in ring); rx1 = max(cb(c)[2] for c in ring)
    dup = [[(x + (rx1 - rx0) + 0.25 * t, y, on) for x, y, on in c] for c in ring]
    pen = pathops.Path(); pp = pen.getPen(); draw_contours(pp, pc + dup)
    pm = union([pen])
    path_centred('perthousand', [0x2030], pm, W(0x2030, hm['percent'][0] + 500))
    # franc, ruble, tenge
    fs0, fs1 = uruns('F', cap * 0.25)[0]
    path_centred('uni20A3', [0x20A3], union([Up('F'), capsule((fs0 - 1.0 * t + t / 2, cap * 0.27), (fs1 + 1.0 * t - t / 2, cap * 0.27), t)]), W(0x20A3, hm['F'][0]))
    ps0, ps1 = uruns('P', cap * 0.2)[0]; pbb = ink('P')
    path_centred('uni20BD', [0x20BD], union([Up('P'), capsule((ps0 - 1.0 * t + t / 2, cap * 0.22), (ps1 + 0.45 * (pbb[2] - ps1), cap * 0.22), t)]), W(0x20BD, hm['P'][0]))
    tb_ = ink('T'); tgap = 0.55 * t
    tl = tpath(Up('T'), Transform(1, 0, 0, 1, 0, -(t + tgap)))
    path_centred('uni20B8', [0x20B8], union([tl, capsule((tb_[0] + t / 2, tb_[3] - t / 2), (tb_[2] - t / 2, tb_[3] - t / 2), t)]), W(0x20B8, hm['T'][0]))
    # service mark: a small S where the trademark sign has its T
    tmc = contours_of(f, 'trademark', UN)
    tmc.sort(key=lambda c: cb(c)[0])
    first = tmc[0]; fx1 = cb(first)[2]
    Tpart = [c for c in tmc if cb(c)[2] <= fx1 + 1]
    Mpart = [c for c in tmc if c not in Tpart]
    tby0 = min(cb(c)[1] for c in Tpart); tby1 = max(cb(c)[3] for c in Tpart)
    tbx0 = min(cb(c)[0] for c in Tpart); tbx1 = max(cb(c)[2] for c in Tpart)
    sc = (tby1 - tby0) / (ink('S')[3] - ink('S')[1])
    ty_mid = (tby0 + tby1) / 2
    tm_stem = min(b - a for a, b in uruns('trademark', ty_mid) if a < tbx1)
    sp = embolden(tpath(Up('S'), Transform(sc, 0, 0, sc, 0, 0)), max(0, (tm_stem - sc * t) / 2))
    sp = fill_holes(sp)
    sb = sp.bounds
    sp = tpath(sp, Transform(1, 0, 0, 1, (tbx0 + tbx1) / 2 - (sb[0] + sb[2]) / 2, tby0 - sb[1]))
    pen = pathops.Path(); draw_contours(pen.getPen(), Mpart)
    path_centred('uni2120', [0x2120], union([pen, sp]), W(0x2120, hm['trademark'][0]))
    # math
    plb = ink('plus'); ax = (plb[1] + plb[3]) / 2          # math axis
    def hollow_tri(w, h):
        return polyline([(-w / 2 + t / 2, t / 2), (w / 2 - t / 2, t / 2), (0, h - t / 2), (-w / 2 + t / 2, t / 2)], t)
    dW = W(0x2206, 1627)
    path_centred('uni2206', [0x2206], hollow_tri(dW * 0.78, cap), dW)
    pW = W(0x220F, 1860); px = pW * 0.36
    path_centred('product', [0x220F], polyline([(-px, -0.08 * cap), (-px, cap - t / 2), (px, cap - t / 2), (px, -0.08 * cap)], t), pW)
    sW = W(0x2211, 1530); sx = sW * 0.33
    path_centred('summation', [0x2211], polyline([(sx + 0.05 * cap, cap - t / 2), (-sx, cap - t / 2), (sx * 0.15, cap * 0.46),
                                                    (-sx, t / 2 - 0.08 * cap), (sx + 0.05 * cap, t / 2 - 0.08 * cap)], t), sW)
    rW = W(0x221A, 1244); rw = rW * 0.82
    path_centred('radical', [0x221A], polyline([(0, 0.50 * cap), (0.12 * rw, 0.56 * cap), (0.34 * rw, t / 2 - 0.05 * cap),
                                                (0.66 * rw, cap * 1.03 - t / 2), (rw, cap * 1.03 - t / 2)], t), rW)
    iW = W(0x221E, 1714); ir = 0.23 * cap * 1.0
    loops = union([ring_p(-ir * 0.9, ax, ir, ir - t, 1.1), ring_p(ir * 0.9, ax, ir, ir - t, 1.1)])
    path_centred('infinity', [0x221E], loops, iW)
    # the long s stem and the j stem must line up
    ls0, ls1 = uruns('uni017F', xh * 0.4)[0]
    integ = union([intersect(Up('uni017F'), rect_p(-BIG, xh * 0.25, BIG, BIG)),
                   tpath(jt, Transform(1, 0, 0, 1, (ls0 + ls1) / 2 - (j0 + j1) / 2, 0))])
    path_centred('integral', [0x222B], integ, W(0x222B, hm['f'][0]))
    eqb = ink('equal'); ec = (eqb[0] + eqb[2]) / 2; ew = eqb[2] - eqb[0]
    sl = capsule((ec - 0.22 * ew, eqb[1] - 0.22 * xh), (ec + 0.22 * ew, eqb[3] + 0.22 * xh), t)
    path_centred('notequal', [0x2260], union([Up('equal'), sl]), W(0x2260, hm['equal'][0]))
    for name, cp, src in (('lessequal', 0x2264, 'less'), ('greaterequal', 0x2265, 'greater')):
        b = ink(src); h = b[3] - b[1]
        bar_y = b[1] - 0.1 * h + t / 2
        bot = bar_y + t / 2 + 0.6 * t
        top = b[3] + 0.1 * h
        s = (top - bot) / h
        cx = (b[0] + b[2]) / 2
        ch = embolden(tpath(Up(src), Transform(s, 0, 0, s, cx - s * cx, bot - s * b[1])), (1 - s) * t / 2)
        cbx = ch.bounds
        bar = capsule((cbx[0] + t / 2, bar_y), (cbx[2] - t / 2, bar_y), t)
        path_centred(name, [cp], union([ch, bar]), W(cp, hm[src][0]))
    # geometric shapes and a note
    sq = min(W(0x25A1, 1504) * 0.72, cap * 0.78)
    def sqr(side, cy, k=None):
        o = rect_p(-side / 2, cy - side / 2, side / 2, cy + side / 2)
        return o if k is None else subtract(o, rect_p(-side / 2 + k, cy - side / 2 + k, side / 2 - k, cy + side / 2 - k))
    path_centred('uni25A1', [0x25A1], sqr(sq, ax, t), W(0x25A1, 1504))
    small_sq = 0.36 * cap
    path_centred('uni25AA', [0x25AA], sqr(small_sq, ax), W(0x25AA, 1316))
    path_centred('uni25AB', [0x25AB], sqr(small_sq * 1.1, ax, 0.75 * t), W(0x25AB, 1316))
    path_centred('uni25CF', [0x25CF], disc_p(0, ax, 0.34 * cap), W(0x25CF, 1316))
    bub = ink('bullet'); br = (bub[3] - bub[1]) / 2
    path_centred('uni25E6', [0x25E6], ring_p(0, (bub[1] + bub[3]) / 2, br, br - 0.7 * t), W(0x25E6, hm['bullet'][0]))
    lz_h = cap * 1.0; lz_w = lz_h * 0.62
    path_centred('lozenge', [0x25CA], polyline([(0, t / 2), (lz_w / 2 - t / 2, lz_h / 2), (0, lz_h - t / 2), (-lz_w / 2 + t / 2, lz_h / 2), (0, t / 2)], t), W(0x25CA, 1479))
    hr = 0.20 * cap
    head = tpath(disc_p(0, 0, 1), Transform().rotate(math.radians(22)).scale(hr, hr * 0.72))
    head = tpath(head, Transform(1, 0, 0, 1, 0, 0.14 * cap))
    hb = head.bounds; stx = hb[2] - t / 2
    note = union([head, capsule((stx, 0.14 * cap), (stx, cap - t / 2), t),
                  polyline([(stx, cap - t / 2), (stx + 0.20 * cap, cap * 0.78), (stx + 0.27 * cap, cap * 0.55), (stx + 0.20 * cap, cap * 0.36)], t)])
    path_centred('musicalnote', [0x266A], note, W(0x266A, 1024))
    # box drawing: light lines on the cell centre, never slanted
    bw = W(0x2500, 1451); bt = round(t * 0.8); bcy = 830; btop, bbot = 2257, -597; bx = bw / 2
    hfull = rect_p(0, bcy - bt / 2, bw, bcy + bt / 2)
    vfull = rect_p(bx - bt / 2, bbot, bx + bt / 2, btop)
    hl, hr_ = rect_p(0, bcy - bt / 2, bx + bt / 2, bcy + bt / 2), rect_p(bx - bt / 2, bcy - bt / 2, bw, bcy + bt / 2)
    vu, vd = rect_p(bx - bt / 2, bcy - bt / 2, bx + bt / 2, btop), rect_p(bx - bt / 2, bbot, bx + bt / 2, bcy + bt / 2)
    for name, cp, parts in (('uni2500', 0x2500, [hfull]), ('uni2502', 0x2502, [vfull]), ('uni250C', 0x250C, [hr_, vd]),
                            ('uni2510', 0x2510, [hl, vd]), ('uni2514', 0x2514, [hr_, vu]), ('uni2518', 0x2518, [hl, vu])):
        add(name, path_to_glyph(union(parts)), bw, [cp]); sym.append(name)
    log['symbols drawn or composed'] = ' '.join(sym)
    # ---- 7. kerning and mark positioning for the new glyphs
    # each new glyph takes the kerning classes of the letter its left or right side looks like
    LEFT, RIGHT = {}, {}
    for g in added:
        gl = glyf[g]
        if gl.isComposite():
            c0 = gl.components[0]
            if hm[g][0] == hm[c0.glyphName][0] and c0.x == round(-0 * tan) and gdef.get(c0.glyphName) != 3:
                LEFT[g] = RIGHT[g] = c0.glyphName
    for g, l_, r_ in (('uni014B', 'n', 'n'), ('uni014A', 'N', 'N'), ('uni0138', 'k', 'k'), ('uni0126', 'H', 'H'),
                      ('uni0127', 'h', 'h'), ('uni0166', 'T', 'T'), ('uni0167', 't', 't'), ('uni017F', 'f', None),
                      ('uni0132', 'I', 'J'), ('uni0133', 'i', 'j'), ('uni0149', None, 'n'), ('fi', 'f', 'i'),
                      ('fl', 'f', 'l'), ('uni013F', 'L', None), ('uni0140', 'l', None), ('uni2010', 'hyphen', 'hyphen'),
                      ('uni2015', 'emdash', 'emdash'), ('uni201B', 'quoteleft', 'quoteleft'), ('uni2024', 'period', 'period')):
        if g in names:
            if l_: LEFT[g] = l_
            if r_: RIGHT[g] = r_
    gid = {g: i for i, g in enumerate(f.getGlyphOrder())}
    new_sorted = sorted(set(LEFT) | set(RIGHT), key=gid.get)
    kern_idx = sorted({i for fr in f['GPOS'].table.FeatureList.FeatureRecord if fr.FeatureTag == 'kern'
                       for i in fr.Feature.LookupListIndex})
    copied = 0
    for li in kern_idx:
        lk = f['GPOS'].table.LookupList.Lookup[li]
        for st in lk.SubTable:
            if lk.LookupType == 9:
                st = st.ExtSubTable
            if st.Format == 2:
                cov = st.Coverage.glyphs
                cd1, cd2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                covset = set(cov)
                for g in new_sorted:
                    r_ = RIGHT.get(g)
                    if r_ in covset and g not in covset:
                        cov.append(g); covset.add(g)
                        if cd1.get(r_, 0):
                            cd1[g] = cd1[r_]
                        copied += 1
                    l_ = LEFT.get(g)
                    if l_ in cd2 and g not in cd2:
                        cd2[g] = cd2[l_]; copied += 1
            elif st.Format == 1:
                cov = st.Coverage.glyphs
                pos = {g: i for i, g in enumerate(cov)}
                for ps in st.PairSet:      # second glyphs
                    extra = []
                    for rec in ps.PairValueRecord:
                        for g in new_sorted:
                            if LEFT.get(g) == rec.SecondGlyph:
                                n = copy.deepcopy(rec); n.SecondGlyph = g; extra.append(n)
                    if extra:
                        ps.PairValueRecord = sorted(ps.PairValueRecord + extra, key=lambda r: gid[r.SecondGlyph])
                        ps.PairValueCount = len(ps.PairValueRecord); copied += len(extra)
                for g in new_sorted:       # first glyphs
                    r_ = RIGHT.get(g)
                    if r_ in pos and g not in pos:
                        cov.append(g); st.PairSet.append(copy.deepcopy(st.PairSet[pos[r_]])); pos[g] = len(cov) - 1
                        copied += 1
                st.PairSetCount = len(st.PairSet)
    log['kerning entries copied to new glyphs'] = copied
    # the new combining marks join Comic Neue's main mark-to-base lookup
    best = None
    for lk in f['GPOS'].table.LookupList.Lookup:
        if lk.LookupType == 4:
            for st in lk.SubTable:
                if best is None or len(st.BaseCoverage.glyphs) > len(best.BaseCoverage.glyphs):
                    best = st
    from fontTools.ttLib.tables import otTables as ot
    for m in sorted(('uni0323', 'uni032D', 'uni0312'), key=gid.get):
        cls, (mx, my) = mark_anc[m]
        rec = ot.MarkRecord(); rec.Class = cls
        a = ot.Anchor(); a.Format = 1; a.XCoordinate, a.YCoordinate = int(mx), int(my); rec.MarkAnchor = a
        best.MarkCoverage.glyphs.append(m); best.MarkArray.MarkRecord.append(rec)
    best.MarkArray.MarkCount = len(best.MarkArray.MarkRecord)

    # ---- 8. OpenType features: superiors, inferiors, numerators, denominators, fractions
    gsub = f['GSUB'].table
    for fr in gsub.FeatureList.FeatureRecord:      # Comic Neue's frac only knew 1/2, 1/4, 3/4
        if fr.FeatureTag == 'frac':
            fr.Feature.LookupListIndex = []; fr.Feature.LookupCount = 0
    case_has_0326 = any(lk.LookupType == 1 and any('uni0326' in st.mapping for st in lk.SubTable)
                        for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == 'case'
                        for lk in [gsub.LookupList.Lookup[i] for i in fr.Feature.LookupListIndex])
    dig = ' '.join(DIG)
    supl = ' '.join(SUPS[d] for d in range(10))
    numl = ' '.join(NUMR[d] for d in range(10)); dnl = ' '.join(DNOM[d] for d in range(10))
    subl = ' '.join(SUBS[d] for d in range(10))
    fea = f"""languagesystem DFLT dflt;
@dig = [{dig}];
@sups = [{supl}];
@numr = [{numl}];
@dnom = [{dnl}];
@subs = [{subl}];
@tf = [{' '.join(d + '.tf' for d in DIG)}];
feature tnum {{ sub @dig by @tf; }} tnum;
{'feature case { sub uni0326 by uni0326.case; } case;' if 'uni0326.case' in names and not case_has_0326 else ''}
feature sups {{ sub @dig by @sups; }} sups;
feature subs {{ sub @dig by @subs; }} subs;
feature sinf {{ sub @dig by @subs; }} sinf;
feature numr {{ sub @dig by @numr; }} numr;
feature dnom {{ sub @dig by @dnom; }} dnom;
feature frac {{
  lookup FRAC_NUMR {{ rsub @dig' [slash fraction @numr] by @numr; }} FRAC_NUMR;
  lookup FRAC_SLASH {{ sub @numr [slash fraction]' by fraction.frac; }} FRAC_SLASH;
  lookup FRAC_DNOM {{ sub [fraction.frac @dnom] @dig' by @dnom; }} FRAC_DNOM;
}} frac;
"""
    os.makedirs(os.path.join(HERE, 'features'), exist_ok=True)
    with open(os.path.join(HERE, 'features', f'Copper-{key.replace(" ", "")}-added.fea'), 'w') as fh:
        fh.write(fea)
    merge_fea(f, fea, 'GSUB')
    # frac: pull the figures in against the slash the way the ready-made fractions have them
    k_num = -round(sbf + 0.1 * t + NUM_IN * fw)
    k_den = -round(sbf + 0.1 * t + (1 - DEN_IN) * fw)
    gpos_fea = f"""languagesystem DFLT dflt;
@numr = [{numl}];
@dnom = [{dnl}];
feature kern {{ lookup FRAC_KERN {{ pos @numr fraction.frac {k_num}; pos fraction.frac @dnom {k_den}; }} FRAC_KERN; }} kern;
"""
    with open(os.path.join(HERE, 'features', f'Copper-{key.replace(" ", "")}-added.fea'), 'a') as fh:
        fh.write('\n# GPOS\n' + gpos_fea)
    merge_fea(f, gpos_fea, 'GPOS')
    log['frac kerning'] = (k_num, k_den)
    # drop the frac record left empty (the new frac record carries the new lookups)
    recs = gsub.FeatureList.FeatureRecord
    empty = [i for i, fr in enumerate(recs) if fr.FeatureTag == 'frac' and not fr.Feature.LookupListIndex]
    if empty:
        keepi = [i for i in range(len(recs)) if i not in empty]
        remap = {o: n for n, o in enumerate(keepi)}
        gsub.FeatureList.FeatureRecord = [recs[i] for i in keepi]; gsub.FeatureList.FeatureCount = len(keepi)
        for sr in gsub.ScriptList.ScriptRecord:
            for ls in [sr.Script.DefaultLangSys] + [lr.LangSys for lr in sr.Script.LangSysRecord]:
                if ls is None:
                    continue
                ls.FeatureIndex = [remap[i] for i in ls.FeatureIndex if i in remap]; ls.FeatureCount = len(ls.FeatureIndex)
    gdef_t = f['GDEF'].table
    gdef_t.GlyphClassDef.classDefs.update({g: gdef[g] for g in added})

    # ---- 9. names and tables
    bold = weight == 700
    light = weight == 300
    ps_style = key.replace(' ', '')
    extra = {8: 'Rizonetech / Impossible OS (modifications); Craig Rozynski (Comic Neue)',
             10: DESCRIPTION, 13: LICENSE_DESC, 14: LICENSE_URL, 11: 'https://github.com/crozynski/comicneue'}
    if light:
        set_names(f, 'Copper Light', style, typo_family='Copper', typo_style=typo_style, ps=f'Copper-{ps_style}',
                  version=VERSION, copyright=COPYRIGHT, extra=extra, replace=(('Comic Neue', 'Copper'), ('ComicNeue', 'Copper')))
    else:
        set_names(f, 'Copper', style, ps=f'Copper-{ps_style}', version=VERSION, copyright=COPYRIGHT, extra=extra,
                  replace=(('Comic Neue', 'Copper'), ('ComicNeue', 'Copper')))
    f['name'].names = [r for r in f['name'].names if r.platformID == 3]
    for nid in (8, 10):  # credit lines name the base on purpose (Comic Neue has no Reserved Font Name)
        f['name'].removeNames(nameID=nid); f['name'].setName(extra[nid], nid, 3, 1, 0x409)
    f['name'].removeNames(nameID=3); f['name'].setName(f'{VERSION};RZNT;Copper-{ps_style}', 3, 3, 1, 0x409)
    used = {r.nameID for r in f['name'].names}
    o = f['OS/2']
    o.achVendID = 'RZNT'; o.fsType = 0
    o.usWeightClass = weight; o.usWidthClass = 5
    sel = 0
    if italic: sel |= 1
    if bold: sel |= 0x20
    if not italic and not bold: sel |= 0x40
    o.fsSelection = (o.fsSelection & ~0x61 & ~0x80) | sel
    if o.version < 4:
        o.version = 4
    o.sxHeight = xh; o.sCapHeight = cap
    o.usMaxContext = 3
    f['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    f['head'].fontRevision = float(VERSION)
    f['post'].formatType = 2.0
    f['post'].italicAngle = angle if italic else 0.0
    if italic:
        f['hhea'].caretSlopeRise = 2048; f['hhea'].caretSlopeRun = int(round(2048 * tan))
    else:
        f['hhea'].caretSlopeRise = 1; f['hhea'].caretSlopeRun = 0
    f['OS/2'].recalcUnicodeRanges(f)
    regpost = TTFont(os.path.join(HERE, 'base', 'ComicNeue-Regular.ttf'))['post']
    f['post'].underlinePosition = round(regpost.underlinePosition * K)
    f['post'].underlineThickness = round(regpost.underlineThickness * K)
    from fontTools.otlLib.builder import buildStatTable
    if light:
        wv = dict(value=300, name='Light')
    elif bold:
        wv = dict(value=700, name='Bold')
    else:
        wv = dict(value=400, name='Regular', flags=0x2, linkedValue=700)
    iv = dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
    buildStatTable(f, [dict(tag='wght', name='Weight', values=[wv]), dict(tag='ital', name='Italic', values=[iv])],
                   macNames=False)
    f['STAT'].table.ElidedFallbackNameID = 2
    # flatten components that are themselves composites (fractions, numerators and the like)
    def leaves(g, dx, dy):
        gl = glyf[g]
        if not gl.isComposite():
            return [(g, dx, dy)]
        out = []
        for c in gl.components:
            out += leaves(c.glyphName, dx + c.x, dy + c.y)
        return out
    flat = 0
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if gl.isComposite() and any(glyf[c.glyphName].isComposite() for c in gl.components):
            mm = gl.components[0].flags & 0x200 and hm[g][0] == hm[gl.components[0].glyphName][0]
            new = comp_glyph(leaves(g, 0, 0))
            first = new.components[0].glyphName
            if mm and hm[first][0] == hm[g][0] and new.components[0].x == 0:
                new.components[0].flags |= 0x200
            glyf[g] = new; new.recalcBounds(glyf); flat += 1
    log['nested composites flattened'] = flat
    tmp = io.BytesIO(); f.save(tmp)
    import ttfautohint
    hinted = ttfautohint.ttfautohint(in_buffer=tmp.getvalue(), no_info=True, default_script='latn')
    f2 = TTFont(io.BytesIO(hinted))
    f2['OS/2'].recalcAvgCharWidth(f2)
    f2['head'].flags |= (1 << 3)
    path = os.path.join(outdir, f'Copper-{ps_style}.ttf')
    f2.save(path)
    print(key, 'done:', path)
    for k, v in log.items():
        print('  ', k, ':', v)
    return f2


if __name__ == '__main__':
    refdir, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    only = sys.argv[3:] or [(s[2] or s[1]) for s in STYLES]
    for st in STYLES:
        if (st[2] or st[1]) in only:
            build(*st, refdir, outdir)
    json.dump({k: {kk: vv for kk, vv in v.items()} for k, v in CHANGE_LOG.items()},
              open(os.path.join(HERE, 'build-log.json'), 'w'), indent=1, ensure_ascii=False, default=str)
