"""Characters Sitka has and Source Serif 4 lacks, added to Silicon as composite glyphs built from Source Serif 4's own
letters, accents and signs (nothing is drawn new). Each composite is worked out separately at every master of the
variable font, so the accents stay centred at every weight and optical size.

compute(font) -> list of (glyph name, code point, components, advance) for one static font (one master), where each
component is (glyph, x, y, scale)."""
import math
from fontTools.pens.boundsPen import BoundsPen
import shapes as S


class Kit:
    def __init__(self, f):
        self.f = f
        self.gs = f.getGlyphSet()
        self.cm = f.getBestCmap()
        self.glyf = f['glyf']
        self.hm = f['hmtx'].metrics
        self.slant = math.tan(math.radians(-f['post'].italicAngle))
        self._b = {}

    def g(self, cp):
        return self.cm[cp]

    def bounds(self, g):
        if g not in self._b:
            bp = BoundsPen(self.gs); self.gs[g].draw(bp); self._b[g] = bp.bounds
        return self._b[g]

    def cx(self, g):
        b = self.bounds(g); return (b[0] + b[2]) / 2

    def cy(self, g):
        b = self.bounds(g); return (b[1] + b[3]) / 2

    def adv(self, g):
        return self.hm[g][0]

    def comps(self, g):
        return [(c.glyphName, c.x, c.y) for c in self.glyf[g].components]

    def band(self, g, y0, y1):
        """horizontal extent of the glyph's ink between two heights"""
        p = S.inter(S.from_glyph(self.gs, g), S.rect(-5000, y0, 5000, y1))
        b = p.bounds
        return b[0], b[2]


def compute(f):
    k = Kit(f); g = k.g
    out = []
    cap = k.bounds(g(ord('H')))[3]
    xh = k.bounds(g(ord('x')))[3]

    def swap_accent(name, cp, ref_cp, new_acc):
        """ref composite (base + accent): same base, accent swapped, centred where the old one was"""
        (base, bx, by), (acc, ax, ay) = k.comps(g(ref_cp))
        x = ax + k.cx(acc) - k.cx(new_acc)
        out.append((name, cp, [(base, bx, by, 1), (new_acc, round(x), ay, 1)], k.adv(g(ref_cp))))

    def swap_base(name, cp, ref_cp, new_base):
        """ref composite (base + accent): accent kept, base swapped, accent moved by the difference of ink centres"""
        (base, bx, by), (acc, ax, ay) = k.comps(g(ref_cp))
        x = ax + k.cx(new_base) - k.cx(base)
        out.append((name, cp, [(new_base, 0, 0, 1), (acc, round(x), ay, 1)], k.adv(new_base)))

    # I and i with breve: the breve of E-breve / e-breve over the I / dotless i, where the tilde of I-tilde sits
    cap_breve = k.comps(g(0x114))[1][0]
    swap_accent('Ibreve', 0x12C, 0x128, cap_breve)
    swap_accent('ibreve', 0x12D, 0x129, k.comps(g(0x115))[1][0])

    # A and a with ring and acute: the acute of A-acute / a-acute lifted above the ring by the ring's height
    for name, cp, ring_cp, acute_cp in (('Aringacute', 0x1FA, 0xC5, 0xC1), ('aringacute', 0x1FB, 0xE5, 0xE1)):
        (base, _, _), (ring, rx, ry) = k.comps(g(ring_cp))
        acute, ax0, ay0 = k.comps(g(acute_cp))[1]
        air = 16 if name[0].isupper() else 40   # less on the capital, so it stays inside the win ascent
        dy = k.bounds(ring)[3] - k.bounds(base)[3] + air
        x = rx + k.cx(ring) - k.cx(acute) + dy * k.slant
        out.append((name, cp, [(base, 0, 0, 1), (ring, rx, ry, 1), (acute, round(x), round(ay0 + dy), 1)],
                    k.adv(base)))

    # AE, ae, O slash and o slash with acute: the acute of A-acute, a-acute, O-acute, o-acute over the new base
    swap_base('AEacute', 0x1FC, 0xC1, g(0xC6))
    swap_base('aeacute', 0x1FD, 0xE1, g(0xE6))
    swap_base('Oslashacute', 0x1FE, 0xD3, g(0xD8))
    swap_base('oslashacute', 0x1FF, 0xF3, g(0xF8))

    # IJ and ij ligatures: the two letters side by side
    for name, cp, a, b in (('IJ', 0x132, ord('I'), ord('J')), ('ij', 0x133, ord('i'), ord('j'))):
        A, B = g(a), g(b)
        out.append((name, cp, [(A, 0, 0, 1), (B, k.adv(A), 0, 1)], k.adv(A) + k.adv(B)))

    # T and t with stroke: the hyphen, shortened, across the stem
    hy = g(ord('-'))
    hb = k.bounds(hy); hw = hb[2] - hb[0]
    for name, cp, base, y, frac in (('Tbar', 0x166, g(ord('T')), cap * 0.5, 0.62), ('tbar', 0x167, g(ord('t')), xh * 0.42, 0.95)):
        s0, s1 = k.band(base, y - 4, y + 4)
        stem = (s0 + s1) / 2
        bw = k.bounds(base)
        L = (bw[2] - bw[0]) * frac if name == 'Tbar' else (s1 - s0) * 2.6
        sx = L / hw
        dy = y - k.cy(hy)
        x = stem - sx * k.cx(hy)
        out.append((name, cp, [(base, 0, 0, 1), (hy, round(x), round(dy), (sx, 1))], k.adv(base)))

    # interrobang: the exclamation mark over the question mark, the two dots on top of each other
    q, e = g(ord('?')), g(ord('!'))
    qd = k.band(q, 0, cap * 0.12); ed = k.band(e, 0, cap * 0.12)
    x = (qd[0] + qd[1]) / 2 - (ed[0] + ed[1]) / 2
    out.append(('interrobang', 0x203D, [(q, 0, 0, 1), (e, round(x), 0, 1)], k.adv(q)))

    # superior and inferior plus, minus and equals: the signs scaled to the superior figures' size
    z, zs, zi = g(ord('0')), g(0x2070), g(0x2080)
    s = (k.bounds(zs)[3] - k.bounds(zs)[1]) / (k.bounds(z)[3] - k.bounds(z)[1])
    r = k.adv(zs) / k.adv(z)
    plus, minus = g(ord('+')), g(0x2212)
    eq = k.comps(g(ord('=')))      # two minus signs
    for pos, fig in (('superior', zs), ('inferior', zi)):
        for nm, cp0, src in (('plus', 0x207A, plus), ('minus', 0x207B, minus), ('equal', 0x207C, None)):
            cp = cp0 + (0x10 if pos == 'inferior' else 0)
            ref = src or minus
            adv = round(k.adv(ref if src else g(ord('='))) * r)
            if src:
                y = k.cy(fig) - s * k.cy(src)
                x = (adv - s * (k.bounds(src)[2] - k.bounds(src)[0])) / 2 - s * k.bounds(src)[0] + (k.cy(fig) - 300) * k.slant * 0
                parts = [(src, round(x), round(y), s)]
            else:
                ecy = sum(c[2] for c in eq) / 2 + k.cy(minus)
                x = (adv - s * (k.bounds(minus)[2] - k.bounds(minus)[0])) / 2 - s * k.bounds(minus)[0]
                y0 = k.cy(fig) - s * ecy
                parts = [(c[0], round(x + s * c[1]), round(y0 + s * c[2]), s) for c in eq]
            out.append((f'{nm}{pos}', cp, parts, adv))
    return out
