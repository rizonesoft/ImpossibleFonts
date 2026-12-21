"""Build Titanium (Impossible OS replacement for Times New Roman) from Tinos 1.340 (SIL OFL 1.1).

usage: python3 build_titanium.py TINOS_DIR OUT_DIR
Every existing glyph keeps its outline and advance width; new glyphs and OpenType
features are added; the font is renamed and re-hinted with ttfautohint.
"""
import sys, os, math, unicodedata, copy, io
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
import uharfbuzz as hb
import ttfautohint
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serif_tools import *

FAMILY, PS = "Titanium", "Titanium"
VERSION = "1.002"
BASE_COPYRIGHT_NOTE = "Copyright 2026 The Tinos Project Authors (https://github.com/googlefonts/tinos)"
COPYRIGHT = BASE_COPYRIGHT_NOTE + ". Modifications (c) 2026 Rizonetech / Impossible OS."
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
DESCRIPTION = ("Titanium is a modified version of Tinos (SIL OFL 1.1) for Impossible OS. It keeps every "
               "advance width of Tinos and adds small "
               "capitals (Latin, Greek, Cyrillic), old-style and proportional figures, fractions, superiors "
               "and inferiors, ordinals, case-sensitive punctuation and a slashed zero.")
STYLES = {"Regular": (400, False), "Italic": (400, True), "Bold": (700, False), "BoldItalic": (700, True)}
SKIP_LC = {0x00B5, 0x0138, 0x0149, 0x01F0, 0x0390, 0x03B0}   # micro sign, kra, n-apostrophe, j-caron, Greek dialytika-tonos forms


def measure(font):
    gs = font.getGlyphSet()
    H = glyph_path(gs, 'H'); n = glyph_path(gs, 'n'); o = glyph_path(gs, 'o'); E = glyph_path(gs, 'E'); x = glyph_path(gs, 'x')
    capH = bounds(H)[3]; xH = bounds(x)[3]
    hs = xs_at(H, capH * 0.3); ns = xs_at(n, xH * 0.45)
    bE = bounds(E); ey = ys_at(E, bE[0] + (bE[2] - bE[0]) * 0.45)
    bo = bounds(o); oy = ys_at(o, (bo[0] + bo[2]) / 2)
    return dict(capH=capH, xH=xH, capV=hs[1] - hs[0], lcV=ns[1] - ns[0], capHz=ey[1] - ey[0], lcHz=oy[1] - oy[0])


def slanted(tan, sx, sy, dx=0.0, dy=0.0):
    """affine for: unslant, scale, reslant, translate (keeps the italic angle under non-uniform scale)"""
    # x' = sx*(x - tan*y) + tan*(sy*y) = sx*x + (tan*sy - sx*tan)*y
    return (sx, 0, tan * (sy - sx), sy, dx, dy)


def ref(f, src, dx, dy):
    """composite that points at `src`, or a decomposed copy when `src` is itself a composite"""
    g = f['glyf'][src]
    if g.isComposite():
        return path_to_glyph(glyph_path(f.getGlyphSet(), src, (1, 0, 0, 1, dx, dy)))
    return composite_glyph([(src, int(round(dx)), int(round(dy)))])


INVISIBLE = (0x2028, 0x2029, 0x205F, 0x2060, 0xFEFF)


