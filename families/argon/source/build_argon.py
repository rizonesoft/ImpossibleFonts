"""Build Argon (Impossible OS's Arial slot) from Arimo 1.341 (SIL OFL 1.1).
usage: python3 build_argon.py ARIMO_DIR OUT_DIR"""
import sys, os, math, unicodedata, io, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import *
from symbols import *
from hooks import palatal, mirrored
from fontTools.varLib import instancer
from fontTools.ttLib.tables._g_l_y_f import Glyph

SRC, OUT = sys.argv[1], sys.argv[2]
FAMILY, PS, VERSION = "Argon", "Argon", "1.000"
COPY = ("Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo). "
        "Modifications (c) 2026 Rizonetech / Impossible OS.")
DESC = ("Argon is the Impossible OS sans serif for documents that ask for Arial. It is a modified version of Arimo "
        "(SIL Open Font License 1.1) with the same advance widths, plus extra symbols, fraction and figure features, "
        "a slashed zero, a clearer I and l (ss01) and hinted static fonts.")
WIN_ASC, WIN_DESC = 1854, 434

def fig_names(m):
    cm = m.getBestCmap()
    return [cm[0x30 + i] for i in range(10)]
def sup_names(m):
    cm = m.getBestCmap()
    return [cm[c] for c in (0x2070, 0xB9, 0xB2, 0xB3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079)]
def inf_names(m):
    cm = m.getBestCmap()
    return [cm[0x2080 + i] for i in range(10)]

