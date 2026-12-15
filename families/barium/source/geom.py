"""Outline and metric helpers shared by the Iridium, Francium, Barium and Argon Rounded builds.
All work on TrueType (glyf) fonts."""
import math
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.misc.fixedTools import otRound


def drop_hinting(f):
    """remove TrueType instructions (the build re-hints with ttfautohint)"""
    from fontTools.ttLib.tables import ttProgram
    for t in ('fpgm', 'prep', 'cvt ', 'hdmx', 'LTSH', 'VDMX', 'gasp', 'TTFA', 'DSIG'):
        if t in f:
            del f[t]
    glyf = f['glyf']
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if hasattr(gl, 'program'):
            p = ttProgram.Program(); p.fromBytecode(b'')
            gl.program = p
    if '.ttfautohint' in f.getGlyphOrder():
        from fontTools.subset import Subsetter, Options
        o = Options(); o.glyph_names = True; o.layout_features = ['*']; o.name_IDs = ['*']; o.name_languages = ['*']
        o.notdef_outline = True; o.recalc_bounds = False; o.hinting = False; o.legacy_kern = True
        o.layout_scripts = ['*']; o.drop_tables = []; o.passthrough_tables = True
        s = Subsetter(o)
        s.populate(glyphs=[g for g in f.getGlyphOrder() if g != '.ttfautohint'])
        s.subset(f)
    m = f['maxp']
    for a in ('maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs', 'maxStackElements', 'maxSizeOfInstructions'):
        if hasattr(m, a):
            setattr(m, a, 0)
    if hasattr(m, 'maxZones'):
        m.maxZones = 1


def _walk_ot(obj, fn, seen=None):
    """visit every otTables object below obj"""
    if seen is None:
        seen = set()
    if id(obj) in seen:
        return
    seen.add(id(obj))
    fn(obj)
    if isinstance(obj, list):
        for x in obj:
            if isinstance(x, (ot.BaseTable, list, ot.ValueRecord)):
                _walk_ot(x, fn, seen)
        return
    d = getattr(obj, '__dict__', {})
    for k, v in list(d.items()):
        if isinstance(v, (ot.BaseTable, ot.ValueRecord)) or (isinstance(v, list) and v and isinstance(v[0], (ot.BaseTable, ot.ValueRecord, list, type(None)))):
            _walk_ot(v, fn, seen)


def scale_x(f, s, glyphs=None):
    """scale every outline, advance and horizontal GPOS/GDEF value by s along x (hinting must be dropped first)"""
    glyf, hm = f['glyf'], f['hmtx'].metrics
    order = glyphs or f.getGlyphOrder()
    for g in order:
        gl = glyf[g]
        if gl.isComposite():
            for c in gl.components:
                c.x = otRound(c.x * s)
        elif gl.numberOfContours > 0:
            gl.coordinates = GlyphCoordinates([(otRound(x * s), y) for x, y in gl.coordinates])
            gl.recalcBounds(glyf)
        adv, lsb = hm[g]
        hm[g] = (otRound(adv * s), otRound(lsb * s))
    for g in order:
        gl = glyf[g]
        if gl.isComposite():
            gl.recalcBounds(glyf)
            hm[g] = (hm[g][0], gl.xMin)
        elif gl.numberOfContours > 0:
            hm[g] = (hm[g][0], gl.xMin)
    if glyphs is None:
        def fn(o):
            if isinstance(o, ot.ValueRecord):
                for a in ('XAdvance', 'XPlacement'):
                    if hasattr(o, a) and getattr(o, a):
                        setattr(o, a, otRound(getattr(o, a) * s))
            elif isinstance(o, ot.Anchor):
                o.XCoordinate = otRound(o.XCoordinate * s)
            elif isinstance(o, ot.CaretValue) and o.Format in (1, 3):
                o.Coordinate = otRound(o.Coordinate * s)
        for t in ('GPOS', 'GDEF'):
            if t in f:
                _walk_ot(f[t].table, fn)


def signed_area(coords, ends):
    a = 0.0; st = 0
    for e in ends:
        pts = coords[st:e + 1]
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            a += x1 * y2 - x2 * y1
        st = e + 1
    return a / 2


