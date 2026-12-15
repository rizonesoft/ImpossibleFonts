"""Find kerned pairs whose outlines touch or come too close after kerning.
usage: collide.py FONT [--min 40] [--all-letters]
Reads GPOS PairPos (format 1 and 2) of the 'kern' feature, expands classes to glyphs (cmap'd ones only),
and measures the 2-D gap between the two outlines with shapely. Prints worst pairs."""
import sys, argparse
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
ap = argparse.ArgumentParser(); ap.add_argument("font"); ap.add_argument("--min", type=float, default=40)
ap.add_argument("--top", type=int, default=80); ap.add_argument("--pairs", default="")
a = ap.parse_args()
f = TTFont(a.font); gs = f.getGlyphSet(); hm = f["hmtx"]
cm = f.getBestCmap(); mapped = set(cm.values())
class P(BasePen):
    def __init__(s, gs): super().__init__(gs); s.c = []; s.cur = []
    def _moveTo(s, p): s.cur = [p]
    def _lineTo(s, p): s.cur.append(p)
    def _curveToOne(s, p1, p2, p3):
        p0 = s.cur[-1]
        for i in range(1, 9):
            t = i / 8; m = 1 - t
            s.cur.append((m**3*p0[0]+3*m*m*t*p1[0]+3*m*t*t*p2[0]+t**3*p3[0], m**3*p0[1]+3*m*m*t*p1[1]+3*m*t*t*p2[1]+t**3*p3[1]))
    def _qCurveToOne(s, p1, p2):
        p0 = s.cur[-1]
        for i in range(1, 7):
            t = i / 6; m = 1 - t
            s.cur.append((m*m*p0[0]+2*m*t*p1[0]+t*t*p2[0], m*m*p0[1]+2*m*t*p1[1]+t*t*p2[1]))
    def _closePath(s):
        if len(s.cur) > 2: s.c.append(s.cur)
        s.cur = []
    _endPath = _closePath
shapes = {}
def shape(g):
    if g not in shapes:
        p = P(gs); gs[g].draw(p)
        polys = [Polygon(c).buffer(0) for c in p.c]
        shapes[g] = unary_union(polys) if polys else None
    return shapes[g]
# collect pair kerning
kern = {}
gpos = f["GPOS"].table
idx = set()
for fr in gpos.FeatureList.FeatureRecord:
    if fr.FeatureTag == "kern": idx |= set(fr.Feature.LookupListIndex)
for li in sorted(idx):
    L = gpos.LookupList.Lookup[li]
    for st in L.SubTable:
        if L.LookupType == 9: st = st.ExtSubTable
        if st.LookupType != 2 if hasattr(st, "LookupType") else False: continue
        if not hasattr(st, "Format"): continue
        cov = st.Coverage.glyphs
        if st.Format == 1:
            for g1, ps in zip(cov, st.PairSet):
                for pv in ps.PairValueRecord:
                    v = pv.Value1.XAdvance if pv.Value1 and hasattr(pv.Value1, "XAdvance") else 0
                    kern.setdefault((g1, pv.SecondGlyph), v)
        elif st.Format == 2:
            c1 = st.ClassDef1.classDefs; c2 = st.ClassDef2.classDefs
            inv2 = {}
            for g, c in c2.items(): inv2.setdefault(c, []).append(g)
            for g1 in cov:
                r = st.Class1Record[c1.get(g1, 0)]
                for c, rec in enumerate(r.Class2Record):
                    if c == 0: continue
                    v = rec.Value1.XAdvance if rec.Value1 and hasattr(rec.Value1, "XAdvance") else 0
                    if not v: continue
                    for g2 in inv2.get(c, []):
                        kern.setdefault((g1, g2), v)
res = []
for (g1, g2), k in kern.items():
    if g1 not in mapped or g2 not in mapped: continue
    s1, s2 = shape(g1), shape(g2)
    if s1 is None or s2 is None: continue
    from shapely.affinity import translate
    d = s1.distance(translate(s2, hm[g1][0] + k, 0))
    if d < a.min: res.append((d, g1, g2, k))
res.sort()
print(f"{len(kern)} kerned glyph pairs; {len(res)} closer than {a.min}")
for d, g1, g2, k in res[:a.top]: print(f"{d:7.1f}  {g1:>16} {g2:<16} kern {k}")
