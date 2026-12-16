"""Build Vanadium (Impossible OS's Verdana slot) from DejaVu Sans 2.37.
usage: python3 build_vanadium.py DEJAVU_TTF_DIR OUT_DIR"""
import sys, os, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import *
from symbols import keys
from fontTools.ttLib import TTFont
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen

SRC, OUT = sys.argv[1], sys.argv[2]
VERSION = "1.000"
MOD = " Modifications (c) 2026 Rizonetech / Impossible OS."
DESC = ("Vanadium is the Impossible OS humanist sans for documents that ask for Verdana. It is a modified version of "
        "DejaVu Sans 2.37 (Bitstream Vera licence with DejaVu and Arev additions) with extra symbols, fraction and figure "
        "features, a slashed zero, a clearer I and l (ss01), and fuller ExtraLight and Oblique styles.")
SLANT = math.tan(math.radians(11))
# (source file, out file, upright source for the gap fill, family, name-2 style, typo style, weight, ps)
STYLES = [
    ("DejaVuSans.ttf", "Vanadium-Regular", None, "Vanadium", "Regular", "Regular", 400),
    ("DejaVuSans-Bold.ttf", "Vanadium-Bold", None, "Vanadium", "Bold", "Bold", 700),
    ("DejaVuSans-Oblique.ttf", "Vanadium-Oblique", "DejaVuSans.ttf", "Vanadium", "Italic", "Oblique", 400),
    ("DejaVuSans-BoldOblique.ttf", "Vanadium-BoldOblique", "DejaVuSans-Bold.ttf", "Vanadium", "Bold Italic", "Bold Oblique", 700),
    ("DejaVuSans-ExtraLight.ttf", "Vanadium-ExtraLight", None, "Vanadium ExtraLight", "Regular", "ExtraLight", 200),
    ("DejaVuSansCondensed.ttf", "VanadiumCondensed-Regular", None, "Vanadium Condensed", "Regular", "Condensed", 400),
    ("DejaVuSansCondensed-Bold.ttf", "VanadiumCondensed-Bold", None, "Vanadium Condensed", "Bold", "Condensed Bold", 700),
    ("DejaVuSansCondensed-Oblique.ttf", "VanadiumCondensed-Oblique", "DejaVuSansCondensed.ttf", "Vanadium Condensed", "Italic", "Condensed Oblique", 400),
    ("DejaVuSansCondensed-BoldOblique.ttf", "VanadiumCondensed-BoldOblique", "DejaVuSansCondensed-Bold.ttf", "Vanadium Condensed", "Bold Italic", "Condensed Bold Oblique", 700),
]

def rec(f, n):
    gs = f.getGlyphSet(); p = DecomposingRecordingPen(gs); gs[n].draw(p); return p.value

def copied(src, name, tf=None):
    cs = contours_of(src, name, tf)
    return glyph_from(lambda pen: draw_contours(pen, cs))

def slant_origin(up, ob):
    """y about which DejaVu's oblique was skewed, from the bottom-left of H."""
    xu = xs_at(up, 'H', 0.7)[0]; xo = xs_at(ob, 'H', 0.7)[0]
    return -(xo - xu) / SLANT

