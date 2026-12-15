"""Shared helpers for the Impossible OS serif builds (Titanium, Germanium).

Geometry: outlines are handled as skia-pathops paths so boolean operations keep
quadratic curves.  Weight compensation for scaled glyphs (small caps, figures)
uses a union of translated copies, which equals a Minkowski sum with a small
rectangle to within a fraction of a font unit for strokes wider than the shift.
"""
import io, copy, math
import numpy as np
import pathops
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen, DecomposingRecordingPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables import otTables as ot


# ------------------------------------------------------------------ paths
def glyph_path(glyphset, name, transform=(1, 0, 0, 1, 0, 0)):
    p = pathops.Path()
    pen = TransformPen(p.getPen(), transform)
    rec = DecomposingRecordingPen(glyphset)
    glyphset[name].draw(rec)
    rec.replay(pen)
    return p


def simplify(p):
    out = pathops.Path(p)
    out.simplify(fix_winding=True)
    return out


def union(paths):
    res = pathops.Path()
    for p in paths:
        res = pathops.op(res, p, pathops.PathOp.UNION, fix_winding=True)
    return res


def translated(p, dx, dy):
    q = pathops.Path()
    p.draw(TransformPen(q.getPen(), (1, 0, 0, 1, dx, dy)))
    return q


class _Lines(BasePen):
    """collect straight line segments of an outline"""
    def __init__(self):
        super().__init__(None); self.lines = []; self.cur = None; self.start = None
    def _moveTo(self, p): self.cur = self.start = p
    def _lineTo(self, p): self.lines.append((self.cur, p)); self.cur = p
    def _curveToOne(self, a, b, c): self.cur = c
    def _qCurveToOne(self, a, b): self.cur = b
    def _closePath(self):
        if self.cur and self.cur != self.start: self.lines.append((self.cur, self.start))
        self.cur = None
    _endPath = _closePath


def _sweep1(p, dx, dy, steps=None):
    """Minkowski sum of path p with the segment (0,0)-(dx,dy): copies along the segment plus the
    exact parallelograms swept by every straight edge (removes stair-steps at angled cuts)."""
    L = math.hypot(dx, dy)
    if L < 0.5:
        return p
    n = steps or max(1, int(math.ceil(L / 30.0)))
    copies = [translated(p, dx * i / n, dy * i / n) for i in range(n + 1)]
    lp = _Lines(); p.draw(lp)
    quads = pathops.Path(); qpen = quads.getPen()
    for a, b in lp.lines:
        pts = [a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)]
        area = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
        if abs(area) < 1e-3:
            continue
        if area < 0:
            pts = pts[::-1]
        qpen.moveTo(pts[0]); [qpen.lineTo(q) for q in pts[1:]]; qpen.closePath()
    quads.simplify(fix_winding=True)
    return union(copies + [quads])


def thicken(p, w, h):
    """Grow every stroke by w horizontally and h vertically (left/bottom edges fixed):
    Minkowski sum with the rectangle [0,w]x[0,h]."""
    p = simplify(p)
    p = _sweep1(p, w, 0)
    p = _sweep1(p, 0, h)
    return p


class _Flat(BasePen):
    def __init__(self):
        super().__init__(None); self.segs = []; self.cur = None; self.start = None
    def _moveTo(self, p): self.cur = self.start = p
    def _lineTo(self, p): self.segs.append((*self.cur, *p)); self.cur = p
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur; N = 16
        for i in range(1, N + 1):
            t = i / N; m = 1 - t
            q = (m**3*p0[0]+3*m*m*t*p1[0]+3*m*t*t*p2[0]+t**3*p3[0],
                 m**3*p0[1]+3*m*m*t*p1[1]+3*m*t*t*p2[1]+t**3*p3[1])
            self.segs.append((*self.cur, *q)); self.cur = q
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur
        self._curveToOne((p0[0]+2/3*(p1[0]-p0[0]), p0[1]+2/3*(p1[1]-p0[1])),
                         (p2[0]+2/3*(p1[0]-p2[0]), p2[1]+2/3*(p1[1]-p2[1])), p2)
    def _closePath(self):
        if self.cur and self.cur != self.start: self.segs.append((*self.cur, *self.start))
        self.cur = None
    _endPath = _closePath


