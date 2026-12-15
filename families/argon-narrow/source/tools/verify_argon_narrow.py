"""Compare a built font with a selected private style. Usage: verify_argon_narrow.py FONT STYLE."""
from pathlib import Path
import sys
from fontTools.ttLib import TTFont
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from measure import selected
r = selected("argon-narrow")["ArgonNarrow-" + sys.argv[2]]
f = TTFont(sys.argv[1])
cm = f.getBestCmap(); hm = f["hmtx"]; o = f["OS/2"]; hh = f["hhea"]; p = f["post"]
w = {int(k): v for k, v in r["widths"].items()}
shared = [c for c in cm if c in w]
diff = [(hex(c), hm[cm[c]][0], w[c]) for c in shared if hm[cm[c]][0] != w[c]]
print(f"{sys.argv[1]}: {len(cm)} chars, shared {len(shared)}, width differences {len(diff)}")
print("Arial Narrow chars missing:", len([c for c in w if c not in cm]), " extra in Argon Narrow:", len([c for c in cm if c not in w]))
chk = {"hhea": ([hh.ascent, hh.descent, hh.lineGap], r["hhea"]),
       "typo": ([o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap], r["typo"]),
       "win": ([o.usWinAscent, o.usWinDescent], r["win"]),
       "useTypo": (bool(o.fsSelection & 128), bool(r["fsSel"] & 128)),
       "avg": (o.xAvgCharWidth, r["avg"]),
       "underline": ([p.underlinePosition, p.underlineThickness], r["underline"]),
       "strike": ([o.yStrikeoutPosition, o.yStrikeoutSize], r["strike"]),
       "italicAngle": (p.italicAngle, r["italicAngle"])}
for k, (a, b) in chk.items():
    same = (list(a) == list(b)) if isinstance(a, list) else (a == b)
    print(f"  {k:12s} {'same' if same else 'DIFF'}")
