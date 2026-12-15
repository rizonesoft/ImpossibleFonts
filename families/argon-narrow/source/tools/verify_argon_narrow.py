"""Compare an Argon Narrow font with numbers read from Arial Narrow (a JSON of widths and metrics).
usage: verify_argon_narrow.py FONT REF.json   (the reference JSON is a local working file, never shipped)"""
import sys, json
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1]); r = json.load(open(sys.argv[2]))
cm = f.getBestCmap(); hm = f["hmtx"]; o = f["OS/2"]; hh = f["hhea"]; p = f["post"]
w = {int(k): v for k, v in r["widths"].items()}
shared = [c for c in cm if c in w]
diff = [(hex(c), hm[cm[c]][0], w[c]) for c in shared if hm[cm[c]][0] != w[c]]
print(f"{sys.argv[1]}: {len(cm)} chars, shared {len(shared)}, width differences {len(diff)}", diff[:20])
print("Arial Narrow chars missing:", len([c for c in w if c not in cm]), " extra in Argon Narrow:", len([c for c in cm if c not in w]))
chk = {"hhea": ([hh.ascent, hh.descent, hh.lineGap], r["hhea"]),
       "typo": ([o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap], r["typo"]),
       "win": ([o.usWinAscent, o.usWinDescent], r["win"]),
       "useTypo": (bool(o.fsSelection & 128), bool(r["fsSelection"] & 128)),
       "avg": (o.xAvgCharWidth, r["avg"]),
       "underline": ([p.underlinePosition, p.underlineThickness], r["underline"]),
       "strike": ([o.yStrikeoutPosition, o.yStrikeoutSize], r["strike"]),
       "italicAngle": (p.italicAngle, r["italicAngle"])}
for k, (a, b) in chk.items():
    same = (list(a) == list(b)) if isinstance(a, list) else (a == b)
    print(f"  {k:12s} {'same' if same else 'DIFF'}  ours {a}  ref {b}")
