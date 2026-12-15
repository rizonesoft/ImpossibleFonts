"""Platinum additions: characters Palatino Linotype has that TeX Gyre Pagella lacks, built from Pagella's own
outlines (components, or outlines moved, mirrored, rotated or scaled). Works on the TrueType font at 1000 units."""
import math
import uharfbuzz as hb
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.basePen import BasePen
from fontTools.misc.transform import Transform
from fontTools.ttLib.tables._g_l_y_f import Glyph

SUP_SX, SUP_SY = 0.62, 0.60   # superscript/subscript size, from Pagella's own superior figures


class Builder:
    def __init__(self, font):
        self.f = font
        self.glyf, self.hm = font['glyf'], font['hmtx']
        self.cmap = font.getBestCmap()
        self.added = []
        self.mapped = []
        self.angle = font['post'].italicAngle
        self.slant = math.tan(math.radians(-self.angle))
        self.is_italic = self.angle != 0
        self.capH = font['OS/2'].sCapHeight or self.bounds('H')[3]
        self.xH = font['OS/2'].sxHeight or self.bounds('x')[3]
        self.supbase = self.bounds('one.superior')[1] + 3
        self._hb = None

    # ---------------------------------------------------------------- helpers
    def gs(self):
        return self.f.getGlyphSet()

    def bounds(self, g):
        p = BoundsPen(self.gs()); self.gs()[g].draw(p); return p.bounds

    def adv(self, g):
        return self.hm[g][0]

    def g(self, cp):
        return self.cmap.get(cp)

    def new_glyph(self, name, parts, adv, cp=None):
        """parts: list of (glyph, Transform). Pure translations become components, others are drawn as outlines."""
        gs = self.gs()
        pen = TTGlyphPen(gs)
        simple = any(not (t[0] == 1 and t[1] == 0 and t[2] == 0 and t[3] == 1) for _, t in parts)
        for src, t in parts:
            if simple:
                tp = TransformPen(pen, t)
                if t[0] * t[3] - t[1] * t[2] < 0:
                    from fontTools.pens.reverseContourPen import ReverseContourPen
                    tp = ReverseContourPen(tp)
                gs[src].draw(tp)
            else:
                pen.addComponent(src, (1, 0, 0, 1, round(t[4]), round(t[5])))
        gl = pen.glyph(dropImpliedOnCurves=False) if simple else pen.glyph()
        if simple:
            gl.coordinates.toInt()
        self._store(name, gl, adv, cp)
        return name

    def new_contours(self, name, base_parts, rects, adv, cp=None):
        """outline of base parts plus axis-aligned rectangles (x0,y0,x1,y1)"""
        gs = self.gs()
        pen = TTGlyphPen(gs)
        for src, t in base_parts:
            gs[src].draw(TransformPen(pen, t))
        for x0, y0, x1, y1 in rects:
            # counter-clockwise for TrueType outer? TrueType outer contours are clockwise
            pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
        gl = pen.glyph(); gl.coordinates.toInt()
        self._store(name, gl, adv, cp)
        return name

    def _store(self, name, gl, adv, cp):
        # Cesium (TeX Gyre Adventor) already has some of these characters: keep the font's own glyph
        if cp is not None and cp in self.cmap:
            self.kept = getattr(self, 'kept', []) + [cp]
            return
        if name in self.glyf.glyphs:
            raise KeyError(name)
        self.glyf.glyphs[name] = gl
        order = self.f.getGlyphOrder() + [name]
        self.f.setGlyphOrder(order)
        self.glyf.glyphOrder = order
        gl.recalcBounds(self.glyf)
        self.hm.metrics[name] = (int(round(adv)), getattr(gl, 'xMin', 0) if gl.numberOfContours else 0)
        if 'GDEF' in self.f and self.f['GDEF'].table.GlyphClassDef:
            self.f['GDEF'].table.GlyphClassDef.classDefs[name] = 1
        if cp is not None:
            self.map(cp, name, added=True)
        self.added.append(name)
        self._hb = None

    def map(self, cp, name, added=False):
        if cp in self.cmap:
            self.kept = getattr(self, 'kept', []) + [cp]
            return
        for t in self.f['cmap'].tables:
            if t.isUnicode():
                if cp > 0xFFFF and t.format == 4:
                    continue
                t.cmap[cp] = name
        self.cmap[cp] = name
        if not added:
            self.mapped.append((cp, name))

    def copy(self, cp, src):
        return self.new_glyph(_uname(cp), [(src, Transform())], self.adv(src), cp)

    def hbfont(self):
        if self._hb is None:
            import io
            b = io.BytesIO(); self.f.save(b)
            self._data = b.getvalue()
            self._hb = hb.Font(hb.Face(hb.Blob(self._data)))
        return self._hb

    def shape(self, text):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.hbfont(), buf, {'kern': False})
        names = [self.hbfont().glyph_to_string(i.codepoint) for i in buf.glyph_infos]
        return names, [(p.x_advance, p.x_offset, p.y_offset) for p in buf.glyph_positions]

    def left_edge(self, g, y0, y1, step=10):
        """leftmost ink x of glyph g between heights y0 and y1"""
        xs = []
        for c in _polylines(self.gs(), g):
            for (a, b), (c2, d) in zip(c, c[1:] + c[:1]):
                for y in range(int(y0), int(y1) + 1, step):
                    if (b - y) * (d - y) <= 0 and b != d:
                        xs.append(a + (y - b) * (c2 - a) / (d - b))
        return min(xs) if xs else None

    def stem_center(self, g, y):
        xs = []
        for c in _polylines(self.gs(), g):
            for (a, b), (c2, d) in zip(c, c[1:] + c[:1]):
                if (b - y) * (d - y) < 0:
                    xs.append(a + (y - b) * (c2 - a) / (d - b))
        xs.sort()
        return xs

    # ---------------------------------------------------------------- the additions
    def build_all(self):
        self.greek()
        self.latin()
        self.scripts()
        self.fractions()
        self.punctuation()
        return self.added, self.mapped

    def tonos_glyph(self):
        """the Greek tonos: Pagella's acute turned 15 degrees towards upright (Greek tonos is steeper than the acute)"""
        if 'tonos' in self.glyf.glyphs:
            return 'tonos'
        x0, y0, x1, y1 = self.bounds('acute')
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        t = Transform().translate(cx, cy).rotate(math.radians(15)).translate(-cx, -cy)
        self.new_glyph('tonos', [('acute', t)], self.adv('acute'), 0x0384)
        return 'tonos'

    def greek(self):
        ton = self.tonos_glyph()
        tb = self.bounds(ton)
        tw = tb[2] - tb[0]
        # Pagella has no mark positioning for Greek, so accents are placed the way Pagella places them on
        # Latin letters: same height as in aacute / adieresis / Idieresis, centred on the letter's ink near its top
        acute_bottom = self.bounds('aacute')[3] - (self.bounds('acute')[3] - self.bounds('acute')[1])
        db = self.bounds('dieresis')
        dh = db[3] - db[1]
        die_bottom = self.bounds(self.g(0xEF))[3] - dh          # idieresis
        die_cap_bottom = self.bounds(self.g(0xCF))[3] - dh      # Idieresis

        def top_centre(bg, ytop):
            ys = [ytop - 40, ytop - 80, ytop - 120]
            cs = []
            for y in ys:
                xs = self.stem_center(bg, y)
                if xs:
                    cs.append(((xs[0] + xs[-1]) / 2) + (ytop - y) * self.slant)
            return sum(cs) / len(cs)

        def put(mark, mb, bg, bottom, xheight_top):
            cx = top_centre(bg, xheight_top) + (bottom - xheight_top) * self.slant
            return Transform(1, 0, 0, 1, round(cx - (mb[0] + mb[2]) / 2 - (mb[1] - 0) * 0), round(bottom - mb[1]))

        low = {0x03AC: 0x03B1, 0x03AD: 0x03B5, 0x03AE: 0x03B7, 0x03AF: 0x03B9, 0x03CC: 0x03BF,
               0x03CD: 0x03C5, 0x03CE: 0x03C9}
        for cp, base in low.items():
            bg = self.g(base)
            self.new_glyph(_uname(cp), [(bg, Transform()), (ton, put(ton, tb, bg, acute_bottom, self.xH))], self.adv(bg), cp)
        for cp, base in {0x03CA: 0x03B9, 0x03CB: 0x03C5}.items():
            bg = self.g(base)
            self.new_glyph(_uname(cp), [(bg, Transform()), ('dieresis', put('dieresis', db, bg, die_bottom, self.xH))],
                           self.adv(bg), cp)
        for cp, base in {0x03AA: 0x0399, 0x03AB: 0x03A5}.items():
            bg = self.g(base)
            self.new_glyph(_uname(cp), [(bg, Transform()), ('dieresis', put('dieresis', db, bg, die_cap_bottom, self.capH))],
                           self.adv(bg), cp)
        # dialytika with tonos: the tonos stands between the two dots, a little higher
        dcx = (db[0] + db[2]) / 2
        tdy = db[1] + 0.6 * dh - tb[1]
        self.new_glyph('dieresistonos', [('dieresis', Transform()),
                                         (ton, Transform(1, 0, 0, 1, round(dcx - (tb[0] + tb[2]) / 2 + (0.6 * dh) * self.slant), round(tdy)))],
                       self.adv('dieresis'), 0x0385)
        dtb = self.bounds('dieresistonos')
        for cp, base in {0x0390: 0x03B9, 0x03B0: 0x03C5}.items():
            bg = self.g(base)
            t = put('dieresistonos', (dtb[0], db[1], dtb[2], dtb[3]), bg, die_bottom, self.xH)
            self.new_glyph(_uname(cp), [(bg, Transform()), ('dieresistonos', t)], self.adv(bg), cp)
        # capitals: tonos to the left of the letter at cap height; the letter moves right to make room
        gap = 25
        ty1 = self.capH + 8
        for cp, base in {0x0386: 0x0391, 0x0388: 0x0395, 0x0389: 0x0397, 0x038A: 0x0399, 0x038C: 0x039F,
                         0x038E: 0x03A5, 0x038F: 0x03A9}.items():
            bg = self.g(base)
            tdy = ty1 - tb[3]
            tdx = 10 - tb[0] + (tdy + tb[1]) * self.slant * 0     # tonos left side bearing 10
            t_right = tb[2] + tdx
            le = self.left_edge(bg, tb[1] + tdy, ty1)
            shift = max(0, t_right + gap - le)
            self.new_glyph(_uname(cp), [(ton, Transform(1, 0, 0, 1, tdx, tdy)), (bg, Transform(1, 0, 0, 1, shift, 0))],
                           self.adv(bg) + shift, cp)
        # punctuation that has its own Greek code point: same glyph
        # Greek punctuation with its own code point: a copy of the Latin glyph, so it can take its own width
        for cp, src in ((0x037E, 0x003B), (0x0387, 0x00B7), (0x0374, 0x2032)):
            self.copy(cp, self.g(src))

    def latin(self):
        # kra: Pagella's small-capital k
        self.new_glyph('kgreenlandic', [('k.sc', Transform())], self.adv('k.sc'), 0x0138)
        # n preceded by apostrophe
        q = self.g(0x2019); n = self.g(0x006E)
        self.new_glyph('napostrophe', [(q, Transform()), (n, Transform(1, 0, 0, 1, self.adv(q) - 20, 0))],
                       self.adv(q) - 20 + self.adv(n), 0x0149)
        # T and t with stroke: a bar as thick as the hyphen, through the stem
        hb_ = self.bounds('hyphen'); th = hb_[3] - hb_[1]
        T = self.g(0x0054); Tb = self.bounds(T)
        y = round(self.capH * 0.47)
        xs = self.stem_center(T, y)
        cx = (xs[0] + xs[-1]) / 2
        half = (Tb[2] - Tb[0]) * 0.24
        sl = self.slant
        self.new_contours('Tbar', [(T, Transform())],
                          [_r(cx - half, y - th / 2, cx + half, y + th / 2)], self.adv(T), 0x0166)
        if self.is_italic:
            self._slant_last_rect('Tbar', y)
        t = self.g(0x0074); tb = self.bounds(t)
        y = round(self.xH * 0.52)
        xs = self.stem_center(t, y)
        cx = (xs[0] + xs[1]) / 2
        half = (xs[1] - xs[0]) / 2 + (tb[2] - tb[0]) * 0.22
        self.new_contours('tbar', [(t, Transform())], [_r(cx - half, y - th / 2, cx + half, y + th / 2)], self.adv(t), 0x0167)
        # spacing modifier letters that match existing glyphs
        for cp, src in ((0x02B9, 0x2032), (0x02BA, 0x2033), (0x02C9, 0x00AF)):
            self.copy(cp, self.g(src))

    def _slant_last_rect(self, name, ycenter):
        """shear the bar we just added so it follows the italic angle (only the last contour)"""
        gl = self.glyf[name]
        start = gl.endPtsOfContours[-2] + 1 if len(gl.endPtsOfContours) > 1 else 0
        for i in range(start, len(gl.coordinates)):
            x, y = gl.coordinates[i]
            gl.coordinates[i] = (round(x + (y - ycenter) * self.slant), y)
        gl.recalcBounds(self.glyf)

    def script_t(self, sup=True):
        base = self.supbase if sup else -0.17 * 1000
        return Transform(SUP_SX, 0, SUP_SY * self.slant - SUP_SX * self.slant, SUP_SY, base * self.slant, base) if self.is_italic \
            else Transform(SUP_SX, 0, 0, SUP_SY, 0, base)

    def scripted(self, name, src, sup, cp, adv=None, center_on=None):
        t = self.script_t(sup)
        sb = self.bounds(src)
        if center_on is not None:
            # vertical centring for + - = ( ): centre of the scaled glyph on the centre of the scaled figure
            fy = (self.bounds('zero')[1] + self.bounds('zero')[3]) / 2
            dy = (fy - (sb[1] + sb[3]) / 2) * SUP_SY
            t = Transform(1, 0, 0, 1, dy * self.slant, dy).transform(t) if False else t.translate(0, 0)
            t = Transform(t[0], t[1], t[2], t[3], t[4] + dy * self.slant, t[5] + dy)
        w = adv if adv is not None else round(self.adv(src) * SUP_SX + 40)
        # centre the scaled outline in its advance
        tmp = [(x * t[0] + y * t[2] + t[4]) for x, y in [(sb[0], sb[1]), (sb[2], sb[3]), (sb[0], sb[3]), (sb[2], sb[1])]]
        x0, x1 = min(tmp), max(tmp)
        dx = (w - (x1 - x0)) / 2 - x0
        t = Transform(t[0], t[1], t[2], t[3], t[4] + dx, t[5])
        return self.new_glyph(name, [(src, t)], w, cp)

    def scripts(self):
        names = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
        sw = self.adv('one.superior')
        supcp = {0: 0x2070, 4: 0x2074, 5: 0x2075, 6: 0x2076, 7: 0x2077, 8: 0x2078, 9: 0x2079}
        for i, cp in supcp.items():
            self.scripted(names[i] + '.superior', names[i], True, cp, sw)
        for i in range(10):
            self.scripted(names[i] + '.inferior', names[i], False, 0x2080 + i, sw)
        for src, sup_cp, sub_cp in [('plus', 0x207A, 0x208A), ('minus', 0x207B, 0x208B), ('equal', 0x207C, 0x208C),
                                    ('parenleft', 0x207D, 0x208D), ('parenright', 0x207E, 0x208E)]:
            g = self.g({'plus': 0x2B, 'minus': 0x2212, 'equal': 0x3D, 'parenleft': 0x28, 'parenright': 0x29}[src])
            self.scripted(src + '.superior', g, True, sup_cp, center_on=True)
            self.scripted(src + '.inferior', g, False, sub_cp, center_on=True)
        for ch, cp in zip('nabdegkmoptuv', [0x207F, 0x1D43, 0x1D47, 0x1D48, 0x1D49, 0x1D4D, 0x1D4F, 0x1D50, 0x1D52,
                                             0x1D56, 0x1D57, 0x1D58, 0x1D5B]):
            self.scripted(ch + '.mod', self.g(ord(ch)), True, cp)

    def fractions(self):
        """vulgar fractions laid out like Pagella's own one half: superior numerator, fraction bar, figure-height
        denominator built from the superior figure moved down to the baseline"""
        names = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
        # measure Pagella's one half
        half = self.g(0x00BD)
        W = self.adv(half)
        fr = 'fraction'
        frb = self.bounds(fr)
        sup = lambda d: names[d] + '.superior'
        drop = -self.supbase - 3
        fx = (W - (frb[2] + frb[0])) / 2

        def frac(cp, num, den):
            parts = []
            nb = self.bounds(sup(num))
            parts.append((sup(num), Transform(1, 0, 0, 1, fx + frb[0] + 60 - nb[2] + (self.capH * 0.62) * self.slant * 0, 0)))
            parts.append((fr, Transform(1, 0, 0, 1, fx, 0)))
            db = self.bounds(sup(den))
            parts.append((sup(den), Transform(1, 0, 0, 1, fx + frb[2] - 60 - db[0] + drop * self.slant, drop)))
            self.new_glyph(_uname(cp), parts, W, cp)

        for cp, (a, b) in {0x2153: (1, 3), 0x2154: (2, 3), 0x2155: (1, 5), 0x2156: (2, 5), 0x2157: (3, 5),
                           0x2158: (4, 5), 0x2159: (1, 6), 0x215A: (5, 6), 0x215B: (1, 8), 0x215C: (3, 8),
                           0x215D: (5, 8), 0x215E: (7, 8)}.items():
            frac(cp, a, b)
        # fraction numerator one: 1 over a bar with nothing beneath
        nb = self.bounds(sup(1))
        self.new_glyph('uni215F', [(sup(1), Transform(1, 0, 0, 1, fx + frb[0] + 60 - nb[2], 0)),
                                   (fr, Transform(1, 0, 0, 1, fx, 0))], W, 0x215F)
        # care of: superior c over subscript-height o
        c, o = self.g(ord('c')), self.g(ord('o'))
        cs = self.scripted('c.superior', c, True, None)
        osub = self.scripted('o.lowered', o, True, None)
        cb, ob = self.bounds(cs), self.bounds(osub)
        self.new_glyph('careof', [(cs, Transform(1, 0, 0, 1, fx + frb[0] + 70 - cb[2], 0)), (fr, Transform(1, 0, 0, 1, fx, 0)),
                                  (osub, Transform(1, 0, 0, 1, fx + frb[2] - 70 - ob[0] + drop * self.slant, drop))], W, 0x2105)

    def punctuation(self):
        ex = self.g(0x21)
        self.new_glyph('exclamdbl', [(ex, Transform()), (ex, Transform(1, 0, 0, 1, self.adv(ex) - 30, 0))],
                       2 * self.adv(ex) - 30, 0x203C)
        p = self.g(0x2E); el = self.g(0x2026)
        # two dot leader: the first two dots of Pagella's ellipsis spacing
        pitch = (self.adv(el)) / 3
        self.new_glyph('twodotenleader', [(p, Transform()), (p, Transform(1, 0, 0, 1, pitch, 0))], pitch + self.adv(p), 0x2025)
        # overline: a rule at the height of Pagella's combining overline, as wide as its advance
        ob = self.bounds('overlinecmb')
        w = self.adv(self.g(0x5F))
        self.new_contours('overline', [], [_r(0, ob[1], w, ob[3])], w, 0x203E)
        if self.is_italic:
            self._slant_last_rect('overline', (ob[1] + ob[3]) / 2)
        # single high-reversed-9 quotation mark: the right single quote mirrored
        # (in the italics it is sheared back afterwards so it keeps the italic slant)
        q = self.g(0x2019); qb = self.bounds(q)
        k = 2 * self.slant
        pts = [p for c in _polylines(self.gs(), q) for p in c]
        dx = qb[0] - min(-x + k * y for x, y in pts)
        self.new_glyph('quotereversed', [(q, Transform(-1, 0, k, 1, dx, 0))], self.adv(q), 0x201B)
        # rupee sign Rs and French franc F with stroke
        R, s = self.g(ord('R')), self.g(ord('s'))
        self.new_glyph('rupee', [(R, Transform()), (s, Transform(1, 0, 0, 1, self.adv(R) - 10, 0))],
                       self.adv(R) - 10 + self.adv(s), 0x20A8)
        F = self.g(ord('F')); Fb = self.bounds(F)
        hb_ = self.bounds('hyphen'); th = hb_[3] - hb_[1]
        y = round(self.capH * 0.22)
        xs = self.stem_center(F, y)
        self.new_contours('franc', [(F, Transform())], [_r(xs[0] - 90, y - th / 2, xs[1] + 90, y + th / 2)], self.adv(F), 0x20A3)
        if self.is_italic:
            self._slant_last_rect('franc', y)


