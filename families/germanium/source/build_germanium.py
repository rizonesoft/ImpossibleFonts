"""Build Germanium (Impossible OS replacement for Georgia) from Gelasio 1.008 (SIL OFL 1.1).

usage: python3 build_germanium.py GELASIO_DIR OUT_DIR
Outputs OUT/variable/Germanium[wght].ttf, OUT/variable/Germanium-Italic[wght].ttf and
OUT/ttf/Germanium-<Style>.ttf for 400/500/600/700 roman and italic (static, ttfautohint-hinted).
Every existing glyph keeps its outline and advance width at every weight; small capitals and a
few missing characters are added, and the fonts are renamed.
"""
import sys, os, math, unicodedata, io
import numpy as np
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib import instancer
from fontTools.varLib.hvar import add_HVAR
from fontTools.otlLib.builder import buildStatTable
import uharfbuzz as hb
import ttfautohint
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serif_tools import *

FAMILY = "Germanium"
VERSION = "1.000"
BASE_COPYRIGHT = "Copyright 2022 The Gelasio Project Authors (https://github.com/SorkinType/Gelasio)"
COPYRIGHT = (BASE_COPYRIGHT + ". Copyright 2014 The Source Serif 4 Project Authors (https://github.com/adobe-fonts/source-serif). "
             "© 2014 - 2021 Adobe Systems Incorporated (http://www.adobe.com/), with Reserved Font Name ‘Source’. "
             "Modifications (c) 2026 Rizonetech / Impossible OS.")
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
DESCRIPTION = ("Germanium is a modified version of Gelasio (SIL OFL 1.1) for Impossible OS. It keeps every "
               "advance width of Gelasio, so it stays metric-compatible with Georgia, and adds small capitals "
               "across the weight range, static hinted instances and a few missing characters.")