def build_style(italic):
    src = os.path.join(SRC, "Arimo-Italic[wght].ttf" if italic else "Arimo[wght].ttf")
    vf = load(src)
    masters = {w: instancer.instantiateVariableFont(TTFont(src), {"wght": w}) for w in (400, 700)}
    m4 = masters[400]; cm = m4.getBestCmap()
    A = Adder(vf, masters)
    # slant measured from the I stem
    xa = xs_at(m4, 'I', 50)[0]; xb = xs_at(m4, 'I', 1350)[0]; slant = (xb - xa) / 1300.0
    if not italic: slant = 0.0
    capH, xH = 1409, 1082
    # ------------------------------------------------ weight-invariant symbol parameters (from Arimo's own box/arrow glyphs)
    P = dict(light=145, heavy=290, x0=-10, x1=1461, y0=-621, y1=1864, cx=725.5, cy=621.5, adv=1451,
             bx0=0, bx1=1451,
             ui_light=150, ui_heavy=255, ui_x0=170, ui_y0=40, ui_w=1060, ui_h=1180, ui_adv=1400,
             tri_x0=414, tri_y0=0, tri_s=1198, tri_t=120, tri_adv=2027,
             dia_cx=700, dia_cy=612, dia_r=640, dia_adv=1400,
             star_cx=780, star_cy=600, star_r=700, star_adv=1560,
             ar_x0=418, ar_x1=1630, ar_cy=540, ar_hh=300, ar_t2=86, ar_adv=2048,
             v_cx=512, v_cy=545, v_adv=1024, diag_adv=1366,
             key_t=118, key_x0=200, key_x1=1500, key_y0=0, key_y1=1300, key_adv=1700)
    # ---------------- box drawing and blocks
    for cp in list(range(0x2500, 0x2580)):
        if cp in cm: continue
        A.same(f"uni{cp:04X}", [cp], *box_drawing(cp, P))
    for cp in range(0x2580, 0x25A0):
        if cp in cm: continue
        A.same(f"uni{cp:04X}", [cp], *block_element(cp, P))
    # ---------------- arrows
    ar = contours_of(m4, 'arrowright')
    for cp, ang in ((0x2196, 135), (0x2197, 45), (0x2198, -45), (0x2199, -135)):
        A.same(f"uni{cp:04X}", [cp], *arrow_diag(ar, ang, P))
    for cp, d in ((0x21D0, 'left'), (0x21D2, 'right'), (0x21D4, 'lr'), (0x21D1, 'up'), (0x21D3, 'down'), (0x21D5, 'ud')):
        A.same(f"uni{cp:04X}", [cp], *arrow_double(d, P))
    # ---------------- keys and UI
    for cp in (0x21B5, 0x23CE, 0x21E7, 0x232B, 0x2318, 0x2325, 0x21E5, 0x21E4, 0x238B):
        A.same(f"uni{cp:04X}", [cp], *keys(cp, P))
    for cp, h, c in ((0x2713, 0, 0), (0x2714, 1, 0), (0x2717, 0, 1), (0x2718, 1, 1)):
        A.same(f"uni{cp:04X}", [cp], *check(h, c, P))
    for cp, d, o in ((0x25B3, 'up', 1), (0x25BD, 'down', 1), (0x25B7, 'right', 1), (0x25C1, 'left', 1), (0x25B6, 'right', 0), (0x25C0, 'left', 0)):
        A.same(f"uni{cp:04X}", [cp], *triangle(d, o, P))
    A.same("uni25C6", [0x25C6], *diamond(0, P)); A.same("uni25C7", [0x25C7], *diamond(1, P))
    A.same("uni2605", [0x2605], *star(0, P)); A.same("uni2606", [0x2606], *star(1, P))
    # ---------------- weight-dependent additions
    figs, sups, infs = fig_names(m4), sup_names(m4), inf_names(m4)
    per = {k: {} for k in ('midline', 'diam', 'btc', 'zero', 'I', 'l')}
    dnom_off = {}; frac_tpl = {}
    for w, m in masters.items():
        mcm = m.getBestCmap()
        my = sum(ys_at(m, mcm[0x2212], 600)) / 2          # math axis (centre of minus)
        mt = -(lambda v: v[0] - v[1])(ys_at(m, mcm[0x2212], 600))  # minus thickness
        pb = bounds(m, 'period')
        per['midline'][w] = (comp_glyph([('ellipsis', 0, my - (pb[1] + pb[3]) / 2)]), adv(m, 'ellipsis'))
        # ⌀ diameter sign
        def dia(pen, my=my, mt=mt):
            R = 560; cx = 680; cy = capH / 2
            ring(pen, cx, cy, R, R - mt)
            e = (R + 90) / math.sqrt(2)
            contour(pen, stroke_line([(cx - e, cy - e), (cx + e, cy + e)], mt))
        per['diam'][w] = (glyph_from(dia), 1360)
        # ₿ bitcoin: B plus two bars above and below, in unslanted space
        stemL, stemR = [x - slant*700 for x in xs_at(m, 'B', 700)[:2]] if False else (None, None)
        bxs = xs_at(m, 'B', 700); st = (xs_at(m, 'H', 300)[1] - xs_at(m, 'H', 300)[0])
        bb = bounds(m, 'B', Transform(1, 0, -slant, 1, 0, 0))
        def btc(pen, m=m, st=st, bb=bb):
            draw_contours(pen, contours_of(m, 'B'))
            W = bb[2] - bb[0]; bw = st * 0.55
            for c in (bb[0] + 0.30*W, bb[0] + 0.58*W):
                for ya, yb_ in ((capH - 40, capH + 190), (-190, 40)):
                    contour(pen, skew([(c - bw/2, ya), (c + bw/2, ya), (c + bw/2, yb_), (c - bw/2, yb_)], slant))
        per['btc'][w] = (glyph_from(btc), adv(m, 'B'))
        # slashed zero: floating slash inside the counter
        T = Transform(1, 0, -slant, 1, 0, 0)
        ixs = xs_at(m, 'zero', 703.3, T); iys = ys_at(m, 'zero', 569.7 if not italic else 569.7, T)
        inner_l, inner_r = ixs[1], ixs[2]; inner_b, inner_t = iys[1], iys[2]
        rx, ry = (inner_r - inner_l) / 2, (inner_t - inner_b) / 2
        zcx, zcy = (inner_l + inner_r) / 2, (inner_b + inner_t) / 2
        hb = ys_at(m, 'H', 700); zt = (hb[1] - hb[0]) * 0.92
        ang = math.atan2(ry, rx * 0.9); ux, uy = math.cos(ang), math.sin(ang)
        dmax = 1 / math.sqrt((ux/rx)**2 + (uy/ry)**2)
        L = dmax * 0.92 - zt * 0.9
        def zero(pen, m=m, zcx=zcx, zcy=zcy, ux=ux, uy=uy, L=L, zt=zt):
            draw_contours(pen, contours_of(m, 'zero'))
            contour(pen, skew(stroke_line([(zcx - ux*L, zcy - uy*L), (zcx + ux*L, zcy + uy*L)], zt), slant))
        per['zero'][w] = (glyph_from(zero), adv(m, 'zero'))
        # ss01 I with serifs
        ia, ib = [x - slant*700 for x in xs_at(m, 'I', 700)]
        stem = ib - ia; s = 0.85 * stem; h = (hb[1] - hb[0]) * 0.95
        lsb_old = ia; sb_new = 0.55 * lsb_old
        dx = sb_new + s - ia
        newadv = stem + 2*s + 2*sb_new
        def Iss(pen, m=m, ia=ia, ib=ib, s=s, h=h, dx=dx):
            cs = [[(x + dx, y, on) for x, y, on in c] for c in contours_of(m, 'I')]
            draw_contours(pen, cs)
            for ya, yb_ in ((0, h), (capH - h, capH)):
                contour(pen, skew([(ia + dx - s, ya), (ib + dx + s, ya), (ib + dx + s, yb_), (ia + dx - s, yb_)], slant))
        per['I'][w] = (glyph_from(Iss), newadv)
        # ss01 l with a tail
        la, lb = [x - slant*700 for x in xs_at(m, 'l', 700)]
        lt = lb - la; r_in = 1.05 * lt; R = r_in + lt
        top = bounds(m, 'l')[3]
        Cx, Cy = lb + r_in, R - 20
        end_a = -58
        right_ink = Cx + R * math.cos(math.radians(end_a))
        rsb_old = adv(m, 'l') - (lb)
        ladv = right_ink + 0.75 * rsb_old
        def lss(pen, la=la, lb=lb, Cx=Cx, Cy=Cy, R=R, r_in=r_in, top=top):
            contour(pen, skew([(la, Cy - 10), (lb, Cy - 10), (lb, top), (la, top)], slant))
            o = arc(Cx, Cy, R, 180, 360 + end_a); i = arc(Cx, Cy, r_in, 360 + end_a, 180)
            contour(pen, skew(o + i, slant))
        per['l'][w] = (glyph_from(lss), ladv)
        # templates for denominators and fractions, read from Arimo's own ⅛ and ⅜
        g8 = m['glyf']['oneeighth']; dnom_off[w] = [c for c in g8.components if c.glyphName == sups[8]][0].y
        frac_tpl[w] = {'one': {c.glyphName: (c.x, c.y) for c in g8.components},
                       'three': {c.glyphName: (c.x, c.y) for c in m['glyf']['threeeighths'].components}}
    A.add("uni22EF", [0x22EF], per['midline']); A.add("uni2300", [0x2300], per['diam'])
    A.add("uni20BF", [0x20BF], per['btc']); A.add("zero.zero", [], per['zero'])
    A.add("I.ss01", [], per['I']); A.add("l.ss01", [], per['l'])
    # denominators: Arimo's superior figures moved down onto the baseline (as Arimo's own fractions do)
    dn = [f"{f}.dnom" for f in figs]
    for i in range(10):
        A.add(dn[i], [], {w: (comp_glyph([(sups[i], 0, dnom_off[w])]), adv(masters[w], sups[i])) for w in masters})
    # new vulgar fractions, laid out like Arimo's ⅛ (numerator 1) and ⅜ (other numerators)
    def ctr(m, g): b = bounds(m, g); return (b[0] + b[2]) / 2
    for cp in (0x2150, 0x2151, 0x2155, 0x2156, 0x2157, 0x2158, 0x2159, 0x215A, 0x2189):
        num, den = unicodedata.numeric(chr(cp)).as_integer_ratio() if False else (None, None)
        txt = {0x2150: (1, 7), 0x2151: (1, 9), 0x2155: (1, 5), 0x2156: (2, 5), 0x2157: (3, 5), 0x2158: (4, 5),
               0x2159: (1, 6), 0x215A: (5, 6), 0x2189: (0, 3)}[cp]
        pm = {}
        for w, m in masters.items():
            t1 = frac_tpl[w]['one'] if txt[0] == 1 else frac_tpl[w]['three']
            numg = sups[txt[0]]; deng = sups[txt[1]]
            nx = t1[sups[1]][0] if txt[0] == 1 else t1[sups[3]][0] + ctr(m, sups[3]) - ctr(m, numg)
            dx_, dy_ = t1[sups[8]]
            dx_ = dx_ + ctr(m, sups[8]) - ctr(m, deng)
            pm[w] = (comp_glyph([(numg, nx, 0), ('fraction', t1['fraction'][0], 0), (deng, dx_, dy_)]), adv(m, 'oneeighth'))
        A.add(f"uni{cp:04X}", [cp], pm)
    # capital-height forms for the case feature
    casemap = {}
    for cp in (0x28, 0x29, 0x5B, 0x5D, 0x7B, 0x7D, 0x2D, 0x2010, 0x2013, 0x2014, 0xAB, 0xBB, 0x2039, 0x203A, 0xA1, 0xBF, 0xB7, 0x40, 0x2022):
        g = cm.get(cp)
        if not g: continue
        pm = {}
        for w, m in masters.items():
            b = bounds(m, g)
            if cp in (0xA1, 0xBF): dy = capH - b[3]
            else: dy = capH / 2 - (b[1] + b[3]) / 2
            if cp in (0x28, 0x29, 0x5B, 0x5D, 0x7B, 0x7D): dy = min(dy, 180)
            src, ox, oy = g, 0, 0
            sg = m['glyf'][g]
            if sg.isComposite() and len(sg.components) == 1:   # avoid nested components
                src, ox, oy = sg.components[0].glyphName, sg.components[0].x, sg.components[0].y
            pm[w] = (comp_glyph([(src, ox, oy + dy)]), adv(m, g))
        A.add(g + ".case", [], pm); casemap[g] = g + ".case"
    # capitals that pair with lowercase Arimo already has (case mapping was one-sided)
    A.add("uniA7C4", [0xA7C4], {w: palatal(m, 'C', m.getBestCmap()[0xA794], 'c', slant) for w, m in masters.items()})
    A.add("uniA7C6", [0xA7C6], {w: palatal(m, 'Z', m.getBestCmap()[0x1D8E], 'z', slant) for w, m in masters.items()})
    A.add("uni2183", [0x2183], {w: mirrored(m, 'C', slant) for w, m in masters.items()})
    A.install()
    # ------------------------------------------------ OpenType features
    plus, minus, equal, pl, pr, hyph = cm[0x2B], cm[0x2212], cm[0x3D], cm[0x28], cm[0x29], cm[0x2D]
    supsign = [cm[c] for c in (0x207A, 0x207B, 0x207C, 0x207D, 0x207E)]
    infsign = [cm[c] for c in (0x208A, 0x208B, 0x208C, 0x208D, 0x208E)]
    J = lambda l: " ".join(l)
    fea = f"""
languagesystem DFLT dflt; languagesystem latn dflt;
@fig = [{J(figs)}]; @sup = [{J(sups)}]; @inf = [{J(infs)}]; @dnom = [{J(dn)}];
@sgn = [{plus} {hyph} {minus} {equal} {pl} {pr}];
@supsgn = [{supsign[0]} {supsign[1]} {supsign[1]} {supsign[2]} {supsign[3]} {supsign[4]}];
@infsgn = [{infsign[0]} {infsign[1]} {infsign[1]} {infsign[2]} {infsign[3]} {infsign[4]}];
feature sups {{ sub @fig by @sup; sub @sgn by @supsgn; }} sups;
feature subs {{ sub @fig by @inf; sub @sgn by @infsgn; }} subs;
feature sinf {{ sub @fig by @inf; }} sinf;
feature numr {{ sub @fig by @sup; }} numr;
feature dnom {{ sub @fig by @dnom; }} dnom;
feature frac {{
  lookup FRAC_SLASH {{ sub @fig [{cm[0x2F]} fraction]' @fig by fraction; }} FRAC_SLASH;
  lookup FRAC_NUMR {{ rsub @fig' fraction by @sup; rsub @fig' @sup by @sup; }} FRAC_NUMR;
  lookup FRAC_DNOM {{ sub [fraction @dnom] @fig' by @dnom; }} FRAC_DNOM;
}} frac;
feature ordn {{ sub @fig {cm[0x61]}' by {cm[0xAA]}; sub @fig {cm[0x6F]}' by {cm[0xBA]}; }} ordn;
feature zero {{ sub {figs[0]} by zero.zero; }} zero;
feature case {{ sub [{J(casemap.keys())}] by [{J(casemap.values())}]; }} case;
feature ss01 {{ featureNames {{ name "Clear I and l"; }}; sub I by I.ss01; sub l by l.ss01; }} ss01;
"""
    merge_fea(vf, fea, 'GSUB')
    return vf, masters

