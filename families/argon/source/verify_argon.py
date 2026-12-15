import sys, copy
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
import subprocess
ARI, OUT = sys.argv[1], sys.argv[2]
bad = 0
for it, (a, b) in enumerate([("Arimo[wght].ttf", "Argon[wght].ttf"), ("Arimo-Italic[wght].ttf", "Argon-Italic[wght].ttf")]):
    for w in (400, 500, 600, 700):
        A = instancer.instantiateVariableFont(TTFont(f"{ARI}/{a}"), {"wght": w})
        sfx = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}[w]
        if it: sfx = "Italic" if w == 400 else sfx + "Italic"
        S = TTFont(f"{OUT}/fonts/ttf/Argon-{sfx}.ttf")
        ha, hs = A['hmtx'].metrics, S['hmtx'].metrics
        diff = [g for g in ha if ha[g][0] != hs[g][0]]
        cma, cms = A.getBestCmap(), S.getBestCmap()
        cmd = [c for c in cma if cms.get(c) != cma[c]]
        new = sorted(set(cms) - set(cma))
        # outlines unchanged for existing glyphs
        ga, gs = A.getGlyphSet(), S.getGlyphSet()
        from fontTools.pens.recordingPen import RecordingPen
        od = 0
        U = TTFont(f"{OUT}/fonts/unhinted/Argon-{sfx}.ttf"); gu = U.getGlyphSet()
        for g in A.getGlyphOrder():
            p1, p2 = RecordingPen(), RecordingPen(); ga[g].draw(p1); gu[g].draw(p2)
            if p1.value == p2.value: continue
            if len(p1.value) != len(p2.value): od = max(od, 9999); continue
            for (o1, a1), (o2, a2) in zip(p1.value, p2.value):
                if o1 != o2: od = max(od, 9999); continue
                for q1, q2 in zip(a1, a2):
                    if isinstance(q1, tuple) and len(q1) == 2 and isinstance(q1[0], (int, float)):
                        od = max(od, abs(q1[0] - q2[0]), abs(q1[1] - q2[1]))
                    elif isinstance(q1, tuple) and len(q1) == 6:
                        od = max(od, max(abs(a - b) for a, b in zip(q1, q2)))
                    elif q1 != q2: od = max(od, 9999)
        print(f"Argon-{sfx}: adv diffs {len(diff)} {diff[:5]}, cmap changed {len(cmd)}, new cps {len(new)}, max outline shift {od:.2f} units, glyphs {len(S.getGlyphOrder())}")
        bad += len(diff) + len(cmd) + (od > 0.5)
print("TOTAL PROBLEMS", bad)
