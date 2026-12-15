"""Cyrillic for Cesium: the 94 Cyrillic letters Century Gothic has, drawn new from TeX Gyre Adventor's own outlines
(Latin, small caps, Greek, figures and accents), moved, mirrored, cut or joined with straight strokes measured from the
font's own stems. Nothing here comes from URW Gothic's or any other font's Cyrillic, or from any Microsoft font.

Lowercase Cyrillic follows Century Gothic and Avant Garde: most of it is small-cap shaped. Adventor's small caps sit
exactly at its x-height, so they serve directly. Works on the TrueType font at 1000 units per em, before respacing;
respacing then fits every letter to Century Gothic's widths.

Italic styles are obliques: every outline is taken upright (unslanted), built, and slanted back, so mirrored shapes
lean the right way."""
import math
from fontTools.pens.boundsPen import BoundsPen
import shapes as S


def _unslant(k):
    return (1, 0, -k, 1, 0, 0)


class Cyr:
    def __init__(self, b, widths=None, ref_upm=2048):
        self.b = b
        u = b.f['head'].unitsPerEm
        self.T = {cp: w * u / ref_upm for cp, w in (widths or {}).items()}
        f = b.f
        self.f = f
        self.k = math.tan(math.radians(-f['post'].italicAngle))
        self.gs = f.getGlyphSet()
        self.cm = f.getBestCmap()
        self.capH = self.bb('H')[3]
        self.xH = self.bb('x')[3]
        # stems and bars, measured upright
        hs = self.slice_x(self.up('H'), self.capH * 0.25)
        self.SV = hs[0][1] - hs[0][0]
        hb = self.slice_y(self.up('H'), (hs[0][1] + hs[1][0]) / 2)
        self.SH = max(b_ - a for a, b_ in hb)
        ss = self.slice_x(self.up('h.sc'), self.xH * 0.2)
        self.sv = ss[0][1] - ss[0][0]
        sb_ = self.slice_y(self.up('h.sc'), (ss[0][1] + ss[1][0]) / 2)
        self.sh = max(b_ - a for a, b_ in sb_)
        self.sbS = self.up('H').bounds[0]
        self.sbO = self.up('O').bounds[0]
        self.sbD = self.up('V').bounds[0]
        self.tail = round(self.capH * 0.19)
        self.made = []

    # ------------------------------------------------------------- helpers
    def bb(self, g):
        p = BoundsPen(self.gs); self.gs[g].draw(p); return p.bounds

    def up(self, g):
        """outline of glyph g, upright"""
        return S.from_glyph(self.gs, g, _unslant(self.k))

    def glyph(self, cp):
        return self.cm[cp]

    def slice_x(self, p, y):
        """ink intervals along the horizontal line at height y"""
        q = S.inter(p, S.rect(-3000, y - 0.5, 5000, y + 0.5))
        iv = sorted((c.bounds[0], c.bounds[2]) for c in q.contours)
        return _merge(iv)

    def slice_y(self, p, x):
        q = S.inter(p, S.rect(x - 0.5, -3000, x + 0.5, 3000))
        iv = sorted((c.bounds[1], c.bounds[3]) for c in q.contours)
        return _merge(iv)

    @staticmethod
    def mv(p, dx=0, dy=0):
        return S.transform(p, 1, 0, 0, 1, dx, dy)

    @staticmethod
    def mirror(p):
        b = p.bounds
        return S.transform(p, -1, 0, 0, 1, b[0] + b[2], 0)

    @staticmethod
    def flipv(p, h):
        return S.transform(p, 1, 0, 0, -1, 0, h)

    @staticmethod
    def scalex(p, s, dx):
        """narrow by s and give vertical and diagonal strokes their thickness back (dx = width lost)"""
        q = S.transform(p, s, 0, 0, 1, 0, 0)
        return S.union(q, S.transform(q, 1, 0, 0, 1, dx, 0)) if dx > 0 else q

    def accent(self, accented, base):
        """the accent of a precomposed Latin letter, with its offset from the base's centre"""
        a = S.diff(self.up(accented), self.up(base))
        # drop specks left by rounding
        keep = [c for c in a.contours if (c.bounds[2] - c.bounds[0]) > 8 and (c.bounds[3] - c.bounds[1]) > 8]
        a = S.union(*keep)
        bb = self.up(base).bounds
        return self.mv(a, -(bb[0] + bb[2]) / 2, 0)

    def target_ink(self, cp, ls, rs):
        t = self.T.get(cp)
        return None if t is None else t - ls - rs

    def put(self, cp, p, ls, rs, name=None, fit=None):
        """store upright outline p with side bearings ls, rs, slanted back for the italics.
        fit=stroke: narrow or widen the shape to Century Gothic's width for this letter, keeping its vertical and
        diagonal strokes at their own thickness (stroke is the stem width to keep)"""
        p = self.fitp(cp, p, ls, rs, fit)
        b = p.bounds
        p = self.mv(p, ls - b[0], 0)
        adv = (b[2] - b[0]) + ls + rs
        if self.k:
            p = S.transform(p, 1, 0, self.k, 1, 0, 0)
        name = name or 'uni%04X' % cp
        self.b.put_path(name, p, adv, cp)
        self.made.append(name)

    def fitp(self, cp, p, ls, rs, fit):
        b = p.bounds
        ink = self.target_ink(cp, ls, rs)
        if fit and ink:
            s = max(0.82, min(1.3, ink / (b[2] - b[0])))
            if abs(s - 1) > 0.01:
                q = S.transform(self.mv(p, -b[0], 0), s, 0, 0, 1, 0, 0)
                dlt = (s - 1) * fit
                if dlt > 0:
                    q = self.mv(S.inter(q, self.mv(q, dlt, 0)), -dlt, 0)
                else:
                    q = S.union(q, self.mv(q, -dlt, 0))
                p = q
        return p

    def copy(self, cp, src):
        self.b.copy(cp, src)
        self.made.append('uni%04X' % cp)

    def with_accent(self, cp, base_p, acc, ls, rs, fit=None):
        base_p = self.fitp(cp, base_p, ls, rs, fit)
        bb = base_p.bounds
        self.put(cp, S.union(base_p, self.mv(acc, (bb[0] + bb[2]) / 2, 0)), ls, rs)

    # ------------------------------------------------------------- shared shapes
    def soft_sign(self, src, h):
        """Ь: P (or P small cap) turned upside down, so the bowl sits on the baseline"""
        return self.flipv(self.up(src), h)

    def stems(self, xs, top, w, bottom=0):
        return [S.rect(x, bottom, x + w, top) for x in xs]

    def bowl_of(self, sign, w):
        """the bowl of a soft sign, without its stem; attach x is the stem's right edge"""
        b = sign.bounds
        return S.diff(sign, S.rect(b[0] - 50, -500, b[0] + w - 1, 2000)), b[0] + w

    def leg_stem(self, top, w, hw, run):
        """the left half of an Avant Garde Л: a diagonal leg up to a straight stem (as in Љ)"""
        x0 = 0
        leg = S.poly([(x0, 0), (x0 + hw, 0), (x0 + run + hw, top), (x0 + run, top)])
        st = S.rect(x0 + run, 0, x0 + run + w, top)
        return S.union(leg, st), x0 + run + w

    def diag_hw(self, g, y):
        iv = self.slice_x(self.up(g), y)
        return iv[0][1] - iv[0][0]

    def comb(self, cp, n, tail, ls, rs, w, top, bar, d0, topbar=False):
        """n straight stems on a bar (Ш, Ц, Щ, Џ, П and their lowercase); the gaps are set so the letter takes
        Century Gothic's width with these side bearings"""
        ext = w * 0.55 if tail == 'right' else 0
        ink = self.target_ink(cp, ls, rs)
        d = (ink - n * w - ext) / (n - 1) if ink else d0
        d = max(d0 * 0.75, min(d0 * 1.5, d))
        xs = [i * (d + w) for i in range(n)]
        right = xs[-1] + w
        yb = (top - bar, top) if topbar else (0, bar)
        parts = self.stems(xs, top, w) + [S.rect(0, yb[0], right, yb[1])]
        if tail == 'right':
            parts += [S.rect(right - 1, 0, right + ext, bar), S.rect(right + ext - w * 0.9, -self.tail, right + ext, bar)]
        elif tail == 'mid':
            parts += [S.rect(right / 2 - w / 2, -self.tail, right / 2 + w / 2, bar)]
        self.put(cp, S.union(*parts), ls, rs)

    def fill(self, cp, ls, rs, fixed, d0, lo, hi):
        """the one free length of a letter (a gap or a bar) that gives it Century Gothic's width"""
        ink = self.target_ink(cp, ls, rs)
        d = ink - fixed if ink else d0
        return max(lo, min(hi, d))

    # ------------------------------------------------------------- build
    def build(self):
        cap, x = self.capH, self.xH
        SV, SH, sv, sh = self.SV, self.SH, self.sv, self.sh
        S_, O_, D_ = self.sbS, self.sbO, self.sbD
        g = self.glyph
        # ---- letters that look like Latin or Greek ones
        same = {0x410: 'A', 0x412: 'B', 0x415: 'E', 0x41A: 'K', 0x41C: 'M', 0x41D: 'H', 0x41E: 'O', 0x420: 'P',
                0x421: 'C', 0x422: 'T', 0x425: 'X', 0x405: 'S', 0x406: 'I', 0x408: 'J',
                0x430: 'a', 0x435: 'e', 0x43E: 'o', 0x440: 'p', 0x441: 'c', 0x443: 'y', 0x445: 'x',
                0x455: 's', 0x456: 'i', 0x458: 'j'}
        for cp, ch in same.items():
            self.copy(cp, g(ord(ch)))
        self.copy(0x401, g(0xCB))      # Ё = Ë
        self.copy(0x407, g(0xCF))      # Ї = Ï
        self.copy(0x451, g(0xEB))      # ё = ë
        self.copy(0x457, g(0xEF))      # ї = ï
        self.copy(0x413, g(0x393))     # Г = Gamma
        self.copy(0x424, g(0x3A6))     # Ф = Phi
        self.copy(0x41B, g(0x39B))     # Л = Lambda, as in Avant Garde and Century Gothic
        self.copy(0x45B, g(0x127))     # ћ = h with stroke
        self.copy(0x43A, 'k.sc')       # к = small-cap K

        acute = self.accent(g(0xC9), g(ord('E')))
        breve = self.accent(g(0x114), g(ord('E')))
        acute_l = self.accent(g(0xE9), g(ord('e')))
        breve_l = self.accent(g(0x115), g(ord('e')))

        # ---- capitals
        Gm = self.up(g(0x393)); gb = Gm.bounds
        up = S.rect(gb[2] - SV, gb[3] - 1, gb[2], gb[3] + round(cap * 0.2))
        self.put(0x490, S.union(Gm, up), S_, self.bb(g(0x393))[0] * 0 + 20)                  # Ґ
        self.with_accent(0x403, Gm, acute, S_, 20)                                            # Ѓ
        self.with_accent(0x40C, self.up(g(ord('K'))), acute, S_, D_)                          # Ќ
        I_ = self.mirror(self.up(g(ord('N'))))
        self.put(0x418, I_, S_, S_)                                                           # И
        self.with_accent(0x419, I_, breve, S_, S_)                                            # Й
        self.put(0x42F, self.mirror(self.up(g(ord('R')))), D_, S_)                            # Я
        C = self.up(g(ord('C'))); cb = C.bounds; cw = cb[2] - cb[0]
        midC = (cb[1] + cb[3]) / 2
        E3 = self.mirror(C)
        self.put(0x42D, S.union(E3, S.rect(cb[0] + cw * 0.30, midC - SH / 2, cb[2] - SV * 0.5, midC + SH / 2)), O_ * 0.6, O_)  # Э
        self.put(0x404, S.union(C, S.rect(cb[0] + SV * 0.5, midC - SH / 2, cb[0] + cw * 0.70, midC + SH / 2)), O_, O_ * 0.6)   # Є
        self.put(0x417, self.up(g(ord('3'))), O_ * 0.6, O_)                                   # З
        # У: Adventor's y, drawn at capital height
        V = self.up(g(ord('V'))); vb = V.bounds
        hw = self.diag_hw(g(ord('V')), cap * 0.6)
        run = ((vb[2] - vb[0]) / 2 - hw / 2) / cap        # horizontal run per unit height of V's arms
        ym = cap * 0.30
        L = 0
        Rr = L + 2 * (cap - ym) * run + 2 * hw - hw
        left = S.poly([(L, cap), (L + hw, cap), (L + hw + (cap - ym) * run, ym), (L + (cap - ym) * run, ym)])
        xb = Rr - cap * run
        right = S.poly([(Rr, cap), (Rr + hw, cap), (xb + hw, 0), (xb, 0)])
        U_ = S.union(left, right)
        U_ = S.inter(U_, S.rect(-500, 0, 3000, cap))
        self.put(0x423, U_, D_, D_)                                                           # У
        self.with_accent(0x40E, U_, breve, D_, D_)                                            # Ў
        # Ж: K's arms on both sides of one stem
        K = self.up(g(ord('K'))); kb = K.bounds
        kst = self.slice_x(K, cap * 0.95)[0]
        arms = S.diff(K, S.rect(kb[0] - 50, -500, kst[1] - 2, 2000))
        arms = self.mv(arms, -kst[1], 0)
        ab = arms.bounds
        st = S.rect(-SV / 2, 0, SV / 2, cap)
        zh = S.union(st, self.mv(arms, SV / 2 - 2, 0), self.mv(S.transform(arms, -1, 0, 0, 1, 0, 0), -SV / 2 + 2, 0))
        self.put(0x416, zh, D_, D_, fit=SV)                                                           # Ж
        # Ь, Б, Ъ, Ы: P turned upside down
        soft = self.soft_sign(g(ord('P')), cap); sb_ = soft.bounds
        self.put(0x42C, soft, S_, O_)                                                         # Ь
        bar_be = S.rect(sb_[0], cap - SH, sb_[0] + (sb_[2] - sb_[0]) * 0.86, cap)
        self.put(0x411, S.union(soft, bar_be), S_, O_)                                        # Б
        arm = round(cap * 0.2)
        self.put(0x42A, S.union(soft, S.rect(sb_[0] - arm, cap - SH, sb_[0] + SV, cap)), D_, O_)   # Ъ
        gap = S_ + O_ * 0.5
        self.put(0x42B, S.union(soft, S.rect(sb_[2] + gap, 0, sb_[2] + gap + SV, cap)), S_, S_)  # Ы
        # Ю: a stem, a short bar and O
        O = self.up(g(ord('O'))); ob = O.bounds
        oc = (ob[1] + ob[3]) / 2
        bl = self.fill(0x42E, S_, O_, SV + (ob[2] - ob[0]), SV * 0.9, SV * 0.6, SV * 3)
        yu = S.union(S.rect(0, 0, SV, cap), S.rect(SV - 1, oc - SH / 2, SV + bl + 4, oc + SH / 2),
                     self.mv(O, SV + bl - ob[0], 0))
        self.put(0x42E, yu, S_, O_)                                                           # Ю
        # Ц, Ш, Щ, Џ: straight stems on a baseline bar, with a tail
        H = self.up(g(ord('H'))); hb_ = H.bounds
        inner = (hb_[2] - hb_[0]) - 2 * SV
        self.comb(0x426, 2, 'right', S_, D_, SV, cap, SH, inner)                              # Ц
        self.comb(0x428, 3, None, S_, S_, SV, cap, SH, inner * 0.86)                          # Ш
        self.comb(0x429, 3, 'right', S_, D_, SV, cap, SH, inner * 0.86)                       # Щ
        self.comb(0x40F, 2, 'mid', S_, S_, SV, cap, SH, inner)                                # Џ
        self.comb(0x41F, 2, None, S_, S_, SV, cap, SH, inner, topbar=True)                    # П
        # Д: Lambda, a little narrower, standing on a bar with two short legs
        La = self.up(g(0x39B)); lb = La.bounds
        hwl = self.diag_hw(g(0x39B), cap * 0.5)
        lam = self.scalex(self.mv(La, -lb[0], 0), 0.84, hwl * 0.16)
        lam = S.inter(lam, S.rect(-500, SH * 0.5, 3000, 2000))
        mb = lam.bounds
        ext = SV * 0.35
        de = S.union(lam, S.rect(mb[0] - ext, 0, mb[2] + ext, SH),
                     S.rect(mb[0] - ext, -self.tail, mb[0] - ext + SV * 0.9, SH),
                     S.rect(mb[2] + ext - SV * 0.9, -self.tail, mb[2] + ext, SH))
        self.put(0x414, de, D_, D_)                                                           # Д
        # Ч: U lifted, narrowed, on a full-height right stem
        U = self.up(g(ord('U'))); ub = U.bounds
        u2 = self.scalex(self.mv(U, -ub[0], 0), 0.78, SV * 0.22)
        u2 = S.inter(self.mv(u2, 0, cap * 0.40), S.rect(-500, 0, 3000, cap))
        u2b = u2.bounds
        self.put(0x427, S.union(u2, S.rect(u2b[2] - SV, 0, u2b[2], cap)), S_, S_, fit=SV)            # Ч
        # Ћ and Ђ: T with h's arch
        T = self.up(g(ord('T'))); tb = T.bounds
        tsl = self.slice_x(T, cap * 0.3)[0]
        h = self.up(g(ord('h'))); hhb = h.bounds
        hst = self.slice_x(h, 200)[0]
        arch = S.diff(h, S.rect(hhb[0] - 50, -500, hst[1] - 2, 2000))
        arch = self.scalex(self.mv(arch, -hst[1], 0), 1.0, max(0, SV - (hst[1] - hst[0])))
        arch = self.mv(arch, tsl[1] - 2, 0)
        tshe = S.union(T, arch)
        self.put(0x40B, tshe, D_, S_)                                                         # Ћ
        j = self.up(g(ord('j'))); jb = j.bounds
        jst = self.slice_x(j, 200)[0]
        ab_ = arch.bounds
        hook = S.inter(j, S.rect(-500, -1000, 3000, 20))
        hook = self.mv(hook, ab_[2] - jst[1], 0)
        armr = S.rect(ab_[2] - (jst[1] - jst[0]), -10, ab_[2], 60)
        self.put(0x402, S.union(tshe, hook, armr), D_, S_)                                    # Ђ
        # Љ, Њ: bowls of the soft sign added to Л's leg and stem, and to Н
        bowl, attach = self.bowl_of(soft, SV)
        bowl = self.mv(bowl, -attach, 0)
        btop = bowl.bounds[3]
        bw = bowl.bounds[2] - bowl.bounds[0]
        run = self.fill(0x409, D_, O_, max(SV, hwl) + bw - 2, (vb[2] - vb[0]) * 0.40, cap * 0.25, cap * 0.9)
        lst, sx = self.leg_stem(cap, SV, hwl, run)
        self.put(0x409, S.union(lst, self.mv(bowl, sx - 2, 0)), D_, O_)                      # Љ
        nin = self.fill(0x40A, S_, O_, 2 * SV + bw - 2, inner, inner * 0.6, inner * 1.6)
        nj = S.union(S.rect(0, 0, SV, cap), S.rect(SV + nin, 0, 2 * SV + nin, cap),
                     S.rect(SV - 1, btop - SH, SV + nin + 1, btop),
                     self.mv(bowl, 2 * SV + nin - 2, 0))
        self.put(0x40A, nj, S_, O_)                                                           # Њ

        # ---- lowercase (small-cap shaped where Century Gothic's are)
        Es = self.up('e.sc'); esb = Es.bounds
        esl = self.slice_x(Es, x * 0.3)[0]
        esv = self.slice_y(Es, esl[1] + 15)
        topbar = esv[-1]
        ge = S.diff(Es, S.rect(esl[1] + 1, -100, 3000, topbar[0] - 1))
        ge = self.fitp(0x433, ge, S_, 20, sv)
        self.put(0x433, ge, S_, 20)                                                           # г
        gbx = ge.bounds
        self.put(0x491, S.union(ge, S.rect(gbx[2] - sv, x - 1, gbx[2], x + round(x * 0.22))), S_, 20)  # ґ
        self.with_accent(0x453, ge, acute_l, S_, 20)                                          # ѓ
        self.with_accent(0x45C, self.up('k.sc'), acute_l, S_, D_)                             # ќ
        i_ = self.mirror(self.up('n.sc'))
        self.put(0x438, i_, S_, S_, fit=sv)                                                           # и
        self.with_accent(0x439, i_, breve_l, S_, S_, fit=sv)                                          # й
        self.put(0x44F, self.mirror(self.up('r.sc')), D_, S_)                                 # я
        y_ = self.up(g(ord('y')))
        self.with_accent(0x45E, y_, breve_l, D_, D_)                                          # ў
        c = self.up(g(ord('c'))); ccb = c.bounds; ccw = ccb[2] - ccb[0]
        mc = (ccb[1] + ccb[3]) / 2
        self.put(0x44D, S.union(self.mirror(c), S.rect(ccb[0] + ccw * 0.32, mc - sh / 2, ccb[2] - sv * 0.5, mc + sh / 2)), O_ * 0.6, O_)  # э
        self.put(0x454, S.union(c, S.rect(ccb[0] + sv * 0.5, mc - sh / 2, ccb[0] + ccw * 0.68, mc + sh / 2)), O_, O_ * 0.6)   # є
        # з: the figure 3 at x-height, its strokes kept at full weight
        th = self.up(g(ord('3'))); tb3 = th.bounds
        s = (x + 26) / (tb3[3] - tb3[1])
        z = S.transform(th, s, 0, 0, s, 0, 0)
        z = S.union(z, self.mv(z, sv * (1 - s), 0), self.mv(z, 0, -sh * (1 - s)))
        zb = z.bounds
        z = self.mv(z, 0, -13 - zb[1])
        self.put(0x437, z, O_ * 0.6, O_)                                                      # з
        self.put(0x442, self.up('t.sc'), D_, D_, fit=sv)                                      # т
        self.put(0x432, self.up('b.sc'), S_, O_, fit=sv)                                      # в
        self.put(0x43C, self.up('m.sc'), S_, S_, fit=sv)                                      # м
        self.put(0x43D, self.up('h.sc'), S_, S_, fit=sv)                                      # н
        # ж
        ks = self.up('k.sc'); ksb = ks.bounds
        ksv = self.slice_x(ks, x * 0.95)[0]
        karms = self.mv(S.diff(ks, S.rect(ksb[0] - 50, -500, ksv[1] - 2, 2000)), -ksv[1], 0)
        zh_ = S.union(S.rect(-sv / 2, 0, sv / 2, x), self.mv(karms, sv / 2 - 2, 0),
                      self.mv(S.transform(karms, -1, 0, 0, 1, 0, 0), -sv / 2 + 2, 0))
        self.put(0x436, zh_, D_, D_, fit=sv)                                                  # ж
        # л, д: v turned over (as Л is Lambda)
        v = self.up(g(ord('v'))); vvb = v.bounds
        lam_l = self.flipv(v, x)
        self.put(0x43B, lam_l, D_, D_)                                                        # л
        hwv = self.diag_hw(g(ord('v')), x * 0.5)
        ll = self.scalex(self.mv(lam_l, -vvb[0], 0), 0.9, hwv * 0.1)
        ll = S.inter(ll, S.rect(-500, sh * 0.5, 3000, 2000))
        lb2 = ll.bounds; ex = sv * 0.35
        self.put(0x434, S.union(ll, S.rect(lb2[0] - ex, 0, lb2[2] + ex, sh),
                                S.rect(lb2[0] - ex, -self.tail, lb2[0] - ex + sv * 0.9, sh),
                                S.rect(lb2[2] + ex - sv * 0.9, -self.tail, lb2[2] + ex, sh)), D_, D_)  # д
        # п, ц, ш, щ, џ from the small-cap stems
        hs_ = self.up('h.sc'); hsb = hs_.bounds
        inner_s = (hsb[2] - hsb[0]) - 2 * sv
        self.comb(0x43F, 2, None, S_, S_, sv, x, sh, inner_s, topbar=True)                    # п
        self.comb(0x446, 2, 'right', S_, D_, sv, x, sh, inner_s)                              # ц
        self.comb(0x448, 3, None, S_, S_, sv, x, sh, inner_s * 0.92)                          # ш
        self.comb(0x449, 3, 'right', S_, D_, sv, x, sh, inner_s * 0.92)                       # щ
        self.comb(0x45F, 2, 'mid', S_, S_, sv, x, sh, inner_s)                                # џ
        # ч: small-cap U lifted, on a full right stem
        us = self.up('u.sc'); usb = us.bounds
        u3 = self.scalex(self.mv(us, -usb[0], 0), 0.82, sv * 0.18)
        u3 = S.inter(self.mv(u3, 0, x * 0.40), S.rect(-500, 0, 3000, x))
        u3b = u3.bounds
        self.put(0x447, S.union(u3, S.rect(u3b[2] - sv, 0, u3b[2], x)), S_, S_, fit=sv)              # ч
        # ь, ъ, ы, љ, њ: small-cap P turned over
        soft_l = self.soft_sign('p.sc', x); slb = soft_l.bounds
        self.put(0x44C, soft_l, S_, O_)                                                       # ь
        arm_l = round(x * 0.22)
        self.put(0x44A, S.union(soft_l, S.rect(slb[0] - arm_l, x - sh, slb[0] + sv, x)), D_, O_, fit=sv)  # ъ
        gl_ = S_ + O_ * 0.4
        self.put(0x44B, S.union(soft_l, S.rect(slb[2] + gl_, 0, slb[2] + gl_ + sv, x)), S_, S_)  # ы
        bowl_l, att_l = self.bowl_of(soft_l, sv)
        bowl_l = self.mv(bowl_l, -att_l, 0)
        btl = bowl_l.bounds[3]
        bwl = bowl_l.bounds[2] - bowl_l.bounds[0]
        run_l = self.fill(0x459, D_, O_, max(sv, hwv) + bwl - 2, (vvb[2] - vvb[0]) * 0.40, x * 0.25, x * 0.9)
        lst_l, sxl = self.leg_stem(x, sv, hwv, run_l)
        self.put(0x459, S.union(lst_l, self.mv(bowl_l, sxl - 2, 0)), D_, O_)                 # љ
        nil = self.fill(0x45A, S_, O_, 2 * sv + bwl - 2, inner_s, inner_s * 0.6, inner_s * 1.6)
        self.put(0x45A, S.union(S.rect(0, 0, sv, x), S.rect(sv + nil, 0, 2 * sv + nil, x),
                                S.rect(sv - 1, btl - sh, sv + nil + 1, btl),
                                self.mv(bowl_l, 2 * sv + nil - 2, 0)), S_, O_)           # њ
        # ю: small-cap stem, bar and o
        o = self.up(g(ord('o'))); obb = o.bounds
        mo = (obb[1] + obb[3]) / 2
        bll = self.fill(0x44E, S_, O_, sv + (obb[2] - obb[0]), sv * 0.9, sv * 0.6, sv * 3)
        self.put(0x44E, S.union(S.rect(0, 0, sv, x), S.rect(sv - 1, mo - sh / 2, sv + bll + 4, mo + sh / 2),
                                self.mv(o, sv + bll - obb[0], 0)), S_, O_)             # ю
        # б: o with a neck leaning up from its left side to a short flat flag, as in Adventor's 6
        asc = self.bb(g(ord('b')))[3]
        ow = obb[2] - obb[0]
        x0 = obb[0]; xt = obb[0] + ow * 0.42; hwn = sv * 1.12
        neck = S.poly([(x0, mo), (x0 + hwn, mo), (xt + hwn, asc), (xt, asc)])
        flag = S.rect(xt, asc - sh, xt + ow * 0.38, asc)
        self.put(0x431, S.union(o, neck, flag), O_, O_)                                       # б
        # ф: d and p back to back on one stem
        d = self.up(g(ord('d'))); p_ = self.up(g(ord('p')))
        dst = self.slice_x(d, 650)[0]; pst = self.slice_x(p_, -100)[0]
        ef = S.union(d, self.mv(p_, dst[0] - pst[0], 0))
        self.put(0x444, ef, O_, O_, fit=sv)                                                           # ф
        # ђ: ћ whose right leg turns into j's hook
        hb2 = self.up(g(0x127)); h2b = hb2.bounds
        hook_l = self.mv(S.inter(j, S.rect(-500, -1000, 3000, 20)), h2b[2] - jst[1], 0)
        self.put(0x452, S.union(hb2, hook_l), h2b[0], S_)                      # ђ
        return self.made


def _merge(iv):
    out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 0.5:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def add(builder, widths=None):
    return Cyr(builder, widths).build()