def segs_of(path):
    f = _Flat(); path.draw(f)
    return np.array(f.segs, dtype=float).reshape(-1, 4)


def xs_at(path, y):
    s = segs_of(path)
    m = (s[:, 1] - y) * (s[:, 3] - y) < 0
    s = s[m]
    return np.sort(s[:, 0] + (y - s[:, 1]) * (s[:, 2] - s[:, 0]) / (s[:, 3] - s[:, 1]))


def ys_at(path, x):
    s = segs_of(path)
    m = (s[:, 0] - x) * (s[:, 2] - x) < 0
    s = s[m]
    return np.sort(s[:, 1] + (x - s[:, 0]) * (s[:, 3] - s[:, 1]) / (s[:, 2] - s[:, 0]))


def bounds(path):
    b = path.bounds
    return b  # (xMin, yMin, xMax, yMax)


def path_to_glyph(path):
    """pathops path -> TrueType glyf glyph (clockwise outer contours)."""
    path = simplify(path)
    rec = RecordingPen(); path.draw(rec)
    # pathops output follows non-zero with outer contours counter-clockwise; TrueType wants clockwise.
    from fontTools.pens.reverseContourPen import ReverseContourPen
    ap = AreaPen(); rec.replay(ap)
    tt = TTGlyphPen(None)
    target = Cu2QuPen(tt, max_err=1.0, reverse_direction=False)
    if ap.value > 0:      # counter-clockwise overall -> reverse
        rec.replay(ReverseContourPen(target))
    else:
        rec.replay(target)
    g = tt.glyph()
    return g


def empty_glyph():
    return TTGlyphPen(None).glyph()


def composite_glyph(components):
    """components: list of (glyphName, dx, dy)."""
    from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
    g = Glyph(); g.numberOfContours = -1; g.components = []
    for i, (n, dx, dy) in enumerate(components):
        c = GlyphComponent(); c.glyphName = n; c.x = int(dx); c.y = int(dy)
        c.flags = 0x0004 if i == 0 else 0   # ROUND_XY_TO_GRID on first
        g.components.append(c)
    return g


# ------------------------------------------------------------------ font editing
def add_glyph(font, name, glyph, advance, lsb=None, gdef_class=1):
    order = font.getGlyphOrder()
    if name in font['glyf'].glyphs:
        raise ValueError('duplicate glyph ' + name)
    order.append(name)
    font.setGlyphOrder(order)
    font['glyf'].glyphs[name] = glyph
    glyf = font['glyf']
    if hasattr(glyf, 'glyphOrder'):
        glyf.glyphOrder = order
    if not glyph.isComposite() and glyph.numberOfContours != 0:
        glyph.recalcBounds(glyf)
    elif glyph.isComposite():
        glyph.recalcBounds(glyf)
    if lsb is None:
        lsb = getattr(glyph, 'xMin', 0) if glyph.numberOfContours else 0
    font['hmtx'].metrics[name] = (int(round(advance)), int(round(lsb)))
    if 'GDEF' in font and font['GDEF'].table.GlyphClassDef is not None and gdef_class:
        font['GDEF'].table.GlyphClassDef.classDefs[name] = gdef_class


def glyph_lsb(font, name):
    g = font['glyf'][name]
    g.recalcBounds(font['glyf'])
    return getattr(g, 'xMin', 0) if g.numberOfContours else 0


def clone_font(font):
    b = io.BytesIO(); font.save(b); b.seek(0)
    return TTFont(b)


def scripts_langsys(table):
    out = []
    for sr in table.ScriptList.ScriptRecord:
        langs = ['dflt'] if sr.Script.DefaultLangSys is not None else []
        langs += [lr.LangSysTag.strip() for lr in sr.Script.LangSysRecord]
        out.append((sr.ScriptTag.strip(), langs))
    return out