def build(srcfile, outname, upfile, family, st2, typo, weight):
    f = load(os.path.join(SRC, srcfile)); cm = f.getBestCmap()
    oblique = 'Oblique' in typo
    sl = SLANT if oblique else 0.0
    un = Transform(1, 0, -sl, 1, 0, 0)
    A = Adder(f, {None: f})
    added = {}
    def add(name, cps, g_adv, why):
        if name in f['glyf'].glyphs or A.has(name): return
        if any(c in cm for c in cps): return
        A.same(name, cps, *g_adv); added.setdefault(why, []).append(name)
    # ---------- 1. oblique gap fill from the matching upright
    if upfile:
        up = load(os.path.join(SRC, upfile)); ucm = up.getBestCmap()
        y0 = slant_origin(up, f)
        sk = Transform(1, 0, sl, 1, -sl * y0, 0)
        for c, n in sorted(ucm.items()):
            if c in cm: continue
            if 0x2D30 <= c <= 0x2D7F or 0x1680 <= c <= 0x16FF:       # Tifinagh, Ogham, Runic: slant
                add(f"uni{c:04X}" if c <= 0xFFFF else f"u{c:05X}", [c], (copied(up, n, sk), adv(up, n)), "oblique: slanted from upright")
            elif 0x1D400 <= c <= 0x1D7FF:                              # math sans-serif letters: style is fixed, copy as is
                add(f"u{c:05X}", [c], (copied(up, n), adv(up, n)), "oblique: math letters and digits (style fixed by Unicode)")
    # ---------- 2. ExtraLight gap fill: glyphs that are identical in DejaVu Book and Bold
    if 'ExtraLight' in typo:
        bk = load(os.path.join(SRC, "DejaVuSans.ttf")); bd = load(os.path.join(SRC, "DejaVuSans-Bold.ttf"))
        bcm, dcm = bk.getBestCmap(), bd.getBestCmap()
        for c, n in sorted(bcm.items()):
            if c in cm or c not in dcm: continue
            if adv(bk, n) != adv(bd, dcm[c]) or rec(bk, n) != rec(bd, dcm[c]): continue
            add(f"uni{c:04X}" if c <= 0xFFFF else f"u{c:05X}", [c], (copied(bk, n), adv(bk, n)), "extralight: weight-independent symbols from Book")
    # ---------- measurements
    hy = ys_at(f, 'H', 300.3, un) if False else None
    hxs = [x - sl * 300.3 for x in xs_at(f, 'H', 300.3)]
    stem = hxs[1] - hxs[0]
    hb = ys_at(f, 'H', (hxs[1] + hxs[2]) / 2 + sl * 700)  # crossbar sits near 700 in DejaVu
    bar = hb[1] - hb[0]
    capH = bounds(f, 'H', un)[3]
    # ---------- 3. keys (⎋ everywhere; the whole set where the style lacks it)
    ref = load(os.path.join(SRC, "DejaVuSans.ttf")); kb = bounds(ref, 'uni2318'); kad = adv(ref, 'uni2318')
    P = dict(key_t=max(40, round(bar * 0.9)), key_x0=kb[0], key_x1=kb[2], key_y0=kb[1], key_y1=kb[3], key_adv=kad)
    if 'Condensed' in typo:
        k = adv(f, 'H') / adv(ref, 'H'); P.update(key_x0=kb[0]*k, key_x1=kb[2]*k, key_adv=kad*k)
    for c in (0x238B, 0x2318, 0x2325, 0x21E7, 0x232B, 0x23CE, 0x21B5, 0x21E5, 0x21E4):
        g, a = keys(c, P)
        if sl: g = copied_skew(g, sl, f)
        add(f"uni{c:04X}", [c], (g, a), "keys")
    # ---------- 4. ₿ bitcoin, ₼ manat
    bb = bounds(f, 'B', un)
    def btc(pen):
        draw_contours(pen, contours_of(f, 'B'))
        W = bb[2] - bb[0]; bw = stem * 0.55
        for cx in (bb[0] + 0.30 * W, bb[0] + 0.58 * W):
            for ya, yb_ in ((capH - 40, capH + 190), (-190, 40)):
                contour(pen, skew([(cx - bw/2, ya), (cx + bw/2, ya), (cx + bw/2, yb_), (cx - bw/2, yb_)], sl))
    add("uni20BF", [0x20BF], (glyph_from(btc), adv(f, 'B')), "currency")
    # manat: an arch on two legs with a centre stroke, set on the figure width
    fw = adv(f, 'zero'); xh = bounds(f, 'x', un)[3]
    def manat(pen):
        m = fw * 0.12; x0, x1 = m, fw - m; R = (x1 - x0) / 2; cx = (x0 + x1) / 2; cy = xh * 1.02 - R
        stem_ = min(stem, R * 0.34)
        o = arc(cx, cy, R, 0, 180); i_ = arc(cx, cy, R - stem_, 180, 0)
        contour(pen, skew(o + i_, sl))                                     # arch
        for lx in (x0, x1 - stem_):                                         # legs
            contour(pen, skew([(lx, 0), (lx + stem_, 0), (lx + stem_, cy + 1), (lx, cy + 1)], sl))
        contour(pen, skew([(cx - stem_/2, 0), (cx + stem_/2, 0), (cx + stem_/2, capH), (cx - stem_/2, capH)], sl))
    add("uni20BC", [0x20BC], (glyph_from(manat), fw), "currency")
    # ---------- 5. slashed zero, ss01 I and l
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
    # ---------- 6. denominators (only where all ten superior figures exist)
    supc = (0x2070, 0xB9, 0xB2, 0xB3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079)
    figs = [cm[0x30 + i] for i in range(10)]
    have_figs = all(c in cm for c in supc) and all(0x2080 + i in cm for i in range(10)) and 'onequarter' in f['glyf'].glyphs
    if have_figs:
        sups = [cm[c] for c in supc]; infs = [cm[0x2080 + i] for i in range(10)]
        q = f['glyf']['onequarter']
        off = [c for c in q.components if c.glyphName == cm[0x2074]][0].y
        dn = [f"{n}.dnom" for n in figs]
        for i in range(10):
            cs = [[(x, y + off, on) for x, y, on in c] for c in contours_of(f, sups[i])]
            add(dn[i], [], (glyph_from(lambda pen, cs=cs: draw_contours(pen, cs)), adv(f, sups[i])), "features")
    A.install()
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
    fea += 'feature ss01 { featureNames { name "Clear I and l"; }; sub I by I.ss01; sub l by l.ss01; } ss01;\n'
    merge_fea(f, fea, 'GSUB')
    # ---------- names and flags
    n = f['name']; cp = n.getDebugName(0).rstrip(); cp = (cp if cp.endswith('.') else cp + '.') + MOD
    ps = outname
    full = (family + ("" if st2 == "Regular" else " " + st2)) if typo in ("Regular", "Bold", "Condensed", "Condensed Bold") else f"Vanadium {typo}"
    if typo == "Regular": full = "Vanadium"
    set_names(f, family, st2, typo_family="Vanadium", typo_style=typo, ps=ps, version=VERSION, copyright=cp,
              extra={4: full, 10: DESC, 8: "Rizonetech / Impossible OS (modifications); DejaVu fonts team (original)"},
              replace=(("DejaVu Sans", "Vanadium"), ("DejaVuSans", "Vanadium")))
    f['name'].names = [r for r in f['name'].names if r.platformID != 1]   # Windows/Unicode names only
    o = f['OS/2']; o.usWeightClass = weight; o.achVendID = "RZNT"
    sel = o.fsSelection & ~(1 | 32 | 64)
    if 'Italic' in st2: sel |= 1
    if 'Bold' in st2: sel |= 32
    if st2 == 'Regular': sel |= 64
    o.fsSelection = sel
    f['head'].macStyle = (1 if 'Bold' in st2 else 0) | (2 if 'Italic' in st2 else 0)
    f['head'].fontRevision = float(VERSION)
    return f, added

def copied_skew(g, sl, f):
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    pen = TTGlyphPen(None); g.draw(TransformPen(pen, Transform(1, 0, sl, 1, 0, 0)), f['glyf']); return pen.glyph()

if __name__ == "__main__":
    os.makedirs(f"{OUT}/fonts/ttf", exist_ok=True)
    log = []
    for st in STYLES:
        f, added = build(*st)
        f.save(f"{OUT}/fonts/ttf/{st[1]}.ttf")
        line = f"{st[1]}: " + "; ".join(f"{k} {len(v)}" for k, v in added.items())
        print(line); log.append(line)
    open(f"{OUT}/build-log.txt", "w").write("\n".join(log) + "\n")
