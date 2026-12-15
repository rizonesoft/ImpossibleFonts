"""Stage 1 for Terbium (Impossible OS's Trebuchet MS slot) on Fira Sans 4.203: units per em raised to 2048
(the outlines are scaled, not redrawn), the old hinting removed (ttfautohint hints the finished fonts), the
characters Trebuchet MS has and Fira Sans lacks added in Fira's own strokes, a few more symbols, and the
names changed. Stage 2 (respacing to Trebuchet's widths) is in build_terbium.py."""
import os, math, re
from fontlib import *
from symbols import keys
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import ttProgram
from fontTools.misc.transform import Transform
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

MOD = " Modifications (c) 2026 Rizonetech / Impossible OS."
UPM = 2048


def strip_hinting(f):
    for t in ('fpgm', 'prep', 'cvt ', 'hdmx', 'LTSH', 'VDMX', 'DSIG'):
        if t in f: del f[t]
    for g in f['glyf'].glyphs.values():
        if hasattr(g, 'program'):
            g.program = ttProgram.Program(); g.program.fromBytecode(b'')
    m = f['maxp']
    for a in ('maxZones', 'maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs',
              'maxStackElements', 'maxSizeOfInstructions'):
        if hasattr(m, a): setattr(m, a, 0 if a != 'maxZones' else 1)


def copied(src, name, tf=None):
    cs = contours_of(src, name, tf)
    return glyph_from(lambda pen: draw_contours(pen, cs))


def reversed_contours(cs):
    return [list(reversed(c)) for c in cs]


def shifted(cs, dx, dy=0, k=1.0, ox=0, oy=0):
    """scale by k about (ox, oy), then move by (dx, dy)"""
    return [[((x - ox) * k + ox + dx, (y - oy) * k + oy + dy, on) for x, y, on in c] for c in cs]


