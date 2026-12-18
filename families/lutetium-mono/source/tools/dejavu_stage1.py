"""Stage 1 for the DejaVu-based Impossible OS families (Thallium on DejaVu Sans Condensed,
Lutetium Mono on DejaVu Sans Mono): additions and features on the untouched DejaVu outlines.
Adapted from Vanadium's build_vanadium.py. Stage 2 (respacing to the Microsoft font's widths)
is in each family's build script."""
import os, math, unicodedata
from fontlib import *
from symbols import keys
from fontTools.ttLib import TTFont
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

SLANT = math.tan(math.radians(11))
MOD = " Modifications (c) 2026 Rizonetech / Impossible OS."


def rec(f, n):
    gs = f.getGlyphSet(); p = DecomposingRecordingPen(gs); gs[n].draw(p); return p.value


def copied(src, name, tf=None):
    cs = contours_of(src, name, tf)
    return glyph_from(lambda pen: draw_contours(pen, cs))


def slant_origin(up, ob):
    xu = xs_at(up, 'H', 0.7)[0]; xo = xs_at(ob, 'H', 0.7)[0]
    return -(xo - xu) / SLANT


def copied_skew(g, sl, f):
    pen = TTGlyphPen(None); g.draw(TransformPen(pen, Transform(1, 0, sl, 1, 0, 0)), f['glyf']); return pen.glyph()


def oblique_fill_kind(c, mono):
    """how a character missing from the oblique is filled from the upright, or None"""
    cat = unicodedata.category(chr(c)); nm = unicodedata.name(chr(c), '')
    if 0x2D30 <= c <= 0x2D7F or 0x1680 <= c <= 0x16FF:
        return 'slant', "oblique: Tifinagh and Ogham slanted from the upright"
    if 0x1D400 <= c <= 0x1D7FF:
        return 'copy', "oblique: math letters and digits (style fixed by Unicode)"
    if not mono:
        return None
    # Lutetium Mono: DejaVu keeps symbols upright in its obliques, so copy them upright
    if cat in ('So', 'Ps', 'Pe') and not ('ARABIC' in nm):
        return 'copy', "oblique: symbols and dingbats, upright as in DejaVu's own obliques"
    if cat in ('Lu', 'Ll') and 'LATIN' in nm:
        return 'slant', "oblique: Latin letters slanted from the upright"
    return None


