"""Build Argon Narrow (Impossible OS's Arial Narrow slot) from Liberation Sans Narrow 1.07.x
(GPL v2 with font exceptions, see License.txt).

usage: python3 build_argon_narrow.py SFD_DIR OUT_DIR
  SFD_DIR: the four upstream .sfd sources (source/src in the package)
  needs: fontforge (command line), fontTools, ttfautohint-py
  The whole font is hinted again with ttfautohint at the end, so old and new glyphs get the same hinting.

Steps per style
  1. FontForge (small_figures.pe): compile the SFD to TTF with its own TrueType hinting and draw the
     missing superior 0, 6, 9 and superior signs from the full-size glyphs.
  2. Python, outlines: Arial Narrow advance widths, a full-width macron, a separate spacing modifier
     macron, no-break space, slashed zero, ss01 I and l, inferior / denominator figures.
  3. Python, tables: Arial Narrow vertical metrics and line spacing, names without the base's trademark,
     OpenType features (sups subs sinf numr dnom frac ordn zero ss01 locl).
"""
import sys, os, math, copy, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import xs_at, ys_at, bounds, contours_of, draw_contours, glyph_from, contour, skew, \
    stroke_line, arc, comp_glyph
from fontTools.ttLib import TTFont
from fontTools.misc.transform import Transform
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables import ttProgram
from fontTools.otlLib.builder import buildStatTable

SRC, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FAMILY, PS, VERSION = "Argon Narrow", "ArgonNarrow", "1.000"
STYLES = ["Regular", "Bold", "Italic", "BoldItalic"]
COPY = "Copyright 2010 Oracle and/or its affiliates. Modifications (c) 2026 Rizonetech / Impossible OS."
LIC = ("Licensed under the GNU General Public License version 2 with the font exceptions of the original "
       "license agreement (see License.txt): documents that embed this font are not covered by the GPL.")
DESC = ("Argon Narrow is the Impossible OS condensed sans serif for documents that ask for Arial Narrow. "
        "Same advance widths and line spacing as Arial Narrow, with extra superior and inferior figures, "
        "fractions, a slashed zero and a clearer I and l (ss01).")

# --- small figures (FontForge pass 1): scale %, stem thickening in units, superior baseline -----------
# scale and thickening are solved so the new figures have the height and stem width of the font's own
# superior one: s*1409 + d = height of the superior 1, s*stem(1) + d = stem(superior 1)
SMALL = {"Regular": (58.65, 19.6, 563), "Bold": (48.43, 37.6, 694),
         "Italic": (58.56, 21.0, 563), "BoldItalic": (48.50, 36.6, 693)}

# --- Arial Narrow advance widths where the base differs (numbers read from Arial Narrow 2.40) ----------
WIDTHS = {
    "Regular":    {0x00AF: 1024, 0x00B5: 1180, 0x02C9: 559, 0x0439: 934, 0x2126: 1573, 0x2190: 2048, 0x2219: 467},
    "Bold":       {0x00A0: 934, 0x00AF: 1024, 0x00B5: 1180, 0x01FA: 1251, 0x01FB: 1024, 0x02C9: 559,
                   0x0439: 1026, 0x2126: 1573, 0x2219: 467},
    "Italic":     {0x00AF: 1024, 0x02C9: 559, 0x045E: 909, 0x2126: 1573, 0x2190: 2048, 0x2206: 1253, 0x2219: 467},
    "BoldItalic": {0x00AF: 1024, 0x00B5: 1180, 0x02C9: 559, 0x2126: 1573, 0x2219: 467},
}
# --- Arial Narrow vertical metrics (hhea, typo, win), underline, strikeout, xAvgCharWidth -----------
VMET = {
    "Regular":    dict(hhea=(1916, -434, 0), typo=(1491, -431, 269), win=(1888, 431), ul=(-217, 150), avg=741),
    "Bold":       dict(hhea=(1916, -434, 0), typo=(1491, -431, 269), win=(1910, 431), ul=(-217, 150), avg=803),
    "Italic":     dict(hhea=(1916, -434, 0), typo=(1491, -425, 275), win=(1873, 431), ul=(-217, 150), avg=741),
    "BoldItalic": dict(hhea=(1916, -434, 0), typo=(1491, -431, 269), win=(1916, 434), ul=(-217, 215), avg=803),
}
SUP_NATIVE = {0x2074: "glyph653", 0x2075: "glyph654", 0x2077: "glyph655", 0x2078: "glyph656"}
INF_DROP = -930        # inferior figures sit 930 units below the superiors (as in Argon)


