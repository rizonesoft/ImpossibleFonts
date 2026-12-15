"""Shared helpers for building on binary TrueType fonts with fontTools.

Measuring (segs, xs_at, ys_at, bounds), drawing (contour, arc, ring, rect, stroke_line,
outline_polygon, rot, skew, copy_outline, draw_contours), installing new glyphs into a static
or one-axis variable font (Adder), composite glyphs (comp_glyph), appending a feature file to an
existing GSUB/GPOS without losing the old lookups (merge_fea) and writing the name table (set_names).
Import it from your build script: sys.path.insert(0, SKILL_SCRIPTS); import fontlib as L
"""
import math, io, copy
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.feaLib.builder import Builder
from fontTools.misc.transform import Transform

def load(path):
    f = TTFont(path, lazy=False)
    for t in list(f.keys()):
        f[t]
    return f

# ---------------------------------------------------------------- measuring
class Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.segs = []; self.cur = None; self.start = None
    def _moveTo(self, p): self.cur = self.start = p
    def _lineTo(self, p): self.segs.append((*self.cur, *p)); self.cur = p
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur; N = 16
        for i in range(1, N + 1):
            t = i / N; m = 1 - t
            q = (m**3*p0[0]+3*m*m*t*p1[0]+3*m*t*t*p2[0]+t**3*p3[0], m**3*p0[1]+3*m*m*t*p1[1]+3*m*t*t*p2[1]+t**3*p3[1])
            self.segs.append((*self.cur, *q)); self.cur = q
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur
        self._curveToOne((p0[0]+2/3*(p1[0]-p0[0]), p0[1]+2/3*(p1[1]-p0[1])), (p2[0]+2/3*(p1[0]-p2[0]), p2[1]+2/3*(p1[1]-p2[1])), p2)
    def _closePath(self):
        if self.cur is not None and self.cur != self.start: self.segs.append((*self.cur, *self.start))
        self.cur = None
    _endPath = _closePath

def segs(font, name, tf=None):
    gs = font.getGlyphSet(); p = Flat(gs)
    gs[name].draw(TransformPen(p, tf) if tf else p)
    return p.segs

def xs_at(font, name, y, tf=None):
    out = []
    for x0, y0, x1, y1 in segs(font, name, tf):
        if (y0 - y) * (y1 - y) < 0:
            out.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return sorted(out)

def ys_at(font, name, x, tf=None):
    out = []
    for x0, y0, x1, y1 in segs(font, name, tf):
        if (x0 - x) * (x1 - x) < 0:
            out.append(y0 + (x - x0) * (y1 - y0) / (x1 - x0))
    return sorted(out)

def bounds(font, name, tf=None):
    gs = font.getGlyphSet(); bp = BoundsPen(gs)
    gs[name].draw(TransformPen(bp, tf) if tf else bp)
    return bp.bounds

def adv(font, name): return font['hmtx'][name][0]

def cmapname(font, cp): return font.getBestCmap().get(cp)

# ---------------------------------------------------------------- drawing
def area(pts):
    return sum(pts[i-1][0]*pts[i][1] - pts[i][0]*pts[i-1][1] for i in range(len(pts))) / 2

def contour(pen, pts, hole=False):
    """pts: list of (x, y) or (x, y, on). TrueType: filled = clockwise, hole = counter-clockwise."""
    pts = [p if len(p) == 3 else (p[0], p[1], True) for p in pts]
    a = area([(p[0], p[1]) for p in pts])
    if (a > 0) != hole: pts = pts[::-1]
    k = next(i for i, p in enumerate(pts) if p[2])
    pts = pts[k:] + pts[:k]
    R = lambda p: (int(round(p[0])), int(round(p[1])))
    pen.moveTo(R(pts[0])); offs = []
    for p in pts[1:] + [pts[0]]:
        if p[2]:
            if offs: pen.qCurveTo(*[R(o) for o in offs], R(p)); offs = []
            elif p is not pts[0]: pen.lineTo(R(p))
        else:
            offs.append(p)
    if offs: pen.qCurveTo(*[R(o) for o in offs], R(pts[0]))
    pen.closePath()

