"""Geometric symbol designs shared by Argon and Vanadium. All functions return (Glyph, advance)."""
import math, unicodedata
from fontlib import *

def box_drawing(cp, P):
    """P: dict with cell x0,x1 (ink), y0,y1, cx, cy, light, heavy, adv, dbl_gap."""
    name = unicodedata.name(chr(cp)).replace("BOX DRAWINGS ", "")
    L, H = P['light'], P['heavy']
    x0, x1, y0, y1, cx, cy = P['x0'], P['x1'], P['y0'], P['y1'], P['cx'], P['cy']
    def arm(pen, d, w, ext):
        h = w / 2
        if d == 'L': rect(pen, x0, cy - h, cx + ext, cy + h)
        if d == 'R': rect(pen, cx - ext, cy - h, x1, cy + h)
        if d == 'U': rect(pen, cx - h, cy - ext, cx + h, y1)
        if d == 'D': rect(pen, cx - h, y0, cx + h, cy + ext)
    W = {'LIGHT': L, 'HEAVY': H}
    def draw(pen):
        if 'DASH' in name:
            n = {'DOUBLE': 2, 'TRIPLE': 3, 'QUADRUPLE': 4}[name.split()[1]]
            w = W[name.split()[0]]
            if 'HORIZONTAL' in name:
                span = (x1 - x0) / n; gap = span * 0.28
                for i in range(n):
                    a = x0 + i*span + gap/2; rect(pen, a, cy - w/2, a + span - gap, cy + w/2)
            else:
                span = (y1 - y0) / n; gap = span * 0.28
                for i in range(n):
                    a = y0 + i*span + gap/2; rect(pen, cx - w/2, a, cx + w/2, a + span - gap)
            return
        if name.startswith('LIGHT ARC'):
            r = min(x1 - cx, cx - x0) * 0.9; h = L / 2
            # arc joins two arms: e.g. DOWN AND RIGHT -> arms go to right edge and bottom edge
            dirs = name.replace('LIGHT ARC ', '').split(' AND ')
            sx = 1 if 'RIGHT' in dirs else -1; sy = -1 if 'DOWN' in dirs else 1
            ccx, ccy = cx + sx*r, cy + sy*r
            a0 = math.degrees(math.atan2(-sy, -sx))  # direction from arc centre back to the cell centre
            # quarter arc from the vertical arm to the horizontal arm
            start = 180 if sx > 0 else 0
            end = 270 if sy > 0 else 90
            if abs(end - start) != 90: end -= 360
            ring_sector(pen, ccx, ccy, r + h, r - h, start, end)
            # straight continuations
            if sx > 0: rect(pen, ccx - 2, cy - h, x1, cy + h)
            else: rect(pen, x0, cy - h, ccx + 2, cy + h)
            if sy > 0: rect(pen, cx - h, ccy - 2, cx + h, y1)
            else: rect(pen, cx - h, y0, cx + h, ccy + 2)
            return
        if 'DIAGONAL' in name:
            w = L * 1.05
            ln = lambda a, b: contour(pen, stroke_line([a, b], w))
            if 'UPPER RIGHT TO LOWER LEFT' in name or 'CROSS' in name: ln((x1, y1), (x0, y0))
            if 'UPPER LEFT TO LOWER RIGHT' in name or 'CROSS' in name: ln((x0, y1), (x1, y0))
            return
        arms = {}
        toks = name.split(' AND ')
        per = any(t.split()[-1] in W for t in toks)
        glob = name.split()[0] if name.split()[0] in W else None
        for t in toks:
            ws = t.split(); w = None
            if ws[-1] in W: w = W[ws[-1]]; ws = ws[:-1]
            if ws and ws[0] in W: w = W[ws[0]]; ws = ws[1:]
            if w is None: w = W[glob] if glob else L
            for word in ws:
                for d in {'LEFT': 'L', 'RIGHT': 'R', 'UP': 'U', 'DOWN': 'D', 'HORIZONTAL': 'LR', 'VERTICAL': 'UD'}.get(word, ''):
                    arms[d] = w
        if not arms: raise ValueError(name)
        for d, w in arms.items():
            perp = [arms.get(e, 0) for e in (('U', 'D') if d in 'LR' else ('L', 'R'))]
            arm(pen, d, w, max(perp) / 2)
    return glyph_from(draw), P['adv']