def merge_features(font, fea, table_tag):
    """Compile `fea` (lookups + feature blocks, no languagesystem statements) into a scratch
    copy of `font`, then append the resulting lookups/features to font[table_tag], registering
    the new features in every script/language system the font already has."""
    scratch = clone_font(font)
    base = font[table_tag].table if table_tag in font else None
    ls = scripts_langsys(base) if base is not None else [('DFLT', ['dflt']), ('latn', ['dflt'])]
    header = ''.join(f'languagesystem {s} {l};\n' for s, langs in ls for l in langs)
    for t in ('GSUB', 'GPOS'):
        if t in scratch:
            del scratch[t]
    addOpenTypeFeaturesFromString(scratch, header + fea, tables=[table_tag])
    new = scratch[table_tag].table
    if base is None:
        font[table_tag] = scratch[table_tag]
        return
    nL = len(base.LookupList.Lookup)
    base.LookupList.Lookup.extend(new.LookupList.Lookup)
    base.LookupList.LookupCount = len(base.LookupList.Lookup)

    def shift_lookup_refs(lookup):
        for st in lookup.SubTable:
            sub = st.ExtSubTable if lookup.LookupType in (7, 9) and hasattr(st, 'ExtSubTable') else st
            for attr in ('SubstLookupRecord', 'PosLookupRecord'):
                for r in getattr(sub, attr, []) or []:
                    r.LookupListIndex += nL
            for rsname in ('SubRuleSet', 'SubClassSet', 'PosRuleSet', 'PosClassSet', 'ChainSubRuleSet',
                           'ChainSubClassSet', 'ChainPosRuleSet', 'ChainPosClassSet'):
                for rs in getattr(sub, rsname, []) or []:
                    if rs is None: continue
                    for rule in (getattr(rs, rsname.replace('Set', ''), []) or []):
                        for attr in ('SubstLookupRecord', 'PosLookupRecord'):
                            for r in getattr(rule, attr, []) or []:
                                r.LookupListIndex += nL
    for lk in new.LookupList.Lookup:
        shift_lookup_refs(lk)
    nF = len(base.FeatureList.FeatureRecord)
    for fr in new.FeatureList.FeatureRecord:
        fr.Feature.LookupListIndex = [i + nL for i in fr.Feature.LookupListIndex]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
        base.FeatureList.FeatureRecord.append(fr)
    # register
    def lang_of(table, stag, ltag):
        for sr in table.ScriptList.ScriptRecord:
            if sr.ScriptTag.strip() == stag:
                if ltag == 'dflt':
                    return sr.Script.DefaultLangSys
                for lr in sr.Script.LangSysRecord:
                    if lr.LangSysTag.strip() == ltag:
                        return lr.LangSys
    for s, langs in ls:
        for l in langs:
            nls = lang_of(new, s, l); bls = lang_of(base, s, l)
            if nls is None or bls is None:
                continue
            bls.FeatureIndex = list(bls.FeatureIndex) + [i + nF for i in nls.FeatureIndex]
    sort_features(base)


def sort_features(table):
    recs = table.FeatureList.FeatureRecord
    order = sorted(range(len(recs)), key=lambda i: (recs[i].FeatureTag, i))
    remap = {old: new for new, old in enumerate(order)}
    table.FeatureList.FeatureRecord = [recs[i] for i in order]
    table.FeatureList.FeatureCount = len(recs)
    for sr in table.ScriptList.ScriptRecord:
        lss = [sr.Script.DefaultLangSys] + [lr.LangSys for lr in sr.Script.LangSysRecord]
        for ls in lss:
            if ls is None: continue
            ls.FeatureIndex = sorted(remap[i] for i in ls.FeatureIndex)
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]
    fv = getattr(table, 'FeatureVariations', None)
    if fv is not None:
        for rec in fv.FeatureVariationRecord:
            for sub in rec.FeatureTableSubstitution.SubstitutionRecord:
                sub.FeatureIndex = remap[sub.FeatureIndex]


# ------------------------------------------------------------------ names
def set_name(font, nid, s):
    name = font['name']
    name.removeNames(nameID=nid)
    if s is not None:
        name.setName(s, nid, 3, 1, 0x409)


def gsub_feature_tags(font, tag='GSUB'):
    if tag not in font: return []
    return sorted({fr.FeatureTag for fr in font[tag].table.FeatureList.FeatureRecord})