def ff(script, *args):
    r = subprocess.run(["fontforge", "-lang=ff", "-script", os.path.join(HERE, script), *args],
                       capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr)


def shift_glyph(f, name, dx):
    g = f["glyf"][name]
    if g.isComposite():
        for c in g.components: c.x += dx
    elif g.numberOfContours > 0:
        g.coordinates.translate((dx, 0))
    g.recalcBounds(f["glyf"])
    adv, lsb = f["hmtx"][name]
    f["hmtx"][name] = (adv, g.xMin if g.numberOfContours else lsb)


def users_of(f, name):
    return [n for n in f.getGlyphOrder() if f["glyf"][n].isComposite()
            and any(c.glyphName == name for c in f["glyf"][n].components)]


def add_glyph(f, name, glyph, adv, cp=None):
    if name not in f["glyf"].glyphs:
        order = f.getGlyphOrder() + [name]
        f["glyf"].glyphOrder = order; f.setGlyphOrder(order)
    f["glyf"][name] = glyph
    glyph.recalcBounds(f["glyf"])
    f["hmtx"][name] = (int(round(adv)), glyph.xMin if glyph.numberOfContours else 0)
    if cp is not None:
        for t in f["cmap"].tables:
            if t.isUnicode(): t.cmap[cp] = name