SOURCES = [("Gelasio[wght].ttf", False, "Germanium[wght].ttf"), ("Gelasio-Italic[wght].ttf", True, "Germanium-Italic[wght].ttf")]
WEIGHTS = [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")]
SKIP_LC = {0x00B5, 0x0138, 0x0149, 0x01F0} | set(range(0x0370, 0x0400))   # Gelasio has only a few Greek symbols (micro, pi), no Greek alphabet
REGION = {'wght': (0.0, 1.0, 1.0)}


def measure(font):
    gs = font.getGlyphSet()
    H = glyph_path(gs, 'H'); n = glyph_path(gs, 'n'); o = glyph_path(gs, 'o'); E = glyph_path(gs, 'E'); x = glyph_path(gs, 'x')
    capH = bounds(H)[3]; xH = bounds(x)[3]
    hs = xs_at(H, capH * 0.3); ns = xs_at(n, xH * 0.45)
    bE = bounds(E); ey = ys_at(E, bE[0] + (bE[2] - bE[0]) * 0.45)
    bo = bounds(o); oy = ys_at(o, (bo[0] + bo[2]) / 2)
    return dict(capH=capH, xH=xH, capV=hs[1] - hs[0], lcV=ns[1] - ns[0], capHz=ey[1] - ey[0], lcHz=oy[1] - oy[0])


def slanted(tan, sx, sy, dx=0.0, dy=0.0):
    return (sx, 0, tan * (sy - sx), sy, dx, dy)


def apply_affine(pts, T):
    a, b, c, d, e, f_ = T
    return np.column_stack([a * pts[:, 0] + c * pts[:, 1] + e, b * pts[:, 0] + d * pts[:, 1] + f_])


def decomposed(font, name):
    c, e, fl = font['glyf'][name].getCoordinates(font['glyf'])
    return np.array(c, dtype=float), list(e), [x & 1 for x in fl]


def simple_glyph(pts, ends, flags, overlap=False):
    g = Glyph(); g.numberOfContours = len(ends)
    g.coordinates = GlyphCoordinates([(int(round(x)), int(round(y))) for x, y in pts])
    g.endPtsOfContours = list(ends); g.flags = bytearray(flags)
    if overlap and len(g.flags):
        g.flags[0] |= 0x40
    from fontTools.ttLib.tables import ttProgram
    g.program = ttProgram.Program(); g.program.fromBytecode(b'')
    return g


def set_var(vf, name, deltas, adv_delta):
    """one linear wght region: point (or component offset) deltas plus the 4 phantom points"""
    coords = [(int(round(dx)), int(round(dy))) for dx, dy in deltas] + [(0, 0), (int(round(adv_delta)), 0), (0, 0), (0, 0)]
    if any(c != (0, 0) for c in coords):
        vf['gvar'].variations[name] = [TupleVariation(dict(REGION), coords)]
    else:
        vf['gvar'].variations[name] = []


def build_vf(src_dir, src_name, italic, out_path, log):
    src = os.path.join(src_dir, src_name)
    vf = TTFont(src)
    for t in list(vf.keys()):
        vf[t]   # load every table before the glyph order grows
    del vf['HVAR']   # rebuilt from gvar at the end
    I = [instancer.instantiateVariableFont(TTFont(src), {'wght': 400}),
         instancer.instantiateVariableFont(TTFont(src), {'wght': 700})]
    cmap = vf.getBestCmap()
    tan = math.tan(math.radians(-vf['post'].italicAngle)) if italic else 0.0
    M = [measure(i) for i in I]

    # ---------------------------------------------- small caps: one design at 400, one at 700,
    # built from that weight's own capitals, emboldened so stems match the lowercase
    P = []
    for e, m in enumerate(M):
        target = m['xH'] * 1.053
        tH = m['lcHz'] * 1.03; tV = m['lcV'] * 1.02
        sy = (target - tH) / (m['capH'] - m['capHz']); h = tH - sy * m['capHz']
        sx = sy * 1.07; w = tV - sx * m['capV']
        track = 12 if e == 0 else 14
        P.append(dict(sx=sx, sy=sy, w=w, h=h, track=track, T=slanted(tan, sx, sy)))
        log.append(f"  small caps at {400 if e == 0 else 700}: sx={sx:.4f} sy={sy:.4f} stem+{w:.1f} stroke+{h:.1f} track={track} height={target:.0f}")

    rev = {v: k for k, v in cmap.items()}
    lc_to_uc = {}
    for u, g in sorted(cmap.items()):
        c = chr(u)
        if u in SKIP_LC or unicodedata.category(c) != 'Ll':
            continue
        up = c.upper()
        if len(up) != 1 or up == c or ord(up) not in cmap:
            continue
        lc_to_uc[g] = cmap[ord(up)]
    primary = {}
    for lg, ug in lc_to_uc.items():
        want = cmap.get(ord(chr(rev[ug]).lower())) if ug in rev and len(chr(rev[ug]).lower()) == 1 else None
        if ug not in primary or lg == want:
            primary[ug] = lg
    sc_of = {}
    skipped = []
    for ug, lg in sorted(primary.items(), key=lambda kv: vf.getGlyphID(kv[0])):
        name = lg + '.sc'
        Q, adv = [], []
        ok = True
        for e in (0, 1):
            pts, ends, fl = decomposed(I[e], ug)
            if e == 1 and (ends != ends0 or fl != fl0):
                ok = False; break
            if e == 0:
                ends0, fl0 = ends, fl
            p = P[e]
            q = apply_affine(pts, p['T'])
            q = embolden_points(q, ends, p['w'], p['h'])
            q = q + (p['w'] / 2 + p['track'], p['h'] / 2)
            Q.append(np.round(q)); adv.append(round(p['sx'] * I[e]['hmtx'][ug][0] + p['w'] + 2 * p['track']))
        if not ok:
            skipped.append(ug); continue
        g = simple_glyph(Q[0], ends0, fl0, overlap=vf['glyf'][ug].isComposite())
        add_glyph(vf, name, g, adv[0])
        set_var(vf, name, Q[1] - Q[0], adv[1] - adv[0])
        sc_of[ug] = name
    log.append(f"  small caps built: {len(sc_of)}; skipped (incompatible outlines): {skipped}")

    # anchors for combining marks on small caps (static, scaled from the 400 capitals' anchors)
    p0 = P[0]
    def scale_anchor(a):
        x, y = a.XCoordinate, a.YCoordinate
        na = ot.Anchor(); na.Format = 1
        na.XCoordinate = int(round(p0['sx'] * x + tan * (p0['sy'] - p0['sx']) * y + p0['track'] + p0['w'] / 2))
        na.YCoordinate = int(round(p0['sy'] * y + p0['h']))
        return na
    added = 0
    for lk in vf['GPOS'].table.LookupList.Lookup:
        if lk.LookupType != 4:
            continue
        for st in lk.SubTable:
            pairs = list(zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord))
            for ug, rec in list(pairs):
                if ug in sc_of:
                    nr = ot.BaseRecord(); nr.BaseAnchor = [scale_anchor(a) if a is not None else None for a in rec.BaseAnchor]
                    pairs.append((sc_of[ug], nr)); added += 1
            pairs.sort(key=lambda p: vf.getGlyphID(p[0]))
            st.BaseCoverage.glyphs = [p[0] for p in pairs]
            st.BaseArray.BaseRecord = [p[1] for p in pairs]; st.BaseArray.BaseCount = len(pairs)
    log.append(f"  mark anchors added for small caps: {added}")

    # ---------------------------------------------- missing characters
    added_chars = []
    def adv_e(e, g): return I[e]['hmtx'][g][0]
    def add_composite(u, name, comps_fn):
        """comps_fn(e) -> (list of (glyph, dx, dy), advance) for weight end e"""
        if u in cmap: return
        def flat(comps, e):
            out = []
            for g, dx, dy in comps:
                gl = I[e]['glyf'][g]
                if gl.isComposite():
                    out += [(c.glyphName, c.x + dx, c.y + dy) for c in gl.components]
                else:
                    out.append((g, dx, dy))
            return out
        c0, a0 = comps_fn(0); c1, a1 = comps_fn(1)
        c0, c1 = flat(c0, 0), flat(c1, 1)
        add_glyph(vf, name, composite_glyph(c0), a0)
        set_var(vf, name, [(b[1] - a[1], b[2] - a[2]) for a, b in zip(c0, c1)], a1 - a0)
        cmap_add(vf, u, name); added_chars.append(f"U+{u:04X}")
    def bbox(e, g):
        gl = I[e]['glyf'][g]; gl.recalcBounds(I[e]['glyf']); return gl.xMin, gl.yMin, gl.xMax, gl.yMax

    # soft hyphen: same glyph as the hyphen (as in Georgia, where it has the hyphen's width)
    if 0x00AD not in cmap:
        cmap_add(vf, 0x00AD, cmap[0x2D]); added_chars.append("U+00AD")
    if 0x2060 not in cmap:
        add_glyph(vf, 'uni2060', empty_glyph(), 0); set_var(vf, 'uni2060', [], 0)
        cmap_add(vf, 0x2060, 'uni2060'); added_chars.append("U+2060")
    pc = cmap[0xB7]
    add_composite(0x2027, 'uni2027', lambda e: ([(pc, 0, 0)], adv_e(e, pc)))
    qr, n_ = cmap[0x2019], cmap[ord('n')]
    add_composite(0x0149, 'napostrophe', lambda e: ([(qr, 0, 0), (n_, adv_e(e, qr) - 20, 0)], adv_e(e, qr) - 20 + adv_e(e, n_)))
    bar = cmap[0x7C]
    def dbar(e):
        x0, _, x1, _ = bbox(e, bar); gap = int(round((x1 - x0) * 2.2))
        return [(bar, 0, 0), (bar, gap, 0)], adv_e(e, bar) + gap
    add_composite(0x2016, 'uni2016', dbar)
    us = cmap[0x5F]
    def dlow(e):
        _, y0, _, y1 = bbox(e, us); return [(us, 0, 0), (us, 0, -int(round((y1 - y0) * 2.2)))], adv_e(e, us)
    add_composite(0x2017, 'uni2017', dlow)
    def oline(e):
        _, y0, _, y1 = bbox(e, us); return [(us, 0, int(round(M[0]['capH'] + 170 - y1)))], adv_e(e, us)
    add_composite(0x203E, 'uni203E', oline)
    eq, mi = cmap[0x3D], cmap[0x2212]
    def ident(e):
        # three bars: equal's bar spacing, centred on the minus
        pts, ends, _ = decomposed(I[e], eq)
        ys = sorted(np.mean(pts[s:t + 1, 1]) for s, t in zip([0] + [x + 1 for x in ends[:-1]], ends))
        gap = int(round(ys[-1] - ys[0]))
        return [(mi, 0, -gap), (mi, 0, 0), (mi, 0, gap)], adv_e(e, mi)
    add_composite(0x2261, 'uni2261', ident)
    R, s_ = cmap[ord('R')], cmap[ord('s')]
    add_composite(0x20A8, 'uni20A8', lambda e: ([(R, 0, 0), (s_, adv_e(e, R) - 10, 0)], adv_e(e, R) - 10 + adv_e(e, s_)))
    log.append("  characters added: " + ', '.join(added_chars))

    # ---------------------------------------------- OpenType features
    smcp = ' '.join(f"sub {lg} by {sc_of[ug]};" for lg, ug in sorted(lc_to_uc.items(), key=lambda kv: vf.getGlyphID(kv[0])) if ug in sc_of)
    c2sc = ' '.join(f"sub {ug} by {sc};" for ug, sc in sorted(sc_of.items(), key=lambda kv: vf.getGlyphID(kv[0])))
    S_sc = sc_of.get(cmap[ord('S')])
    extra_ss = f"sub {cmap[0xDF]} by {S_sc} {S_sc};" if 0xDF in cmap and S_sc else ''
    extra_c2 = f"sub {cmap[0x1E9E]} by {S_sc} {S_sc};" if 0x1E9E in cmap and S_sc and cmap[0x1E9E] not in sc_of else ''
    fea = f"""
lookup SMCP {{ {smcp} }} SMCP;
lookup SMCP_SS {{ {extra_ss} }} SMCP_SS;
lookup C2SC {{ {c2sc} }} C2SC;
lookup C2SC_SS {{ {extra_c2} }} C2SC_SS;
feature smcp {{ lookup SMCP; lookup SMCP_SS; }} smcp;
feature c2sc {{ lookup C2SC; lookup C2SC_SS; }} c2sc;
"""
    if not extra_ss:
        fea = fea.replace("lookup SMCP_SS { } SMCP_SS;\n", "").replace(" lookup SMCP_SS;", "")
    if not extra_c2:
        fea = fea.replace("lookup C2SC_SS { } C2SC_SS;\n", "").replace(" lookup C2SC_SS;", "")
    merge_features(vf, fea, 'GSUB')
    # small caps must act before ligatures, so that "fi" in small-cap text becomes F.sc I.sc, not a lowercase ligature
    if move_feature_lookups_before(vf['GSUB'].table, ('smcp', 'c2sc'), ('liga', 'dlig', 'clig', 'rlig')):
        log.append("  smcp/c2sc lookups moved before the ligature lookups")

    # small-cap kerning (static values scaled from the 400 capitals' kerning)
    hbfont = hb.Font(hb.Face(open(src, 'rb').read()))
    def kern_val(a, b):
        buf = hb.Buffer(); buf.add_str(chr(rev[a]) + chr(rev[b])); buf.guess_segment_properties()
        hb.shape(hbfont, buf, {"kern": True, "liga": False})
        return buf.glyph_positions[0].x_advance - I[0]['hmtx'][a][0]
    groups = {}
    for ug, sc in sc_of.items():
        u = rev.get(ug)
        if u is None: continue
        b0 = unicodedata.normalize('NFD', chr(u))[0]
        if ord(b0) in cmap and cmap[ord(b0)] in sc_of:
            groups.setdefault(cmap[ord(b0)], []).append(sc)
    keys = [cmap[ord(c)] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if cmap[ord(c)] in groups]
    keys += [g for g in groups if g not in keys and unicodedata.category(chr(rev[g])) == 'Lu']
    cls_defs = [f"@SCK_{k} = [{' '.join(sorted(set(groups[k]), key=vf.getGlyphID))}];" for k in keys]
    lines, capk = [], []
    for a in keys:
        for b in keys:
            v = kern_val(a, b)
            if v:
                lines.append(f"pos @SCK_{a} @SCK_{b} {int(round(v * p0['sx']))};")
                capk.append(f"pos {a} @SCK_{b} {int(round(v * (1 + p0['sx']) / 2))};")
    kfea = '\n'.join(cls_defs) + "\nlookup SCKERN {\n" + '\n'.join(lines) + "\n} SCKERN;\nlookup CAPSCKERN {\n" + \
        '\n'.join(capk) + "\n} CAPSCKERN;\nfeature kern { lookup SCKERN; lookup CAPSCKERN; } kern;\n"
    merge_features(vf, kfea, 'GPOS')
    log.append(f"  small-cap kerning: {len(lines)} class pairs, {len(capk)} capital+small-cap pairs")

    # ---------------------------------------------- variations bookkeeping
    if 'HVAR' in vf: del vf['HVAR']
    add_HVAR(vf)
    vf['maxp'].recalc(vf) if hasattr(vf['maxp'], 'recalc') else None

    # ---------------------------------------------- names
    style = 'Italic' if italic else 'Regular'
    psn = f"{FAMILY}Variable-{style}"
    for nid in (7, 8, 9, 10, 11, 12, 16, 17, 18, 19, 20, 21, 22, 25):
        set_name(vf, nid, None)
    set_name(vf, 0, COPYRIGHT); set_name(vf, 1, FAMILY + " Variable"); set_name(vf, 2, style)
    set_name(vf, 3, f"{VERSION};IMOS;{psn}"); set_name(vf, 4, f"{FAMILY} Variable {style}")
    set_name(vf, 5, f"Version {VERSION}"); set_name(vf, 6, psn)
    set_name(vf, 8, "Rizonetech / Impossible OS (modifications); Sorkin Type (original Gelasio design)")
    set_name(vf, 9, "Eben Sorkin (Gelasio); Impossible OS modifications")
    set_name(vf, 10, DESCRIPTION); set_name(vf, 11, "https://rizonetech.com")
    set_name(vf, 13, LICENSE); set_name(vf, 14, "https://openfontlicense.org")
    set_name(vf, 25, FAMILY + "Variable" + ('Italic' if italic else ''))
    # Mac-platform names and Gelasio strings in the STAT/fvar range stay as Windows names only
    vf['name'].names = [n for n in vf['name'].names if n.platformID == 3]
    vf['head'].fontRevision = float(VERSION)
    vf['OS/2'].achVendID = 'IMOS'
    vf['OS/2'].usMaxContext = max(vf['OS/2'].usMaxContext, 2)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    vf.save(out_path)
    return out_path


