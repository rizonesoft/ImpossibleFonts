"""The WGL4 symbols Bookman Old Style and Century Schoolbook have and TeX Gyre Bonum and Schola lack: box drawing,
block elements, shades, geometric shapes, card suits, faces, the sun, gender signs, beamed notes, the right angle,
the house, integral pieces, integral and intersection. Drawn new, from rectangles, circles and strokes sized from
the font's own stems; nothing is taken from any Microsoft font except the advance width of each character.

Runs after respacing, at 2048 units per em, so box drawing and blocks can fill the cell exactly:
add_all(font, widths, win) where widths is {code point: advance} and win is (ascent, descent) of the cell."""
import math
from fontTools.pens.boundsPen import BoundsPen
import shapes as S

BOX = {  # code point: arms (left, right, up, down), 0 none, 1 single, 2 double
    0x2500: (1, 1, 0, 0), 0x2502: (0, 0, 1, 1), 0x250C: (0, 1, 0, 1), 0x2510: (1, 0, 0, 1),
    0x2514: (0, 1, 1, 0), 0x2518: (1, 0, 1, 0), 0x251C: (0, 1, 1, 1), 0x2524: (1, 0, 1, 1),
    0x252C: (1, 1, 0, 1), 0x2534: (1, 1, 1, 0), 0x253C: (1, 1, 1, 1),
    0x2550: (2, 2, 0, 0), 0x2551: (0, 0, 2, 2), 0x2552: (0, 2, 0, 1), 0x2553: (0, 1, 0, 2), 0x2554: (0, 2, 0, 2),
    0x2555: (2, 0, 0, 1), 0x2556: (1, 0, 0, 2), 0x2557: (2, 0, 0, 2), 0x2558: (0, 2, 1, 0), 0x2559: (0, 1, 2, 0),
    0x255A: (0, 2, 2, 0), 0x255B: (2, 0, 1, 0), 0x255C: (1, 0, 2, 0), 0x255D: (2, 0, 2, 0), 0x255E: (0, 2, 1, 1),
    0x255F: (0, 1, 2, 2), 0x2560: (0, 2, 2, 2), 0x2561: (2, 0, 1, 1), 0x2562: (1, 0, 2, 2), 0x2563: (2, 0, 2, 2),
    0x2564: (2, 2, 0, 1), 0x2565: (1, 1, 0, 2), 0x2566: (2, 2, 0, 2), 0x2567: (2, 2, 1, 0), 0x2568: (1, 1, 2, 0),
    0x2569: (2, 2, 2, 0), 0x256A: (2, 2, 1, 1), 0x256B: (1, 1, 2, 2), 0x256C: (2, 2, 2, 2),
}

NAMES = {0x2580: 'upblock', 0x2584: 'dnblock', 0x2588: 'block', 0x258C: 'lfblock', 0x2590: 'rtblock',
         0x2591: 'ltshade', 0x2592: 'shade', 0x2593: 'dkshade', 0x25A0: 'filledbox', 0x25A1: 'H22073',
         0x25AA: 'H18543', 0x25AB: 'H18551', 0x25AC: 'filledrect', 0x25B2: 'triagup', 0x25BA: 'triagrt',
         0x25BC: 'triagdn', 0x25C4: 'triaglf', 0x25CF: 'H18533', 0x25CB: 'circle', 0x25D8: 'invbullet',
         0x25D9: 'invcircle', 0x263A: 'smileface', 0x263B: 'invsmileface', 0x263C: 'sun', 0x2640: 'female',
         0x2642: 'male', 0x2660: 'spade', 0x2663: 'club', 0x2665: 'heart', 0x2666: 'diamond', 0x266B: 'musicalnotedbl',
         0x221F: 'orthogonal', 0x2302: 'house', 0x2320: 'integraltp', 0x2321: 'integralbt', 0x2229: 'intersection',
         0x222B: 'integral'}