def finish_vf(vf, italic):
    o = vf["OS/2"]  # win metrics kept as Arimo has them (see docs)
    o.achVendID = "IMPO"
    vf['head'].fontRevision = float(VERSION)
    style = "Italic" if italic else "Regular"
    set_names(vf, FAMILY + " Variable", style, ps=f"{PS}Variable-{style}", version=VERSION, copyright=COPY,
              extra={10: DESC, 8: "Rizonetech / Impossible OS (modifications); original by Steve Matteson", 25: PS + "Variable" + ("Italic" if italic else "")},
              replace=(("Arimo-", "ArgonVariable-"), ("Arimo", "Argon")))
    return vf

def static(vf, w, italic):
    s = instancer.instantiateVariableFont(copy.deepcopy(vf), {"wght": w}, updateFontNames=False)
    wn = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}[w]
    ribbi = w in (400, 700)
    if italic: style = "Italic" if w == 400 else f"{wn} Italic"
    else: style = wn
    fam = FAMILY if ribbi else f"{FAMILY} {wn}"
    st2 = ("Bold " if w == 700 else "") + ("Italic" if italic else "")
    st2 = st2.strip() or "Regular"
    if not ribbi: st2 = "Italic" if italic else "Regular"
    ps = f"{PS}-{style.replace(' ', '')}"
    set_names(s, fam, st2, typo_family=FAMILY if not ribbi else None, typo_style=style if not ribbi else None,
              ps=ps, version=VERSION, copyright=COPY, extra={10: DESC}, replace=(("Arimo", "Argon"),))
    for nid in (25,): s['name'].removeNames(nameID=nid)
    if not ribbi:
        s['name'].removeNames(nameID=16); s['name'].removeNames(nameID=17)
        s['name'].setName(FAMILY, 16, 3, 1, 0x409); s['name'].setName(style, 17, 3, 1, 0x409)
    o = s['OS/2']; o.usWeightClass = w
    sel = o.fsSelection & ~(1 | 32 | 64)
    if italic: sel |= 1
    if w == 700: sel |= 32
    if not italic and w != 700: sel |= 64
    o.fsSelection = sel
    s['head'].macStyle = (1 if w == 700 else 0) | (2 if italic else 0)
    return s, ps

if __name__ == "__main__":
    import ttfautohint
    os.makedirs(f"{OUT}/fonts/variable", exist_ok=True); os.makedirs(f"{OUT}/fonts/ttf", exist_ok=True)
    os.makedirs(f"{OUT}/fonts/unhinted", exist_ok=True)
    for italic in (False, True):
        vf, masters = build_style(italic)
        vf = finish_vf(vf, italic)
        vpath = f"{OUT}/fonts/variable/{PS}{'-Italic' if italic else ''}[wght].ttf"
        vf.save(vpath); vf = load(vpath)
        for w in (400, 500, 600, 700):
            s, ps = static(vf, w, italic)
            up = f"{OUT}/fonts/unhinted/{ps}.ttf"; s.save(up)
            ttfautohint.ttfautohint(in_file=up, out_file=f"{OUT}/fonts/ttf/{ps}.ttf", windows_compatibility=True,
                                    hint_composites=True, no_info=True, default_script="latn", fallback_script="none")
            h = TTFont(f"{OUT}/fonts/ttf/{ps}.ttf"); h['head'].flags |= (1 << 3); h.save(f"{OUT}/fonts/ttf/{ps}.ttf")
            print("built", ps)
