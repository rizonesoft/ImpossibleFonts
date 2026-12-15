"""Calcium 1.100: match Calcium 1.000 to Cambria's advance widths and line spacing.

usage: python3 -I build_calcium_1100.py CALCIUM_1000_TTF_DIR METRICS_DIR OUT_DIR [STYLE ...]
CALCIUM_1000_TTF_DIR holds Calcium-{Regular,Italic,Bold,BoldItalic}.ttf (version 1.000).
METRICS_DIR holds CAMBRIA.json, CAMBRIAB.json, CAMBRIAI.json, CAMBRIAZ.json made by msmetrics.py from your
own copy of Cambria (advance widths per character and line-spacing values only; no outline, kerning, hinting
or other data is read, and neither the Cambria files nor the JSON go into a release). A style whose JSON is
missing is skipped.
Steps per style: remove the old hinting, scale to 2048 units per em (Cambria's, so every width can match
exactly), make the default figures tabular like Cambria's (the old proportional figures stay under pnum),
respace to Cambria's widths (respace.py, the same code as Argon, Germanium and Vanadium 1.100), keep every
kerned gap, take Cambria's line spacing, keep stacked capitals inside the new Windows ascent, rehint with
ttfautohint. Writes OUT/unhinted, OUT/ttf, OUT/check (the pre-respacing font, for verify_respace.py) and a log.
"""
import sys, os, json, datetime, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import otTables as ot, ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.misc.timeTools import timestampNow
import ttfautohint
import respace as R

VERSION = "1.100"
UPM = 2048
STYLES = {"Regular": "CAMBRIA", "Bold": "CAMBRIAB", "Italic": "CAMBRIAI", "BoldItalic": "CAMBRIAZ"}
DIGITS = "zero one two three four five six seven eight nine".split()


def set_name(f, nid, s):
    for rec in list(f['name'].names):
        if rec.nameID == nid:
            f['name'].names.remove(rec)
    if s is not None:
        f['name'].setName(s, nid, 3, 1, 0x409)


def dehint(f):
    for t in ('fpgm', 'prep', 'cvt ', 'TTFA'):
        if t in f:
            del f[t]
    empty = b''
    for g in f.getGlyphOrder():
        gl = f['glyf'][g]
        if gl.numberOfContours != 0 and hasattr(gl, 'program'):
            gl.program = ttProgram.Program(); gl.program.fromBytecode(empty)
    m = f['maxp']
    for a in ('maxFunctionDefs', 'maxInstructionDefs', 'maxStackElements', 'maxSizeOfInstructions',
              'maxTwilightPoints', 'maxStorage'):
        setattr(m, a, 0)
    m.maxZones = 1


def gsub_lookups(f, tag):
    gs = f['GSUB'].table
    out = set()
    for fr in gs.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag:
            out.update(fr.Feature.LookupListIndex)
    return sorted(out)


