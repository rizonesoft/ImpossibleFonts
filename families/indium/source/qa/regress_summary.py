"""Group regress.py differences: substitutions (which glyph pairs, which features) and advance-only.
usage: regress_summary.py INTER.ttf INDIUM.ttf"""
import sys
src = open(__file__.replace("regress_summary.py", "regress.py")).read().split("for fs in featsets:")[0]
exec(src)
from collections import Counter
sub = Counter(); adv = Counter()
for fs in featsets:
    for lang in langs:
        if lang and fs: continue
        for t in samples:
            ra = shape(A, t, {**BASE, **fs}, lang); rb = shape(B, t, fs, lang)
            if len(ra) != len(rb): sub[("length", str(fs), lang)] += 1; continue
            for x, y in zip(ra, rb):
                if x[0] != y[0]: sub[(",".join(sorted(fs)) or "default", lang)] += 1
                elif x != y: adv[x[0]] += 1
print("substitution differences by feature:", dict(sub))
print("spacing differences by glyph:", dict(adv))