# ------------------------------------------------------------------ point-preserving emboldening
def embolden_points(pts, ends, xs, ys, truetype_orientation=True):
    """Port of FreeType's FT_Outline_EmboldenXY: moves every point (on- and off-curve) outwards so
    that vertical stems grow by xs and horizontal strokes by ys (half on each side). The point
    structure is unchanged, so two masters stay interpolation-compatible."""
    import numpy as np
    pts = np.asarray(pts, dtype=float); out_pts = pts.copy()
    xs /= 2.0; ys /= 2.0
    start = 0
    for end in ends:
        idx = list(range(start, end + 1)); n = len(idx)
        start = end + 1
        if n < 3:
            continue
        P = pts[idx]
        for k in range(n):
            # incoming direction: from previous distinct point
            j = (k - 1) % n
            while j != k and np.allclose(P[j], P[k]): j = (j - 1) % n
            m = (k + 1) % n
            while m != k and np.allclose(P[m], P[k]): m = (m + 1) % n
            if j == k or m == k:
                continue
            vin = P[k] - P[j]; vout = P[m] - P[k]
            lin = np.hypot(*vin); lout = np.hypot(*vout)
            vin = vin / lin; vout = vout / lout
            d = vin[0] * vout[0] + vin[1] * vout[1]
            if d <= -0.9375:
                continue
            d += 1.0
            sx_ = vin[1] + vout[1]; sy_ = vin[0] + vout[0]
            if truetype_orientation: sx_ = -sx_
            else: sy_ = -sy_
            q = vout[0] * vin[1] - vout[1] * vin[0]
            if truetype_orientation: q = -q
            l = min(lin, lout)
            if xs * q <= l * d: sx_ = sx_ * xs / d
            else: sx_ = sx_ * l / q
            if ys * q <= l * d: sy_ = sy_ * ys / d
            else: sy_ = sy_ * l / q
            out_pts[idx[k]] = P[k] + (sx_, sy_)
    return out_pts


def reorder_lookups(table, new_order):
    """new_order: list of old lookup indices in their new order. Remaps features and nested lookup references."""
    ll = table.LookupList
    remap = {old: new for new, old in enumerate(new_order)}
    ll.Lookup = [ll.Lookup[i] for i in new_order]
    for fr in table.FeatureList.FeatureRecord:
        fr.Feature.LookupListIndex = [remap[i] for i in fr.Feature.LookupListIndex]
    fv = getattr(table, 'FeatureVariations', None)
    if fv:
        for rec in fv.FeatureVariationRecord:
            for sub in rec.FeatureTableSubstitution.SubstitutionRecord:
                sub.Feature.LookupListIndex = [remap[i] for i in sub.Feature.LookupListIndex]
    def fix(st):
        if hasattr(st, 'ExtSubTable'):
            fix(st.ExtSubTable); return
        for attr in ('SubstLookupRecord', 'PosLookupRecord'):
            for r in getattr(st, attr, None) or []:
                r.LookupListIndex = remap[r.LookupListIndex]
        for attr in ('SubRuleSet', 'SubClassSet', 'PosRuleSet', 'PosClassSet', 'ChainSubRuleSet', 'ChainSubClassSet',
                     'ChainPosRuleSet', 'ChainPosClassSet'):
            for rs in getattr(st, attr, None) or []:
                if rs is None: continue
                for rule in (getattr(rs, 'SubRule', None) or getattr(rs, 'SubClassRule', None) or getattr(rs, 'PosRule', None)
                             or getattr(rs, 'PosClassRule', None) or getattr(rs, 'ChainSubRule', None)
                             or getattr(rs, 'ChainSubClassRule', None) or getattr(rs, 'ChainPosRule', None)
                             or getattr(rs, 'ChainPosClassRule', None) or []):
                    for attr2 in ('SubstLookupRecord', 'PosLookupRecord'):
                        for r in getattr(rule, attr2, None) or []:
                            r.LookupListIndex = remap[r.LookupListIndex]
    for lk in ll.Lookup:
        for st in lk.SubTable:
            fix(st)


def move_feature_lookups_before(table, feature_tags, before_tags):
    """Move the lookups used by `feature_tags` so they come before the first lookup used by `before_tags`."""
    use = lambda tags: sorted({i for fr in table.FeatureList.FeatureRecord if fr.FeatureTag in tags for i in fr.Feature.LookupListIndex})
    mine, theirs = use(feature_tags), use(before_tags)
    if not theirs or not mine or max(mine) < min(theirs):
        return False
    n = len(table.LookupList.Lookup)
    first = min(theirs)
    rest = [i for i in range(n) if i not in mine]
    pos = rest.index(first)
    order = rest[:pos] + mine + rest[pos:]
    reorder_lookups(table, order)
    return True