def build(SRC, cfg, srcfile, outname, upfile, family, st2, typo, weight, version="1.000"):
    mono = cfg.get('mono', False); condensed = cfg.get('condensed', False)
    f = load(os.path.join(SRC, srcfile)); cm = f.getBestCmap()
    oblique = 'Oblique' in typo
    sl = SLANT if oblique else 0.0
    un = Transform(1, 0, -sl, 1, 0, 0)
    A = Adder(f, {None: f})
    added = {}
    cell = adv(f, 'H') if mono else None

    def add(name, cps, g_adv, why):
        if name in f['glyf'].glyphs or A.has(name): return
        if any(c in cm for c in cps): return
        g, a = g_adv
        if mono and a != 0: a = cell
        A.same(name, cps, g, a); added.setdefault(why, []).append(name)
    # ---------- 1. oblique gap fill from the matching upright
    if upfile:
        up = load(os.path.join(SRC, upfile)); ucm = up.getBestCmap()
        y0 = slant_origin(up, f)
        sk = Transform(1, 0, sl, 1, -sl * y0, 0)
        for c, n in sorted(ucm.items()):
            if c in cm: continue
            k = oblique_fill_kind(c, mono)
            if not k: continue
            nm = f"uni{c:04X}" if c <= 0xFFFF else f"u{c:05X}"
            if k[0] == 'slant':
                add(nm, [c], (copied(up, n, sk), adv(up, n)), k[1])
            else:
                add(nm, [c], (copied(up, n), adv(up, n)), k[1])
    # ---------- measurements
    hxs = [x - sl * 300.3 for x in xs_at(f, 'H', 300.3)]
    stem = hxs[1] - hxs[0]
    hb = ys_at(f, 'H', (hxs[1] + hxs[2]) / 2 + sl * 700)
    bar = hb[1] - hb[0]
    capH = bounds(f, 'H', un)[3]
    # ---------- 2. characters the Microsoft font has and DejaVu lacks (fraction slash, A ring acute)
    if 0x2044 not in cm:
        add("fraction", [0x2044], (copied(f, cm[0x2F]), adv(f, cm[0x2F])), "Microsoft-font coverage")
    for c, base, mk in ((0x01FA, 0xC5, 0xB4), (0x01FB, 0xE5, 0xB4)):
        if c in cm or base not in cm or mk not in cm: continue
        bb = bounds(f, cm[base], un); mb = bounds(f, cm[mk], un)
        ring_top = bb[3]
        gap = bar * 0.35
        dy = ring_top + gap - mb[1]
        dx = ((bb[0] + bb[2]) / 2) - ((mb[0] + mb[2]) / 2) + sl * dy
        cs = contours_of(f, cm[base]) + [[(x + dx, y + dy, on) for x, y, on in c_] for c_ in contours_of(f, cm[mk])]
        add(f"uni{c:04X}", [c], (glyph_from(lambda pen, cs=cs: draw_contours(pen, cs)), adv(f, cm[base])), "Microsoft-font coverage")
    # ---------- 3. keys
    ref = load(os.path.join(SRC, "DejaVuSans.ttf")); kb = bounds(ref, 'uni2318'); kad = adv(ref, 'uni2318')
    # Mono Oblique alone maps modifier capital OU to an empty glyph.
    if mono and 0x1D3D in cm and not f["glyf"][cm[0x1D3D]].numberOfContours:
        name = cm[0x1D3D]
        source = ref.getBestCmap()[0x1D3D]
        left, bottom, right, top = bounds(ref, source)
        x0, y0, x1, y1 = bounds(f, cm[0x1D3C], un)
        a, _, b, _ = bounds(ref, ref.getBestCmap()[0x1D3C])
        sx, sy = (x1 - x0) / (b - a), (y1 - y0) / (top - bottom)
        dx = (x0 + x1 - sx * (left + right)) / 2
        transform = Transform(1, 0, sl, 1, 0, 0).translate(dx, y0 - sy * bottom).scale(sx, sy)
        glyph = glyph_from(lambda pen: copy_outline(ref, source, pen, transform))
        glyph.recalcBounds(f["glyf"])
        f["glyf"][name] = glyph
        f["hmtx"][name] = (cell, glyph.xMin)
    P = dict(key_t=max(40, round(bar * 0.9)), key_x0=kb[0], key_x1=kb[2], key_y0=kb[1], key_y1=kb[3], key_adv=kad)
    if condensed:
        k = adv(f, 'H') / adv(ref, 'H'); P.update(key_x0=kb[0]*k, key_x1=kb[2]*k, key_adv=kad*k)
    if mono:
        m = cell * 0.09; P.update(key_x0=m, key_x1=cell - m, key_adv=cell)
    for c in (0x238B, 0x2318, 0x2325, 0x21E7, 0x232B, 0x23CE, 0x21B5, 0x21E5, 0x21E4):
        g, a = keys(c, P)
        if sl: g = copied_skew(g, sl, f)
        add(f"uni{c:04X}", [c], (g, a), "keys")
    # ---------- 4. bitcoin, manat
    bb = bounds(f, 'B', un)
    def btc(pen):
        draw_contours(pen, contours_of(f, 'B'))
        W = bb[2] - bb[0]; bw = stem * 0.55
        for cx in (bb[0] + 0.30 * W, bb[0] + 0.58 * W):
            for ya, yb_ in ((capH - 40, capH + 190), (-190, 40)):
                contour(pen, skew([(cx - bw/2, ya), (cx + bw/2, ya), (cx + bw/2, yb_), (cx - bw/2, yb_)], sl))
    add("uni20BF", [0x20BF], (glyph_from(btc), adv(f, 'B')), "currency")
    fw = adv(f, 'zero'); xh = bounds(f, 'x', un)[3]
    def manat(pen):
        m = fw * 0.12; x0, x1 = m, fw - m; R = (x1 - x0) / 2; cx = (x0 + x1) / 2; cy = xh * 1.02 - R
        stem_ = min(stem, R * 0.34)
        o = arc(cx, cy, R, 0, 180); i_ = arc(cx, cy, R - stem_, 180, 0)
        contour(pen, skew(o + i_, sl))
        for lx in (x0, x1 - stem_):
            contour(pen, skew([(lx, 0), (lx + stem_, 0), (lx + stem_, cy + 1), (lx, cy + 1)], sl))
        contour(pen, skew([(cx - stem_/2, 0), (cx + stem_/2, 0), (cx + stem_/2, capH), (cx - stem_/2, capH)], sl))
    add("uni20BC", [0x20BC], (glyph_from(manat), fw), "currency")
    # ---------- 5. slashed zero, ss01 I and l (proportional fonts only; DejaVu Mono already marks 0, I and l)
    if not mono:
        zx = xs_at(f, 'zero', 650.3, un); zy = ys_at(f, 'zero', (zx[1] + zx[2]) / 2 + sl * 650.3)
        if len(zx) >= 4 and len(zy) >= 4:
            il, ir, ib, it = zx[1], zx[2], zy[1], zy[2]
            rx, ry = (ir - il) / 2, (it - ib) / 2; zcx, zcy = (il + ir) / 2, (ib + it) / 2
            zt = min(bar * 0.92, rx * 0.6); ang = math.atan2(ry, rx * 0.9); ux, uy = math.cos(ang), math.sin(ang)
            L = 0.92 / math.sqrt((ux/rx)**2 + (uy/ry)**2) - zt * 0.5
            def zero(pen):
                draw_contours(pen, contours_of(f, 'zero'))
                contour(pen, skew(stroke_line([(zcx - ux*L, zcy - uy*L), (zcx + ux*L, zcy + uy*L)], zt), sl))
            add("zero.zero", [], (glyph_from(zero), adv(f, 'zero')), "features")
        ia, ib_ = [x - sl * 700 for x in xs_at(f, 'I', 700.3)]
        s = 0.85 * stem; h = bar * 0.95; sb = 0.55 * ia; dx = sb + s - ia
        def Iss(pen):
            draw_contours(pen, [[(x + dx, y, on) for x, y, on in c] for c in contours_of(f, 'I')])
            for ya, yb_ in ((0, h), (capH - h, capH)):
                contour(pen, skew([(ia + dx - s, ya), (ib_ + dx + s, ya), (ib_ + dx + s, yb_), (ia + dx - s, yb_)], sl))
        add("I.ss01", [], (glyph_from(Iss), (ib_ - ia) + 2*s + 2*sb), "features")
        la, lb = [x - sl * 700 for x in xs_at(f, 'l', 700.3)]
        lt = lb - la; r_in = 1.05 * lt; R = r_in + lt; top = bounds(f, 'l', un)[3]
        Cx, Cy = lb + r_in, R - 20; end_a = -58
        right_ink = Cx + R * math.cos(math.radians(end_a)); rsb = adv(f, 'l') - lb
        def lss(pen):
            contour(pen, skew([(la, Cy - 10), (lb, Cy - 10), (lb, top), (la, top)], sl))
            o = arc(Cx, Cy, R, 180, 360 + end_a); i_ = arc(Cx, Cy, r_in, 360 + end_a, 180)
            contour(pen, skew(o + i_, sl))
        add("l.ss01", [], (glyph_from(lss), right_ink + 0.75 * rsb), "features")
    # ---------- 6. denominators
    supc = (0x2070, 0xB9, 0xB2, 0xB3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079)
    figs = [cm[0x30 + i] for i in range(10)]
    have_figs = all(c in cm for c in supc) and all(0x2080 + i in cm for i in range(10)) and 'onequarter' in f['glyf'].glyphs
    if have_figs:
        sups = [cm[c] for c in supc]; infs = [cm[0x2080 + i] for i in range(10)]
        q = f['glyf']['onequarter']
        if q.isComposite():
            off = [c for c in q.components if c.glyphName == cm[0x2074]][0].y
        else:  # measure: the bottom of the 4 in the quarter vs the bottom of the superior 4
            off = -(bounds(f, cm[0x2074], un)[1] - 0) + 0
            off = -bounds(f, cm[0x2074], un)[1] + bounds(f, 'onequarter', un)[1] - 0
        dn = [f"{n}.dnom" for n in figs]
        for i in range(10):
            cs = [[(x - sl * off, y + off, on) for x, y, on in c] for c in contours_of(f, sups[i])]
            add(dn[i], [], (glyph_from(lambda pen, cs=cs: draw_contours(pen, cs)), adv(f, sups[i])), "features")
    A.install()
    cm = f.getBestCmap()
    # ---------- features
    J = " ".join
    fea = "languagesystem DFLT dflt; languagesystem latn dflt;\n"
    if have_figs:
        sg = [cm[c] for c in (0x2B, 0x2D, 0x2212, 0x3D, 0x28, 0x29)]
        ss = [cm[c] for c in (0x207A, 0x207B, 0x207B, 0x207C, 0x207D, 0x207E)]
        si = [cm[c] for c in (0x208A, 0x208B, 0x208B, 0x208C, 0x208D, 0x208E)]
        fea += f"""@fig = [{J(figs)}]; @sup = [{J(sups)}]; @inf = [{J(infs)}]; @dnom = [{J(dn)}];
feature sups {{ sub @fig by @sup; sub [{J(sg)}] by [{J(ss)}]; }} sups;
feature subs {{ sub @fig by @inf; sub [{J(sg)}] by [{J(si)}]; }} subs;
feature sinf {{ sub @fig by @inf; }} sinf;
feature numr {{ sub @fig by @sup; }} numr;
feature dnom {{ sub @fig by @dnom; }} dnom;
feature frac {{
  lookup FRAC_SLASH {{ sub @fig [{cm[0x2F]} {cm[0x2044]}]' @fig by {cm[0x2044]}; }} FRAC_SLASH;
  lookup FRAC_NUMR {{ rsub @fig' {cm[0x2044]} by @sup; rsub @fig' @sup by @sup; }} FRAC_NUMR;
  lookup FRAC_DNOM {{ sub [{cm[0x2044]} @dnom] @fig' by @dnom; }} FRAC_DNOM;
}} frac;
feature ordn {{ sub @fig {cm[0x61]}' by {cm[0xAA]}; sub @fig {cm[0x6F]}' by {cm[0xBA]}; }} ordn;
"""
    if "zero.zero" in f['glyf'].glyphs: fea += f"feature zero {{ sub {figs[0]} by zero.zero; }} zero;\n"
    if "I.ss01" in f['glyf'].glyphs:
        fea += 'feature ss01 { featureNames { name "Clear I and l"; }; sub I by I.ss01; sub l by l.ss01; } ss01;\n'
    merge_fea(f, fea, 'GSUB')
    # ---------- names and flags
    n = f['name']; cp = n.getDebugName(0).rstrip(); cp = (cp if cp.endswith('.') else cp + '.') + MOD
    TF = cfg['typo_family']
    if typo == "Regular": full = TF
    elif typo in ("Bold",): full = f"{TF} Bold"
    else: full = f"{TF} {typo}"
    set_names(f, family, st2, typo_family=TF, typo_style=typo, ps=outname, version=version, copyright=cp,
              extra={4: full, 10: cfg['desc'], 8: "Rizonetech / Impossible OS (modifications); DejaVu fonts team (original)",
                     3: f"{version};RZNT;{outname}"},
              replace=cfg['replace'])
    f['name'].names = [r for r in f['name'].names if r.platformID != 1]
    f['name'].removeNames(nameID=10); f['name'].setName(cfg['desc'], 10, 3, 1, 0x409)
    for r in f['name'].names:   # nothing of DejaVu's names may remain outside the licence texts and description
        if r.nameID not in (0, 8, 10, 13, 14) and 'DejaVu' in r.toUnicode():
            raise SystemExit(f"leftover DejaVu name in {outname} name {r.nameID}: {r.toUnicode()}")
    o = f['OS/2']; o.usWeightClass = weight; o.achVendID = "RZNT"
    sel = o.fsSelection & ~(1 | 32 | 64)
    if 'Italic' in st2: sel |= 1
    if 'Bold' in st2: sel |= 32
    if st2 == 'Regular': sel |= 64
    o.fsSelection = sel
    f['head'].macStyle = (1 if 'Bold' in st2 else 0) | (2 if 'Italic' in st2 else 0)
    f['head'].fontRevision = float(version)
    return f, added