def cmap_add(font, u, name):
    for t in font['cmap'].tables:
        if t.isUnicode():
            if t.format == 4 and u > 0xFFFF: continue
            t.cmap[u] = name


def make_static(vf_path, weight, wname, italic, out_dir, log, base_glyphs):
    f = instancer.instantiateVariableFont(TTFont(vf_path), {'wght': weight})
    # OS/2 xAvgCharWidth as the base font would have it at this weight (base glyphs only)
    ws = [f['hmtx'][g][0] for g in base_glyphs if f['hmtx'][g][0] > 0]
    f['OS/2'].xAvgCharWidth = int(round(sum(ws) / len(ws)))
    rib = weight in (400, 700)
    if italic:
        style = 'Italic' if weight == 400 else ('Bold Italic' if weight == 700 else f"{wname} Italic")
    else:
        style = wname
    fam = FAMILY if rib else f"{FAMILY} {wname}"
    sub = style if rib else ('Italic' if italic else 'Regular')
    psn = f"{FAMILY}-{(wname if weight != 400 else '') + ('Italic' if italic else '') or 'Regular'}"
    for n in list(f['name'].names):
        if n.nameID >= 256 or n.nameID in (16, 17, 25):
            f['name'].names.remove(n)
    set_name(f, 1, fam); set_name(f, 2, sub)
    set_name(f, 3, f"{VERSION};IMOS;{psn}"); set_name(f, 4, f"{FAMILY} {style}")
    set_name(f, 6, psn)
    if not rib:
        set_name(f, 16, FAMILY); set_name(f, 17, style)
    os2 = f['OS/2']; os2.usWeightClass = weight
    sel = os2.fsSelection & ~(0x01 | 0x20 | 0x40)
    if italic: sel |= 0x01
    if weight == 700: sel |= 0x20
    if not italic and weight != 700: sel |= 0x40
    os2.fsSelection = sel
    f['head'].macStyle = (0x01 if weight == 700 else 0) | (0x02 if italic else 0)
    if 'STAT' in f: del f['STAT']
    wv = dict(value=weight, name=wname)
    if weight == 400: wv.update(flags=0x2, linkedValue=700)
    iv = dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
    buildStatTable(f, [dict(tag='wght', name='Weight', values=[wv]), dict(tag='ital', name='Italic', values=[iv])],
                   elidedFallbackName=2, macNames=False)
    unh = os.path.join(out_dir, 'unhinted', psn + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
    f.save(unh)
    hinted = os.path.join(out_dir, 'ttf', psn + '.ttf'); os.makedirs(os.path.dirname(hinted), exist_ok=True)
    data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                   increase_x_height=14, default_script='latn', fallback_script='latn',
                                   no_info=True)
    open(hinted, 'wb').write(data)
    h = TTFont(hinted)
    set_name(h, 5, f"Version {VERSION}")
    h['head'].flags |= 1 << 3
    h.save(hinted)
    log.append(f"  static {psn}: hinted")
    return hinted


def main(src_dir, out_dir):
    log = []
    for src_name, italic, out_name in SOURCES:
        log.append(src_name)
        vfp = build_vf(src_dir, src_name, italic, os.path.join(out_dir, 'variable', out_name), log)
        for w, wn in WEIGHTS:
            make_static(vfp, w, wn, italic, out_dir, log, TTFont(os.path.join(src_dir, src_name)).getGlyphOrder())
    print('\n'.join(log))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