def block_element(cp, P):
    x0, x1, y0, y1 = P['bx0'], P['bx1'], P['y0'], P['y1']
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    H, Wd = y1 - y0, x1 - x0
    def draw(pen):
        if 0x2581 <= cp <= 0x2587: rect(pen, x0, y0, x1, y0 + H * (cp - 0x2580) / 8)
        elif 0x2589 <= cp <= 0x258F: rect(pen, x0, y0, x0 + Wd * (0x2590 - cp) / 8, y1)
        elif cp == 0x2594: rect(pen, x0, y1 - H / 8, x1, y1)
        elif cp == 0x2595: rect(pen, x1 - Wd / 8, y0, x1, y1)
        else:
            q = {0x2596: 'LL', 0x2597: 'LR', 0x2598: 'UL', 0x259D: 'UR', 0x259A: 'UL LR', 0x259E: 'UR LL',
                 0x2599: 'UL LL LR', 0x259B: 'UL UR LL', 0x259C: 'UL UR LR', 0x259F: 'UR LL LR'}[cp].split()
            for k in q:
                xa, xb = (x0, mx) if k[1] == 'L' else (mx, x1)
                ya, yb = (y0, my) if k[0] == 'L' else (my, y1)
                rect(pen, xa, ya, xb, yb)
    return glyph_from(draw), P['adv']

def check(heavy, cross, P):
    t = P['ui_heavy'] if heavy else P['ui_light']
    x0, y0, w, h = P['ui_x0'], P['ui_y0'], P['ui_w'], P['ui_h']
    def draw(pen):
        if not cross:
            pts = [(x0 + 0.04*w, y0 + 0.50*h), (x0 + 0.36*w, y0 + 0.10*h), (x0 + 0.96*w, y0 + 0.94*h)]
            contour(pen, stroke_line(pts, t))
        else:
            contour(pen, stroke_line([(x0 + 0.08*w, y0 + 0.12*h), (x0 + 0.92*w, y0 + 0.92*h)], t))
            contour(pen, stroke_line([(x0 + 0.08*w, y0 + 0.92*h), (x0 + 0.92*w, y0 + 0.12*h)], t))
    return glyph_from(draw), P['ui_adv']

def triangle(direction, outline, P):
    x0, y0, s, t, ad = P['tri_x0'], P['tri_y0'], P['tri_s'], P['tri_t'], P['tri_adv']
    base = {'up': [(x0, y0), (x0 + s, y0), (x0 + s/2, y0 + s)],
            'down': [(x0, y0 + s), (x0 + s, y0 + s), (x0 + s/2, y0)],
            'right': [(x0, y0), (x0, y0 + s), (x0 + s, y0 + s/2)],
            'left': [(x0 + s, y0), (x0 + s, y0 + s), (x0, y0 + s/2)]}[direction]
    def draw(pen):
        if outline: outline_polygon(pen, base, t)
        else: contour(pen, base)
    return glyph_from(draw), ad

def diamond(outline, P):
    cx, cy, r, t, ad = P['dia_cx'], P['dia_cy'], P['dia_r'], P['tri_t'], P['dia_adv']
    pts = [(cx, cy - r), (cx + r*0.86, cy), (cx, cy + r), (cx - r*0.86, cy)]
    def draw(pen):
        if outline: outline_polygon(pen, pts, t)
        else: contour(pen, pts)
    return glyph_from(draw), ad