def tabular_default_figures(f, log):
    """default figures take the tabular glyphs' outlines (Cambria's default figures are tabular); the old
    proportional figures move to new glyphs zero.pnum ... nine.pnum, reached with pnum"""
    glyf, hm = f['glyf'], f['hmtx'].metrics
    order = list(f.getGlyphOrder())
    if not all(d + '.tf' in glyf for d in DIGITS):
        log.append("  figures: no tabular set, default figures left as they are"); return
    new = []
    for d in DIGITS:
        if glyf[d + '.tf'].isComposite():
            R.decompose(f, d + '.tf')
        if glyf[d].isComposite():
            R.decompose(f, d)
    for d in DIGITS:
        p = d + '.pnum'
        glyf[p] = copy.deepcopy(glyf[d]); hm[p] = hm[d]
        glyf[d] = copy.deepcopy(glyf[d + '.tf']); hm[d] = hm[d + '.tf']
        new.append(p)
    f.setGlyphOrder(order + new)
    glyf.glyphOrder = f.getGlyphOrder()
    f['post'].extraNames = []
    # glyphs built from the old default figures keep the proportional outlines they were drawn with
    moved = []
    for g in order:
        gl = glyf[g]
        if g in DIGITS or not gl.isComposite():
            continue
        for c in gl.components:
            if c.glyphName in DIGITS:
                c.glyphName = c.glyphName + '.pnum'; moved.append(g)
    log.append("  composites now pointing at the .pnum figures: " + (' '.join(sorted(set(moved))) or 'none'))
    # kerning: the proportional figures keep the old figures' kerning; tabular figures do not kern with each other
    D = set(DIGITS); P = {d: d + '.pnum' for d in DIGITS}
    copied = dropped = 0
    for lk in f['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t != 2:
                continue
            if st.Format == 1:
                newsets = []
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    extra = []
                    for r in ps.PairValueRecord:
                        if r.SecondGlyph in D:
                            r2 = copy.deepcopy(r); r2.SecondGlyph = P[r.SecondGlyph]; extra.append(r2)
                    ps.PairValueRecord += extra; copied += len(extra)
                    if g in D:
                        n = copy.deepcopy(ps)
                        n.PairValueRecord = [r for r in n.PairValueRecord if r.SecondGlyph not in D]
                        newsets.append((P[g], n)); copied += len(n.PairValueRecord)
                        keep = [r for r in ps.PairValueRecord if r.SecondGlyph not in D and r.SecondGlyph not in P.values()]
                        dropped += sum(1 for r in ps.PairValueRecord if r.SecondGlyph in D)
                        ps.PairValueRecord = keep
                    ps.PairValueRecord.sort(key=lambda r: f.getGlyphID(r.SecondGlyph)); ps.PairValueCount = len(ps.PairValueRecord)
                for g, n in sorted(newsets, key=lambda x: f.getGlyphID(x[0])):
                    n.PairValueRecord.sort(key=lambda r: f.getGlyphID(r.SecondGlyph)); n.PairValueCount = len(n.PairValueRecord)
                    st.Coverage.glyphs.append(g); st.PairSet.append(n)
                st.PairSetCount = len(st.PairSet)
            else:
                for d in DIGITS:
                    if d in st.Coverage.glyphs:
                        st.Coverage.glyphs.append(P[d])
                        if d in st.ClassDef1.classDefs:
                            st.ClassDef1.classDefs[P[d]] = st.ClassDef1.classDefs[d]
                    if d in st.ClassDef2.classDefs:
                        st.ClassDef2.classDefs[P[d]] = st.ClassDef2.classDefs[d]
    log.append(f"  figure kerning: {copied} pair records copied to the proportional figures, "
               f"{dropped} figure-to-figure pairs removed from the tabular defaults")
    gdef = f['GDEF'].table
    if gdef.GlyphClassDef:
        for p in new:
            gdef.GlyphClassDef.classDefs[p] = 1
    # pnum: default and tabular figures -> proportional
    gs = f['GSUB'].table
    old_pnum = gsub_lookups(f, 'pnum')
    mapping = {}
    for d in DIGITS:
        mapping[d] = d + '.pnum'; mapping[d + '.tf'] = d + '.pnum'
    if old_pnum:
        for li in old_pnum:   # Caladea's italics map the tabular figures back to the defaults: retarget
            for st in gs.LookupList.Lookup[li].SubTable:
                st.mapping = dict(mapping)
        log.append(f"  figures: default figures now tabular; existing pnum lookup(s) {old_pnum} retargeted to .pnum")
    else:
        lk = ot.Lookup(); lk.LookupType = 1; lk.LookupFlag = 0
        st = ot.SingleSubst(); st.mapping = dict(mapping); lk.SubTable = [st]; lk.SubTableCount = 1
        gs.LookupList.Lookup.append(lk); li = len(gs.LookupList.Lookup) - 1
        gs.LookupList.LookupCount = len(gs.LookupList.Lookup)
        # one pnum feature record per script/language system that has tnum
        tnum_idx = [i for i, fr in enumerate(gs.FeatureList.FeatureRecord) if fr.FeatureTag == 'tnum']
        remap = {}
        for i in tnum_idx:
            fr = ot.FeatureRecord(); fr.FeatureTag = 'pnum'
            fr.Feature = ot.Feature(); fr.Feature.LookupListIndex = [li]; fr.Feature.LookupCount = 1
            fr.Feature.FeatureParams = None
            gs.FeatureList.FeatureRecord.append(fr); remap[i] = len(gs.FeatureList.FeatureRecord) - 1
        for sr in gs.ScriptList.ScriptRecord:
            lss = [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]
            for ls in lss:
                if ls is None:
                    continue
                for i in list(ls.FeatureIndex):
                    if i in remap:
                        ls.FeatureIndex.append(remap[i])
                ls.FeatureCount = len(ls.FeatureIndex)
        # feature records must be sorted by tag; re-sort and remap indices
        recs = gs.FeatureList.FeatureRecord
        perm = sorted(range(len(recs)), key=lambda i: (recs[i].FeatureTag, i))
        inv = {o: n for n, o in enumerate(perm)}
        gs.FeatureList.FeatureRecord = [recs[i] for i in perm]
        gs.FeatureList.FeatureCount = len(recs)
        for sr in gs.ScriptList.ScriptRecord:
            for ls in [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]:
                if ls is None:
                    continue
                ls.FeatureIndex = sorted(inv[i] for i in ls.FeatureIndex)
                if ls.ReqFeatureIndex != 0xFFFF:
                    ls.ReqFeatureIndex = inv[ls.ReqFeatureIndex]
        log.append(f"  figures: default figures now tabular; new pnum lookup {li} gives the proportional figures")


def rows_of(contours):
    """group contours (with their bounds) into rows that overlap vertically"""
    rows = []
    for c in sorted(contours, key=lambda c: c['yMin']):
        for r in rows:
            if c['yMin'] < r['yMax'] - 10 and c['yMax'] > r['yMin'] + 10:
                r['ids'].append(c['i']); r['yMin'] = min(r['yMin'], c['yMin']); r['yMax'] = max(r['yMax'], c['yMax'])
                r['xMin'] = min(r['xMin'], c['xMin']); r['xMax'] = max(r['xMax'], c['xMax']); break
        else:
            rows.append(dict(ids=[c['i']], yMin=c['yMin'], yMax=c['yMax'], xMin=c['xMin'], xMax=c['xMax']))
    return sorted(rows, key=lambda r: r['yMin'])


def fit_tall(f, limit, log):
    """keep stacked marks over capitals below `limit` (the Windows ascent): close the gaps between the marks
    a little, then scale the top mark down about its bottom centre (never below 0.75)"""
    glyf = f['glyf']
    cap = f['OS/2'].sCapHeight
    gap_cap, gap_marks, smin = round(38 * UPM / 1000), round(14 * UPM / 1000), 0.75
    done, left = [], []
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if gl.numberOfContours == 0:
            continue
        gl.recalcBounds(glyf)
        if gl.yMax <= limit:
            continue
        if gl.isComposite():
            R.decompose(f, g); gl = glyf[g]
        coords = list(gl.coordinates); ends = list(gl.endPtsOfContours)
        cons, s = [], 0
        for i, e in enumerate(ends):
            pts = coords[s:e + 1]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            cons.append(dict(i=i, s=s, e=e, xMin=min(xs), xMax=max(xs), yMin=min(ys), yMax=max(ys)))
            s = e + 1
        marks = [c for c in cons if c['yMin'] > cap + 10]
        rows = rows_of(marks)
        n = len(rows)
        scales, base, hs, gaps = [], 0, [], []
        if n:
            base = rows[0]['yMin'] - max(0, min(round(12 * UPM / 1000), rows[0]['yMin'] - (cap + gap_cap)))
            hs = [r['yMax'] - r['yMin'] for r in rows]
            gaps = [min(gap_marks, rows[i + 1]['yMin'] - rows[i]['yMax']) for i in range(n - 1)]
            # first try: shrink only the top mark (not below 0.85); otherwise shrink every mark alike (not below 0.7)
            st = min(1.0, (limit - (base + sum(hs[:-1]) + sum(gaps))) / hs[-1])
            if st >= 0.85 or n == 1 and st >= 0.7:
                scales = [1.0] * (n - 1) + [st]
            else:
                sc_all = max(0.7, (limit - base - sum(gaps)) / sum(hs))
                scales = [sc_all] * n
        move, y = {}, base
        for i, r in enumerate(rows):
            k = scales[i]
            cx = (r['xMin'] + r['xMax']) / 2
            for c in r['ids']:
                move[c] = (r['yMin'], y, k, cx)
            y += hs[i] * k + (gaps[i] if i < n - 1 else 0)
        new = []
        for c in cons:
            m = move.get(c['i'])
            for x, yy in coords[c['s']:c['e'] + 1]:
                if m is None:
                    new.append((x, yy))
                else:
                    y0, y1, k, cx = m
                    new.append((round(cx + (x - cx) * k), round(y1 + (yy - y0) * k)))
        sc = min(scales or [1.0])
        gl.coordinates = GlyphCoordinates(new)
        gl.program = ttProgram.Program(); gl.program.fromBytecode(b'')
        gl.recalcBounds(glyf)
        f['hmtx'][g] = (f['hmtx'][g][0], gl.xMin)
        if gl.yMax > limit:
            # marks joined to the letter: squeeze everything above the cap height a little (not below 0.9)
            k = (limit - cap) / (gl.yMax - cap)
            if k >= 0.9:
                gl.coordinates = GlyphCoordinates([(x, y if y <= cap else round(cap + (y - cap) * k)) for x, y in gl.coordinates])
                gl.recalcBounds(glyf); sc = min(sc, round(k, 3))
        (done if gl.yMax <= limit else left).append((g, gl.yMax, round(sc, 3)))
    log.append(f"  stacked marks kept under the Windows ascent {limit}: " + (' '.join(f"{g}(top {y}, marks x{s})" for g, y, s in done) or 'none needed'))
    if left:
        log.append("  STILL ABOVE the Windows ascent: " + ' '.join(f"{t[0]}({t[1]})" for t in left))
    return done, left


MIN_SQUEEZE = 0.85    # the most a letter (or the florin, which overhangs by design) is narrowed; beyond this it overhangs
MIN_SQUEEZE_SYMBOL = 0.72   # symbols and currency signs may be narrowed further, so they don't run into their neighbours
BARS = {'underscore', 'underscoredbl', 'uni203E', 'macron', 'uni02C9', 'uni2015', 'emdash', 'endash'}   # plain bars: any squeeze is fine
OVERHANG_OK = {'fraction'}


def pair_tighten(gl, glyf, new, L3, R3, gap_ratio=0.12):
    """Glyph made of a left and a right copy of one mark (‼): scale each copy sideways about its own centre and
    set them gap_ratio of one copy's ink apart, filling exactly new - L3 - R3."""
    ends = gl.endPtsOfContours; coords = list(gl.coordinates); st = 0; contours = []
    for e in ends:
        contours.append(list(range(st, e + 1))); st = e + 1
    mid = (min(x for x, y in coords) + max(x for x, y in coords)) / 2
    left = [c for c in contours if sum(coords[i][0] for i in c) / len(c) < mid]
    right = [c for c in contours if c not in left]
    def span(cs):
        xs = [coords[i][0] for c in cs for i in c]; return min(xs), max(xs)
    (a0, a1), (b0, b1) = span(left), span(right)
    room = new - L3 - R3
    k = room / ((a1 - a0) + (b1 - b0) + gap_ratio * (a1 - a0))
    k = min(k, 1.0)
    w1 = (a1 - a0) * k; gap = gap_ratio * (a1 - a0) * k
    off_r = L3 + w1 + gap
    newc = list(coords)
    for c in left:
        for i in c:
            x, y = coords[i]; newc[i] = (round(L3 + (x - a0) * k), y)
    for c in right:
        for i in c:
            x, y = coords[i]; newc[i] = (round(off_r + (x - b0) * k), y)
    gl.coordinates = GlyphCoordinates(newc)
    return f"{'exclamdbl'} each mark x{k:.3f}, closer together"


def condense(f, plan, before, log, minfrac=0.25):
    """letters and symbols whose new width is narrower than their outline plus a little air (Cambria draws
    them narrower): after respacing, squeeze the outline horizontally only, so each side keeps at least
    `minfrac` of its old side bearing (or 0 for symbols). Composites built on a squeezed glyph follow it."""
    import unicodedata
    glyf, hm = f['glyf'], f['hmtx'].metrics
    rc = {}
    for cp, g in f.getBestCmap().items():
        rc.setdefault(g, cp)
    rep = R.sidebearing_report(before, plan)
    names = {t[0] for t in rep}
    out, hang = [], []
    used = {c.glyphName for n in glyf.keys() if glyf[n].isComposite() for c in glyf[n].components}
    for g, old, new, L, Rr, L2, R2 in rep:
        gcat = unicodedata.category(chr(rc[g])) if g in rc else 'Lu'
        if g in OVERHANG_OK or (g in used and gcat[0] != 'L'):
            # drawn to overlap (fraction slash), or an accent that accented letters are built from:
            # only moved, never squeezed, so no accented letter changes shape
            hang.append(f"{g} (left {L2}, right {R2})")
            continue   # drawn to overlap its neighbours (fraction slash): only moved, never squeezed
            hang.append(f"{g} (left {L2}, right {R2})")
            continue
        gl = glyf[g]
        if gl.isComposite():
            if gl.components[0].glyphName in names:
                continue   # follows its base letter
            R.decompose(f, g); gl = glyf[g]
        cat = unicodedata.category(chr(rc[g])) if g in rc else 'Lu'
        k = minfrac if cat[0] == 'L' and g != 'florin' else 0.0
        L3, R3 = max(L2, round(max(L, 0) * k)), max(R2, round(max(Rr, 0) * k))
        gl.recalcBounds(glyf)
        x0, x1 = gl.xMin, gl.xMax
        s = (new - L3 - R3) / (x1 - x0)
        if g == 'exclamdbl' and s < MIN_SQUEEZE and gl.numberOfContours == 4:
            # two exclamation marks: narrow each one a little and close the gap between them, rather than
            # squeezing the pair (and its gap) as one shape
            L3, R3 = max(L3, round(max(L, 0) * 0.2)), max(R3, round(max(Rr, 0) * 0.2))   # keep some air beside it
            out.append(pair_tighten(gl, glyf, new, L3, R3) + f" (instead of x{s:.3f})")
            gl.program = ttProgram.Program(); gl.program.fromBytecode(b'')
            gl.recalcBounds(glyf); hm[g] = (hm[g][0], gl.xMin)
            continue
        lim = MIN_SQUEEZE if (cat[0] == 'L' or g == 'florin') else MIN_SQUEEZE_SYMBOL
        if g not in BARS and s < lim:
            # don't distort the drawing more than that: squeeze that far and let the rest overhang evenly,
            # as Cambria's own florin does
            s = lim
            L3 = round((new - (x1 - x0) * s) / 2)
            hang.append(f"{g} (left {L3}, right {new - L3 - round((x1 - x0) * s)})")
        gl.coordinates = GlyphCoordinates([(round(L3 + (x - x0) * s), y) for x, y in gl.coordinates])
        gl.program = ttProgram.Program(); gl.program.fromBytecode(b'')
        gl.recalcBounds(glyf); hm[g] = (hm[g][0], gl.xMin)
        for gg, obj, key, _ in R.gpos_anchor_sites(f):
            if gg == g:
                a = R._get(obj, key); a = copy.copy(a); a.XCoordinate = round(L3 + (a.XCoordinate - x0) * s); R._set(obj, key, a)
        out.append(f"{g} x{s:.3f}")
    log.append("  squeezed sideways to fit Cambria's narrower width (sides kept clear): " + (' '.join(out) or 'none'))
    log.append(f"  overhanging their width (negative side bearings; letters and florin squeezed no more than x{MIN_SQUEEZE}, symbols x{MIN_SQUEEZE_SYMBOL}): " + (' '.join(hang) or 'none'))


def build_style(src, metrics, out, style, log):
    refn = STYLES[style]
    refp = os.path.join(metrics, refn + '.json')
    widths = os.path.exists(refp)
    if not widths:   # line spacing from Cambria Regular so the family sets on one grid; widths wait for that style's file
        refp = os.path.join(metrics, STYLES['Regular'] + '.json')
    ref = json.load(open(refp))
    assert ref['upm'] == UPM, ref['upm']
    psn = f"Calcium-{style}"
    f = TTFont(os.path.join(src, psn + '.ttf'))
    if widths:
        log.append(f"\n{psn} (widths and line spacing from {ref['name']} {ref['version']})")
    else:
        log.append(f"\n{psn} (no {refn}.json: widths stay Caladea's; line spacing from {ref['name']} {ref['version']}, "
                   f"so the family keeps one line height)")
    dehint(f)
    scale_upem(f, UPM)
    log.append(f"  hinting removed, scaled from 1000 to {UPM} units per em")
    tabular_default_figures(f, log)
    os.makedirs(os.path.join(out, 'check'), exist_ok=True)
    pre = os.path.join(out, 'check', psn + '-pre.ttf'); f.save(pre)
    f = TTFont(pre); before = TTFont(pre)
    if widths:
        tg, conf, _ = R.load_targets(f, refp)
        dw = ref['widths'].get(str(ord('0')))
        for d in DIGITS:   # tnum still gives the same width as the (now tabular) defaults
            tg[d + '.tf'] = dw
        plan = R.make_plan(f, tg)
        scaled = R.plan_scaling(f, plan)
        tight = R.sidebearing_report(f, plan)
        ch = sorted(g for g, nw in plan['newadv'].items() if nw != f['hmtx'][g][0])
        stats = R.apply_plan(f, plan)
        R.apply_scaling(f, plan)
        condense(f, plan, before, log)
        dL, dR = R.side_changes(before, f)
        kst = R.rekern_exact(f, dL, dR)
        shared = sum(1 for cp in ref['widths'] if int(cp) in f.getBestCmap())
        log.append(f"  {shared} characters shared with Cambria; {len(tg)} glyphs targeted; {len(ch)} widths changed; "
                   f"{sum(1 for r in plan['reason'].values() if r.startswith('inherit'))} glyphs follow their base or source glyph")
        log.append("  combining marks kept at zero width: " + str(len(plan['skipped'])))
        log.append("  code points sharing a glyph that Cambria spaces differently (majority width used): " +
                   (' '.join(f"{g}->{b}" for g, lst, b in conf) or 'none'))
        log.append("  scaled (symbols that cannot fit otherwise): " + (', '.join(scaled) or 'none'))
        log.append("  before squeezing, side bearings more than 30 units past the outline: " + (' '.join(t[0] for t in tight) or 'none'))
        log.append("  outlines: " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
    R.set_vertical(f, ref)
    v = ref['vert']
    log.append(f"  line spacing: hhea {v['hhea']}, typo {v['typo']}, win {v['win']}, USE_TYPO_METRICS off (as Cambria)")
    fit_tall(f, v['win'][0], log)
    # names and version
    set_name(f, 3, f"{VERSION};RZNT;{psn}")
    set_name(f, 5, f"Version {VERSION}")
    f['head'].fontRevision = float(VERSION); f['head'].modified = timestampNow()
    f['OS/2'].recalcAvgCharWidth(f)
    f['maxp'].recalc(f)
    unh = os.path.join(out, 'unhinted', psn + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
    f.save(unh)
    hinted = os.path.join(out, 'ttf', psn + '.ttf'); os.makedirs(os.path.dirname(hinted), exist_ok=True)
    data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hint_composites=True, no_info=True,
                                   default_script='latn', fallback_script='none')
    open(hinted, 'wb').write(data)
    h = TTFont(hinted); set_name(h, 5, f"Version {VERSION}"); h['head'].flags |= 1 << 3; h.save(hinted)
    log.append("  hinted with ttfautohint (Windows compatibility on)")
    return hinted


def main(src, metrics, out, *styles):
    log = [f"Calcium {VERSION} build, {datetime.date.today()}"]
    for s in (styles or STYLES):
        build_style(src, metrics, out, s, log)
    open(os.path.join(out, f'build-log-{VERSION}.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:])
