"""Build Calcium (Impossible OS replacement for Cambria) from Caladea.
usage: python3 -I build_calcium.py CALADEA_DIR OUT_DIR [--only-viet]
Never changes an existing outline, advance width or existing kerning value."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttkit, symbols, calcium_viet

SRC, OUT = sys.argv[1], sys.argv[2]
VERSION = "1.000"; FAMILY = PS = "Calcium"
STYLES = ["Regular", "Italic", "Bold", "BoldItalic"]
STYLE_NAME = {"Regular": "Regular", "Italic": "Italic", "Bold": "Bold", "BoldItalic": "Bold Italic"}
os.makedirs(f"{OUT}/fonts/ttf", exist_ok=True)
log = open(os.path.join(OUT, "build-log.txt"), "w")
def L(*a): print(*a); print(*a, file=log)


def letters_kern(fe, mk, made):
    """new accented letters kern like the letter they are built on"""
    import unicodedata
    for ch, name in made:
        base_ch = unicodedata.normalize("NFD", ch)[0]
        base = mk.cm[ord(base_ch)]
        horn = "̛" in unicodedata.normalize("NFD", ch)
        ttkit.inherit_kerning(fe.f, name, left_like=None if horn else base, right_like=base)

def scaled(fe, path, gname, k, emb, dx=0, dy=0):
    pts, fl, ep = ttkit.ft_contours(path, gname, fe.f, matrix=(k, 0, 0, k), embolden=(emb, emb))
    return [([(x + dx, y + dy) for x, y in pts], fl, ep)]

def parts_bounds(parts):
    xs = [x for p in parts for x, y in p[0]]; ys = [y for p in parts for x, y in p[0]]
    return min(xs), min(ys), max(xs), max(ys)

for st in STYLES:
    src = os.path.join(SRC, f"Caladea-{st}.ttf")
    fe = ttkit.FontEdit(src); f = fe.f; cm = fe.cmap()
    slant = math.tan(math.radians(-f["post"].italicAngle)); italic = slant > 0; bold = "Bold" in st
    os2 = f["OS/2"]; cap = os2.sCapHeight; xh = os2.sxHeight
    def bb(n): return fe.bounds(n)
    def comp(name, cp, src_name, dx=0, dy=0, adv=None):
        return fe.composite(name, [(src_name, dx + dy * slant, dy)], fe.adv(src_name) if adv is None else adv, [cp] if cp else [])
    L(f"== {st}: cap {cap} x-height {xh} slant {slant:.3f}")

    # ---------------------------------------------------------- 1. Vietnamese, Pinyin, T cedilla
    mk = calcium_viet.Marks(fe, src); mk.make_marks()
    made = []
    for ch in calcium_viet.target_chars():
        if ord(ch) in cm: continue
        name = f"uni{ord(ch):04X}"; mk.compose(ch, name); made.append((ch, name))
    letters_kern(fe, mk, made)
    if 0x0326 not in cm and "uniF6C3" in f.getGlyphOrder():
        fe.map(0x0326, "uniF6C3"); L("U+0326 combining comma below mapped to the italic's own comma-below mark")
    L("accented letters added:", len(made))
    # mark positioning for decomposed text (letter + U+0323 / U+0309 / U+031B)
    tops = [b for b, a in mk.base_anchor.items() if a[1]]
    fea = []
    ha = mk.mark_anchor["hookabovecomb"]; hc = mk.mark_anchor["hookabovecomb.case"]; da = mk.mark_anchor["dotbelowcomb"]
    fea.append(f"markClass hookabovecomb <anchor {round(ha[1])} {ha[2]}> @VHOOK;")
    fea.append(f"markClass hookabovecomb.case <anchor {round(hc[1])} {hc[2]}> @VHOOK;")
    fea.append(f"markClass dotbelowcomb <anchor {round(da[1])} 0> @VDOT;")
    fea.append("markClass horncomb <anchor 0 0> @VHORN;")
    fea.append("lookup VietMark {")
    for b in tops:
        x, y = mk.base_anchor[b][1]; fea.append(f"  pos base {b} <anchor {x} {y}> mark @VHOOK;")
    bases_below = [cm[ord(c)] for c in "AaBbDdEeHhIiKkLlMmNnOoRrSsTtUuVvWwYyZz" if ord(c) in cm]
    for b in bases_below:
        x, y = mk.bottom_anchor(b)
        if b in ("y", "Y"): x = (bb(b)[0] + bb(b)[2]) / 2 + (0.18 * fe.adv(b) if b == "y" else 0)
        fea.append(f"  pos base {b} <anchor {round(x)} 0> mark @VDOT;")
    for b in ("o", "u", "O", "U"):
        x, y = mk.horn_pos(b) if b.islower() else (0, 0)
        if b.isupper(): continue      # capitals use the precomposed letters (bigger horn)
        fea.append(f"  pos base {b} <anchor {round(x)} {round(y)}> mark @VHORN;")
    fea.append("} VietMark;\nfeature mark { lookup VietMark; } mark;")
    fe.add_features("\n".join(fea), "GPOS", "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n")
    uc = " ".join(n for c, n in sorted(cm.items()) if chr(c).isupper() and chr(c).isalpha() and c < 0x250)
    fe.add_features(f"@VUC = [{uc}];\nlookup VietCase {{ sub @VUC hookabovecomb' by hookabovecomb.case; }} VietCase;\nfeature ccmp {{ lookup VietCase; }} ccmp;", "GSUB")

    # ---------------------------------------------------------- 2. schwa (rotated e)
    e = cm[ord("e")]; eb = bb(e)
    cx, cy = (eb[0] + eb[2]) / 2, (eb[1] + eb[3]) / 2
    fe.composite("schwa", [(e, round(2 * cx + 2 * cy * slant * 0), round(2 * cy), (-1, 0, 0, -1))], fe.adv(e), [0x0259])
    made.append(("ə", "schwa"))
    ev = ttkit.xs_at(f, e, (eb[1] + eb[3]) / 2 + 0 * slant); stem_v = ev[1] - ev[0]
    eh = ttkit.ys_at(f, e, cx + ((eb[1] + eb[3]) / 2) * slant * 0); stem_h = min(eh[i + 1] - eh[i] for i in range(0, len(eh) - 1, 2))
    kx, ky = 1.22, (cap + 10) / (eb[3] - eb[1])
    pts, fl, ep = ttkit.ft_contours(src, e, f, matrix=(kx, 0, slant * (ky - kx) / 1, ky), embolden=(stem_v * (1 - kx) * 0.9, stem_h * (1 - ky) * 0.9))
    xs = [x for x, y in pts]; ys = [y for x, y in pts]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    Ob = bb("O"); tx = (Ob[0] + Ob[2]) / 2 + 0; ty = (Ob[1] + Ob[3]) / 2
    rot = [(2 * mx - x - mx + tx, 2 * my - y - my + ty) for x, y in pts]
    fe.simple("uni018F", [(rot, fl, ep)], fe.adv("O"), [0x018F])
    made.append(("Ə", "uni018F"))

    # ---------------------------------------------------------- 3. tabular figures in every style
    tf = [n for n in f.getGlyphOrder() if n.endswith(".tf")]
    tfw = fe.adv("zero.tf")
    if "nine.tf" not in tf:
        nb = bb("nine"); eb8 = bb("eight.tf"); e8 = bb("eight")
        # centre nine the way Caladea centres eight in its tabular slot
        off = (eb8[0] + eb8[2]) / 2 - (e8[0] + e8[2]) / 2
        fe.composite("nine.tf", [("nine", round(off), 0)], tfw, [])
    digits = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    fe.add_features("lookup TabFix { " + " ".join(f"sub {d} by {d}.tf;" for d in digits) + " } TabFix;\nfeature tnum { lookup TabFix; } tnum;", "GSUB")
    L("tnum fixed: all ten figures now switch to", tfw, "units")

    # ---------------------------------------------------------- 4. spaces, joiners, hyphens, figure dash
    em = f["head"].unitsPerEm
    for cp, w in [(0x2000, em // 2), (0x2001, em), (0x2002, em // 2), (0x2003, em), (0x2004, round(em / 3)), (0x2005, em // 4),
                  (0x2006, round(em / 6)), (0x2007, tfw), (0x2008, fe.adv("period")), (0x2009, em // 5), (0x200A, em // 10),
                  (0x202F, em // 5), (0x205F, round(em * 4 / 18))]:
        fe.simple(f"uni{cp:04X}", [], w, [cp], gdef=0)
    for cp in (0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0xFEFF):
        fe.simple(f"uni{cp:04X}", [], 0, [cp], gdef=0)
    comp("uni2010", 0x2010, "hyphen"); comp("uni2011", 0x2011, "hyphen")
    enb = bb("endash"); sbx = 0.07 * tfw; k = (tfw - 2 * sbx) / (enb[2] - enb[0])
    fe.composite("figuredash", [("endash", round(sbx - enb[0] * k), 0, (k, 0, 0, 1))], tfw, [0x2012])
    ttkit.inherit_kerning(f, "uni2010", "hyphen", "hyphen"); ttkit.inherit_kerning(f, "uni2011", "hyphen", "hyphen")

    # ---------------------------------------------------------- 5. superior / inferior / fraction figures
    one_stem = ttkit.xs_at(f, "one", 335); one_stem = one_stem[1] - one_stem[0]
    s1 = bb("uni00B9"); sup_stem = ttkit.xs_at(f, "uni00B9", (s1[1] + s1[3]) / 2); sup_stem = sup_stem[1] - sup_stem[0]
    k = (s1[3] - s1[1]) / (bb("one")[3] - bb("one")[1]); ysup = s1[1] - bb("one")[1] * k
    emb = max(0.0, sup_stem - one_stem * k)
    supw = fe.adv("uni00B9")
    L(f"superiors: scale {k:.3f}, raised {ysup:.0f}, thickened {emb:.1f} (designed ¹ stem {sup_stem:.0f}, scaled 1 stem {one_stem * k:.0f})")
    designed = {"one": "uni00B9", "two": "uni00B2", "three": "uni00B3", "four": "uni2074"}
    sup = {}
    for i, d in enumerate(digits):
        if d in designed: sup[d] = designed[d]; continue
        cp = 0x2070 if d == "zero" else 0x2070 + i
        parts = scaled(fe, src, d, k, emb, 0, ysup)
        pb = parts_bounds(parts); w = pb[2] - pb[0]
        # centre in the designed superiors' width, allowing for slant
        mid_y = (pb[1] + pb[3]) / 2
        shift = supw / 2 - ((pb[0] + pb[2]) / 2 - (mid_y - ysup - (s1[3] - s1[1]) / 2) * 0)
        ref_mid = (s1[0] + s1[2]) / 2
        parts = ttkit.transform_parts(parts, (1, 0, 0, 1), (ref_mid - (pb[0] + pb[2]) / 2, 0))
        sup[d] = fe.simple(f"uni{cp:04X}", parts, supw, [cp])
    signs = {"plus": 0x207A, "minus": 0x207B, "equal": 0x207C, "parenleft": 0x207D, "parenright": 0x207E}
    sup_sign = {}
    for g, cp in signs.items():
        parts = scaled(fe, src, g, k, emb, 0, ysup)
        pb = parts_bounds(parts); sb_ = fe.f["hmtx"][g][1] * k
        adv = round(fe.adv(g) * k + 2 * emb)
        sup_sign[g] = fe.simple(f"uni{cp:04X}", ttkit.transform_parts(parts, (1, 0, 0, 1), (emb, 0)), adv, [cp])
    # other positions are composites of the superior shapes
    dy_inf = -0.20 * (s1[3] - s1[1]) - ysup - 25      # inferiors hang just below the baseline
    dy_num = cap - s1[3]                                # numerators top-align with the capitals
    dy_den = -s1[1]                                     # denominators sit on the baseline
    inf, num, den = {}, {}, {}
    pad = round(supw * 0.07)
    def tight(name, cp, src_g, dy):
        g0 = bb(src_g); x0 = g0[0] + dy * slant; x1 = g0[2] + dy * slant
        return fe.composite(name, [(src_g, round(pad - x0 + dy * slant), round(dy))], round(x1 - x0 + 2 * pad), [cp] if cp else [])
    for i, d in enumerate(digits):
        src_g = sup[d]
        inf[d] = tight(f"uni{0x2080 + i:04X}", 0x2080 + i, src_g, dy_inf)
        num[d] = tight(f"{d}.numr", None, src_g, dy_num)
        den[d] = tight(f"{d}.dnom", None, src_g, dy_den)
    fr = bb("fraction"); frw = fr[2] - fr[0]
    if fe.adv("fraction") > frw * 0.7:
        fe.composite("fraction.frac", [("fraction", round(-fr[0] - frw * 0.30), 0)], round(frw * 0.40), [])
        FRAC = "fraction.frac"
    else:
        FRAC = "fraction"
    for g, cp in signs.items():
        comp(f"uni{cp + 0x10:04X}", cp + 0x10, sup_sign[g], 0, round(dy_inf), fe.adv(sup_sign[g]))
    fea = "lookup SupsAll { " + " ".join(f"sub {d} by {sup[d]};" for d in digits if d not in designed) + \
          " " + " ".join(f"sub {g} by {sup_sign[g]};" for g in signs) + " } SupsAll;\nfeature sups { lookup SupsAll; } sups;\n"
    fea += "lookup Sinf { " + " ".join(f"sub {d} by {inf[d]};" for d in digits) + " " + \
           " ".join(f"sub {g} by uni{cp + 0x10:04X};" for g, cp in signs.items()) + " } Sinf;\nfeature subs { lookup Sinf; } subs;\nfeature sinf { lookup Sinf; } sinf;\n"
    fea += "lookup Numr { " + " ".join(f"sub {d} by {num[d]};" for d in digits) + " } Numr;\nfeature numr { lookup Numr; } numr;\n"
    fea += "lookup Dnom { " + " ".join(f"sub {d} by {den[d]};" for d in digits) + " } Dnom;\nfeature dnom { lookup Dnom; } dnom;\n"
    fea += ("@FIG = [" + " ".join(digits) + "];\n@NUMR = [" + " ".join(num[d] for d in digits) + "];\n@DNOM = [" + " ".join(den[d] for d in digits) + "];\n"
            f"lookup FracSlash {{ sub slash by {FRAC}; sub fraction by {FRAC}; }} FracSlash;\n"
            "lookup FracNumr { sub @FIG by @NUMR; } FracNumr;\n"
            f"lookup FracDnom {{ sub [{FRAC} @DNOM] @NUMR' by @DNOM; }} FracDnom;\n"
            "feature frac { lookup FracSlash; lookup FracNumr; lookup FracDnom; } frac;\n")
    # the old frac only joined 1/2, 1/4, 3/4 and the eighths; replace it with the full version
    for fr in f["GSUB"].table.FeatureList.FeatureRecord:
        if fr.FeatureTag == "frac": fr.Feature.LookupListIndex = []; fr.Feature.LookupCount = 0
    fe.add_features(fea, "GSUB")
    L("figures: superiors, inferiors, numerators, denominators, full frac feature")

    # ---------------------------------------------------------- 6. currency signs from Caladea's own letters
    Hs = ttkit.xs_at(f, cm[ord("H")], cap * 0.3); stem = Hs[1] - Hs[0]
    Hb = ttkit.ys_at(f, cm[ord("H")], (bb("H")[0] + bb("H")[2]) / 2 + cap * 0.5 * slant); hbar = Hb[1] - Hb[0]
    barw = max(hbar * 1.05, stem * 0.55)
    def hrect(d, x0, x1, y, w=barw):
        d.poly([(x0 + (y - w / 2) * slant, y - w / 2), (x0 + (y + w / 2) * slant, y + w / 2), (x1 + (y + w / 2) * slant, y + w / 2), (x1 + (y - w / 2) * slant, y - w / 2)])
    def vrect(d, xc, y0, y1, w):
        d.poly([(xc - w / 2 + y0 * slant, y0), (xc - w / 2 + y1 * slant, y1), (xc + w / 2 + y1 * slant, y1), (xc + w / 2 + y0 * slant, y0)])
    def letter(ch, dx=0): return ttkit.transform_parts([ttkit.contours_of(f, cm[ord(ch)])], (1, 0, 0, 1), (dx, 0))
    def at0(ch, y):  # stroke edges of a letter at height y, de-slanted to y=0
        return [x - y * slant for x in ttkit.xs_at(f, cm[ord(ch)], y)]
    cur = []
    # ruble: P with a bar across the stem below the bowl
    pb = bb("P"); ps = at0("P", cap * 0.15); ext = round(stem * 0.9)
    d = ttkit.PDraw(); d.parts_in(letter("P", ext))
    bowl_bottom = min(y for y in ttkit.ys_at(f, "P", ps[1] + (pb[2] - ps[1]) * 0.4 + 0.4 * cap * slant) if y > cap * 0.2)
    hrect(d, ps[0] + ext - stem * 1.0, ps[1] + ext + (pb[2] - ps[1]) * 0.45, bowl_bottom * 0.5)
    cur.append(fe.simple("uni20BD", d.result(), fe.adv("P") + ext, [0x20BD]))
    # peso: P with two bars through the bowl
    d = ttkit.PDraw(); d.parts_in(letter("P", ext))
    for y in (cap * 0.80, cap * 0.62):
        hrect(d, ps[0] + ext - stem * 0.9, pb[2] + ext + stem * 0.35, y, barw * 0.85)
    cur.append(fe.simple("uni20B1", d.result(), fe.adv("P") + ext + round(stem * 0.35), [0x20B1]))
    # naira: N with two bars
    nb_ = bb("N"); d = ttkit.PDraw(); d.parts_in(letter("N"))
    for y in (cap * 0.40, cap * 0.60): hrect(d, nb_[0] - stem * 0.1 - y * slant, nb_[2] + stem * 0.1 - y * slant, y, barw * 0.85)
    cur.append(fe.simple("uni20A6", d.result(), fe.adv("N"), [0x20A6]))
    # won: W with two bars
    wb = bb("W"); d = ttkit.PDraw(); d.parts_in(letter("W"))
    for y in (cap * 0.36, cap * 0.58): hrect(d, wb[0] + stem * 0.2 - y * slant, wb[2] - stem * 0.2 - y * slant, y, barw * 0.85)
    cur.append(fe.simple("uni20A9", d.result(), fe.adv("W"), [0x20A9]))
    # tenge: T with a second bar above
    tb = bb("T"); xprobe = tb[2] - (tb[2] - tb[0]) * 0.12
    tys = ttkit.ys_at(f, "T", xprobe); tw = tys[-1] - tys[-2]
    gap = max(hbar * 1.3, tw * 0.9); sv = (cap - tw - gap) / cap
    tparts = [ttkit.ft_contours(src, "T", f, matrix=(1, 0, slant * (sv - 1), sv))]
    d = ttkit.PDraw(); d.parts_in(tparts)
    yb2 = cap - tw * sv / 2
    hrect(d, tb[0] + (tb[3] - yb2) * slant * 0 - (cap - yb2) * slant * 0 + 0, tb[2] - cap * slant, yb2, tw * sv)
    parts = d.result()
    cur.append(fe.simple("uni20B8", parts, fe.adv("T"), [0x20B8]))
    # bitcoin: B with two short bars above and below
    bbB = bb("B"); bs = at0("B", cap * 0.5)
    d = ttkit.PDraw(); d.parts_in(letter("B"))
    vw = max(hbar * 0.9, stem * 0.42); h = cap * 0.12
    for xc in (bs[0] + (bs[1] - bs[0]) * 0.5, bs[1] + (bbB[2] - bs[1]) * 0.30):
        vrect(d, xc, bbB[3] - hbar, bbB[3] + h, vw); vrect(d, xc, -h, hbar, vw)
    cur.append(fe.simple("uni20BF", d.result(), fe.adv("B"), [0x20BF]))
    # Turkish lira: L with two rising strokes
    lb = bb("L"); ls = at0("L", cap * 0.5); sh = round(stem * 0.55)
    d = ttkit.PDraw(); d.parts_in(letter("L", sh)); span = (lb[2] - ls[0]) * 0.55
    for yc in (cap * 0.34, cap * 0.54):
        x0 = ls[0] + sh - stem * 0.55 + yc * slant
        d.line((x0, yc - span * 0.15), (x0 + span + stem * 0.55, yc + span * 0.18), barw * 0.95)
    cur.append(fe.simple("uni20BA", d.result(), fe.adv("L") + sh, [0x20BA]))
    # dong: d with stroke, plus a bar under the baseline
    dc = cm[0x0111]; db_ = bb(dc); d = ttkit.PDraw(); d.parts_in([ttkit.contours_of(f, dc)])
    yb = -hbar * 2.3; hrect(d, db_[0] + stem * 0.15 - yb * slant, db_[2] - stem * 0.6 - yb * slant, yb, hbar * 1.1)
    cur.append(fe.simple("uni20AB", d.result(), fe.adv(dc), [0x20AB]))
    for n in cur:
        ttkit.inherit_kerning(f, n, None, None)
    L("currency signs:", " ".join(cur))

    # ---------------------------------------------------------- 7. document symbols
    hy = bb("hyphen"); axis = (hy[1] + hy[3]) / 2
    box = round(cap * 0.74); sbx = round(box * 0.14)
    ring = max(stem * 0.62, 40 if not bold else 60)
    disc_d = round(box * 0.98)
    sm = symbols.SymbolMaker(fe, (sbx, 0, box), (sbx + box / 2, axis, disc_d), sbx, ring, stem)
    sm.circle("uni25CF", 0x25CF, True); sm.circle("uni25CB", 0x25CB, False)
    sm.square("filledbox", 0x25A0, True); sm.square("H22073", 0x25A1, False); sm.square("uni2610", 0x2610, False)
    small = round(box * 0.46)
    sm.square("H18543", 0x25AA, True, size=small, cy=axis); sm.square("H18551", 0x25AB, False, size=small, cy=axis)
    sm.ballot("uni2611", 0x2611, "check"); sm.ballot("uni2612", 0x2612, "x")
    sm.tick("uni2713", 0x2713); sm.tick("uni2714", 0x2714, heavy=True)
    sm.cross("uni2717", 0x2717); sm.cross("uni2718", 0x2718, heavy=True)
    sm.triangle("triagup", 0x25B2, "up", 0.92); sm.triangle("triagdn", 0x25BC, "down", 0.92)
    sm.triangle("triagrt", 0x25BA, "right", 0.92); sm.triangle("triaglf", 0x25C4, "left", 0.92)
    sm.star("uni2605", 0x2605, True); sm.star("uni2606", 0x2606, False)
    bu = bb("bullet"); bd = bu[3] - bu[1]
    sm.circle("openbullet", 0x25E6, False, diameter=bd, adv=fe.adv("bullet")) if False else None
    # white bullet and triangular bullet sit exactly where Caladea's bullet sits
    sm2 = symbols.SymbolMaker(fe, (sbx, 0, box), ((bu[0] + bu[2]) / 2 - ((bu[1] + bu[3]) / 2) * slant, (bu[1] + bu[3]) / 2, bd), sbx, max(ring * 0.75, bd * 0.16), stem, disc_adv=fe.adv("bullet"))
    sm2.circle("openbullet", 0x25E6, False)
    sm2.triangle("uni2023", 0x2023, "right", 0.95)
    L("symbols: box", box, "disc", disc_d, "ring", round(ring), "axis", axis)

    # ---------------------------------------------------------- 8. case-sensitive punctuation
    case_pairs = {}
    def raise_to(g, dy):
        n = fe.unique(g + ".case"); fe.composite(n, [(g, round(dy * slant), round(dy))], fe.adv(g), []); case_pairs[g] = n
        ttkit.inherit_kerning(f, n, g, g)
    for g in ("parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright"):
        b = bb(g); raise_to(g, round(cap / 2 - (b[1] + b[3]) / 2))
    for g in ("hyphen", "endash", "emdash", "uni00AD", "guillemotleft", "guillemotright", "guilsinglleft", "guilsinglright", "bullet", "periodcentered"):
        b = bb(g); raise_to(g, round(cap / 2 - (b[1] + b[3]) / 2))
    for g in ("exclamdown", "questiondown"):
        b = bb(g); raise_to(g, round(cap - b[3]))
    b = bb("at"); raise_to("at", round(cap / 2 - (b[1] + b[3]) / 2))
    fe.add_features("lookup CasePunct { " + " ".join(f"sub {a} by {b};" for a, b in case_pairs.items()) + " } CasePunct;\nfeature case { lookup CasePunct; } case;", "GSUB")
    L("case alternates:", len(case_pairs))

    # ---------------------------------------------------------- names, version, OS/2
    ttkit.set_names(f, FAMILY, STYLE_NAME[st], PS, VERSION,
        "Modifications (c) 2026 Rizonetech / Impossible OS. Calcium is a Modified Version of Caladea",
        "Andrés Torresi and Carolina Giovagnoli, Huerta Tipográfica (Caladea); Calcium changes by Rizonetech / Impossible OS",
        "Rizonetech / Impossible OS", "https://rizonetech.com",
        "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        "https://openfontlicense.org")
    os2.achVendID = "NONE"; f["head"].fontRevision = float(VERSION)
    os2.recalcUnicodeRanges(f)
    if "DSIG" in f: del f["DSIG"]
    f.save(f"{OUT}/fonts/ttf/{PS}-{st}.ttf")
    L(st, "added glyphs:", len(fe.added))
log.close()