def embolden_xy(coords, ends, xs, ys):
    """FreeType's FT_Outline_EmboldenXY on a list of points (on- and off-curve). Returns new list.
    xs, ys: total extra width and height (negative thins). TrueType outlines (clockwise outer)."""
    pts = [list(p) for p in coords]
    if not pts:
        return coords
    area = signed_area(coords, ends)
    tt = area < 0  # clockwise -> TrueType orientation
    xs /= 2.0; ys /= 2.0
    first = 0
    for last in ends:
        n = last - first + 1
        if n < 2:
            first = last + 1; continue
        P = [tuple(coords[i]) for i in range(first, last + 1)]
        shifts = [(0.0, 0.0)] * n
        # for each point, incoming = from previous distinct point, outgoing = to next distinct point
        def vec(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy)
            return (dx / l, dy / l, l) if l else (0, 0, 0)
        for i in range(n):
            # previous distinct
            j = (i - 1) % n; k = 0
            while P[j] == P[i] and k < n:
                j = (j - 1) % n; k += 1
            m = (i + 1) % n; k = 0
            while P[m] == P[i] and k < n:
                m = (m + 1) % n; k += 1
            ix, iy, li = vec(P[j], P[i]); ox, oy, lo = vec(P[i], P[m])
            if li == 0 or lo == 0:
                continue
            d = ix * ox + iy * oy
            if d > -0.9375:
                d += 1
                sx, sy = iy + oy, ix + ox
                if tt:
                    sx = -sx
                else:
                    sy = -sy
                q = ox * iy - oy * ix
                if tt:
                    q = -q
                l = min(li, lo)
                if xs * q <= l * d:
                    sx = sx * xs / d
                else:
                    sx = sx * l / q
                if ys * q <= l * d:
                    sy = sy * ys / d
                else:
                    sy = sy * l / q
            else:
                sx = sy = 0.0
            shifts[i] = (xs + sx, ys + sy)
        for i in range(n):
            pts[first + i][0] += shifts[i][0]; pts[first + i][1] += shifts[i][1]
        first = last + 1
    return [(otRound(x), otRound(y)) for x, y in pts]


def embolden_glyphs(f, xs, ys=0, glyphs=None, keep_center=True):
    """embolden simple glyphs; composites follow. keep_center: shift so the ink centre stays put."""
    glyf, hm = f['glyf'], f['hmtx'].metrics
    for g in (glyphs or f.getGlyphOrder()):
        gl = glyf[g]
        if gl.isComposite() or gl.numberOfContours <= 0:
            continue
        old = list(gl.coordinates)
        gl.recalcBounds(glyf); c0 = (gl.xMin + gl.xMax) / 2
        new = embolden_xy(old, gl.endPtsOfContours, xs, ys)
        if keep_center:
            xmin = min(p[0] for p in new); xmax = max(p[0] for p in new)
            dx = otRound(c0 - (xmin + xmax) / 2)
            new = [(x + dx, y) for x, y in new]
        if ys and keep_center:
            pass
        gl.coordinates = GlyphCoordinates(new)
        gl.recalcBounds(glyf)
    for g in f.getGlyphOrder():
        gl = glyf[g]
        gl.recalcBounds(glyf)
        if gl.numberOfContours != 0:
            hm[g] = (hm[g][0], gl.xMin)


def glyph_bounds(f, g):
    gs = f.getGlyphSet(); bp = BoundsPen(gs); gs[g].draw(bp); return bp.bounds


def put_glyph(f, name, glyph, adv, cp=None):
    """add or replace a glyph (TTGlyph) with advance; map cp in all unicode cmaps"""
    glyf, hm = f['glyf'], f['hmtx'].metrics
    if name not in glyf.glyphs:
        order = f.getGlyphOrder() + [name]
        f.setGlyphOrder(order)
        glyf.glyphOrder = order
    glyf[name] = glyph
    glyph.recalcBounds(glyf)
    hm[name] = (adv, getattr(glyph, 'xMin', 0) if glyph.numberOfContours else 0)
    if cp is not None:
        for t in f['cmap'].tables:
            if t.isUnicode():
                if cp > 0xFFFF and t.format == 4:
                    continue
                t.cmap[cp] = name
    return name


def draw_from(src_font, src_glyph, transform=(1, 0, 0, 1, 0, 0)):
    """copy a glyph's outline (decomposed) from another font into a new TTGlyph"""
    gs = src_font.getGlyphSet()
    pen = TTGlyphPen(None)
    gs[src_glyph].draw(TransformPen(pen, transform))
    return pen.glyph()