def build(path, family, st2, typo, typo_family, ps, weight, desc, version="1.000"):
    f = load(path)
    scale_upem(f, UPM)
    strip_hinting(f)
    cm = f.getBestCmap()
    sl = math.tan(math.radians(-f['post'].italicAngle))
    un = Transform(1, 0, -sl, 1, 0, 0)
    A = Adder(f, {None: f})
    added = {}
    C = lambda cp: cm[cp]

    def add(name, cps, g, a, why):
        if A.has(name) or any(c in cm for c in cps): return
        A.same(name, cps, g, a); added.setdefault(why, []).append(name)

    def G(cs): return glyph_from(lambda pen, cs=cs: draw_contours(pen, cs))

    # ---------- measurements (in upright coordinates; shapes are skewed back for the italics)
    capH = bounds(f, 'H', un)[3]; xh = bounds(f, 'x', un)[3]
    hx = xs_at(f, 'H', capH * 0.25, un); stem = hx[1] - hx[0]
    mid = (hx[1] + hx[2]) / 2
    hy = [y for y in ys_at(f, 'H', mid, un)]
    bar = min((b - a for a, b in zip(hy[::2], hy[1::2])), default=stem * 0.8)
    mb = bounds(f, C(0x2212), un); axis = (mb[1] + mb[3]) / 2
    us = bounds(f, C(0x5F), un); ut = us[3] - us[1]
    asc = bounds(f, 'l', un)[3]
    S = lambda pts: skew(pts, sl)

    # ---------- 1. characters Trebuchet MS has and Fira Sans lacks
    add("uni02C9", [0x02C9], copied(f, C(0xAF)), adv(f, C(0xAF)), "Trebuchet coverage")      # modifier macron
    add("uni2010", [0x2010], copied(f, C(0x2D)), adv(f, C(0x2D)), "Trebuchet coverage")      # hyphen
    gap = ut * 0.9
    add("uni2017", [0x2017], G(contours_of(f, C(0x5F)) + shifted(contours_of(f, C(0x5F)), -sl * (ut + gap), -(ut + gap))),
        adv(f, C(0x5F)), "Trebuchet coverage")                                               # double low line
    dy = asc - us[3]
    add("uni203E", [0x203E], G(shifted(contours_of(f, C(0x5F)), sl * dy, dy)), adv(f, C(0x5F)), "Trebuchet coverage")  # overline
    qb = bounds(f, C(0x2019), un); W = qb[0] + qb[2]
    add("uni201B", [0x201B], G(reversed_contours(contours_of(f, C(0x2019), Transform(-1, 0, 2 * sl, 1, W, 0)))),
        adv(f, C(0x2019)), "Trebuchet coverage")                                             # reversed comma quote
    ex = adv(f, C(0x21)); exb = bounds(f, C(0x21), un); step = (exb[2] - exb[0]) + stem * 0.9
    add("uni203C", [0x203C], G(contours_of(f, C(0x21)) + shifted(contours_of(f, C(0x21)), step)), ex + step,
        "Trebuchet coverage")                                                                # double exclamation
    # primes: a tapered stroke leaning right, as tall as the quote marks
    qs = bounds(f, C(0x27), un); top, bot = qs[3], qs[3] - (qs[3] - qs[1]) * 0.95
    wt, wb = stem * 0.8, stem * 0.38; lean = (top - bot) * math.tan(math.radians(17))
    def prime_pts(x):
        return S([(x - wb / 2, bot), (x + wb / 2, bot), (x + lean + wt / 2, top), (x + lean - wt / 2, top)])
    p_lsb = max(qs[0], stem * 0.5); px = p_lsb + wb / 2
    pad = adv(f, C(0x27)) - qs[2]
    add("uni2032", [0x2032], glyph_from(lambda pen: contour(pen, prime_pts(px))), px + lean + wt / 2 + max(pad, stem * 0.5),
        "Trebuchet coverage")
    pstep = wt + stem * 0.45
    add("uni2033", [0x2033], glyph_from(lambda pen: (contour(pen, prime_pts(px)), contour(pen, prime_pts(px + pstep)))),
        px + pstep + lean + wt / 2 + max(pad, stem * 0.5), "Trebuchet coverage")
    # franc: F with a bar across its stem near the baseline
    fb = bounds(f, 'F', un); ext = stem * 0.85
    fy = capH * 0.2; fx = xs_at(f, 'F', fy, un)
    def franc(pen):
        draw_contours(pen, shifted(contours_of(f, 'F'), ext))
        contour(pen, S([(fx[0], fy), (fx[1] + 2 * ext, fy), (fx[1] + 2 * ext, fy + bar), (fx[0], fy + bar)]))
    add("uni20A3", [0x20A3], glyph_from(franc), adv(f, 'F') + ext, "Trebuchet coverage")
    # lira: the pound sign with a second bar
    lb = bounds(f, C(0xA3), un); rows = []
    for i in range(int(capH * 0.2), int(capH * 0.75), 4):
        xs = xs_at(f, C(0xA3), i + 0.5, un)
        if len(xs) >= 2:
            wmax = max(b - a for a, b in zip(xs[::2], xs[1::2]))
            if wmax > stem * 1.6:
                iv = max(zip(xs[::2], xs[1::2]), key=lambda p: p[1] - p[0]); rows.append((i, iv))
    lira_ok = False
    runs = []
    for i, iv in rows:   # group the wide rows into runs; the run touching the bottom of the scan is the foot
        if runs and i - runs[-1][-1][0] <= 4: runs[-1].append((i, iv))
        else: runs.append([(i, iv)])
    runs = [r for r in runs if r[0][0] > int(capH * 0.2) + 4]
    if runs:
        run = min(runs, key=lambda r: abs((r[0][0] + r[-1][0]) / 2 - capH * 0.45))
        y0, y1 = run[0][0], run[-1][0] + 4; h = y1 - y0
        iv = run[len(run) // 2][1]; c0 = (iv[0] + iv[1]) / 2
        def stem_c(y):
            xs = xs_at(f, C(0xA3), y, un); ps = list(zip(xs[::2], xs[1::2]))
            p = min(ps, key=lambda q: abs((q[0] + q[1]) / 2 - c0)) if ps else (c0, c0)
            return (p[0] + p[1]) / 2
        def clear_right(ya, yb, xr, sc):
            for yy in range(int(ya), int(yb) + 1, 4):
                xs = xs_at(f, C(0xA3), yy + 0.5, un)
                if len(xs) > 2:
                    for p, q in zip(xs[::2], xs[1::2]):
                        if p > sc + stem * 0.3: xr = min(xr, p - stem * 0.3)
                elif xs and xs[-1] - xs[0] > stem * 1.6: return None   # runs into the top curve
            return xr
        cand = None
        if h < bar * 2.2:
            # first choice: a bar of the same thickness above the existing one
            ny0 = y1 + h * 0.9; sh = stem_c(ny0 + h / 2) - stem_c((y0 + y1) / 2 - h * 1.5)
            xr = clear_right(ny0, ny0 + h, iv[1] + sh, stem_c(ny0 + h / 2))
            if xr is not None and abs(sh) < stem * 1.5 and xr - (iv[0] + sh) > stem * 1.4:
                cand = (iv[0] + sh, xr, ny0, ny0 + h)
            else:
                # heavy weights: a thinner bar between the existing bar and the foot
                foot = 0
                for yy in range(y0 - 8, 0, -4):
                    xs = xs_at(f, C(0xA3), yy + 0.5, un)
                    if len(xs) >= 2 and max(q - p for p, q in zip(xs[::2], xs[1::2])) > stem * 1.6:
                        foot = yy + 4; break
                hb = min(h, (y0 - foot) / 2.6)
                if hb >= h * 0.5:
                    ny0 = foot + (y0 - foot) / 2 - hb / 2
                    sh = stem_c(ny0 + hb / 2) - stem_c(y1 + h * 0.6)
                    if abs(sh) < stem * 1.5:
                        cand = (iv[0] + sh, iv[1] + sh, ny0, ny0 + hb)
        if cand:
            xl, xr, ya, yb = cand
            def lira(pen):
                draw_contours(pen, contours_of(f, C(0xA3)))
                contour(pen, S([(xl, ya), (xr, ya), (xr, yb), (xl, yb)]))
            add("uni20A4", [0x20A4], glyph_from(lira), adv(f, C(0xA3)), "Trebuchet coverage"); lira_ok = True
    if not lira_ok:
        added.setdefault("not drawn", []).append("uni20A4 (could not find the bar of the pound sign)")
    # peseta: P followed by a smaller ts
    k = 0.8; Pw = adv(f, 'P'); Pr = Pw - bounds(f, 'P', un)[2]
    tL = bounds(f, 't', un)[0]; tw = adv(f, 't'); sw = adv(f, 's')
    x_t = Pw - Pr * 0.6 - tL * k
    x_s = x_t + tw * k * 0.92
    cs = contours_of(f, 'P') + shifted(contours_of(f, 't', un), x_t, 0, k) + shifted(contours_of(f, 's', un), x_s, 0, k)
    cs = cs[:len(contours_of(f, 'P'))] + [[(x + sl * y, y, on) for x, y, on in c] for c in cs[len(contours_of(f, 'P')):]]
    add("uni20A7", [0x20A7], G(cs), x_s + sw * k, "Trebuchet coverage")
    # tenge: a T with a second bar above
    tb = bounds(f, 'T', un); kk = (capH - bar * 2.1) / capH
    tc = [[(x - sl * y + sl * y * kk, y * kk, on) for x, y, on in c] for c in contours_of(f, 'T')]
    def tenge(pen):
        draw_contours(pen, tc)
        contour(pen, S([(tb[0], capH - bar), (tb[2], capH - bar), (tb[2], capH), (tb[0], capH)]))
    add("uni20B8", [0x20B8], glyph_from(tenge), adv(f, 'T'), "Trebuchet coverage")
    # care of: small c over small o with the fraction slash, spaced by their ink
    kc = 0.62; fr = C(0x2044); frb = bounds(f, fr, un); gapc = max(stem * 0.45, 70)
    cb_ = bounds(f, 'c', un); ob_ = bounds(f, 'o', un)
    cdy = capH - xh * kc
    c_right = cb_[2] * kc; c_mid = cdy + xh * kc / 2
    def slash_left(y): return xs_at(f, fr, y, un)[0]
    def slash_right(y): return xs_at(f, fr, y, un)[-1]
    fdx = max(c_right + gapc - slash_left(cdy + 1), c_right + gapc * 0.3 - frb[0] - (frb[2] - frb[0]) * 0.55)
    o_mid = xh * kc / 2
    odx = fdx + slash_right(xh * kc - 1) + gapc - ob_[0] * kc
    cs = (shifted(contours_of(f, 'c', un), 0, cdy, kc) + shifted(contours_of(f, fr, un), fdx, 0) +
          shifted(contours_of(f, 'o', un), odx, 0, kc))
    cs = [[(x + sl * y, y, on) for x, y, on in c] for c in cs]
    add("uni2105", [0x2105], G(cs), odx + adv(f, 'o') * kc, "Trebuchet coverage")
    # f ligatures as their own characters (Fira's ligature glyphs, copied so the ligature feature keeps its own)
    for cp, lg in ((0xFB00, 'f_f'), (0xFB03, 'f_f_i'), (0xFB04, 'f_f_l')):
        if lg in f['glyf'].glyphs:
            add(f"uni{cp:04X}", [cp], copied(f, lg), adv(f, lg), "Trebuchet coverage")
    stw = adv(f, 's')
    add("uniFB06", [0xFB06], G(contours_of(f, 's') + shifted(contours_of(f, 't'), stw - stem * 0.15)),
        stw - stem * 0.15 + adv(f, 't'), "Trebuchet coverage")
    # geometric shapes, centred on the minus sign
    tline = max(stem * 0.55, 30)
    def square(side, hollow):
        sb = side * 0.18
        def d(pen):
            x0, y0 = sb, axis - side / 2
            contour(pen, S([(x0, y0), (x0 + side, y0), (x0 + side, y0 + side), (x0, y0 + side)]))
            if hollow:
                t = min(tline, side * 0.2)
                contour(pen, S([(x0 + t, y0 + t), (x0 + t, y0 + side - t), (x0 + side - t, y0 + side - t), (x0 + side - t, y0 + t)]), hole=True)
        return glyph_from(d), side + 2 * sb
    def circle(dia, hollow):
        sb = dia * 0.16; r = dia / 2
        def d(pen):
            cx = sb + r
            contour(pen, S(arc(cx, axis, r, 0, 360)[:-1]))
            if hollow:
                t = min(tline, dia * 0.18)
                contour(pen, S(arc(cx, axis, r - t, 360, 0)[:-1]), hole=True)
        return glyph_from(d), dia + 2 * sb
    big, small = capH * 0.66, capH * 0.36
    for cp, (g, a) in ((0x25A0, square(big, False)), (0x25A1, square(big, True)), (0x25AA, square(small, False)),
                       (0x25AB, square(small, True)), (0x25CF, circle(big * 1.08, False)), (0x25CB, circle(big * 1.08, True)),
                       (0x25E6, circle(small * 1.1, True))):
        add(f"uni{cp:04X}", [cp], g, a, "Trebuchet coverage" if cp not in (0x25A0, 0x25CB) else "improvements")

    # ---------- 2. improvements: keys, bitcoin, manat
    P = dict(key_t=max(36, round(bar * 0.85)), key_x0=stem * 0.9, key_x1=stem * 0.9 + capH * 1.02,
             key_y0=0, key_y1=capH, key_adv=stem * 1.8 + capH * 1.02)
    for c in (0x238B, 0x2318, 0x2325, 0x21E7, 0x232B, 0x23CE, 0x21B5, 0x21E5, 0x21E4):
        g, a = keys(c, P)
        if sl:
            pen = TTGlyphPen(None); g.draw(TransformPen(pen, Transform(1, 0, sl, 1, 0, 0)), f['glyf']); g = pen.glyph()
        add(f"uni{c:04X}", [c], g, a, "improvements")
    bb = bounds(f, 'B', un)
    def btc(pen):
        draw_contours(pen, contours_of(f, 'B'))
        Wb = bb[2] - bb[0]; bw = stem * 0.55
        for cx in (bb[0] + 0.30 * Wb, bb[0] + 0.58 * Wb):
            for ya, yb_ in ((capH - 40, capH + 190), (-190, 40)):
                contour(pen, S([(cx - bw / 2, ya), (cx + bw / 2, ya), (cx + bw / 2, yb_), (cx - bw / 2, yb_)]))
    add("uni20BF", [0x20BF], glyph_from(btc), adv(f, 'B'), "improvements")
    fw = adv(f, 'zero')
    def manat(pen):
        m = fw * 0.1; x0, x1 = m, fw - m; R = (x1 - x0) / 2; cx = (x0 + x1) / 2; cy = xh * 1.02 - R
        st_ = min(stem, R * 0.34)
        contour(pen, S(arc(cx, cy, R, 0, 180) + arc(cx, cy, R - st_, 180, 0)))
        for lx in (x0, x1 - st_):
            contour(pen, S([(lx, 0), (lx + st_, 0), (lx + st_, cy + 1), (lx, cy + 1)]))
        contour(pen, S([(cx - st_ / 2, 0), (cx + st_ / 2, 0), (cx + st_ / 2, capH), (cx - st_ / 2, capH)]))
    add("uni20BC", [0x20BC], glyph_from(manat), fw, "Trebuchet coverage")
    A.install()

    # ---------- names and flags
    n = f['name']
    cp0 = n.getDebugName(0).rstrip(); cp0 = (cp0 if cp0.endswith('.') else cp0 + '.') + MOD
    full = typo_family if typo == "Regular" else f"{typo_family} {typo}"
    n.removeNames(nameID=7)
    set_names(f, family, st2, typo_family=typo_family, typo_style=typo, ps=ps, version=version, copyright=cp0,
              extra={4: full, 10: desc, 3: f"{version};RZNT;{ps}",
                     8: "Rizonetech / Impossible OS (modifications); Carrois Corporate GbR & Edenspiekermann AG (original)"},
              replace=(("Fira Sans", typo_family), ("FiraSans", "Terbium")))
    n.names = [r for r in n.names if r.platformID != 1]
    n.removeNames(nameID=10); n.setName(desc, 10, 3, 1, 0x409)
    for nid in (16, 17):
        if typo_family == family and nid in (16, 17) and typo in ("Regular", "Italic", "Bold", "Bold Italic"):
            n.removeNames(nameID=nid)   # RIBBI members need no typographic names
    for r in n.names:
        if r.nameID not in (0, 8, 9, 10, 11, 12, 13, 14) and 'Fira' in r.toUnicode():
            raise SystemExit(f"leftover Fira name in {ps} name {r.nameID}: {r.toUnicode()}")
    o = f['OS/2']; o.usWeightClass = weight; o.achVendID = "RZNT"; o.fsType = 0
    sel = o.fsSelection & ~(1 | 32 | 64)
    if 'Italic' in st2: sel |= 1
    if 'Bold' in st2: sel |= 32
    if st2 == 'Regular' and family == typo_family: sel |= 64
    o.fsSelection = sel
    f['head'].macStyle = (1 if 'Bold' in st2 else 0) | (2 if 'Italic' in st2 else 0)
    f['head'].fontRevision = float(version)
    return f, added