def star(outline, P):
    cx, cy, R, t, ad = P['star_cx'], P['star_cy'], P['star_r'], P['tri_t'], P['star_adv']
    pts = []
    for i in range(10):
        a = math.radians(90 + 36 * i); r = R if i % 2 == 0 else R * 0.40
        pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    def draw(pen):
        if outline: outline_polygon(pen, pts, t)
        else: contour(pen, pts)
    return glyph_from(draw), ad

def arrow_double(direction, P):
    """⇐ ⇒ ⇔ ⇑ ⇓ ⇕ built in a horizontal frame then rotated."""
    xa, xb, cy, hh, t = P['ar_x0'], P['ar_x1'], P['ar_cy'], P['ar_hh'] * 1.15, P['ar_t2']
    gap = hh * 0.62  # distance between the two shaft centre lines
    k = 0.80         # chevron run per unit rise
    def chevron(tip_x, s):
        # s=+1 points right, -1 left
        return [(tip_x - s*k*hh, cy + hh), (tip_x, cy), (tip_x - s*k*hh, cy - hh)]
    def centre_x_at(tip_x, s, dy): return tip_x - s*k*abs(dy)
    def shapes(both, right):
        out = []
        tipR = xb - t*0.7; tipL = xa + t*0.7
        heads = []
        if right or both: heads.append((tipR, 1))
        if (not right) or both: heads.append((tipL, -1))
        for tip, s in heads: out.append(stroke_line(chevron(tip, s), t))
        for dy in (gap/2, -gap/2):
            ends = []
            for tip, s in ((tipR, 1), (tipL, -1)):
                if (tip, s) in heads: ends.append(centre_x_at(tip, s, dy) - s*t*0.3)
                else: ends.append(tip + (0 if s > 0 else 0))
            x_left, x_right = ends[1], ends[0]
            if not both and right: x_left = xa
            if not both and not right: x_right = xb
            out.append([(x_left, cy + dy - t/2), (x_right, cy + dy - t/2), (x_right, cy + dy + t/2), (x_left, cy + dy + t/2)])
        return out
    both = direction in ('lr', 'ud'); right = direction in ('right', 'lr', 'up', 'ud')
    polys = shapes(both, right)
    vertical = direction in ('up', 'down', 'ud')
    if vertical:
        mx = (xa + xb) / 2
        polys = [rot(p, 90, mx, cy) for p in polys]
        dx = P['v_cx'] - mx; dy = P['v_cy'] - cy
        polys = [[(x + dx, y + dy) for x, y in p] for p in polys]
        if direction == 'down': polys = [[(x, 2*P['v_cy'] - y) for x, y in p] for p in polys]
    def draw(pen):
        for p in polys: contour(pen, p)
    return glyph_from(draw), (P['v_adv'] if vertical else P['ar_adv'])

def arrow_diag(src_contours, ang, P):
    """Rotate an existing horizontal right arrow by ang degrees around its centre."""
    xs = [p[0] for c in src_contours for p in c]; ys = [p[1] for c in src_contours for p in c]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    cs = [rot(c, ang, mx, my) for c in src_contours]
    xs = [p[0] for c in cs for p in c]; ys = [p[1] for c in cs for p in c]
    w = max(xs) - min(xs); ad = P['diag_adv']
    dx = ad / 2 - (min(xs) + max(xs)) / 2; dy = P['v_cy'] - (min(ys) + max(ys)) / 2
    cs = [[(x + dx, y + dy, on) for x, y, on in c] for c in cs]
    return glyph_from(lambda pen: draw_contours(pen, cs)), ad