def outlines(f, style):
    """step 2: everything that changes or adds outlines"""
    glyf, hmtx = f["glyf"], f["hmtx"]; cm = f.getBestCmap()
    italic = "Italic" in style; ang = 12.0 if italic else 0.0; slant = math.tan(math.radians(ang))
    if "FFTM" in f: del f["FFTM"]
    # 2a  U+02C9 gets its own glyph (the old one stays as the accent inside Ā ā Ē ...), U+00AF a full-width bar
    # U+02C9 takes a copy of the base's spacing macron (its bar fits Arial Narrow's 559 advance); the old
    # uni02C9 glyph, a wider bar, stays as the accent inside the precomposed letters
    g = copy.deepcopy(glyf[cm[0x00AF]]); add_glyph(f, "macronmod", g, hmtx[cm[0x00AF]][0], 0x02C9)
    mac = glyf[cm[0x00AF]]
    x0 = mac.xMin; w0 = hmtx[cm[0x00AF]][0]; target = WIDTHS[style][0x00AF]
    k = (target - 2 * x0) / (w0 - 2 * x0)
    mac.coordinates.transform(((k, 0), (0, 1)))
    mac.coordinates.translate((x0 - x0 * k, 0))
    mac.recalcBounds(glyf); hmtx[cm[0x00AF]] = (target, mac.xMin)
    # 2b  U+00A0 its own glyph (it shares the space glyph in the base)
    sp = Glyph(); sp.numberOfContours = 0
    add_glyph(f, "uni00A0", sp, hmtx[cm[0x20]][0], 0x00A0)
    cm = f.getBestCmap()
    # 2c  remaining advance widths: change the advance and keep the drawing centred in it
    for cp, w in WIDTHS[style].items():
        if cp == 0x00AF: continue
        n = cm[cp]; a = hmtx[n][0]
        if a == w: continue
        if any(c != cp and g == n for c, g in cm.items()):     # glyph shared with another character: split it
            new = f"uni{cp:04X}"; add_glyph(f, new, copy.deepcopy(glyf[n]), a, cp); n = new
        dx = (w - a) / 2.0
        for u in users_of(f, n):      # composites that use this glyph keep their drawing where it was
            for c in glyf[u].components:
                if c.glyphName == n: c.x -= int(round(dx))
        hmtx[n] = (w, hmtx[n][1]); shift_glyph(f, n, int(round(dx)))
    # 2d  superior 0 6 9 and signs: same bottom as the font's superior 8, centred in the figure width
    sup_bottom = glyf["glyph656"].yMin
    for cp in (0x2070, 0x2076, 0x2079):
        n = cm[cp]; g = glyf[n]; g.coordinates.translate((0, sup_bottom - g.yMin)); g.recalcBounds(glyf)
    for cp in list(range(0x2070, 0x207F)):
        if cp in (0x2071, 0x2072, 0x2073): continue
        n = cm.get(cp) or SUP_NATIVE.get(cp)
        if n is None: continue
        g = glyf[n]
        if not g.isComposite():
            ref = glyf[cm[0xB9]]     # line up with the superior one's own centre (italics lean)
            c_ref = (ref.xMin + ref.xMax) / 2 - hmtx[cm[0xB9]][0] / 2
            dx = int(round(559 / 2 + c_ref - (g.xMin + g.xMax) / 2))
            g.coordinates.translate((dx, 0)); g.recalcBounds(glyf)
            hmtx[n] = (559, g.xMin)
    for cp, n in SUP_NATIVE.items():
        for t in f["cmap"].tables:
            if t.isUnicode(): t.cmap[cp] = n
    cm = f.getBestCmap()
    sups = [cm[c] for c in (0x2070, 0xB9, 0xB2, 0xB3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079)]
    signs = [cm[c] for c in range(0x207A, 0x207F)]
    # 2e  inferiors and denominators: composites of the superiors moved down (and left along the slant)
    half = glyf[cm[0xBD]]
    dnom_dy = [c.y for c in half.components if c.y < 0][0]
    for i, s in enumerate(sups + signs):
        cp = 0x2080 + i if i < 10 else 0x208A + (i - 10)
        add_glyph(f, f"uni{cp:04X}", comp_glyph([(s, -INF_DROP * -slant, INF_DROP)]), 559, cp)
    for i, s in enumerate(sups):
        add_glyph(f, f"{['zero','one','two','three','four','five','six','seven','eight','nine'][i]}.dnom",
                  comp_glyph([(s, dnom_dy * slant, dnom_dy)]), 559)
    # 2f  slashed zero, ss01 I with serifs and l with a tail (same construction as Argon)
    T = Transform(1, 0, -slant, 1, 0, 0)
    zb = bounds(f, cm[0x30], T); zy = (zb[1] + zb[3]) / 2 + 0.37; zx = (zb[0] + zb[2]) / 2 + 0.37
    ixs = xs_at(f, cm[0x30], zy, T); iys = ys_at(f, cm[0x30], zx, T)
    inner_l, inner_r = ixs[1], ixs[2]; inner_b, inner_t = iys[1], iys[2]
    rx, ry = (inner_r - inner_l) / 2, (inner_t - inner_b) / 2
    zcx, zcy = (inner_l + inner_r) / 2, (inner_b + inner_t) / 2
    Hb = bounds(f, cm[0x48], T); hb = ys_at(f, cm[0x48], (Hb[0] + Hb[2]) / 2 + 0.37, T)
    capH = Hb[3]
    hst = (hb[1] - hb[0]) if len(hb) >= 2 else 150
    ixs_H = xs_at(f, cm[0x49], 700.37, T); st = ixs_H[1] - ixs_H[0]
    zt = min(hst, st) * 0.78                 # a little lighter than in Argon: the counter is narrow
    ang2 = math.atan2(ry, rx * 0.9); ux, uy = math.cos(ang2), math.sin(ang2)
    dmax = 1 / math.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
    L = dmax * 0.97 - zt * 0.45
    zcs = contours_of(f, cm[0x30])
    def zero(pen):
        draw_contours(pen, zcs)
        contour(pen, skew(stroke_line([(zcx - ux * L, zcy - uy * L), (zcx + ux * L, zcy + uy * L)], zt), slant))
    add_glyph(f, "zero.zero", glyph_from(zero), hmtx[cm[0x30]][0])
    ia, ib = ixs_H[0], ixs_H[1]
    s_ = 0.85 * st; h = hst * 0.95
    lsb_old = ia; sb_new = 0.55 * lsb_old; dx = sb_new + s_ - ia
    newadv = st + 2 * s_ + 2 * sb_new
    Ics = contours_of(f, cm[0x49])
    def Iss(pen):
        draw_contours(pen, [[(x + dx, y, on) for x, y, on in c] for c in Ics])
        for ya, yb in ((0, h), (capH - h, capH)):
            contour(pen, skew([(ia + dx - s_, ya), (ib + dx + s_, ya), (ib + dx + s_, yb), (ia + dx - s_, yb)], slant))
    add_glyph(f, "I.ss01", glyph_from(Iss), newadv)
    la, lb = xs_at(f, cm[0x6C], 700.37, T)[:2]
    lt = lb - la; r_in = 1.05 * lt; R = r_in + lt
    top = bounds(f, cm[0x6C], T)[3]
    Cx, Cy = lb + r_in, R - 20; end_a = -58
    right_ink = Cx + R * math.cos(math.radians(end_a))
    rsb_old = hmtx[cm[0x6C]][0] - lb
    ladv = right_ink + 0.75 * rsb_old
    def lss(pen):
        contour(pen, skew([(la, Cy - 10), (lb, Cy - 10), (lb, top), (la, top)], slant))
        o = arc(Cx, Cy, R, 180, 360 + end_a); i = arc(Cx, Cy, r_in, 360 + end_a, 180)
        contour(pen, skew(o + i, slant))
    gl = glyph_from(lss); gl.flags[0] |= 0x40
    add_glyph(f, "l.ss01", gl, ladv)
    return sups, signs