def arc(cx, cy, r, a0, a1, maxstep=45.0):
    """on/off quadratic points from angle a0 to a1 (degrees), inclusive of both ends."""
    n = max(1, int(math.ceil(abs(a1 - a0) / maxstep - 1e-9)))
    d = (a1 - a0) / n; out = []
    for i in range(n + 1):
        a = math.radians(a0 + d * i)
        out.append((cx + r*math.cos(a), cy + r*math.sin(a), True))
        if i < n:
            am = math.radians(a0 + d * (i + .5)); rr = r / math.cos(math.radians(d / 2))
            out.append((cx + rr*math.cos(am), cy + rr*math.sin(am), False))
    return out

def ring(pen, cx, cy, r_out, r_in):
    contour(pen, arc(cx, cy, r_out, 0, 360)[:-1])
    if r_in > 0: contour(pen, arc(cx, cy, r_in, 0, 360)[:-1], hole=True)

def disc(pen, cx, cy, r): contour(pen, arc(cx, cy, r, 0, 360)[:-1])

def ring_sector(pen, cx, cy, r_out, r_in, a0, a1):
    o = arc(cx, cy, r_out, a0, a1); i = arc(cx, cy, r_in, a1, a0)
    contour(pen, o + i)

def rect(pen, x0, y0, x1, y1): contour(pen, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def _isect(p, d, q, e):
    den = d[0]*e[1] - d[1]*e[0]
    if abs(den) < 1e-9: return None
    t = ((q[0]-p[0])*e[1] - (q[1]-p[1])*e[0]) / den
    return (p[0] + t*d[0], p[1] + t*d[1])

def stroke_line(pts, t):
    """Open polyline -> single polygon outline (miter joins, butt caps), 2*len(pts) points."""
    h = t / 2; L, Rr = [], []
    n = len(pts)
    def nrm(a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); return (-dy/l, dx/l), (dx/l, dy/l)
    for i in range(n):
        if i == 0:
            nv, dv = nrm(pts[0], pts[1]); L.append((pts[0][0]+nv[0]*h, pts[0][1]+nv[1]*h)); Rr.append((pts[0][0]-nv[0]*h, pts[0][1]-nv[1]*h))
        elif i == n - 1:
            nv, dv = nrm(pts[-2], pts[-1]); L.append((pts[-1][0]+nv[0]*h, pts[-1][1]+nv[1]*h)); Rr.append((pts[-1][0]-nv[0]*h, pts[-1][1]-nv[1]*h))
        else:
            n1, d1 = nrm(pts[i-1], pts[i]); n2, d2 = nrm(pts[i], pts[i+1])
            for s, lst in ((1, L), (-1, Rr)):
                p = (pts[i-1][0]+s*n1[0]*h, pts[i-1][1]+s*n1[1]*h); q = (pts[i][0]+s*n2[0]*h, pts[i][1]+s*n2[1]*h)
                x = _isect(p, d1, q, d2) or (pts[i][0]+s*n1[0]*h, pts[i][1]+s*n1[1]*h)
                lst.append(x)
    return L + Rr[::-1]

def offset_polygon(pts, d):
    """Offset a closed polygon inwards by d (positive = towards inside). Edge-parallel, mitered."""
    if area(pts) < 0: pts = pts[::-1]          # make CCW: inside is to the left
    n = len(pts); lines = []
    for i in range(n):
        a, b = pts[i], pts[(i+1) % n]
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy)
        nx, ny = -dy/l, dx/l
        lines.append(((a[0]+nx*d, a[1]+ny*d), (dx, dy)))
    out = []
    for i in range(n):
        p, dv = lines[i-1]; q, ev = lines[i]
        out.append(_isect(p, dv, q, ev))
    return out

def outline_polygon(pen, pts, t):
    contour(pen, pts); contour(pen, offset_polygon(pts, t), hole=True)

def rot(pts, ang, cx=0, cy=0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + (p[0]-cx)*c - (p[1]-cy)*s, cy + (p[0]-cx)*s + (p[1]-cy)*c) + tuple(p[2:]) for p in pts]

