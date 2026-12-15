"""For each base->alt pair, list GSUB/GPOS lookups (with feature tags) where base is an input/covered glyph and alt is not."""
import sys
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1]); tags = sys.argv[2:]
def glyphs_in(obj, acc, depth=0):
    if depth > 12 or obj is None: return
    cls = type(obj).__name__
    if cls == "Coverage": acc.update(obj.glyphs); return
    if cls == "ClassDef": acc.update(obj.classDefs.keys()); return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str): acc.add(k)
            if isinstance(k, tuple): pass
            glyphs_in(v, acc, depth + 1) if not isinstance(v, (str, int)) else None
        return
    if isinstance(obj, (list, tuple)):
        for v in obj: glyphs_in(v, acc, depth + 1)
        return
    if hasattr(obj, "__dict__"):
        for k, v in vars(obj).items():
            if k in ("mapping",) and isinstance(v, dict): acc.update(v.keys())
            elif k == "ligatures" and isinstance(v, dict):
                acc.update(v.keys())
                for ls in v.values():
                    for l in ls: acc.update(l.Component)
            elif k == "alternates" and isinstance(v, dict): acc.update(v.keys())
            elif not isinstance(v, (str, int, float, bytes)): glyphs_in(v, acc, depth + 1)
M = {}
for t in tags:
    for fr in f["GSUB"].table.FeatureList.FeatureRecord:
        if fr.FeatureTag != t: continue
        for li in fr.Feature.LookupListIndex:
            for st in f["GSUB"].table.LookupList.Lookup[li].SubTable:
                st = getattr(st, "ExtSubTable", st)
                if hasattr(st, "mapping"): M.update(st.mapping)
for T in ("GSUB", "GPOS"):
    tab = f[T].table
    feats = {}
    for fr in tab.FeatureList.FeatureRecord:
        for li in fr.Feature.LookupListIndex: feats.setdefault(li, set()).add(fr.FeatureTag)
    for i, lk in enumerate(tab.LookupList.Lookup):
        if feats.get(i) and feats[i] & set(tags): continue
        acc = set(); glyphs_in(lk, acc)
        miss = [(g, a) for g, a in M.items() if g in acc and a not in acc]
        if miss: print(T, i, sorted(feats.get(i, {"(nested)"})), "type", lk.LookupType, len(miss), miss[:6])