def flatten_nested(f):
    """Components that point to other composites (nested) are replaced by that composite's own
    components, so every composite is one level deep (some rasterisers mishandle nested ones)."""
    glyf = f["glyf"]; changed = True
    while changed:
        changed = False
        for gn in f.getGlyphOrder():
            g = glyf[gn]
            if not g.isComposite(): continue
            new = []
            for c in g.components:
                sub = glyf[c.glyphName]
                if sub.isComposite() and hasattr(c, "x") and not hasattr(c, "transform") and \
                        all(hasattr(sc, "x") and not hasattr(sc, "transform") for sc in sub.components):
                    for sc in sub.components:
                        nc = copy.deepcopy(sc); nc.x += c.x; nc.y += c.y
                        nc.flags = sc.flags & ~0x200      # USE_MY_METRICS only valid on the original
                        new.append(nc)
                    changed = True
                else:
                    new.append(c)
            g.components = new


def tables(f, style, sups, signs):
    """step 4: metrics, names, features"""
    cm = f.getBestCmap(); m = VMET[style]
    hh, o, post, head = f["hhea"], f["OS/2"], f["post"], f["head"]
    hh.ascent, hh.descent, hh.lineGap = m["hhea"]
    o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = m["typo"]
    o.usWinAscent, o.usWinDescent = m["win"]
    post.underlinePosition, post.underlineThickness = m["ul"]
    o.yStrikeoutPosition, o.yStrikeoutSize = 530, 102
    o.xAvgCharWidth = m["avg"]
    bold, italic = "Bold" in style, "Italic" in style
    o.fsSelection = (1 if italic else 0) | (32 if bold else 0) | (64 if not (bold or italic) else 0)   # no USE_TYPO_METRICS, as Arial Narrow
    o.usWeightClass = 700 if bold else 400
    o.usWidthClass = 3                     # condensed
    head.macStyle = (1 if bold else 0) | (2 if italic else 0)
    o.achVendID = "RZNT"; head.fontRevision = float(VERSION)
    o.recalcUnicodeRanges(f)
    # names: nothing that refers to the base's trademark
    sub = {"Regular": "Regular", "Bold": "Bold", "Italic": "Italic", "BoldItalic": "Bold Italic"}[style]
    ps = f"{PS}-{style}"
    n = f["name"]; n.names = []
    vals = {0: COPY, 1: FAMILY, 2: sub, 3: f"{VERSION};RZNT;{ps}", 4: f"{FAMILY} {sub}".replace(" Regular", ""),
            5: f"Version {VERSION}", 6: ps, 8: "Rizonetech / Impossible OS (modifications); original by Oracle Corporation",
            9: "Oracle Corporation (original design); Rizonetech (Argon Narrow changes)", 10: DESC, 13: LIC,
            14: "https://www.gnu.org/licenses/old-licenses/gpl-2.0.html"}
    for k, v in vals.items(): n.setName(v, k, 3, 1, 0x409)
    # OpenType features (the base has none)
    figs = [cm[c] for c in range(0x30, 0x3A)]
    infs = [cm[c] for c in range(0x2080, 0x208A)]
    infsign = [cm[c] for c in range(0x208A, 0x208F)]
    dn = [f"{x}.dnom" for x in ['zero','one','two','three','four','five','six','seven','eight','nine']]
    sgn = [cm[c] for c in (0x2B, 0x2212, 0x3D, 0x28, 0x29)]
    J = " ".join
    fea = f"""
languagesystem DFLT dflt; languagesystem latn dflt; languagesystem latn ROM; languagesystem latn MOL;
languagesystem cyrl dflt; languagesystem grek dflt;
@fig = [{J(figs)}]; @sup = [{J(sups)}]; @inf = [{J(infs)}]; @dnom = [{J(dn)}];
@sgn = [{J(sgn)}]; @supsgn = [{J(signs)}]; @infsgn = [{J(infsign)}];
feature sups {{ sub @fig by @sup; sub @sgn by @supsgn; }} sups;
feature subs {{ sub @fig by @inf; sub @sgn by @infsgn; }} subs;
feature sinf {{ sub @fig by @inf; }} sinf;
feature numr {{ sub @fig by @sup; }} numr;
feature dnom {{ sub @fig by @dnom; }} dnom;
feature frac {{
  lookup FRAC_SLASH {{ sub @fig [{cm[0x2F]} {cm[0x2044]}]' @fig by {cm[0x2044]}; }} FRAC_SLASH;
  lookup FRAC_NUMR {{ rsub @fig' {cm[0x2044]} by @sup; rsub @fig' @sup by @sup; }} FRAC_NUMR;
  lookup FRAC_DNOM {{ sub [{cm[0x2044]} @dnom] @fig' by @dnom; }} FRAC_DNOM;
}} frac;
feature ordn {{ sub @fig {cm[0x61]}' by {cm[0xAA]}; sub @fig {cm[0x6F]}' by {cm[0xBA]}; }} ordn;
feature zero {{ sub {figs[0]} by zero.zero; }} zero;
feature ss01 {{ featureNames {{ name "Clear I and l"; }}; sub {cm[0x49]} by I.ss01; sub {cm[0x6C]} by l.ss01; }} ss01;
feature locl {{
  script latn; language ROM exclude_dflt;
    sub [{cm[0x15E]} {cm[0x15F]} {cm[0x162]} {cm[0x163]}] by [{cm[0x218]} {cm[0x219]} {cm[0x21A]} {cm[0x21B]}];
  language MOL exclude_dflt;
    sub [{cm[0x15E]} {cm[0x15F]} {cm[0x162]} {cm[0x163]}] by [{cm[0x218]} {cm[0x219]} {cm[0x21A]} {cm[0x21B]}];
}} locl;
"""
    # STAT: weight and italic, so the four styles read as one family in apps that use it
    axes = [dict(tag="wght", name="Weight", values=[dict(value=700 if bold else 400, name="Bold" if bold else "Regular",
                                                         flags=0 if bold else 0x2, **({} if bold else {"linkedValue": 700}))]),
            dict(tag="ital", name="Italic", values=[dict(value=1 if italic else 0, name="Italic" if italic else "Roman",
                                                         flags=0 if italic else 0x2, **({} if italic else {"linkedValue": 1}))])]
    buildStatTable(f, axes, elidedFallbackName=2)
    flatten_nested(f)
    if "GSUB" in f: del f["GSUB"]
    addOpenTypeFeaturesFromString(f, fea, tables=["GSUB"])
    n.names = [r for r in n.names if r.platformID == 3]


