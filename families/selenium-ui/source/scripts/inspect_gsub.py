import sys
from fontTools.ttLib import TTFont
f=TTFont(sys.argv[1])
gs=f['GSUB'].table
def lookups_for(tag):
    idx=set()
    for fr in gs.FeatureList.FeatureRecord:
        if fr.FeatureTag==tag: idx|=set(fr.Feature.LookupListIndex)
    return sorted(idx)
for tag in sys.argv[2:]:
    for li in lookups_for(tag):
        L=gs.LookupList.Lookup[li]
        for st in L.SubTable:
            if L.LookupType==7: st=st.ExtSubTable
            m=getattr(st,'mapping',None)
            print(tag, li, L.LookupType, type(st).__name__, (dict(list(m.items())[:40]) if m else ''), len(m) if m else '')
