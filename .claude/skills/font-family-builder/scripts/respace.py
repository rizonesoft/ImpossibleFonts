"""Respace a TrueType font to a set of target advance widths without changing any outline.

Only side bearings change: each glyph's outline is moved sideways by a whole number of font units
inside its new advance width. Composite glyphs, GPOS anchors, GDEF caret positions and MATH top-accent
positions are moved with the outlines so every relationship inside a glyph stays as it was.
Works on static fonts and, with apply_vf, on a variable font with one weight axis.

Target widths are per code point and come from a JSON file of advance widths only.
"""
import copy, json
from collections import Counter, defaultdict
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables import otTables as ot


# ------------------------------------------------------------------ targets
def load_targets(font, refjson):
    """glyph -> target width; conflicts when one glyph serves code points the reference spaces differently"""
    ref = json.load(open(refjson))
    cmap = font.getBestCmap()
    per = defaultdict(list)
    for cp, w in ref['widths'].items():
        g = cmap.get(int(cp))
        if g is not None:
            per[g].append((int(cp), w))
    tg, conflicts = {}, []
    for g, lst in per.items():
        ws = Counter(w for _, w in lst)
        if len(ws) > 1:
            # most common width wins; on a tie, the lowest code point's width
            best = max(ws.items(), key=lambda kv: (kv[1], -min(cp for cp, w in lst if w == kv[0])))[0]
            conflicts.append((g, lst, best))
            tg[g] = best
        else:
            tg[g] = lst[0][1]
    return tg, conflicts, ref


def mark_glyphs(font):
    gdef = font['GDEF'].table if 'GDEF' in font else None
    if gdef is None or gdef.GlyphClassDef is None:
        return set()
    return {g for g, c in gdef.GlyphClassDef.classDefs.items() if c == 3}