def build(src, out_dir, style):
    weight, italic = STYLES[style]
    f = TTFont(src)
    base = TTFont(src)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    tan = math.tan(math.radians(-f['post'].italicAngle)) if italic else 0.0
    M = measure(f)
    log = []

    # ------------------------------------------------ small caps
    target = M['xH'] * 1.053
    tH = M['lcHz'] * 1.03; tV = M['lcV'] * 1.02
    sy = (target - tH) / (M['capH'] - M['capHz']); h = tH - sy * M['capHz']
    sx = sy * 1.07; w = tV - sx * M['capV']
    track = 12 if weight < 600 else 14
    log.append(f"small caps: sx={sx:.4f} sy={sy:.4f} w={w:.1f} h={h:.1f} track={track} height={target:.0f}")
    T = slanted(tan, sx, sy)

    sc_of = {}      # uppercase glyph -> sc glyph name
    lc_to_uc = {}   # lowercase glyph -> uppercase glyph
    for u, g in sorted(cmap.items()):
        c = chr(u)
        if u in SKIP_LC or unicodedata.category(c) != 'Ll':
            continue
        up = c.upper()
        if len(up) != 1 or up == c or ord(up) not in cmap:
            continue
        lc_to_uc[g] = cmap[ord(up)]
    # primary lowercase name for each uppercase glyph
    primary = {}
    rev_c = {v: k for k, v in cmap.items()}
    for lg, ug in lc_to_uc.items():
        want = cmap.get(ord(chr(rev_c[ug]).lower())) if ug in rev_c and len(chr(rev_c[ug]).lower()) == 1 else None
        if ug not in primary or lg == want:
            primary[ug] = lg
    for ug, lg in sorted(primary.items(), key=lambda kv: f.getGlyphID(kv[0])):
        name = lg + '.sc'
        path = glyph_path(gs, ug, T)
        path = translated(thicken(path, w, h), track, 0)
        adv = sx * f['hmtx'][ug][0] + w + 2 * track
        add_glyph(f, name, path_to_glyph(path), adv)
        sc_of[ug] = name
    log.append(f"small caps built: {len(sc_of)} glyphs from {len(lc_to_uc)} lowercase letters")

    # anchors for combining marks on small caps (scaled from the capitals' anchors)
    def scale_anchor(a):
        x, y = a.XCoordinate, a.YCoordinate
        nx = sx * x + tan * (sy - sx) * y + track + w / 2
        ny = sy * y + h
        na = ot.Anchor(); na.Format = 1; na.XCoordinate = int(round(nx)); na.YCoordinate = int(round(ny))
        return na
    added_anchors = 0
    for lk in f['GPOS'].table.LookupList.Lookup:
        if lk.LookupType != 4:
            continue
        for st in lk.SubTable:
            cov = st.BaseCoverage.glyphs
            recs = st.BaseArray.BaseRecord
            pairs = list(zip(cov, recs))
            for ug, rec in list(pairs):
                if ug in sc_of:
                    nr = ot.BaseRecord()
                    nr.BaseAnchor = [scale_anchor(a) if a is not None else None for a in rec.BaseAnchor]
                    pairs.append((sc_of[ug], nr)); added_anchors += 1
            pairs.sort(key=lambda p: f.getGlyphID(p[0]))
            st.BaseCoverage.glyphs = [p[0] for p in pairs]
            st.BaseArray.BaseRecord = [p[1] for p in pairs]
            st.BaseArray.BaseCount = len(pairs)
    log.append(f"mark anchors added for small caps: {added_anchors}")

    # ------------------------------------------------ figures
    digits = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    digits = [cmap[ord(str(i))] for i in range(10)]
    o_b = bounds(glyph_path(gs, 'o'))
    fig_b = {d: bounds(glyph_path(gs, d)) for d in digits}
    figH = fig_b[digits[1]][3]
    osf = {}
    for i, d in enumerate(digits):
        b = fig_b[d]
        if i in (0, 1, 2):
            fsy = (o_b[3] - o_b[1]) / (b[3] - b[1]) if i == 0 else (M['xH'] + 8) / b[3]
            fsx = 0.90 if i != 1 else 0.95
            fw = (1 - fsx) * M['lcV'] * 0.9; fh = (1 - fsy) * M['lcHz'] * 0.9
            dy = o_b[1] - fsy * b[1] if i == 0 else 0
        elif i in (3, 4, 5, 7, 9):
            fsx = fsy = 0.94
            fw = 0.06 * M['lcV']; fh = 0.06 * M['lcHz']
            top_target = M['xH'] + (14 if i in (3, 5, 9) else 0)
            dy = top_target - (fsy * b[3] + fh)
        else:  # 6, 8 ascend
            fsx = fsy = 0.97
            fw = 0.03 * M['lcV']; fh = 0.03 * M['lcHz']
            dy = 0
        p = glyph_path(gs, d, slanted(tan, fsx, fsy, 0, dy))
        p = thicken(p, fw, fh)
        pb = bounds(p)
        # centre on the original glyph's centre (italic: centre measured at mid x-height)
        ocx = (b[0] + b[2]) / 2 + tan * ((b[1] + b[3]) / 2 - M['xH'] / 2)
        ncx = (pb[0] + pb[2]) / 2 + tan * ((pb[1] + pb[3]) / 2 - M['xH'] / 2)
        p = translated(p, ocx - ncx, 0)
        name = d + '.osf'
        add_glyph(f, name, path_to_glyph(p), f['hmtx'][d][0])
        osf[d] = name

    # proportional figures (lining and old-style): same outlines, fitted advance widths
    def lsb_rsb(gname):
        b = bounds(glyph_path(gs, gname)); return b[0], f['hmtx'][gname][0] - b[2]
    lo, ro = lsb_rsb('o'); ln_, rn = lsb_rsb('n')
    sb_round = (lo + ro) / 2 + 6; sb_straight = (ln_ + rn) / 2 + 6
    side = {0: 'r', 1: 's', 2: 'm', 3: 'r', 4: 's', 5: 'm', 6: 'r', 7: 'm', 8: 'r', 9: 'r'}
    def sb_for(i):
        return {'r': sb_round, 's': sb_straight, 'm': (sb_round + sb_straight) / 2}[side[i]]
    pnum = {}
    for i, d in enumerate(digits):
        for src_name in (d, osf[d]):
            b = bounds(glyph_path(f.getGlyphSet(), src_name))
            sb = sb_for(i)
            adv = (b[2] - b[0]) + 2 * sb
            dx = sb - b[0]
            name = src_name + '.pnum'
            add_glyph(f, name, ref(f, src_name, dx, 0), adv)
            pnum[src_name] = name

    # tabular figures for tnum: same outline and width as the default figures, but outside the
    # kerning (Tinos kerns 1-1, which breaks column alignment even when tnum is asked for)
    tnum = {}
    for d in digits:
        add_glyph(f, d + '.tnum', ref(f, d, 0, 0), f['hmtx'][d][0])
        tnum[d] = d + '.tnum'

    # numerators / denominators from the superior figures
    sups = [cmap[u] for u in [0x2070, 0xB9, 0xB2, 0xB3] + list(range(0x2074, 0x207A))]
    infs = [cmap[u] for u in range(0x2080, 0x208A)]
    sup_b = [bounds(glyph_path(gs, s)) for s in sups]
    sup_bottom = min(b[1] for b in sup_b)
    numr, dnom = {}, {}
    for i, d in enumerate(digits):
        add_glyph(f, d + '.numr', ref(f, sups[i], 0, 0), f['hmtx'][sups[i]][0])
        dyd = int(round(-sup_bottom))
        add_glyph(f, d + '.dnom', ref(f, sups[i], -tan * sup_bottom, dyd), f['hmtx'][sups[i]][0])
        numr[d] = d + '.numr'; dnom[d] = d + '.dnom'

    # slashed zero (lining and old-style)
    def slashed(zname, newname):
        zp = glyph_path(f.getGlyphSet(), zname)
        zp = simplify(zp)
        b = bounds(zp)
        # outer filled shape = outline with counters removed: keep only contours whose area sign is outer
        from fontTools.pens.recordingPen import RecordingPen
        rec = RecordingPen(); zp.draw(rec)
        contours, cur = [], []
        for op, args in rec.value:
            cur.append((op, args))
            if op in ('closePath', 'endPath'):
                contours.append(cur); cur = []
        def carea(c):
            ap = AreaPen()
            for op, args in c: getattr(ap, op)(*args)
            return ap.value
        areas = [carea(c) for c in contours]
        outer_sign = np.sign(max(areas, key=abs))
        outer = pathops.Path(); op_ = outer.getPen()
        for c, a in zip(contours, areas):
            if np.sign(a) == outer_sign:
                for op, args in c: getattr(op_, op)(*args)
        outer = simplify(outer)
        cx = (b[0] + b[2]) / 2; cy = (b[1] + b[3]) / 2
        hw = (b[2] - b[0]) * 0.36; hh = (b[3] - b[1]) * 0.36
        t = M['lcHz'] * 1.25
        x0, y0, x1, y1 = cx - hw + tan * (-hh), cy - hh, cx + hw + tan * hh, cy + hh
        ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang) * t / 2, math.cos(ang) * t / 2
        ext = 400
        ux, uy = math.cos(ang) * ext, math.sin(ang) * ext
        sl = pathops.Path(); sp = sl.getPen()
        pts = [(x0 - ux + nx, y0 - uy + ny), (x1 + ux + nx, y1 + uy + ny), (x1 + ux - nx, y1 + uy - ny), (x0 - ux - nx, y0 - uy - ny)]
        sp.moveTo(pts[0]); [sp.lineTo(q) for q in pts[1:]]; sp.closePath()
        # clip the bar to the counter's extent (scaled box) and to the outer shape
        box = pathops.Path(); bp = box.getPen()
        bx = [(cx - hw + tan * (-hh), cy - hh), (cx + hw + tan * (-hh), cy - hh), (cx + hw + tan * hh, cy + hh), (cx - hw + tan * hh, cy + hh)]
        bp.moveTo(bx[0]); [bp.lineTo(q) for q in bx[1:]]; bp.closePath()
        sl = pathops.op(sl, box, pathops.PathOp.INTERSECTION, fix_winding=True)
        sl = pathops.op(sl, outer, pathops.PathOp.INTERSECTION, fix_winding=True)
        res = union([zp, sl])
        add_glyph(f, newname, path_to_glyph(res), f['hmtx'][zname][0])
    slashed(digits[0], 'zero.zero'); slashed(osf[digits[0]], 'zero.osf.zero')

    # case-sensitive punctuation: recentre on the capital height
    capmid = M['capH'] / 2
    case = {}
    for g, mode in [('hyphen', 'c'), ('uni2010', 'c'), ('uni2011', 'c'), ('endash', 'c'), ('emdash', 'c'),
                    ('guillemotleft', 'c'), ('guillemotright', 'c'), ('guilsinglleft', 'c'), ('guilsinglright', 'c'),
                    ('bullet', 'c'), ('periodcentered', 'c'), ('parenleft', 'c'), ('parenright', 'c'),
                    ('bracketleft', 'c'), ('bracketright', 'c'), ('braceleft', 'c'), ('braceright', 'c'),
                    ('at', 'c'), ('exclamdown', 'u'), ('questiondown', 'u')]:
        if g not in f['glyf'].glyphs:
            continue
        b = bounds(glyph_path(gs, g))
        if mode == 'c':
            dy = capmid - (b[1] + b[3]) / 2
        else:  # inverted marks: sit on the baseline like the capital letters' punctuation
            dy = -b[1] + 0
        dy = int(round(dy))
        if abs(dy) < 8:
            continue
        add_glyph(f, g + '.case', ref(f, g, tan * dy, dy), f['hmtx'][g][0])
        case[g] = g + '.case'

    # ------------------------------------------------ GSUB
    gsub = f['GSUB'].table
    names = {sr.ScriptTag for sr in gsub.ScriptList.ScriptRecord}
    latn = [sr for sr in gsub.ScriptList.ScriptRecord if sr.ScriptTag == 'latn'][0]
    for tag in ('DFLT', 'cyrl'):
        if tag not in names:
            nr = ot.ScriptRecord(); nr.ScriptTag = tag; nr.Script = copy.deepcopy(latn.Script)
            gsub.ScriptList.ScriptRecord.append(nr)
    gsub.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    gsub.ScriptList.ScriptCount = len(gsub.ScriptList.ScriptRecord)

    lc_pairs = sorted(lc_to_uc.items(), key=lambda kv: f.getGlyphID(kv[0]))
    smcp = ' '.join(f'sub {lg} by {sc_of[ug]};' for lg, ug in lc_pairs if ug in sc_of)
    c2sc = ' '.join(f'sub {ug} by {sc};' for ug, sc in sorted(sc_of.items(), key=lambda kv: f.getGlyphID(kv[0])))
    germ = cmap.get(0xDF); S_sc = sc_of.get(cmap[ord('S')])
    smcp_mult = f'sub {germ} by {S_sc} {S_sc};' if germ and S_sc else ''
    if cmap.get(0x1E9E) and cmap.get(0x1E9E) not in sc_of and S_sc:
        c2sc_extra = f"sub {cmap[0x1E9E]} by {S_sc} {S_sc};"
    else:
        c2sc_extra = ''
    lining = digits; old = [osf[d] for d in digits]
    pl = [pnum[d] for d in digits]; po = [pnum[osf[d]] for d in digits]; tl = [tnum[d] for d in digits]
    allfig = lining + old + pl + po + tl
    def cls(lst): return '[' + ' '.join(lst) + ']'
    sup_letters = {}
    mods = dict(zip('abcdefghijklmnoprstuvwxyz', [0x1D43, 0x1D47, 0x1D9C, 0x1D48, 0x1D49, 0x1DA0, 0x1D4D, 0x2B0, 0x2071, 0x2B2, 0x1D4F, 0x2E1, 0x1D50, 0x207F, 0x1D52, 0x1D56, 0x2B3, 0x2E2, 0x1D57, 0x1D58, 0x1D5B, 0x2B7, 0x2E3, 0x2B8, 0x1DBB]))
    for c, u in mods.items():
        if u in cmap and ord(c) in cmap:
            sup_letters[cmap[ord(c)]] = cmap[u]
    sign_sup = {cmap[ord(a)]: cmap[b] for a, b in zip('+-=()', (0x207A, 0x207B, 0x207C, 0x207D, 0x207E)) if b in cmap}
    sign_inf = {cmap[ord(a)]: cmap[b] for a, b in zip('+-=()', (0x208A, 0x208B, 0x208C, 0x208D, 0x208E)) if b in cmap}
    fea = f"""
@lin = {cls(lining)};
@osf = {cls(old)};
@plin = {cls(pl)};
@posf = {cls(po)};
@tlin = {cls(tl)};
@allfig = {cls(allfig)};
@numr = {cls([numr[d] for d in digits])};
@dnom = {cls([dnom[d] for d in digits])};
@numr4 = {cls([numr[d] for d in digits]*4)};
lookup SMCP {{ {smcp} }} SMCP;
lookup SMCP_SS {{ {smcp_mult} }} SMCP_SS;
lookup C2SC {{ {c2sc} {c2sc_extra} }} C2SC;
lookup ONUM {{ sub @lin by @osf; sub @plin by @posf; sub @tlin by @osf; }} ONUM;
lookup LNUM {{ sub @osf by @lin; sub @posf by @plin; }} LNUM;
lookup PNUM {{ sub @lin by @plin; sub @osf by @posf; }} PNUM;
lookup TNUM {{ sub @lin by @tlin; sub @plin by @tlin; sub @posf by @osf; }} TNUM;
lookup ZERO {{ sub {digits[0]} by zero.zero; sub {tnum[digits[0]]} by zero.zero; sub {osf[digits[0]]} by zero.osf.zero; }} ZERO;
lookup NUMR {{ {' '.join(f'sub {a} by {numr[d]};' for d in digits for a in (d, osf[d], pnum[d], pnum[osf[d]], tnum[d]))} }} NUMR;
lookup DNOM {{ {' '.join(f'sub {a} by {dnom[d]};' for d in digits for a in (d, osf[d], pnum[d], pnum[osf[d]], tnum[d]))} }} DNOM;
lookup FRAC_N {{ {' '.join(f'sub {a} by {numr[d]};' for d in digits for a in (d, osf[d], pnum[d], pnum[osf[d]], tnum[d]))} }} FRAC_N;
lookup FRAC_D {{ {' '.join(f'sub {a} by {dnom[d]};' for d in digits for a in (d, osf[d], pnum[d], pnum[osf[d]], tnum[d]))} }} FRAC_D;
lookup FRAC_S {{ sub slash by fraction; }} FRAC_S;
lookup FRAC_CTX {{
  {' '.join("sub @allfig' lookup FRAC_N " + "@allfig " * k + "[slash fraction] @allfig;" for k in range(0, 8))}
  sub @numr slash' lookup FRAC_S @allfig;
  sub [fraction @dnom] @allfig' lookup FRAC_D;
}} FRAC_CTX;
lookup SUPS {{ {' '.join(f'sub {a} by {sups[i]};' for i, d in enumerate(digits) for a in (d, osf[d], pnum[d], pnum[osf[d]], tnum[d]))} {' '.join(f'sub {a} by {b};' for a, b in sup_letters.items())} {' '.join(f'sub {a} by {b};' for a, b in sign_sup.items())} }} SUPS;
lookup SUBS {{ {' '.join(f'sub {a} by {infs[i]};' for i, d in enumerate(digits) for a in (d, osf[d], pnum[d], pnum[osf[d]], tnum[d]))} {' '.join(f'sub {a} by {b};' for a, b in sign_inf.items())} }} SUBS;
lookup ORDN {{ sub @allfig [{cmap[ord('a')]} {cmap[ord('o')]}]' by [ordfeminine ordmasculine]; }} ORDN;
lookup CASE {{ {' '.join(f'sub {a} by {b};' for a, b in case.items())} }} CASE;

feature smcp {{ lookup SMCP; lookup SMCP_SS; }} smcp;
feature c2sc {{ lookup C2SC; }} c2sc;
feature onum {{ lookup ONUM; }} onum;
feature lnum {{ lookup LNUM; }} lnum;
feature pnum {{ lookup PNUM; }} pnum;
feature tnum {{ lookup TNUM; }} tnum;
feature frac {{ lookup FRAC_CTX; }} frac;
feature numr {{ lookup NUMR; }} numr;
feature dnom {{ lookup DNOM; }} dnom;
feature sups {{ lookup SUPS; }} sups;
feature subs {{ lookup SUBS; }} subs;
feature sinf {{ lookup SUBS; }} sinf;
feature ordn {{ lookup ORDN; }} ordn;
feature case {{ lookup CASE; }} case;
feature zero {{ lookup ZERO; }} zero;
"""
    merge_features(f, fea, 'GSUB')

    # ------------------------------------------------ small-cap kerning (scaled from the capitals' kerning)
    tmp = clone_font(f)
    blob = hb.Blob(io.BytesIO(open(src, 'rb').read()).getvalue())
    hbfont = hb.Font(hb.Face(blob))
    rev = {v: k for k, v in cmap.items()}
    def kern_val(a, b):
        buf = hb.Buffer(); buf.add_str(chr(rev[a]) + chr(rev[b])); buf.guess_segment_properties()
        hb.shape(hbfont, buf, {"kern": True, "liga": False})
        adv = buf.glyph_positions[0].x_advance
        return adv - base['hmtx'][a][0]
    # group small caps by their base letter (first character of the NFD decomposition)
    groups = {}
    for ug, sc in sc_of.items():
        u = rev.get(ug)
        if u is None: continue
        b0 = unicodedata.normalize('NFD', chr(u))[0]
        if ord(b0) in cmap and cmap[ord(b0)] in sc_of:
            groups.setdefault(cmap[ord(b0)], []).append(sc)
    keys = [cmap[ord(c)] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if cmap[ord(c)] in groups]
    keys += [g for g in groups if g not in keys and unicodedata.category(chr(rev[g])) == 'Lu']
    lines = []
    cls_defs = []
    for k in keys:
        cls_defs.append(f"@SCK_{k} = [{' '.join(sorted(set(groups[k]), key=f.getGlyphID))}];")
    npairs = 0
    for a in keys:
        for b in keys:
            v = kern_val(a, b)
            if v:
                lines.append(f"pos @SCK_{a} @SCK_{b} {int(round(v * sx))};"); npairs += 1
    # capital followed by small cap (e.g. "To", "Va" in caps-and-small-caps setting)
    capk = []
    for a in keys:
        for b in keys:
            v = kern_val(a, b)
            if v:
                capk.append(f"pos {a} @SCK_{b} {int(round(v * (1 + sx) / 2))};")
    kfea = '\n'.join(cls_defs) + "\nlookup SCKERN {\n" + '\n'.join(lines) + "\n} SCKERN;\nlookup CAPSCKERN {\n" + '\n'.join(capk) + "\n} CAPSCKERN;\nfeature kern { lookup SCKERN; lookup CAPSCKERN; } kern;\n"
    merge_features(f, kfea, 'GPOS')
    log.append(f"small-cap kerning: {npairs} class pairs (scaled by {sx:.3f}), {len(capk)} capital+small-cap pairs")

    # ------------------------------------------------ glyph fixes: invisible characters drew a dotted box
    fixed = []
    for u in INVISIBLE:
        g = cmap.get(u)
        if g and f['glyf'][g].numberOfContours != 0:
            adv, lsb = f['hmtx'][g]
            f['glyf'].glyphs[g] = empty_glyph(); f['hmtx'].metrics[g] = (adv, 0)
            fixed.append(f"U+{u:04X}")
    log.append("ink removed from invisible characters (width kept): " + ', '.join(fixed))

    # ------------------------------------------------ names / metadata
    fam = FAMILY
    sub = {"Regular": "Regular", "Italic": "Italic", "Bold": "Bold", "BoldItalic": "Bold Italic"}[style]
    psn = f"{PS}-{style}"
    for nid in list({n.nameID for n in f['name'].names}):
        if nid >= 256 or nid in (7, 8, 9, 10, 11, 12, 16, 17, 18, 19, 20, 21, 22, 25):
            set_name(f, nid, None)
    set_name(f, 0, COPYRIGHT)
    set_name(f, 1, fam); set_name(f, 2, sub)
    set_name(f, 3, f"{VERSION};RZNT;{psn}")
    set_name(f, 4, f"{fam} {sub}" if sub != "Regular" else f"{fam} Regular")
    set_name(f, 5, f"Version {VERSION}")
    set_name(f, 6, psn)
    set_name(f, 8, "Rizonetech / Impossible OS (modifications); Monotype Imaging Inc. (original Tinos design)")
    set_name(f, 9, "Steve Matteson (Tinos); Impossible OS modifications")
    set_name(f, 10, DESCRIPTION)
    set_name(f, 11, "https://rizonetech.com")
    set_name(f, 13, LICENSE); set_name(f, 14, "https://openfontlicense.org")
    # ------------------------------------------------ STAT (style linking for apps that read it)
    from fontTools.otlLib.builder import buildStatTable
    # one STAT entry per axis, describing this style only (static family)
    wv = dict(value=weight, name='Bold' if weight == 700 else 'Regular')
    if weight == 400: wv.update(flags=0x2, linkedValue=700)
    iv = dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
    buildStatTable(f, [dict(tag='wght', name='Weight', values=[wv]),
                       dict(tag='ital', name='Italic', values=[iv])],
                   elidedFallbackName=2, macNames=False)

    f['head'].fontRevision = float(VERSION)
    f['OS/2'].achVendID = 'RZNT'
    if style == 'Regular':
        # Tinos Regular alone has an empty PANOSE. GDI then synthesizes
        # the other three styles. Use the matching text family, serif and
        # proportions from all three siblings, leaving unknown fields unset.
        panose = f['OS/2'].panose
        panose.bFamilyType, panose.bSerifStyle, panose.bProportion = 2, 2, 3
    if 'Debg' in f:
        del f['Debg']
    # keep the base's vertical metrics, widths, style bits untouched
    f['OS/2'].usMaxContext = max(f['OS/2'].usMaxContext, 3)

    # ------------------------------------------------ hint
    for t in ('fpgm', 'prep', 'cvt '):
        if t in f: del f[t]
    for g in f['glyf'].glyphs.values():
        if g.isComposite() or g.numberOfContours > 0:
            if hasattr(g, 'program'):
                from fontTools.ttLib.tables import ttProgram
                g.program = ttProgram.Program(); g.program.fromBytecode(b'')
    unh = io.BytesIO()
    f.save(unh)
    hinted = os.path.join(out_dir, 'ttf', psn + '.ttf')
    os.makedirs(os.path.dirname(hinted), exist_ok=True)
    ttfautohint.ttfautohint(in_buffer=unh.getvalue(), out_file=hinted, windows_compatibility=True, no_info=True,
                            hinting_range_max=50, increase_x_height=14, default_script='latn',
                            fallback_script='latn')
    hf = TTFont(hinted)
    set_name(hf, 5, f"Version {VERSION}")
    hf['head'].flags |= (1 << 3)
    hf.save(hinted)
    return hinted, log


if __name__ == '__main__':
    src_dir, out_dir = sys.argv[1], sys.argv[2]
    only = sys.argv[3:] or list(STYLES)
    for st in only:
        path, log = build(os.path.join(src_dir, f"Tinos-{st}.ttf"), out_dir, st)
        print(st, '->', path)
        for l in log: print('   ', l)
