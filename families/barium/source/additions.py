"""Characters made from a font's own glyphs (no outside source): ‗ ‛ ‼ ‾ ⁿ ℅ ﬃ ﬄ ſ and similar."""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent
from fontTools.misc.fixedTools import otRound
from geom import put_glyph, glyph_bounds


def _composite(parts, glyphset=None):
    """parts: list of (glyph, dx, dy) -> composite TTGlyph"""
    pen = TTGlyphPen(glyphset or {g: None for g, *_ in parts})
    for g, dx, dy in parts:
        pen.addComponent(g, (1, 0, 0, 1, dx, dy))
    return pen.glyph()


def _drawn(f, parts):
    """parts: list of (glyph, transform) drawn (decomposed) into one simple glyph"""
    gs = f.getGlyphSet(); pen = TTGlyphPen(None)
    for g, tr in parts:
        gs[g].draw(TransformPen(pen, tr))
    return pen.glyph()


class Adder:
    def __init__(self, f, log):
        self.f = f; self.log = log; self.added = []
        self.cmap = f.getBestCmap()

    def has(self, cp):
        return cp in self.f.getBestCmap()

    def g(self, cp):
        return self.f.getBestCmap().get(cp)

    def adv(self, g):
        return self.f['hmtx'][g][0]

    def put(self, cp, glyph, adv, name=None):
        if self.has(cp):
            return
        name = name or (f'uni{cp:04X}' if cp <= 0xFFFF else f'u{cp:05X}')
        put_glyph(self.f, name, glyph, adv, cp); self.added.append(cp)

    def map_existing(self, cp, glyph_name):
        if self.has(cp) or glyph_name not in self.f.getGlyphOrder():
            return
        for t in self.f['cmap'].tables:
            if t.isUnicode():
                t.cmap[cp] = glyph_name
        self.added.append(cp)

    def all(self, sup_ref='uni2077'):
        f = self.f; G = self.g
        cap = glyph_bounds(f, G(0x48))[3]
        # ‗ double low line: two underscores
        us = G(0x5F)
        if us:
            b = glyph_bounds(f, us); h = b[3] - b[1]
            self.put(0x2017, _composite([(us, 0, 0), (us, 0, -otRound(h * 1.9))]), self.adv(us))
            # ‾ overline: underscore at cap height
            self.put(0x203E, _composite([(us, 0, otRound(cap + h * 0.3 - b[1]))]), self.adv(us))
        # ‛ high reversed-9 quotation mark: the right single quote mirrored
        q = G(0x2019)
        if q:
            b = glyph_bounds(f, q); a = self.adv(q)
            self.put(0x201B, _drawn(f, [(q, (-1, 0, 0, 1, a, 0))]), a)
        # ‼ two exclamation marks
        ex = G(0x21)
        if ex:
            b = glyph_bounds(f, ex); a = self.adv(ex)
            gap = otRound((b[2] - b[0]) * 0.35)
            w = b[2] - b[0]
            self.put(0x203C, _composite([(ex, 0, 0), (ex, w + gap, 0)]), a + w + gap)
        # ⁿ superscript n, at the size and height of the font's own superscript figures
        n = G(0x6E)
        ref = sup_ref if sup_ref in f.getGlyphOrder() else None
        if n and ref:
            rb = glyph_bounds(f, ref); fb = glyph_bounds(f, G(0x37))
            s = (rb[3] - rb[1]) / (fb[3] - fb[1])
            nb = glyph_bounds(f, n); xh = nb[3]
            dy = rb[1]
            lsb = otRound(nb[0] * s)
            self.put(0x207F, _drawn(f, [(n, (s, 0, 0, s, 0, dy))]), otRound(self.adv(n) * s) + otRound(lsb * 0.2))
            # ℅ care of: small c over small o, the font's own fraction layout
            c, o = G(0x63), G(0x6F)
            if c and o and self.g(0x2044):
                sl = G(0x2044); slb = glyph_bounds(f, sl); sa = self.adv(sl)
                cw, ow = self.adv(c) * s, self.adv(o) * s
                top = fb[3]
                parts = [(c, (s, 0, 0, s, 0, top - xh * s)), (sl, (1, 0, 0, 1, cw * 0.75, 0)),
                         (o, (s, 0, 0, s, cw * 0.75 + sa * 0.75, 0))]
                self.put(0x2105, _drawn(f, parts), otRound(cw * 0.75 + sa * 0.75 + ow))
        # ligatures
        for cp, names in ((0xFB03, ('f_f_i', 'ffi')), (0xFB04, ('f_f_l', 'ffl')), (0xFB00, ('f_f', 'ff')),
                          (0xFB01, ('fi', 'f_i')), (0xFB02, ('fl', 'f_l'))):
            for nm in names:
                if nm in f.getGlyphOrder():
                    self.map_existing(cp, nm); break
        self.log.append(f"  made from the font's own glyphs: {len(self.added)} " + ''.join(chr(c) for c in self.added))
        return self.added