def single_sub_sources(font):
    """dst glyph -> set of src glyphs, for single and alternate substitutions"""
    src = defaultdict(set)
    if 'GSUB' not in font:
        return src
    for lk in font['GSUB'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 7:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t == 1:
                for a, b in st.mapping.items():
                    src[b].add(a)
            elif t == 3:
                for a, bs in st.alternates.items():
                    for b in bs:
                        src[b].add(a)
    return src


# ------------------------------------------------------------------ plan
def unicode_bases(font):
    """glyph -> glyph of the first character of its canonical decomposition (accented letters)"""
    import unicodedata
    cmap = font.getBestCmap()
    out = {}
    for cp, g in cmap.items():
        d = unicodedata.decomposition(chr(cp))
        if not d or d.startswith('<'):
            continue
        base = int(d.split()[0], 16)
        # follow nested decompositions down to the letter
        while True:
            dd = unicodedata.decomposition(chr(base))
            if not dd or dd.startswith('<'):
                break
            base = int(dd.split()[0], 16)
        if base in cmap and cmap[base] != g and unicodedata.category(chr(base))[0] in 'L':
            out[g] = cmap[base]
    return out


def xbounds(font, g):
    gl = font['glyf'][g]
    if gl.numberOfContours == 0:
        return None
    gl.recalcBounds(font['glyf'])
    return gl.xMin, gl.xMax


def make_plan(font, targets, keep=(), tight_split=False):
    """returns dict with newadv[g], dx[g] for every glyph, plus notes.
    keep: glyphs that must not change width even if targeted.
    tight_split: for glyphs with almost no side bearing (superiors and the like) split the width change
    evenly instead of in proportion to the side bearings, which would be lopsided (Copper)."""
    glyf, hm = font['glyf'], font['hmtx'].metrics
    order = font.getGlyphOrder()
    marks = mark_glyphs(font)
    alt = single_sub_sources(font)
    newadv, reason, skipped = {}, {}, []
    ubase = unicode_bases(font)
    for g, w in targets.items():
        if g in keep:
            skipped.append((g, hm[g][0], w, 'kept by rule')); continue
        if g in marks or hm[g][0] == 0:
            skipped.append((g, hm[g][0], w, 'combining mark (zero width kept)')); continue
        if w != hm[g][0]:
            newadv[g] = w
        reason[g] = 'target'
    # inheritance: composites built on a changed base, and same-width alternates of a changed glyph
    changed = True
    while changed:
        changed = False
        for g in order:
            if g in reason or g in marks or g in keep:
                continue
            src = None
            gl = glyf[g]
            b = ubase.get(g)
            if b and b in newadv and hm[b][0] == hm[g][0]:
                src = b
            if src is None and gl.isComposite():
                b = gl.components[0].glyphName
                if b in newadv and hm[b][0] == hm[g][0]:
                    src = b
            if src is None:
                for s in sorted(alt.get(g, ())):
                    if s in newadv and hm[s][0] == hm[g][0]:
                        src = s; break
            if src is not None:
                newadv[g] = newadv[src]; reason[g] = 'inherit:' + src; changed = True
    dx = {}
    cycles = []

    def prop(g, D):
        b = xbounds(font, g)
        if b is None:
            return 0
        L, R = b[0], hm[g][0] - b[1]
        floor = max(80, 0.15 * (b[1] - b[0])) if tight_split else 0
        if L >= 0 and R >= 0 and L + R > floor:
            return int(round(D * L / (L + R)))
        return int(round(D / 2))

    visiting = set()

    def get_dx(g):
        if g in dx:
            return dx[g]
        if g in visiting:   # a cycle (accented letter <-> composite base): fall back to proportional
            gl = glyf[g]; D = newadv.get(g, hm[g][0]) - hm[g][0]
            dx[g] = prop(g, D); cycles.append(g); return dx[g]
        visiting.add(g)
        gl = glyf[g]
        old = hm[g][0]
        new = newadv.get(g, old)
        D = new - old
        ub = ubase.get(g)
        if D == 0 and not reason.get(g, '').startswith('inherit'):
            d = 0
        elif ub and ub in newadv and hm[ub][0] == old and (new - newadv[ub]) % 2 == 0 or \
                (ub and ub in newadv and hm[ub][0] == old):
            # an accented letter: its body stays where the base letter's body goes
            d = get_dx(ub) + int(round((new - newadv[ub]) / 2))
        elif gl.isComposite():
            b = gl.components[0].glyphName
            if b in newadv and hm[b][0] == old:
                d = get_dx(b) + int(round((new - newadv[b]) / 2))
            else:
                d = prop(g, D)
        elif reason.get(g, '').startswith('inherit:') and gl.numberOfContours > 0:
            s = reason[g].split(':', 1)[1]
            bs, bg = xbounds(font, s), xbounds(font, g)
            # an alternate with the same width: shift like its source if it sits in the same place
            d = get_dx(s) if bs and bg and abs(bs[0] - bg[0]) < 60 and abs(bs[1] - bg[1]) < 60 else prop(g, D)
        else:
            d = prop(g, D)
        dx[g] = d
        visiting.discard(g)
        return d

    for g in order:
        get_dx(g)
    return dict(newadv=newadv, dx=dx, reason=reason, skipped=skipped, cycles=cycles)


def sidebearing_report(font, plan, slack=30):
    """glyphs whose new side bearing goes negative and tighter than before by more than slack"""
    hm = font['hmtx'].metrics
    out = []
    for g, new in plan['newadv'].items():
        b = xbounds(font, g)
        if b is None:
            continue
        L, R = b[0], hm[g][0] - b[1]
        d = plan['dx'][g]
        L2, R2 = L + d, new - (b[1] + d)
        if (L2 < 0 and L2 < L - slack) or (R2 < 0 and R2 < R - slack):
            out.append((g, hm[g][0], new, L, R, L2, R2))
    return out


# ------------------------------------------------------------------ apply (static or VF default)
def _shift_anchor(a, d):
    a = copy.copy(a)
    a.XCoordinate += d
    return a


def gpos_anchor_sites(font):
    """yield (glyph, getter, setter) for every anchor in GPOS"""
    if 'GPOS' not in font:
        return
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t == 3:
                for g, rec in zip(st.Coverage.glyphs, st.EntryExitRecord):
                    for attr in ('EntryAnchor', 'ExitAnchor'):
                        if getattr(rec, attr) is not None:
                            yield g, rec, attr, None
            elif t in (4, 5, 6):
                if t == 6:
                    mcov, marr = st.Mark1Coverage, st.Mark1Array
                else:
                    mcov, marr = st.MarkCoverage, st.MarkArray
                for g, rec in zip(mcov.glyphs, marr.MarkRecord):
                    yield g, rec, 'MarkAnchor', None
                if t == 4:
                    for g, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                        for i in range(len(rec.BaseAnchor)):
                            if rec.BaseAnchor[i] is not None:
                                yield g, rec.BaseAnchor, i, None
                elif t == 6:
                    for g, rec in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                        for i in range(len(rec.Mark2Anchor)):
                            if rec.Mark2Anchor[i] is not None:
                                yield g, rec.Mark2Anchor, i, None
                else:
                    for g, la in zip(st.LigatureCoverage.glyphs, st.LigatureArray.LigatureAttach):
                        for cr in la.ComponentRecord:
                            for i in range(len(cr.LigatureAnchor)):
                                if cr.LigatureAnchor[i] is not None:
                                    yield g, cr.LigatureAnchor, i, None


def _get(obj, key):
    return obj[key] if isinstance(key, int) else getattr(obj, key)


def _set(obj, key, v):
    if isinstance(key, int):
        obj[key] = v
    else:
        setattr(obj, key, v)


def apply_plan(font, plan):
    """apply to the font's default outlines and metrics. Returns stats."""
    glyf, hm = font['glyf'], font['hmtx'].metrics
    dx, newadv = plan['dx'], plan['newadv']
    order = font.getGlyphOrder()
    stats = Counter()
    for g in order:
        gl = glyf[g]
        if gl.isComposite():
            for c in gl.components:
                d = dx[g] - dx[c.glyphName]
                if d:
                    c.x += d; stats['component offsets moved'] += 1
        elif gl.numberOfContours > 0 and dx[g]:
            gl.coordinates.translate((dx[g], 0)); stats['outlines moved'] += 1
    # USE_MY_METRICS stays only where the composite keeps its component's metrics
    for g in order:
        gl = glyf[g]
        if gl.isComposite():
            for c in gl.components:
                if c.flags & 0x200:
                    k = c.glyphName
                    if newadv.get(g, hm[g][0]) != newadv.get(k, hm[k][0]) or dx[g] != dx[k]:
                        c.flags &= ~0x200; stats['USE_MY_METRICS cleared'] += 1
    for g in order:
        adv = newadv.get(g, hm[g][0])
        b = xbounds(font, g)
        lsb = b[0] if b else 0
        if (adv, lsb) != hm[g]:
            stats['hmtx changed'] += 1
        hm[g] = (adv, lsb)
    # anchors
    for g, obj, key, _ in gpos_anchor_sites(font):
        if dx.get(g):
            _set(obj, key, _shift_anchor(_get(obj, key), dx[g])); stats['anchors moved'] += 1
    # ligature carets
    gdef = font['GDEF'].table if 'GDEF' in font else None
    if gdef is not None and gdef.LigCaretList:
        lcl = gdef.LigCaretList
        for g, lg in zip(lcl.Coverage.glyphs, lcl.LigGlyph):
            if dx.get(g):
                for cv in lg.CaretValue:
                    if cv.Format in (1, 3):
                        cv.Coordinate += dx[g]; stats['carets moved'] += 1
    # MATH top accent attachment
    if 'MATH' in font:
        mgi = font['MATH'].table.MathGlyphInfo
        ta = mgi.MathTopAccentAttachment if mgi else None
        if ta:
            for g, v in zip(ta.TopAccentCoverage.glyphs, ta.TopAccentAttachment):
                if dx.get(g):
                    v.Value += dx[g]; stats['math accents moved'] += 1
    return stats


# ------------------------------------------------------------------ variable font (one axis, region (0,1,1))
REGION = {'wght': (0.0, 1.0, 1.0)}


def apply_vf(vf, plan0, plan1):
    """plan0: plan made on the default instance; plan1: plan made on the instance at the axis maximum.
    Moves default outlines by plan0 and adds (plan1 - plan0) to the variation at the maximum."""
    glyf = vf['glyf']
    hm = vf['hmtx'].metrics
    old_hm = dict(hm)
    order = vf.getGlyphOrder()
    # original coordinates for inferring deltas
    orig = {}
    for g in order:
        coords, ctrl = glyf._getCoordinatesAndControls(g, hm)
        orig[g] = (coords, ctrl)
    stats = apply_plan(vf, plan0)
    gv = vf['gvar'].variations
    dx0, dx1 = plan0['dx'], plan1['dx']
    for g in order:
        gl = glyf[g]
        coords, ctrl = orig[g]
        n = len(coords)  # includes 4 phantom points
        corr = [(0, 0)] * n
        if gl.isComposite():
            for i, c in enumerate(gl.components):
                k = c.glyphName
                corr[i] = ((dx1[g] - dx1[k]) - (dx0[g] - dx0[k]), 0)
        elif gl.numberOfContours > 0:
            cx = dx1[g] - dx0[g]
            corr = [(cx, 0)] * (n - 4) + [(0, 0)] * 4
        # advance: phantom point 1
        # old advance at max = old_hm0 + old delta; we need new delta = new1 - new0
        # plan1['newadv'] is relative to the max instance's old widths
        # correction = (new1 - old1) - (new0 - old0)
        # (old widths of each instance are implied by the plans' reference fonts)
        corr[n - 3] = (plan1['wcorr'].get(g, 0) - plan0['wcorr'].get(g, 0), 0)
        if not any(c != (0, 0) for c in corr):
            continue
        tvs = gv.get(g, [])
        tv = next((t for t in tvs if t.axes == REGION), None)
        if tv is None:
            tv = TupleVariation(dict(REGION), [(0, 0)] * n)
            tvs.append(tv); gv[g] = tvs
        if any(c is None for c in tv.coordinates) and not (gl.numberOfContours > 0):
            tv.calcInferredDeltas(coords, ctrl.endPts)
        if gl.numberOfContours > 0 and any(c is None for c in tv.coordinates):
            # simple glyph with IUP-omitted points: a uniform x shift of every explicit point shifts the
            # inferred points by the same amount, so add it only where a delta is stored (exact, no rounding);
            # contours with no stored delta at all get explicit deltas.
            tc = list(tv.coordinates); start = 0
            for end in ctrl.endPts:
                rng = range(start, end + 1)
                if all(tc[i] is None for i in rng):
                    for i in rng: tc[i] = (0, 0)
                start = end + 1
            for i in range(n - 4, n):
                if tc[i] is None and corr[i] != (0, 0): tc[i] = (0, 0)
            tv.coordinates = [None if a is None else (round(a[0] + b[0]), round(a[1] + b[1])) for a, b in zip(tc, corr)]
        else:
            tv.coordinates = [(round(a[0] + b[0]), round(a[1] + b[1])) for a, b in zip(tv.coordinates, corr)]
        stats['gvar glyphs corrected'] += 1
    # anchors with variation
    anchor_var_corrections(vf, plan0, plan1, stats)
    return stats


def anchor_var_corrections(vf, plan0, plan1, stats):
    gdef = vf['GDEF'].table
    store = gdef.VarStore
    regions = store.VarRegionList.Region
    ridx = None
    for i, r in enumerate(regions):
        ax = r.VarRegionAxis[0]
        if (ax.StartCoord, ax.PeakCoord, ax.EndCoord) == (0.0, 1.0, 1.0):
            ridx = i
    assert ridx is not None
    dx0, dx1 = plan0['dx'], plan1['dx']
    newdata = None

    def add_row(row_from, corr):
        nonlocal newdata
        if row_from is not None:
            o, i = row_from
            vd = store.VarData[o]
            if ridx in vd.VarRegionIndex:
                row = list(vd.Item[i])
                row[vd.VarRegionIndex.index(ridx)] += corr
                vd.Item.append(row); vd.ItemCount = len(vd.Item)
                return o, len(vd.Item) - 1
        if newdata is None:
            newdata = ot.VarData(); newdata.VarRegionIndex = [ridx]; newdata.VarRegionCount = 1
            newdata.Item = []; newdata.NumShorts = 0; newdata.ItemCount = 0
            store.VarData.append(newdata); store.VarDataCount = len(store.VarData)
        base = 0
        if row_from is not None:
            o, i = row_from
            vd = store.VarData[o]
            base = sum(v for r, v in zip(vd.VarRegionIndex, vd.Item[i]) if r == ridx)
        newdata.Item.append([base + corr]); newdata.ItemCount = len(newdata.Item)
        return store.VarData.index(newdata), len(newdata.Item) - 1

    for g, obj, key, _ in gpos_anchor_sites(vf):
        c = dx1.get(g, 0) - dx0.get(g, 0)
        if not c:
            continue
        a = _get(obj, key)
        row_from = None
        if a.Format == 3 and a.XDeviceTable is not None and a.XDeviceTable.DeltaFormat == 0x8000:
            row_from = (a.XDeviceTable.StartSize, a.XDeviceTable.EndSize)
        o, i = add_row(row_from, c)
        a = copy.copy(a)
        dev = ot.Device(); dev.DeltaFormat = 0x8000; dev.StartSize = o; dev.EndSize = i
        if a.Format != 3:
            a.Format = 3; a.YDeviceTable = None
            if hasattr(a, 'AnchorPoint'):
                del a.AnchorPoint
        a.XDeviceTable = dev
        _set(obj, key, a)
        stats['variable anchors corrected'] += 1
    if newdata is not None:
        newdata.calculateNumShorts() if hasattr(newdata, 'calculateNumShorts') else None


def add_wcorr(font, plan):
    hm = font['hmtx'].metrics
    plan['wcorr'] = {g: w - hm[g][0] for g, w in plan['newadv'].items() if w != hm[g][0]}
    return plan


# ------------------------------------------------------------------ vertical metrics
def set_vertical(font, ref):
    v = ref['vert']
    hh, os2 = font['hhea'], font['OS/2']
    hh.ascent, hh.descent, hh.lineGap = v['hhea']
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = v['typo']
    os2.usWinAscent, os2.usWinDescent = v['win']
    os2.fsSelection &= ~(1 << 7)   # USE_TYPO_METRICS off, as in the reference


# ------------------------------------------------------------------ kerning check
def kern_pairs(font):
    """yield (left glyphs, right glyphs, value) groups from GPOS pair positioning"""
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t != 2:
                continue
            if st.Format == 1:
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        v = getattr(r.Value1, 'XAdvance', 0) if r.Value1 else 0
                        if v:
                            yield [g], [r.SecondGlyph], v
            else:
                cov = st.Coverage.glyphs
                c1 = defaultdict(list)
                for g in cov:
                    c1[st.ClassDef1.classDefs.get(g, 0)].append(g)
                c2 = defaultdict(list)
                for g, c in st.ClassDef2.classDefs.items():
                    c2[c].append(g)
                for i, rec in enumerate(st.Class1Record):
                    for j, r2 in enumerate(rec.Class2Record):
                        v = getattr(r2.Value1, 'XAdvance', 0) if r2.Value1 else 0
                        if v and j in c2 and i in c1:
                            yield c1[i], c2[j], v


# ------------------------------------------------------------------ exception: symbols that cannot fit
def decompose(font, g):
    """turn a composite into a simple glyph with the same outline (instructions dropped)"""
    from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
    from fontTools.ttLib.tables import ttProgram
    glyf = font['glyf']
    coords, ends, flags = glyf[g].getCoordinates(glyf)
    ng = Glyph(); ng.numberOfContours = len(ends)
    ng.coordinates = GlyphCoordinates(coords); ng.endPtsOfContours = list(ends)
    ng.flags = bytearray(f & 0x01 for f in flags)
    ng.program = ttProgram.Program(); ng.program.fromBytecode(b'')
    glyf[g] = ng


def plan_scaling(font, plan, cats=('So',), limit=-40, sb_cap=None, no_cap=()):
    """symbols (Unicode category So) whose new advance is so much narrower that both side bearings would
    go below `limit`: scale the outline uniformly about its centre so the old side-bearing proportions
    are kept. Returns the list of scaled glyphs. Must run before apply_plan."""
    import unicodedata
    hm, glyf = font['hmtx'].metrics, font['glyf']
    rc = {}
    for cp, g in font.getBestCmap().items():
        rc.setdefault(g, cp)
    scaled = {}
    for g, new in plan['newadv'].items():
        cp = rc.get(g)
        if cp is None or unicodedata.category(chr(cp)) not in cats:
            continue
        b = xbounds(font, g)
        if b is None:
            continue
        old = hm[g][0]; L, R = b[0], old - b[1]; d = plan['dx'][g]
        if L + d < limit and new - (b[1] + d) < limit:
            scaled[g] = None
    if not scaled:
        plan['scaled'] = {}; return []
    # composites that use a scaled glyph, or scaled composites, become simple glyphs first
    for g in font.getGlyphOrder():
        gl = glyf[g]
        if gl.isComposite() and (g in scaled or any(c.glyphName in scaled for c in gl.components)):
            decompose(font, g)
            plan['decomposed'] = plan.get('decomposed', []) + [g]
    for g in scaled:
        gl = glyf[g]; gl.recalcBounds(glyf)
        old, new = hm[g][0], plan['newadv'][g]
        L, R, W = gl.xMin, old - gl.xMax, gl.xMax - gl.xMin
        nL, nR = L * new / old, R * new / old
        if sb_cap is not None and g not in no_cap:   # tighter side bearings so scaled symbols stay near figure size (Platinum)
            nL, nR = min(nL, sb_cap), min(nR, sb_cap)
        nW = new - nL - nR
        s = nW / W
        cy = (gl.yMin + gl.yMax) / 2
        cx_old, cx_new = gl.xMin + W / 2, nL + nW / 2
        scaled[g] = (s, cx_old, cx_new, cy)
    plan['scaled'] = scaled
    return sorted(scaled)


def apply_scaling(font, plan):
    """run after apply_plan: replaces the shifted outline with the scaled one and fixes hmtx"""
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    from fontTools.ttLib.tables import ttProgram
    glyf, hm = font['glyf'], font['hmtx'].metrics
    for g, (s, cxo, cxn, cy) in plan.get('scaled', {}).items():
        gl = glyf[g]
        d = plan['dx'][g]   # apply_plan already moved it by d
        pts = [((x - d - cxo) * s + cxn, (y - cy) * s + cy) for x, y in gl.coordinates]
        gl.coordinates = GlyphCoordinates([(round(x), round(y)) for x, y in pts])
        gl.program = ttProgram.Program(); gl.program.fromBytecode(b'')
        gl.recalcBounds(glyf)
        hm[g] = (hm[g][0], gl.xMin)


def side_changes(font_before, font_after):
    """per glyph change of left and right side bearing (bbox based)"""
    dL, dR = {}, {}
    for g in font_after.getGlyphOrder():
        a, b = xbounds(font_before, g), xbounds(font_after, g)
        if a is None or b is None:
            continue
        dL[g] = b[0] - a[0]
        dR[g] = (font_after['hmtx'][g][0] - b[1]) - (font_before['hmtx'][g][0] - a[1])
    return dL, dR


def rekern(font, dL, dR):
    """keep the gap of every kerned pair: new kern = old kern - (change of right SB of left glyph + change of
    left SB of right glyph). Class pairs use the median over their members."""
    import statistics
    st_ = Counter()
    spreads = []
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t != 2:
                continue
            if st.Format == 1:
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        v = getattr(r.Value1, 'XAdvance', None) if r.Value1 else None
                        if v:
                            d = dR.get(g, 0) + dL.get(r.SecondGlyph, 0)
                            if d:
                                r.Value1.XAdvance = v - d; st_['pairs adjusted'] += 1
            else:
                c1 = defaultdict(list)
                for g in st.Coverage.glyphs:
                    c1[st.ClassDef1.classDefs.get(g, 0)].append(g)
                c2 = defaultdict(list)
                for g, c in st.ClassDef2.classDefs.items():
                    c2[c].append(g)
                for i, rec in enumerate(st.Class1Record):
                    for j, r2 in enumerate(rec.Class2Record):
                        v = getattr(r2.Value1, 'XAdvance', None) if r2.Value1 else None
                        if not v or i not in c1 or j not in c2:
                            continue
                        ds = [dR.get(a, 0) + dL.get(b, 0) for a in c1[i] for b in c2[j]]
                        d = int(round(statistics.median(ds)))
                        spreads.append(max(ds) - min(ds))
                        if d:
                            r2.Value1.XAdvance = v - d; st_['class pairs adjusted'] += 1
    if 'kern' in font:
        for kt in font['kern'].kernTables:
            for (a, b), v in list(kt.kernTable.items()):
                d = dR.get(a, 0) + dL.get(b, 0)
                if v and d:
                    kt.kernTable[(a, b)] = v - d; st_['legacy kern pairs adjusted'] += 1
    st_['class pairs with member spread > 20'] = sum(1 for s in spreads if s > 20)
    return st_


def rekern_exact(font, dL, dR):
    """like rekern, but splits kerning classes so every member keeps its own gap exactly"""
    st_ = Counter()
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t != 2:
                continue
            if st.Format == 1:
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        v = getattr(r.Value1, 'XAdvance', None) if r.Value1 else None
                        if v:
                            d = dR.get(g, 0) + dL.get(r.SecondGlyph, 0)
                            if d:
                                r.Value1.XAdvance = v - d; st_['pairs adjusted'] += 1
                continue
            assert not st.ValueFormat2, 'second value records not handled'
            cd1, cd2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
            vals = [[(getattr(r2.Value1, 'XAdvance', 0) or 0) if r2.Value1 else 0 for r2 in rec.Class2Record]
                    for rec in st.Class1Record]
            # class 0 of ClassDef2 (every glyph not listed) must have no kerning for this to be exact
            if any(row[0] for row in vals):
                st_['subtables with class-0 kerning (median used)'] += 1
            n1old = len(vals)
            left_key = {}
            for g in st.Coverage.glyphs:
                left_key[g] = (cd1.get(g, 0), dR.get(g, 0))
            right_key = {g: (c, dL.get(g, 0)) for g, c in cd2.items()}
            k1 = sorted(set(left_key.values())); k2 = sorted(set(right_key.values()))
            i1 = {k: i + 1 for i, k in enumerate(k1)}   # new class 0 of ClassDef1 stays empty
            i2 = {k: i + 1 for i, k in enumerate(k2)}
            st.ClassDef1.classDefs = {g: i1[k] for g, k in left_key.items()}
            st.ClassDef2.classDefs = {g: i2[k] for g, k in right_key.items()}
            vf = st.ValueFormat1 | 0x0004

            def vr(x):
                v = ot.ValueRecord(); v.XAdvance = x
                return v
            recs = []
            empty = ot.Class1Record(); empty.Class2Record = []
            for _ in range(len(k2) + 1):
                c2r = ot.Class2Record(); c2r.Value1 = vr(0); empty.Class2Record.append(c2r)
            recs.append(empty)
            for (oc1, dr) in k1:
                rec = ot.Class1Record(); rec.Class2Record = []
                c2r = ot.Class2Record(); c2r.Value1 = vr(vals[oc1][0] if oc1 < n1old else 0); rec.Class2Record.append(c2r)
                for (oc2, dl) in k2:
                    v = vals[oc1][oc2] if oc1 < n1old and oc2 < len(vals[oc1]) else 0
                    if v:
                        v = v - (dr + dl); st_['class kerning values adjusted'] += 1
                    c2r = ot.Class2Record(); c2r.Value1 = vr(v); rec.Class2Record.append(c2r)
                recs.append(rec)
            st.Class1Record = recs
            st.Class1Count = len(recs); st.Class2Count = len(k2) + 1
            st.ValueFormat1 = vf
            st_['kerning classes after split'] += len(k1) + len(k2)
    if 'kern' in font:
        for kt in font['kern'].kernTables:
            for (a, b), v in list(kt.kernTable.items()):
                d = dR.get(a, 0) + dL.get(b, 0)
                if v and d:
                    kt.kernTable[(a, b)] = v - d; st_['legacy kern pairs adjusted'] += 1
    return st_


# ------------------------------------------------------------------ variable-font kerning helpers
def var_row(store, ridx, row_from, corr, cache={}):
    """new VarStore row = existing row (outer, inner) or zeros, plus corr in region ridx. Returns (outer, inner)."""
    base = 0
    if row_from is not None:
        o, i = row_from
        vd = store.VarData[o]
        base = sum(v for r, v in zip(vd.VarRegionIndex, vd.Item[i]) if r == ridx)
        others = [(r, v) for r, v in zip(vd.VarRegionIndex, vd.Item[i]) if r != ridx and v]
        assert not others, 'row uses other regions'
    key = id(store)
    nd = cache.get(key)
    if nd is None:
        nd = ot.VarData(); nd.VarRegionIndex = [ridx]; nd.VarRegionCount = 1
        nd.Item = []; nd.NumShorts = 0; nd.ItemCount = 0
        store.VarData.append(nd); store.VarDataCount = len(store.VarData)
        cache[key] = nd
    nd.Item.append([base + corr]); nd.ItemCount = len(nd.Item)
    return store.VarData.index(nd), len(nd.Item) - 1


def _region_index(store):
    for i, r in enumerate(store.VarRegionList.Region):
        ax = r.VarRegionAxis[0]
        if (ax.StartCoord, ax.PeakCoord, ax.EndCoord) == (0.0, 1.0, 1.0):
            return i
    raise AssertionError('no (0,1,1) region')


def _vr_get(v):
    """(default XAdvance, (outer, inner) or None) from a ValueRecord"""
    if v is None:
        return 0, None
    x = getattr(v, 'XAdvance', 0) or 0
    d = getattr(v, 'XAdvDevice', None)
    if d is not None and d.DeltaFormat == 0x8000:
        return x, (d.StartSize, d.EndSize)
    assert d is None, 'non-variation device table'
    return x, None


def _vr_make(x, row):
    v = ot.ValueRecord(); v.XAdvance = x
    if row is not None:
        d = ot.Device(); d.DeltaFormat = 0x8000; d.StartSize, d.EndSize = row
        v.XAdvDevice = d
    return v


def rekern_vf(vf, dL0, dR0, dL1, dR1):
    """kerning of a variable font with one (0,1,1) region: every pair keeps its ink gap at both masters.
    Classes are split where members' side-bearing changes differ."""
    store = vf['GDEF'].table.VarStore
    ridx = _region_index(store)
    stt = Counter()
    gl = lambda g: (dL0.get(g, 0), dL1.get(g, 0))
    gr = lambda g: (dR0.get(g, 0), dR1.get(g, 0))
    touched = {g for d in (dL0, dR0, dL1, dR1) for g, v in d.items() if v}

    def newval(v, a, b):
        x, row = _vr_get(v)
        c0 = a[0] + b[0]; c1 = a[1] + b[1]
        if not (x or row) or not (c0 or c1):
            return v, False
        nrow = row
        if c1 - c0:
            nrow = var_row(store, ridx, row, -(c1 - c0))
        return _vr_make(x - c0, nrow), True

    for lk in vf['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 9:
                t, st = st.ExtensionLookupType, st.ExtSubTable
            if t != 2:
                continue
            assert not st.ValueFormat2
            if st.Format == 1:
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        nv, ch = newval(r.Value1, gr(g), gl(r.SecondGlyph))
                        if ch:
                            r.Value1 = nv; stt['pairs adjusted'] += 1
                if stt['pairs adjusted']:
                    st.ValueFormat1 |= 0x44
                continue
            cd1, cd2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
            cov = st.Coverage.glyphs
            if not any(g in touched for g in cov) and not any(g in touched for g in cd2):
                continue
            old = st.Class1Record
            lk1 = {g: (cd1.get(g, 0), gr(g)) for g in cov}
            rk2 = {g: (c, gl(g)) for g, c in cd2.items()}
            k1 = sorted(set(lk1.values())); k2 = sorted(set(rk2.values()))
            i1 = {k: n + 1 for n, k in enumerate(k1)}; i2 = {k: n + 1 for n, k in enumerate(k2)}
            recs = []
            r0 = ot.Class1Record(); r0.Class2Record = []
            for _ in range(len(k2) + 1):
                c = ot.Class2Record(); c.Value1 = _vr_make(0, None); r0.Class2Record.append(c)
            recs.append(r0)
            for (oc1, dr) in k1:
                rec = ot.Class1Record(); rec.Class2Record = []
                orow = old[oc1].Class2Record
                c = ot.Class2Record(); c.Value1 = orow[0].Value1; rec.Class2Record.append(c)
                for (oc2, dl) in k2:
                    nv, ch = newval(orow[oc2].Value1, dr, dl)
                    if ch:
                        stt['class values adjusted'] += 1
                    c = ot.Class2Record(); c.Value1 = nv; rec.Class2Record.append(c)
                recs.append(rec)
            st.ClassDef1.classDefs = {g: i1[k] for g, k in lk1.items()}
            st.ClassDef2.classDefs = {g: i2[k] for g, k in rk2.items()}
            st.Class1Record = recs; st.Class1Count = len(recs); st.Class2Count = len(k2) + 1
            st.ValueFormat1 |= 0x44
            # class 0 of ClassDef2 must carry no kerning for the split to be exact
            if any(_vr_get(r.Class2Record[0].Value1) != (0, None) for r in recs):
                stt['WARNING class-0 right kerning present'] += 1
    assert 'kern' not in vf
    return stt


def scaled_vf_override(vf, inst0_old, inst1_old, plan0, plan1):
    """for glyphs scaled in either master: rewrite default outline and the (0,1,1) gvar delta from
    the two masters' final outlines (shift + uniform scale as plan_scaling/apply_scaling do)."""
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    from fontTools.ttLib.tables import ttProgram
    names = set(plan0.get('scaled', {})) | set(plan1.get('scaled', {}))
    glyf, hm = vf['glyf'], vf['hmtx'].metrics
    gv = vf['gvar'].variations

    def final(inst, plan, g):
        pts = list(inst['glyf'][g].coordinates)
        d = plan['dx'][g]
        sc = plan.get('scaled', {}).get(g)
        if sc:
            s, cxo, cxn, cy = sc
            return [((x - cxo) * s + cxn, (y - cy) * s + cy) for x, y in pts]
        return [(x + d, y) for x, y in pts]
    for g in sorted(names):
        assert not glyf[g].isComposite()
        f0 = final(inst0_old, plan0, g); f1 = final(inst1_old, plan1, g)
        r0 = [(round(x), round(y)) for x, y in f0]
        gl = glyf[g]
        assert len(gl.coordinates) == len(r0)
        gl.coordinates = GlyphCoordinates(r0)
        gl.program = ttProgram.Program(); gl.program.fromBytecode(b'')
        gl.recalcBounds(glyf)
        hm[g] = (plan0['newadv'][g], gl.xMin)
        w1 = plan1['newadv'].get(g, inst1_old['hmtx'][g][0])
        deltas = [(round(a[0]) - b[0], round(a[1]) - b[1]) for a, b in zip(f1, r0)]
        deltas += [(0, 0), (w1 - plan0['newadv'][g], 0), (0, 0), (0, 0)]
        tvs = [t for t in gv.get(g, []) if t.axes != REGION]
        tvs.append(TupleVariation(dict(REGION), deltas)); gv[g] = tvs
    return sorted(names)


def fix_varstore(f):
    for tag in ('GDEF',):
        if tag in f and getattr(f[tag].table, 'VarStore', None):
            for vd in f[tag].table.VarStore.VarData:
                vd.calculateNumShorts()


# ------------------------------------------------------------------ command line
def _clone(f):
    import io
    b = io.BytesIO(); f.save(b); b.seek(0); return TTFont(b)


def _avg_width(old, new):
    hm0, hm1 = old['hmtx'].metrics, new['hmtx'].metrics
    gs = [g for g in old.getGlyphOrder() if g in hm1 and hm0[g][0] > 0]
    return int(round(old['OS/2'].xAvgCharWidth + sum(hm1[g][0] - hm0[g][0] for g in gs) / max(1, len(gs))))


def respace_static(inp, ref, out, keep=(), scale_symbols=True, sb_cap=None, tight_split=False,
                   vertical=True, kerning='exact', log=print):
    """Whole static-font workflow. Returns the plan."""
    f = TTFont(inp); orig = _clone(f)
    t, conflicts, refdata = load_targets(f, ref)
    plan = make_plan(f, t, keep=keep, tight_split=tight_split)
    scaled = plan_scaling(f, plan, sb_cap=sb_cap) if scale_symbols else []
    changed = sorted(g for g, w in plan['newadv'].items() if w != f['hmtx'][g][0])
    tight = sidebearing_report(f, plan)
    st = apply_plan(f, plan)
    apply_scaling(f, plan)
    if vertical and 'vert' in refdata:
        set_vertical(f, refdata)
    kst = Counter()
    if 'GPOS' in f or 'kern' in f:
        dL, dR = side_changes(orig, f)
        if 'GPOS' in f:
            kst = rekern_exact(f, dL, dR) if kerning == 'exact' else rekern(f, dL, dR)
        elif 'kern' in f:
            for kt in f['kern'].kernTables:
                for (a, b), v in list(kt.kernTable.items()):
                    d = dR.get(a, 0) + dL.get(b, 0)
                    if v and d:
                        kt.kernTable[(a, b)] = v - d; kst['legacy kern pairs adjusted'] += 1
    f['OS/2'].xAvgCharWidth = _avg_width(orig, f)
    f.save(out)
    log(f"{inp} -> {out}")
    log(f"  glyphs targeted: {len(t)}; widths changed: {len(changed)}; combining marks kept zero: {len(plan['skipped'])}")
    log(f"  glyphs shared by code points the reference spaces differently (majority width used): {len(conflicts)}"
        + (': ' + ' '.join(g for g, _, _ in conflicts[:40]) if conflicts else ''))
    log(f"  symbols scaled to fit: {', '.join(scaled) or 'none'}; decomposed: {', '.join(plan.get('decomposed', [])) or 'none'}")
    log(f"  side bearings more than 30 units tighter and past the edge: {' '.join(x[0] for x in tight) or 'none'}")
    log(f"  cycles resolved proportionally: {' '.join(plan.get('cycles', [])) or 'none'}")
    log("  outlines: " + ', '.join(f"{k}: {v}" for k, v in sorted(st.items())))
    log("  kerning: " + (', '.join(f"{k}: {v}" for k, v in sorted(kst.items())) or 'no kerned glyph changed'))
    return plan


def respace_vf(inp, ref_lo, ref_hi, out, axis='wght', lo=None, hi=None, scale_symbols=True, vertical=True, log=print):
    """Variable font with ONE axis whose default is the axis minimum, so the only region is (0,1,1)
    (for example Arimo/Argon: wght 400-700, default 400). ref_lo/ref_hi: reference widths for the
    default and the maximum instance (e.g. Regular and Bold)."""
    from fontTools.varLib import instancer
    from fontTools.varLib.hvar import add_HVAR
    vf = TTFont(inp)
    ax = [a for a in vf['fvar'].axes if a.axisTag == axis]
    assert len(vf['fvar'].axes) == 1 and ax, 'respace_vf handles exactly one axis'
    ax = ax[0]
    assert ax.defaultValue == ax.minValue, 'the default instance must be the axis minimum'
    lo = ax.minValue if lo is None else lo
    hi = ax.maxValue if hi is None else hi
    inst = lambda w: instancer.instantiateVariableFont(_clone(vf), {axis: w})
    i0, i1 = inst(lo), inst(hi)
    o0, o1 = _clone(i0), _clone(i1)
    plans = []
    for w, i, ref in ((lo, i0, ref_lo), (hi, i1, ref_hi)):
        t, conf, _ = load_targets(i, ref)
        p = make_plan(i, t)
        sc = plan_scaling(i, p) if scale_symbols else []
        add_wcorr(i, p)
        log(f"  {axis} {w}: {len(t)} targeted, {len(p['wcorr'])} widths changed, scaled: {', '.join(sc) or 'none'}")
        plans.append(p)
    p0, p1 = plans
    st = apply_vf(vf, p0, p1)
    scaled_vf_override(vf, o0, o1, p0, p1)
    fix_varstore(vf)
    if 'HVAR' in vf:
        del vf['HVAR']
    add_HVAR(vf)
    if vertical:
        r = json.load(open(ref_lo))
        if 'vert' in r:
            set_vertical(vf, r)
    n0, n1 = inst(lo), inst(hi)
    dL0, dR0 = side_changes(o0, n0); dL1, dR1 = side_changes(o1, n1)
    kst = rekern_vf(vf, dL0, dR0, dL1, dR1) if 'GPOS' in vf else Counter()
    fix_varstore(vf)
    vf.save(out)
    log("  outlines: " + ', '.join(f"{k}: {v}" for k, v in sorted(st.items())))
    log("  kerning: " + (', '.join(f"{k}: {v}" for k, v in sorted(kst.items())) or 'no kerned glyph changed'))


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description='Respace a TrueType font to reference advance widths, moving outlines only.')
    ap.add_argument('font'); ap.add_argument('ref', help='widths JSON from read_metrics.py (default/Regular for a VF)')
    ap.add_argument('out')
    ap.add_argument('--ref-max', help='variable font: widths JSON for the axis maximum (e.g. Bold)')
    ap.add_argument('--keep', nargs='*', default=[], help='glyph names whose width must not change')
    ap.add_argument('--no-scale-symbols', action='store_true', help='never scale So symbols that cannot fit')
    ap.add_argument('--sb-cap', type=int, help='max side bearing for scaled symbols')
    ap.add_argument('--tight-split', action='store_true', help='split changes evenly on glyphs with tiny side bearings')
    ap.add_argument('--no-vertical', action='store_true', help="don't copy the reference line spacing")
    ap.add_argument('--kerning', choices=('exact', 'median'), default='exact',
                    help='exact splits kerning classes so every pair keeps its ink gap; median keeps classes')
    a = ap.parse_args(argv)
    if a.ref_max:
        respace_vf(a.font, a.ref, a.ref_max, a.out, scale_symbols=not a.no_scale_symbols, vertical=not a.no_vertical)
    else:
        respace_static(a.font, a.ref, a.out, keep=set(a.keep), scale_symbols=not a.no_scale_symbols,
                       sb_cap=a.sb_cap, tight_split=a.tight_split, vertical=not a.no_vertical, kerning=a.kerning)


if __name__ == '__main__':
    main()