def keys(cp, P):
    t = P['key_t']; x0, x1 = P['key_x0'], P['key_x1']; yb, yt = P['key_y0'], P['key_y1']
    W, H = x1 - x0, yt - yb; cx, cy = (x0 + x1) / 2, (yb + yt) / 2
    ad = P['key_adv']
    def head(pen, tip, s, hl, hw):  # filled arrowhead pointing s (+1 right, -1 left, 'u' up)
        if s == 'u': contour(pen, [(tip[0], tip[1]), (tip[0] + hw, tip[1] - hl), (tip[0] - hw, tip[1] - hl)])
        elif s == 'nw':
            pts = [(0, 0), (-hl, hw), (-hl, -hw)]; pts = rot(pts, 135)
            contour(pen, [(tip[0] + p[0], tip[1] + p[1]) for p in pts])
        else: contour(pen, [(tip[0], tip[1]), (tip[0] - s*hl, tip[1] + hw), (tip[0] - s*hl, tip[1] - hw)])
    def draw(pen):
        if cp in (0x21B5, 0x23CE):   # ↵ ⏎
            top = yt if cp == 0x21B5 else yt - H*0.15
            ay = yb + H*0.28; hl, hw = H*0.30, H*0.24
            contour(pen, stroke_line([(x1 - t/2, top), (x1 - t/2, ay), (x0 + hl*0.8, ay)], t))
            head(pen, (x0, ay), -1, hl, hw)
        elif cp == 0x21E7:            # ⇧
            sw = W*0.24; hy = yb + H*0.52
            pts = [(cx, yt), (x1, hy), (cx + sw, hy), (cx + sw, yb), (cx - sw, yb), (cx - sw, hy), (x0, hy)]
            outline_polygon(pen, pts, t)
        elif cp == 0x232B:            # ⌫
            n = H*0.5
            pts = [(x0, cy), (x0 + n, yt), (x1, yt), (x1, yb), (x0 + n, yb)]
            outline_polygon(pen, pts, t)
            xc = (x0 + n + x1) / 2 + t*0.2; d = H*0.17
            contour(pen, stroke_line([(xc - d, cy - d), (xc + d, cy + d)], t))
            contour(pen, stroke_line([(xc - d, cy + d), (xc + d, cy - d)], t))
        elif cp == 0x2318:            # ⌘
            S = min(W, H); r = (S - t) / 6.2; a = 2.2 * r
            for sx in (-1, 1):
                for sy in (-1, 1):
                    ring(pen, cx + sx*(a/2 + r), cy + sy*(a/2 + r), r + t/2, r - t/2)
                rect(pen, cx + sx*a/2 - t/2, cy - a/2 - r, cx + sx*a/2 + t/2, cy + a/2 + r)
                rect(pen, cx - a/2 - r, cy + sx*a/2 - t/2, cx + a/2 + r, cy + sx*a/2 + t/2)
        elif cp == 0x2325:            # ⌥
            ty, by = yt - t/2, yb + t/2
            contour(pen, stroke_line([(x0, ty), (x0 + W*0.36, ty), (x0 + W*0.70, by), (x1, by)], t))
            contour(pen, stroke_line([(x0 + W*0.62, ty), (x1, ty)], t))
        elif cp in (0x21E5, 0x21E4):  # ⇥ ⇤
            s = 1 if cp == 0x21E5 else -1
            ay = cy; hl, hw = H*0.32, H*0.27
            bar_x = x1 - t/2 if s > 0 else x0 + t/2
            tip = bar_x - s*(t/2 + t*0.6)
            tail = x0 if s > 0 else x1
            contour(pen, stroke_line([(tail, ay), (tip - s*hl*0.8, ay)], t))
            head(pen, (tip, ay), s, hl, hw)
            rect(pen, bar_x - t/2, cy - H*0.42, bar_x + t/2, cy + H*0.42)
        elif cp == 0x238B:            # ⎋
            R = min(W, H) / 2 - t/2
            ring_sector(pen, cx, cy, R + t/2, R - t/2, 160, 470)
            L = R * 0.95; hl, hw = H*0.22, H*0.17
            tip = (cx + L*math.cos(math.radians(135)), cy + L*math.sin(math.radians(135)))
            base = (tip[0] + hl*0.8*math.cos(math.radians(-45)), tip[1] + hl*0.8*math.sin(math.radians(-45)))
            contour(pen, stroke_line([(cx + t*0.1, cy - t*0.1), base], t))
            head(pen, tip, 'nw', hl, hw)
    return glyph_from(draw), ad