def skew(pts, slant, y0=0):
    return [(p[0] + (p[1]-y0)*slant, p[1]) + tuple(p[2:]) for p in pts]

def glyph_from(drawfn):
    pen = TTGlyphPen(None); drawfn(pen); return pen.glyph()

def copy_outline(font, name, pen, tf=None):
    gs = font.getGlyphSet(); gs[name].draw(TransformPen(pen, tf) if tf else pen)

def contours_of(font, name, tf=None):
    """Decomposed contours of a glyph as lists of (x,y,on)."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs = font.getGlyphSet(); rp = DecomposingRecordingPen(gs); gs[name].draw(rp)
    out = []; cur = None
    T = tf or Transform()
    for op, args in rp.value:
        if op == 'moveTo': cur = [(*T.transformPoint(args[0]), True)]
        elif op == 'lineTo': cur.append((*T.transformPoint(args[0]), True))
        elif op == 'qCurveTo':
            if cur is None: cur = []
            for a in args[:-1]: cur.append((*T.transformPoint(a), False))
            if args[-1] is not None: cur.append((*T.transformPoint(args[-1]), True))
        elif op == 'curveTo': raise ValueError('cubic')
        elif op in ('closePath', 'endPath'):
            if cur is None: continue
            if len(cur) > 1 and cur[-1][:2] == cur[0][:2] and cur[-1][2]: cur.pop()
            out.append(cur); cur = None
    return out

def draw_contours(pen, cs):
    """Draw contours keeping their direction exactly."""
    R = lambda p: (int(round(p[0])), int(round(p[1])))
    for c in cs:
        k = next((i for i, p in enumerate(c) if p[2]), None)
        if k is None:
            pen.qCurveTo(*[R(p) for p in c], None); pen.closePath(); continue
        c = c[k:] + c[:k]
        pen.moveTo(R(c[0])); offs = []
        for p in c[1:]:
            if p[2]:
                if offs: pen.qCurveTo(*[R(o) for o in offs], R(p)); offs = []
                else: pen.lineTo(R(p))
            else: offs.append(p)
        if offs: pen.qCurveTo(*[R(o) for o in offs], R(c[0]))
        pen.closePath()

# ---------------------------------------------------------------- installing new glyphs
class Adder:
    """Collect new glyphs (per master) and install them into a static font or a variable font.
    masters: dict key -> master TTFont used for measuring (key None for static; 400/700 for VF)."""
    def __init__(self, font, masters, axis_tag='wght', lo=400, hi=700):
        self.font = font; self.masters = masters; self.new = []; self.names = set()
        self.is_vf = 'fvar' in font; self.lo, self.hi = lo, hi; self.tag = axis_tag
    def keys(self): return list(self.masters.keys())
    def has(self, name): return name in self.names or name in self.font['glyf'].glyphs
    def add(self, name, unicodes, per_master):
        """per_master: key -> (Glyph, advance). Glyph may be composite."""
        if self.has(name): raise ValueError(f"duplicate {name}")
        gl = {k: v[0] for k, v in per_master.items()}; ad = {k: int(round(v[1])) for k, v in per_master.items()}
        if self.is_vf:
            a, b = gl[self.lo], gl[self.hi]
            if a.isComposite() != b.isComposite(): raise ValueError(f"{name}: composite mismatch")
            if a.isComposite():
                if [c.glyphName for c in a.components] != [c.glyphName for c in b.components]: raise ValueError(name)
            elif a.numberOfContours:
                if list(a.endPtsOfContours) != list(b.endPtsOfContours) or list(a.flags) != list(b.flags):
                    raise ValueError(f"{name}: incompatible outlines {a.endPtsOfContours} {b.endPtsOfContours}")
        self.new.append((name, list(unicodes), gl, ad)); self.names.add(name)
    def same(self, name, unicodes, glyph, advance):
        self.add(name, unicodes, {k: (glyph, advance) for k in self.keys()})
    def install(self):
        f = self.font; glyf = f['glyf']; hmtx = f['hmtx']
        order = list(f.getGlyphOrder())
        key0 = self.lo if self.is_vf else None
        for name, unis, gl, ad in self.new:
            order.append(name)
        f.setGlyphOrder(order)
        if 'post' in f and hasattr(f['post'], 'extraNames'): pass
        for name, unis, gl, ad in self.new:
            g = gl[key0]
            glyf.glyphs[name] = g
            if g.numberOfContours: g.recalcBounds(glyf)
            hmtx.metrics[name] = (ad[key0], g.xMin if g.numberOfContours else 0)
            for st in f['cmap'].tables:
                if not st.isUnicode(): continue
                for u in unis:
                    if st.format in (4,) and u > 0xFFFF: continue
                    if st.format in (4, 12, 13, 6, 0) and (st.format != 6 and st.format != 0):
                        st.cmap[u] = name
            if 'GDEF' in f and f['GDEF'].table.GlyphClassDef:
                f['GDEF'].table.GlyphClassDef.classDefs[name] = 1
            if self.is_vf:
                a, b = gl[self.lo], gl[self.hi]
                if a.isComposite():
                    ca = [(c.x, c.y) for c in a.components]; cb = [(c.x, c.y) for c in b.components]
                elif a.numberOfContours:
                    ca = list(a.getCoordinates(glyf)[0]); cb = list(b.getCoordinates(glyf)[0])
                else:
                    ca = cb = []
                deltas = [(int(round(q[0]-p[0])), int(round(q[1]-p[1]))) for p, q in zip(ca, cb)]
                dw = ad[self.hi] - ad[self.lo]
                deltas += [(0, 0), (dw, 0), (0, 0), (0, 0)]
                if any(d != (0, 0) for d in deltas):
                    f['gvar'].variations[name] = [TupleVariation({self.tag: (0.0, 1.0, 1.0)}, deltas)]
                else:
                    f['gvar'].variations[name] = []
                if 'HVAR' in f:
                    vs = f['HVAR'].table.VarStore; vd = vs.VarData[0]
                    vd.Item.append([dw] + [0]*(vd.VarRegionCount - 1)); vd.ItemCount = len(vd.Item)
        if self.is_vf and 'HVAR' in f:
            vd = f['HVAR'].table.VarStore.VarData[0]
            assert vd.ItemCount == len(order), (vd.ItemCount, len(order))
            if hasattr(vd, 'calculateNumShorts'): vd.calculateNumShorts()
        if 'post' in f and f['post'].formatType == 2.0:
            pass  # glyph names come from glyph order on compile
        f['maxp'].numGlyphs = len(order)

def comp_glyph(parts, glyf=None):
    """parts: list of (glyphName, dx, dy) -> composite Glyph."""
    g = Glyph(); g.numberOfContours = -1; g.components = []
    for nm, dx, dy in parts:
        c = GlyphComponent(); c.glyphName = nm; c.x = int(round(dx)); c.y = int(round(dy)); c.flags = 0x4  # ROUND_XY_TO_GRID
        g.components.append(c)
    return g

# ---------------------------------------------------------------- OpenType feature merging
def _walk_lookup_refs(obj, off, seen=None):
    if seen is None: seen = set()
    if id(obj) in seen: return
    seen.add(id(obj))
    if isinstance(obj, list):
        for x in obj: _walk_lookup_refs(x, off, seen)
        return
    if not hasattr(obj, '__dict__'): return
    if type(obj).__name__ in ('SubstLookupRecord', 'PosLookupRecord'):
        obj.LookupListIndex += off; return
    for k, v in vars(obj).items():
        if isinstance(v, (list,)) or hasattr(v, '__dict__'):
            _walk_lookup_refs(v, off, seen)

def merge_fea(font, fea, tag='GSUB'):
    """Build `fea` with feaLib, then append its lookups/features to the font's existing table
    and attach every new feature to every existing script/language system."""
    old = font[tag] if tag in font else None
    names_before = len(font['name'].names)
    b = Builder(font, io.StringIO(fea)); b.build(tables=[tag])
    new = font[tag]
    if old is None: return
    font[tag] = old
    T, N = old.table, new.table
    nl = len(T.LookupList.Lookup)
    for lk in N.LookupList.Lookup:
        _walk_lookup_refs(lk, nl)
        T.LookupList.Lookup.append(lk)
    T.LookupList.LookupCount = len(T.LookupList.Lookup)
    oldtags = {fr.FeatureTag for fr in T.FeatureList.FeatureRecord}
    newrecs = []
    for fr in N.FeatureList.FeatureRecord:
        fr.Feature.LookupListIndex = [i + nl for i in fr.Feature.LookupListIndex]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
        if fr.FeatureTag in oldtags:
            for ofr in T.FeatureList.FeatureRecord:
                if ofr.FeatureTag == fr.FeatureTag:
                    ofr.Feature.LookupListIndex = sorted(set(ofr.Feature.LookupListIndex) | set(fr.Feature.LookupListIndex))
                    ofr.Feature.LookupCount = len(ofr.Feature.LookupListIndex)
        if not any(r.FeatureTag == fr.FeatureTag and r.Feature.LookupListIndex == fr.Feature.LookupListIndex for r in newrecs):
            newrecs.append(fr)
    recs = list(T.FeatureList.FeatureRecord); start = len(recs)
    recs += newrecs
    newidx = list(range(start, len(recs)))
    order = sorted(range(len(recs)), key=lambda i: (recs[i].FeatureTag, i))
    remap = {old_i: new_i for new_i, old_i in enumerate(order)}
    T.FeatureList.FeatureRecord = [recs[i] for i in order]; T.FeatureList.FeatureCount = len(recs)
    def fix(ls):
        if ls is None: return
        have = {recs[i].FeatureTag for i in ls.FeatureIndex}
        idx = list(ls.FeatureIndex) + [i for i in newidx if recs[i].FeatureTag not in have]
        ls.FeatureIndex = sorted(remap[i] for i in idx); ls.FeatureCount = len(ls.FeatureIndex)
        if ls.ReqFeatureIndex != 0xFFFF: ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]
    for sr in T.ScriptList.ScriptRecord:
        fix(sr.Script.DefaultLangSys)
        for lr in sr.Script.LangSysRecord: fix(lr.LangSys)

# ---------------------------------------------------------------- names
def set_names(font, family, style, typo_family=None, typo_style=None, ps=None, version="1.000",
              copyright=None, extra=None, replace=(), vendor="NONE"):
    """Write name IDs 1-6 (and 16/17) and replace leftover base-name mentions everywhere except the
    copyright (0) and licence (13/14) records. After calling it, still remove or rewrite ID 7
    (the base's trademark line), 8-12 (manufacturer, designer, description, URLs) by hand and run
    names_audit.py: a plain text replace once turned 'Arimo is a trademark of Google' into
    'Argon is a trademark of Google'."""
    n = font['name']
    full = f"{family} {style}".replace(" Regular", "") if style != "Regular" else family
    if typo_family and typo_style: full = f"{typo_family} {typo_style}".replace(" Regular", "") if typo_style != "Regular" else typo_family
    ps = ps or full.replace(" ", "") + ("" if "-" in full else "")
    vals = {1: family, 2: style, 4: full, 5: f"Version {version}", 6: ps,
            3: f"{version};{vendor};{ps}"}
    if copyright: vals[0] = copyright
    if extra: vals.update(extra)
    for nid in (16, 17):
        n.removeNames(nameID=nid)
    if typo_family: vals[16] = typo_family
    if typo_style: vals[17] = typo_style
    for nid, v in vals.items():
        n.removeNames(nameID=nid)
        n.setName(v, nid, 3, 1, 0x409)
        n.setName(v, nid, 1, 0, 0) if nid in (0,1,2,3,4,5,6) and any(r.platformID == 1 for r in n.names) else None
    # replace leftover base-name mentions in every remaining record (except copyright/licence text)
    for r in n.names:
        if r.nameID in (0, 13, 14): continue
        s = r.toUnicode()
        for a, b in replace:
            s = s.replace(a, b)
        r.string = s
