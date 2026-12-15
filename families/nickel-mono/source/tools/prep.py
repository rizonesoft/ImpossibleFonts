"""Stage 1: Inconsolata VF -> 2048 upm, width pinned to Consolas's cell (1126), hinting dropped,
then three wght masters (200, 400, 900).  usage: prep.py INCONSOLATA_VF OUTDIR"""
import sys, os
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib import instancer
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
CELL = 1126
f = TTFont(src)
scale_upem(f, 2048)
# Inconsolata's width axis grows the advance linearly: 1024 + 8.192*(wdth-100) at 2048 upm
WDTH = 100 + (CELL - 1024) / 8.192
f = instancer.instantiateVariableFont(f, {"wdth": WDTH})
for t in ("fpgm", "prep", "cvt ", "cvar"):
    if t in f: del f[t]
for g in f.getGlyphOrder():
    gl = f["glyf"][g]
    if hasattr(gl, "program"):
        from fontTools.ttLib.tables import ttProgram
        gl.program = ttProgram.Program(); gl.program.fromBytecode(b"")
from collections import Counter
print("wdth", WDTH, Counter(f["hmtx"][g][0] for g in f.getGlyphOrder()).most_common(5))
f.save(f"{out}/vf-pinned.ttf")
for w in (200, 400, 900):
    m = instancer.instantiateVariableFont(TTFont(f"{out}/vf-pinned.ttf"), {"wght": w})
    print(w, Counter(m["hmtx"][g][0] for g in m.getGlyphOrder()).most_common(4))
    m.save(f"{out}/master-{w}.ttf")
