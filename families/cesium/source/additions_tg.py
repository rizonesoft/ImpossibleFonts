"""Additions for Boron (TeX Gyre Bonum) and Cerium (TeX Gyre Schola): characters Bookman Old Style and Century
Schoolbook have that the TeX Gyre fonts lack, built from the font's own outlines. Works on the TrueType font at
1000 units per em, before respacing.

Reuses Platinum's Builder (monotonic Greek, superscripts, subscripts, fractions, kra, n-apostrophe, T/t with stroke,
double exclamation, two-dot leader, reversed quote, rupee, franc) and adds what Bonum and Schola lack beyond what
Pagella lacked: primes, the horizontal bar, double low line, peseta, increment, n-ary product, bullet operator,
identical to, reversed not, double arrows and the overline (Pagella had a combining overline to measure; these
fonts do not)."""
import math
from fontTools.misc.transform import Transform
from additions import Builder, _r, _uname
import shapes as S


class TGBuilder(Builder):
    def build_all(self):
        self.primes()
        self.greek()
        self.latin()
        self.scripts()
        self.fractions()
        self.punctuation()
        self.extras()
        return self.added, self.mapped

    # ------------------------------------------------------------------ helpers
    def put_path(self, name, path, adv, cp=None):
        gl = S.to_glyph(path, self.gs())
        self._store(name, gl, adv, cp)
        return name

    def path(self, g, t=(1, 0, 0, 1, 0, 0)):
        return S.from_glyph(self.gs(), g, t)

    def rule_thickness(self):
        hb_ = self.bounds('hyphen')
        return hb_[3] - hb_[1]

    # ------------------------------------------------------------------ new parts
    def primes(self):
        """prime and double prime: the straight quote, leant forward 18 degrees from its foot (as primes are)"""
        q = self.g(0x27)
        qb = self.bounds(q)
        k = math.tan(math.radians(18))
        t = (1, 0, k, 1, -k * qb[1], 0)
        p1 = self.path(q, t)
        b = p1.bounds
        w = self.adv(q)
        self.put_path('minute', S.transform(p1, 1, 0, 0, 1, (w - (b[2] - b[0])) / 2 - b[0], 0), w, 0x2032)
        gap = (b[2] - b[0]) * 0.45
        two = S.union(S.transform(p1, 1, 0, 0, 1, -b[0], 0), S.transform(p1, 1, 0, 0, 1, -b[0] + (b[2] - b[0]) + gap, 0))
        tb = two.bounds
        w2 = round((tb[2] - tb[0]) + (w - (b[2] - b[0])))
        self.put_path('second', S.transform(two, 1, 0, 0, 1, (w2 - (tb[2] - tb[0])) / 2, 0), w2, 0x2033)

    def punctuation(self):
        """Platinum's punctuation, with the overline measured from the macron instead of a combining overline"""
        if 'overlinecmb' in self.glyf.glyphs:   # TeX Gyre Adventor has its own combining overline to measure
            return super().punctuation()
        mb = self.bounds(self.g(0xAF))
        th = self.rule_thickness() * 0.8
        top = self.capH + (mb[3] - self.xH) * 0.35 + th
        w = self.adv(self.g(0x5F))
        self.new_contours('overlinecmb', [], [_r(0, top - th, w, top)], 0)   # a measuring rule, removed below
        super().punctuation()
        # the measuring glyph is not mapped; drop it so it does not ship
        self.f.setGlyphOrder([g for g in self.f.getGlyphOrder() if g != 'overlinecmb'])
        del self.glyf.glyphs['overlinecmb']; del self.hm.metrics['overlinecmb']
        self.added.remove('overlinecmb')
        if 'GDEF' in self.f:
            self.f['GDEF'].table.GlyphClassDef.classDefs.pop('overlinecmb', None)
        self.glyf.glyphOrder = self.f.getGlyphOrder()

    def extras(self):
        g = self.g
        # horizontal bar: the em dash
        self.copy(0x2015, g(0x2014))
        # double low line: the underscore twice
        u = g(0x5F); ub = self.bounds(u); th = ub[3] - ub[1]
        self.new_glyph('underscoredbl', [(u, Transform()), (u, Transform(1, 0, 0, 1, 0, -th * 1.9))], self.adv(u), 0x2017)
        # peseta: P followed by a smaller t and s, as in Bookman's own design convention for Pts
        Pg, t, s = g(ord('P')), g(ord('t')), g(ord('s'))
        x = self.adv(Pg) - 15
        self.new_glyph('peseta', [(Pg, Transform()), (t, Transform(1, 0, 0, 1, x, 0)),
                                  (s, Transform(1, 0, 0, 1, x + self.adv(t) - 10, 0))],
                       x + self.adv(t) - 10 + self.adv(s), 0x20A7)
        # increment and n-ary product: the Greek capitals Delta and Pi, as in many text fonts
        self.copy(0x2206, g(0x0394))
        self.copy(0x220F, g(0x03A0))
        # division slash: TeX Gyre maps it to a zero-width fraction slash meant for building fractions, so it
        # overprints the next character when typed; it gets a spacing copy of the fraction slash instead
        if self.adv(g(0x2215)) == 0:
            frac = g(0x2044)
            for t in self.f['cmap'].tables:
                t.cmap.pop(0x2215, None)
            self.cmap.pop(0x2215, None)
            self.new_glyph('uni2215', [(frac, Transform())], self.adv(frac), 0x2215)
        # bullet operator: the middle dot
        self.copy(0x2219, g(0xB7))
        # identical to: three of the equal sign's bars
        eq = self.path(g(0x3D)); eb = eq.bounds
        # the two bars of "=": find their thickness from the outline's horizontal slices
        h = eb[3] - eb[1]
        bar = h * 0.30
        gap = (h - 2 * bar)
        mid = (eb[1] + eb[3]) / 2
        step = bar + gap * 0.62
        r = [S.rect(eb[0], mid + k * step - bar / 2, eb[2], mid + k * step + bar / 2) for k in (-1, 0, 1)]
        self.put_path('equivalence', S.union(*r), self.adv(g(0x3D)), 0x2261)
        # reversed not sign: the not sign mirrored
        n = g(0xAC); nb = self.bounds(n)
        self.new_glyph('revlogicalnot', [(n, Transform(-1, 0, 0, 1, nb[0] + nb[2], 0))], self.adv(n), 0x2310)
        # left right arrow, up down arrow, up down arrow with base: the font's own arrows joined
        L, R, U, D = g(0x2190), g(0x2192), g(0x2191), g(0x2193)
        lb, rb = self.bounds(L), self.bounds(R)
        # same length as the single arrows: the left arrow's head and shaft joined to the right arrow's head
        span = (rb[2] - rb[0])
        both = S.union(self.path(L, (1, 0, 0, 1, -lb[0], 0)), self.path(R, (1, 0, 0, 1, span - rb[2], 0)))
        bb = both.bounds; w = round(span + 2 * lb[0])
        self.put_path('arrowboth', S.transform(both, 1, 0, 0, 1, (w - (bb[2] - bb[0])) / 2 - bb[0], 0), w, 0x2194)
        ub_, db_ = self.bounds(U), self.bounds(D)
        hgt = (ub_[3] - ub_[1]) * 1.3
        vert = S.union(self.path(U, (1, 0, 0, 1, 0, -ub_[1] + db_[1] + hgt - (ub_[3] - ub_[1]))), self.path(D))
        vb = vert.bounds
        # centre it on the arrows' own vertical middle
        cy = (ub_[1] + ub_[3]) / 2
        vert = S.transform(vert, 1, 0, 0, 1, 0, cy - (vb[1] + vb[3]) / 2)
        self.put_path('arrowupdn', vert, self.adv(U), 0x2195)
        vb = vert.bounds
        th = self.rule_thickness() * 0.7
        cx = (vb[0] + vb[2]) / 2; half = (vb[2] - vb[0]) * 0.42
        base = S.union(S.transform(vert, 1, 0, 0, 1, 0, th * 1.6), S.rect(cx - half, vb[1] - th * 0.2, cx + half, vb[1] + th * 0.8))
        self.put_path('arrowupdnbse', base, self.adv(U), 0x21A8)