if __name__ == "__main__":
    os.makedirs(f"{OUT}/fonts/ttf", exist_ok=True); os.makedirs(f"{OUT}/fonts/woff2", exist_ok=True)
    tmp = f"{OUT}/_tmp"; os.makedirs(tmp, exist_ok=True)
    for st in STYLES:
        s, d, b = SMALL[st]
        a = f"{tmp}/A-{st}.ttf"
        ff("small_figures.pe", f"{SRC}/{st}.sfd", a, str(s), str(d), str(b))
        f = TTFont(a); sups, signs = outlines(f, st)
        tables(f, st, sups, signs)
        for t in ("fpgm", "prep", "cvt ", "hdmx", "LTSH", "VDMX"):
            if t in f: del f[t]
        for n in f.getGlyphOrder():
            g = f["glyf"][n]
            if g.numberOfContours != 0:
                pr = ttProgram.Program(); pr.fromBytecode(b""); g.program = pr
        bpath = f"{tmp}/B-{st}.ttf"; f.save(bpath)
        out = f"{OUT}/fonts/ttf/{PS}-{st}.ttf"
        import ttfautohint
        ttfautohint.ttfautohint(in_file=bpath, out_file=out, windows_compatibility=True, no_info=True,
                                default_script="latn", fallback_script="none", hinting_range_max=50)
        f = TTFont(out); f["head"].flags |= 1 << 3; f.save(out)
        f = TTFont(out); f.flavor = "woff2"; f.save(f"{OUT}/fonts/woff2/{PS}-{st}.woff2")
        print("built", out)
    import shutil; shutil.rmtree(tmp)