def _r(x0, y0, x1, y1):
    return (round(x0), round(y0), round(x1), round(y1))


def _uname(cp):
    return 'uni%04X' % cp


def _polylines(gs, g):
    class P(BasePen):
        def __init__(s, gs):
            super().__init__(gs); s.c = []

        def _moveTo(s, p): s.c.append([p])

        def _lineTo(s, p): s.c[-1].append(p)

        def _curveToOne(s, a, b, c):
            p0 = s.c[-1][-1]
            for i in range(1, 9):
                t = i / 8; m = 1 - t
                s.c[-1].append((m ** 3 * p0[0] + 3 * m * m * t * a[0] + 3 * m * t * t * b[0] + t ** 3 * c[0],
                                m ** 3 * p0[1] + 3 * m * m * t * a[1] + 3 * m * t * t * b[1] + t ** 3 * c[1]))

        def _qCurveToOne(s, a, c):
            p0 = s.c[-1][-1]
            for i in range(1, 9):
                t = i / 8; m = 1 - t
                s.c[-1].append((m * m * p0[0] + 2 * m * t * a[0] + t * t * c[0], m * m * p0[1] + 2 * m * t * a[1] + t * t * c[1]))

        def _closePath(s): pass
    p = P(gs); gs[g].draw(p)
    return p.c