def rect_glyph(rects):
    """rects: list of (x0,y0,x1,y1); clockwise contours (TrueType outer)"""
    pen = TTGlyphPen(None)
    for x0, y0, x1, y1 in rects:
        pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
    return pen.glyph()


def stem_width(f, g='l'):
    b = glyph_bounds(f, g)
    return b[2] - b[0]


def scale_y(f, s, dy=0):
    """scale every outline and vertical GPOS value by s along y, then move up by dy (hinting dropped first)"""
    glyf = f['glyf']
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if gl.isComposite():
            for c in gl.components:
                c.y = otRound(c.y * s)
        elif gl.numberOfContours > 0:
            gl.coordinates = GlyphCoordinates([(x, otRound(y * s + dy)) for x, y in gl.coordinates])
    for g in f.getGlyphOrder():
        glyf[g].recalcBounds(glyf)

    def fn(o):
        if isinstance(o, ot.ValueRecord):
            for a in ('YAdvance', 'YPlacement'):
                if hasattr(o, a) and getattr(o, a):
                    setattr(o, a, otRound(getattr(o, a) * s))
        elif isinstance(o, ot.Anchor):
            o.YCoordinate = otRound(o.YCoordinate * s + dy)
    if 'GPOS' in f:
        _walk_ot(f['GPOS'].table, fn)


def transform_outlines(f, sx, sy, xs, ys):
    """condense or expand by sx and squash by sy, then put stroke weight back: vertical stems grow by xs, horizontal
    strokes by ys (FreeType-style emboldening, which grows the outline right and up). Baseline stays put; the top ends at sy*top + ys."""
    if sy != 1 or ys:
        scale_y(f, sy)
    if sx != 1:
        scale_x(f, sx)
    if xs or ys:
        embolden_glyphs(f, xs, ys, keep_center=False)
        if xs:
            # emboldening widened each glyph by xs: give the advance the same
            hm = f['hmtx'].metrics; glyf = f['glyf']
            for g in f.getGlyphOrder():
                if glyf[g].numberOfContours > 0 and not glyf[g].isComposite() and hm[g][0] > 0:
                    hm[g] = (hm[g][0] + otRound(xs), hm[g][1])


def _polylines(f, g, steps=8):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.basePen import decomposeQuadraticSegment
    gs = f.getGlyphSet(); rp = DecomposingRecordingPen(gs)
    gs[g].draw(rp)
    polys = []; cur = None; last = None
    for op, args in rp.value:
        if op == 'moveTo':
            cur = [args[0]]; last = args[0]
        elif op == 'lineTo':
            cur.append(args[0]); last = args[0]
        elif op == 'qCurveTo':
            pts = list(args)
            if pts[-1] is None:
                pts = pts[:-1]; n = len(pts)
                mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
                cur = [mids[-1]]; last = mids[-1]
                segs = [(pts[i], mids[i]) for i in range(n)]
            else:
                segs = decomposeQuadraticSegment(pts)
            for c, p in segs:
                p0 = last
                for k in range(1, steps + 1):
                    t = k / steps
                    cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p[0],
                                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p[1]))
                last = p
        elif op == 'curveTo':
            p0 = last; c1, c2, p = args
            for k in range(1, steps + 1):
                t = k / steps; u = 1 - t
                cur.append((u ** 3 * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * p[0],
                            u ** 3 * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * p[1]))
            last = p
        elif op in ('closePath', 'endPath'):
            if cur:
                polys.append(cur)
            cur = None
    return polys


def stroke_estimate(f, g, rows=24):
    """median width of the horizontal ink runs across the glyph (a stand-in for its vertical stroke weight)"""
    import statistics
    polys = _polylines(f, g)
    if not polys:
        return None
    ys = [p[1] for poly in polys for p in poly]
    y0, y1 = min(ys), max(ys)
    runs = []
    for k in range(rows):
        y = y0 + (y1 - y0) * (0.1 + 0.8 * (k + 0.5) / rows)
        xs = []
        for poly in polys:
            n = len(poly)
            for i in range(n):
                (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort()
        runs += [xs[i + 1] - xs[i] for i in range(0, len(xs) - 1, 2)]
    return statistics.median(runs) if runs else None