def make_long_s(f, log=None):
    """ſ from the font's own f: the crossbar is cut away on both sides of the stem"""
    import pathops
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    from geom import _polylines
    cmap = f.getBestCmap()
    if 0x17F in cmap or 0x66 not in cmap:
        return None
    fg = cmap[0x66]; xh = glyph_bounds(f, cmap[0x78])[3]
    polys = _polylines(f, fg)
    def runs_at_y(y):
        xs = []
        for poly in polys:
            n = len(poly)
            for i in range(n):
                (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort(); return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
    def runs_at_x(x):
        ys = []
        for poly in polys:
            n = len(poly)
            for i in range(n):
                (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
                if (ax <= x < bx) or (bx <= x < ax):
                    ys.append(ay + (x - ax) * (by - ay) / (bx - ax))
        ys.sort(); return [(ys[i], ys[i + 1]) for i in range(0, len(ys) - 1, 2)]
    stem = runs_at_y(xh * 0.4)
    if not stem:
        return None
    sl, sr = stem[0]
    b = glyph_bounds(f, fg)
    band = [r for r in runs_at_x(sr + (sr - sl) * 0.15) if r[0] < xh * 1.02 and r[1] > xh * 0.8]
    if not band:
        return None
    y0, y1 = band[0][0] - 2, band[0][1] + 2
    gs = f.getGlyphSet(); rp = DecomposingRecordingPen(gs); gs[fg].draw(rp)
    p = pathops.Path(); rp.replay(p.getPen())
    cut = pathops.Path(); pen = cut.getPen()
    for x0, x1 in ((b[0] - 10, sl + 1), (sr - 1, b[2] + 10)):
        pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    # keep the hook: only cut below the stem's top curve start
    res = pathops.op(p, cut, pathops.PathOp.DIFFERENCE)
    out = TTGlyphPen(None); rec = DecomposingRecordingPen({}); res.draw(rec)
    from fontTools.pens.cu2quPen import Cu2QuPen
    rec.replay(ReverseContourPen(Cu2QuPen(out, 1.0, reverse_direction=False)))
    gl = out.glyph()
    put_glyph(f, 'longs', gl, f['hmtx'][fg][0], 0x17F)
    if log is not None:
        log.append("  ſ made from the font's own f with the crossbar cut away")
    return 'longs'


def barium_extras(f, log):
    """Ɔ ɔ Ǝ ǝ ⁰ № ― ∶ Ṣ ṣ from the font's own glyphs"""
    A = Adder(f, log); G = A.g; added0 = len(A.added)
    def mirror(cp, src):
        g = G(src)
        if g:
            a = A.adv(g); A.put(cp, _drawn(f, [(g, (-1, 0, 0, 1, a, 0))]), a)
    mirror(0x186, 0x43); mirror(0x254, 0x63); mirror(0x18E, 0x45)
    e = G(0x65)
    if e:
        b = glyph_bounds(f, e); a = A.adv(e)
        A.put(0x1DD, _drawn(f, [(e, (-1, 0, 0, -1, a, b[1] + b[3]))]), a)
    one = 'uni00B9' if 'uni00B9' in f.getGlyphOrder() else None
    z = G(0x30)
    if one and z:
        ob = glyph_bounds(f, one); onefull = glyph_bounds(f, G(0x31))
        s = (ob[3] - ob[1]) / (onefull[3] - onefull[1])
        zb = glyph_bounds(f, z)
        A.put(0x2070, _drawn(f, [(z, (s, 0, 0, s, -zb[0] * s + 40, ob[1] - zb[1] * s))]),
              otRound((zb[2] - zb[0]) * s + 80))
    N, o = G(0x4E), G(0x6F)
    if N and o:
        nb = glyph_bounds(f, N); cap = nb[3]; ob_ = glyph_bounds(f, o); xh = ob_[3]
        s = cap * 0.55 / xh
        na = A.adv(N); x0 = na
        pen = TTGlyphPen(None)
        gs = f.getGlyphSet()
        gs[N].draw(TransformPen(pen, (1, 0, 0, 1, 0, 0)))
        oy = cap - xh * s
        gs[o].draw(TransformPen(pen, (s, 0, 0, s, x0 - ob_[0] * s, oy)))
        bar = max(40, round(xh * s * 0.12)); ow = (ob_[2] - ob_[0]) * s
        y1 = oy - bar * 0.9; y0 = y1 - bar
        pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x0 + ow, y1)); pen.lineTo((x0 + ow, y0)); pen.closePath()
        A.put(0x2116, pen.glyph(), otRound(x0 + ow + nb[0]))
    A.map_existing(0x2015, G(0x2014))
    col = G(0x3A)
    if col:
        A.put(0x2236, _composite([(col, 0, 0)], f.getGlyphSet()), A.adv(col))
    # Ṣ ṣ: S and s with the dot below placed as in Ạ ạ
    if 'dotbelowcomb' in f.getGlyphOrder():
        for cp, base, ref in ((0x1E62, 0x53, 'uni1EA0'), (0x1E63, 0x73, 'uni1EA1')):
            gb = G(base)
            if not gb or ref not in f.getGlyphOrder() or not f['glyf'][ref].isComposite():
                continue
            comps = f['glyf'][ref].components
            dot = [c for c in comps if c.glyphName == 'dotbelowcomb']
            if not dot:
                continue
            refbase = comps[0].glyphName
            dx = dot[0].x - A.adv(refbase) / 2 + A.adv(gb) / 2
            A.put(cp, _composite([(gb, 0, 0), ('dotbelowcomb', otRound(dx), dot[0].y)], f.getGlyphSet()), A.adv(gb))
    log.append(f"  made from the font's own glyphs: {len(A.added) - added0} " + ''.join(chr(c) for c in A.added[added0:]))
    return A.added