class Kit:
    def __init__(self, font, win):
        self.f = font
        self.gs = font.getGlyphSet()
        cm = font.getBestCmap()
        self.cm = cm
        self.upm = font['head'].unitsPerEm
        self.asc, self.desc = win
        hb = self.bounds(cm[0x2D]); self.hyphen = hb[3] - hb[1]
        mb = self.bounds(cm[0x2212]); self.axis = (mb[1] + mb[3]) / 2       # math axis: the minus sign
        self.capH = self.bounds(cm[0x48])[3]
        self.xH = self.bounds(cm[0x78])[3]
        # rule weight: the hyphen's thickness, capped at 11% of the cap height (bold hyphens are very heavy)
        self.L = min(self.hyphen, self.capH * 0.11)
        # stem: thickness of the l's stem at x-height/2
        self.stem = self.stem_width(cm[0x6C])

    def bounds(self, g):
        p = BoundsPen(self.gs); self.gs[g].draw(p); return p.bounds

    def stem_width(self, g):
        b = self.bounds(g)
        return (b[2] - b[0]) * 0.42 if b else self.L

    # ---------------------------------------------------------------- box drawing and blocks
    def box(self, cp, W):
        l, r, u, d = BOX[cp]
        L = self.L * 0.9
        x0, x1, y0, y1 = 0, W, -self.desc, self.asc
        cx, cy = W / 2, (y0 + y1) / 2
        g = L * 1.6                        # centre of each double line from the middle
        A, B = g + L / 2, g - L / 2
        arms = {'l': l, 'r': r, 'u': u, 'd': d}
        if all(v in (0, 2) for v in arms.values()):
            thick, chan = [], []
            for k, v in arms.items():
                if not v:
                    continue
                if k == 'l': thick.append(S.rect(x0, cy - A, cx + A, cy + A)); chan.append(S.rect(x0, cy - B, cx + B, cy + B))
                if k == 'r': thick.append(S.rect(cx - A, cy - A, x1, cy + A)); chan.append(S.rect(cx - B, cy - B, x1, cy + B))
                if k == 'u': thick.append(S.rect(cx - A, cy - A, cx + A, y1)); chan.append(S.rect(cx - B, cy - B, cx + B, y1))
                if k == 'd': thick.append(S.rect(cx - A, y0, cx + A, cy + A)); chan.append(S.rect(cx - B, y0, cx + B, cy + B))
            # a straight double line (no corner) keeps both lines through
            return S.diff(S.union(*thick), S.union(*chan))
        parts = []
        horiz = {'l': l, 'r': r}; vert = {'u': u, 'd': d}

        def over(k):
            v = arms[k]
            perp = vert if k in 'lr' else horiz
            pv = [x for x in perp.values() if x]
            if v == 1:
                if 2 in pv:
                    return -B if len(pv) == 2 else A       # stop at the near line of a through double, else span both
                return L / 2
            return L / 2 if pv else A

        for k, v in arms.items():
            if not v:
                continue
            o = over(k)
            offs = [0] if v == 1 else [-g, g]
            for off in offs:
                if k == 'l': parts.append(S.rect(x0, cy + off - L / 2, cx + o, cy + off + L / 2))
                if k == 'r': parts.append(S.rect(cx - o, cy + off - L / 2, x1, cy + off + L / 2))
                if k == 'u': parts.append(S.rect(cx + off - L / 2, cy - o, cx + off + L / 2, y1))
                if k == 'd': parts.append(S.rect(cx + off - L / 2, y0, cx + off + L / 2, cy + o))
        return S.union(*parts)

    def block(self, cp, W):
        x0, x1, y0, y1 = 0, W, -self.desc, self.asc
        ym = (y0 + y1) / 2
        if cp == 0x2580: return S.rect(x0, ym, x1, y1)
        if cp == 0x2584: return S.rect(x0, y0, x1, ym)
        if cp == 0x2588: return S.rect(x0, y0, x1, y1)
        if cp == 0x258C: return S.rect(x0, y0, W / 2, y1)
        if cp == 0x2590: return S.rect(W / 2, y0, x1, y1)
        # shades: a grid of squares, 4 across the cell
        n = 4; c = W / n; rows = max(1, round((y1 - y0) / c)); ch = (y1 - y0) / rows
        sq = []
        frac = {0x2591: 0.25, 0x2592: 0.5, 0x2593: 0.25}[cp]
        for i in range(n):
            for j in range(rows):
                k = math.sqrt(frac)
                w, h = c * k, ch * k
                ox = x0 + i * c + (c - w) / 2 + (c / 2 if j % 2 and cp != 0x2592 else 0) * 0
                oy = y0 + j * ch + (ch - h) / 2
                if cp == 0x2591 and (i + j) % 2:   # light shade: squares on alternate rows offset
                    pass
                sq.append(S.rect(ox, oy, ox + w, oy + h))
        grid = S.union(*sq)
        if cp == 0x2593:
            return S.diff(S.rect(x0, y0, x1, y1), grid)
        return grid

    # ---------------------------------------------------------------- shapes
    def centred(self, p, W, cy=None):
        b = p.bounds
        dy = 0 if cy is None else cy - (b[1] + b[3]) / 2
        return S.transform(p, 1, 0, 0, 1, (W - (b[2] - b[0])) / 2 - b[0], dy)

    def shape(self, cp, W):
        L, ax = self.L, self.axis
        side = W * 0.62
        if cp == 0x25A0: return self.centred(S.rect(0, 0, side, side), W, ax)
        if cp == 0x25A1: return self.centred(S.diff(S.rect(0, 0, side, side), S.rect(L, L, side - L, side - L)), W, ax)
        if cp == 0x25AA:
            s = W * 0.5; return self.centred(S.rect(0, 0, s, s), W, ax)
        if cp == 0x25AB:
            s = W * 0.5; return self.centred(S.diff(S.rect(0, 0, s, s), S.rect(L * .8, L * .8, s - L * .8, s - L * .8)), W, ax)
        if cp == 0x25AC: return self.centred(S.rect(0, 0, W * 0.86, W * 0.22), W, ax)
        if cp in (0x25B2, 0x25BA, 0x25BC, 0x25C4):
            s = W * 0.72; h = s * 0.87
            tri = {0x25B2: [(0, 0), (s / 2, h), (s, 0)], 0x25BC: [(0, h), (s, h), (s / 2, 0)],
                   0x25BA: [(0, 0), (0, s), (h, s / 2)], 0x25C4: [(h, 0), (0, s / 2), (h, s)]}[cp]
            return self.centred(S.poly(tri), W, ax)
        r = W * 0.31
        if cp == 0x25CF: return self.centred(S.circle(0, 0, r), W, ax)
        if cp == 0x25CB: return self.centred(S.ring(0, 0, r, L * 1.1), W, ax)
        if cp in (0x25D8, 0x25D9):
            s = W * 0.86
            sq = S.rect(0, 0, s, s)
            if cp == 0x25D8:
                hole = S.circle(s / 2, s / 2, s * 0.22)
                return self.centred(S.diff(sq, hole), W, ax)
            return self.centred(S.union(S.diff(sq, S.circle(s / 2, s / 2, s * 0.33)), S.circle(s / 2, s / 2, s * 0.33 - L * 1.3)), W, ax)
        return None

    def suit(self, cp, W):
        h = self.capH * 1.0
        if cp == 0x2666:
            w = W * 0.7
            return self.centred(S.poly([(w / 2, 0), (0, h / 2), (w / 2, h), (w, h / 2)]), W, self.capH / 2)
        if cp in (0x2665, 0x2660):
            w = W * 0.82; r = w * 0.27
            heart = S.union(S.circle(w / 2 - r * 0.92, h - r * 1.05, r), S.circle(w / 2 + r * 0.92, h - r * 1.05, r),
                            S.poly([(w / 2 - r * 1.87, h - r * 1.3), (w / 2, 0), (w / 2 + r * 1.87, h - r * 1.3),
                                    (w / 2, h - r * 1.0)]))
            if cp == 0x2665:
                return self.centred(heart, W, self.capH / 2)
            sp = S.transform(heart, 1, 0, 0, -0.85, 0, h)
            b = sp.bounds
            stem = S.poly([(w / 2 - self.stem * 0.35, b[1] + h * 0.08), (w / 2 + self.stem * 0.35, b[1] + h * 0.08),
                           (w / 2 + w * 0.16, b[1] - h * 0.18), (w / 2 - w * 0.16, b[1] - h * 0.18)])
            return self.centred(S.union(sp, stem), W, self.capH / 2)
        if cp == 0x2663:
            w = W * 0.78; r = w * 0.22
            cxm = w / 2
            leaves = S.union(S.circle(cxm, h - r, r), S.circle(cxm - r * 1.25, h - r * 2.6, r), S.circle(cxm + r * 1.25, h - r * 2.6, r),
                             S.rect(cxm - self.stem * 0.3, h * 0.25, cxm + self.stem * 0.3, h - r))
            stem = S.poly([(cxm - self.stem * 0.3, h * 0.3), (cxm + self.stem * 0.3, h * 0.3), (cxm + w * 0.18, 0), (cxm - w * 0.18, 0)])
            return self.centred(S.union(leaves, stem), W, self.capH / 2)

    def arc(self, cx, cy, r, a0, a1, n=24):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]

    def face(self, cp, W):
        L = self.L
        r = min(W * 0.42, self.capH * 0.62)
        cx, cy = W / 2, self.capH / 2
        eyes = S.union(S.ellipse(cx - r * 0.36, cy + r * 0.25, r * 0.11, r * 0.17), S.ellipse(cx + r * 0.36, cy + r * 0.25, r * 0.11, r * 0.17))
        smile = S.stroke(self.arc(cx, cy + r * 0.05, r * 0.55, 205, 335), L * 1.1)
        if cp == 0x263A:
            return S.union(S.ring(cx, cy, r, L * 1.1), eyes, smile)
        return S.diff(S.circle(cx, cy, r), eyes, smile)

    def sun(self, W):
        L = self.L; r = W * 0.17; cx, cy = W / 2, self.capH / 2
        parts = [S.ring(cx, cy, r, L * 1.1)]
        for k in range(8):
            a = math.radians(k * 45)
            parts.append(S.line((cx + (r + L * 1.3) * math.cos(a), cy + (r + L * 1.3) * math.sin(a)),
                                (cx + W * 0.42 * math.cos(a), cy + W * 0.42 * math.sin(a)), L * 1.1))
        return S.union(*parts)

    def gender(self, cp, W):
        L = self.L * 1.25
        h = self.capH
        if cp == 0x2640:
            r = min(W * 0.34, h * 0.3); cx = W / 2; cy = h - r
            y0 = -h * 0.16
            ybar = (y0 + cy - r) / 2 + L * 0.2
            return S.union(S.ring(cx, cy, r, L), S.rect(cx - L / 2, y0, cx + L / 2, cy - r + L / 2),
                           S.rect(cx - r * 0.7, ybar - L / 2, cx + r * 0.7, ybar + L / 2))
        r = min(W * 0.27, h * 0.3)
        cx, cy = W * 0.42, r
        d = (h - cy) * 0.97
        tip = (cx + d * 0.70, cy + d)
        a = math.atan2(tip[1] - cy, tip[0] - cx)
        ca, sa = math.cos(a), math.sin(a)
        start = (cx + (r - L / 2) * ca, cy + (r - L / 2) * sa)
        hl = r * 0.85; hw = r * 0.55
        bx, by = tip[0] - hl * ca, tip[1] - hl * sa
        shaft = S.line(start, (bx + L * ca, by + L * sa), L)
        head = S.poly([tip, (bx - hw * sa, by + hw * ca), (bx + hw * sa, by - hw * ca)])
        return S.union(S.ring(cx, cy, r, L), shaft, head)

    def notes(self, W):
        L = self.L; h = self.capH * 1.05
        hr = W * 0.12
        def head(x):
            e = S.ellipse(0, 0, hr * 1.25, hr * 0.85)
            a = math.radians(-22); c, s = math.cos(a), math.sin(a)
            return S.transform(e, c, s, -s, c, x, hr * 0.8)
        x1, x2 = W * 0.22, W * 0.72
        sw = self.stem * 0.45
        st1 = S.rect(x1 + hr * 1.05 - sw, hr * 0.8, x1 + hr * 1.05, h)
        st2 = S.rect(x2 + hr * 1.05 - sw, hr * 0.8, x2 + hr * 1.05, h * 0.9)
        beam = S.poly([(x1 + hr * 1.05 - sw, h), (x2 + hr * 1.05, h * 0.9), (x2 + hr * 1.05, h * 0.9 - L * 2.2), (x1 + hr * 1.05 - sw, h - L * 2.2)])
        return S.union(head(x1), head(x2), st1, st2, beam)

    def math_(self, cp, W):
        L = self.L; st = self.stem
        if cp == 0x221F:
            m = W * 0.12; top = self.capH * 0.78
            return S.union(S.rect(m, 0, m + L, top), S.rect(m, 0, W - m, L))
        if cp == 0x2302:
            m = W * 0.16; top = self.capH * 0.82; wall = self.capH * 0.42
            outer = S.poly([(m, 0), (m, wall), (W / 2, top), (W - m, wall), (W - m, 0)])
            k = L * 1.1
            inner = S.poly([(m + k, k), (m + k, wall - k * 0.4), (W / 2, top - k * 1.5), (W - m - k, wall - k * 0.4), (W - m - k, k)])
            return S.diff(outer, inner)
        if cp == 0x2229:
            m = W * 0.17; r = (W - 2 * m) / 2; cx = W / 2; top = self.capH * 0.72; base = 0
            pts = [(m, base)] + self.arc(cx, top - r, r, 180, 0) [::-1][::-1]
            pts = [(m, base), (m, top - r)] + self.arc(cx, top - r, r, 180, 0, 30) + [(W - m, base)]
            return S.stroke(pts, L * 1.2)
        # integral and its halves: a stem that swells, with hooked ends and ball terminals
        cx = W / 2
        if cp == 0x222B:
            top, bot = self.capH * 1.12, -self.capH * 0.32
            return self.integral(cx, bot, top, W, 'both')
        if cp == 0x2320:
            return self.integral(cx, -self.desc, self.asc, W, 'top')
        if cp == 0x2321:
            return self.integral(cx, -self.desc, self.asc, W, 'bottom')

    def integral(self, cx, y0, y1, W, which):
        st = self.stem * 0.85; thin = self.L * 0.8
        hook = max(self.capH * 0.16, st * 1.6)
        pts, ws = [], []
        n = 40
        for i in range(n + 1):
            t = i / n
            y = y0 + (y1 - y0) * t
            x = cx
            if which in ('both', 'bottom') and y < y0 + hook * 2:
                # bottom hook curving to the left
                u = 1 - (y - y0) / (hook * 2)
                x = cx - hook * 1.1 * (1 - math.cos(u * math.pi / 2)) * 1.0
            if which in ('both', 'top') and y > y1 - hook * 2:
                u = 1 - (y1 - y) / (hook * 2)
                x = cx + hook * 1.1 * (1 - math.cos(u * math.pi / 2))
            if which == 'both':
                x += (t - 0.5) * W * 0.25
            pts.append((x, y))
            ends = []
            if which in ('both', 'bottom'): ends.append(t)
            if which in ('both', 'top'): ends.append(1 - t)
            e = min(ends) if ends else 1
            ws.append(thin + (st - thin) * min(1, e * 4))
        p = S.stroke(pts, st, ws)
        parts = [p]
        if which in ('both', 'bottom'):
            parts.append(S.circle(pts[0][0], pts[0][1] + st * 0.55, st * 0.62))
        if which in ('both', 'top'):
            parts.append(S.circle(pts[-1][0], pts[-1][1] - st * 0.55, st * 0.62))
        out = S.union(*parts)
        if which != 'both':
            out = S.inter(out, S.rect(-W, y0, 2 * W, y1))
        return out

    def draw(self, cp, W):
        if cp in BOX: return self.box(cp, W)
        if 0x2580 <= cp <= 0x2593: return self.block(cp, W)
        if 0x25A0 <= cp <= 0x25D9: return self.shape(cp, W)
        if cp in (0x2660, 0x2663, 0x2665, 0x2666): return self.suit(cp, W)
        if cp in (0x263A, 0x263B): return self.face(cp, W)
        if cp == 0x263C: return self.sun(W)
        if cp in (0x2640, 0x2642): return self.gender(cp, W)
        if cp == 0x266B: return self.notes(W)
        return self.math_(cp, W)


def add_all(font, widths, win, log=None):
    """add every WGL4 shape in NAMES/BOX whose code point the reference has and the font lacks"""
    kit = Kit(font, win)
    glyf, hm = font['glyf'], font['hmtx']
    added = []
    cps = sorted(set(BOX) | set(NAMES))
    for cp in cps:
        if cp in kit.cm or cp not in widths:
            continue
        W = widths[cp]
        p = kit.draw(cp, W)
        if p is None:
            continue
        name = NAMES.get(cp) or f'uni{cp:04X}'
        gl = S.to_glyph(p, kit.gs)
        glyf.glyphs[name] = gl
        order = font.getGlyphOrder() + [name]
        font.setGlyphOrder(order); glyf.glyphOrder = order
        gl.recalcBounds(glyf)
        hm.metrics[name] = (W, gl.xMin if gl.numberOfContours else 0)
        if 'GDEF' in font and font['GDEF'].table.GlyphClassDef:
            font['GDEF'].table.GlyphClassDef.classDefs[name] = 1
        for t in font['cmap'].tables:
            if t.isUnicode():
                t.cmap[cp] = name
        added.append(name)
    return added
