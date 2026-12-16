"""Compare a built font with a selected private style. Usage: verify_argon_narrow.py FONT STYLE."""
from pathlib import Path
import hashlib
import sys
from fontTools.ttLib import TTFont
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from measure import selected
style = sys.argv[2]
if style not in ("Regular", "Bold", "Italic", "BoldItalic"):
    sys.exit("invalid style")
r = selected("argon-narrow")["ArgonNarrow-" + style]
source = Path(__file__).resolve().parents[1] / "src" / (style + ".sfd")
angle = next(float(line.split()[1]) for line in source.read_text().splitlines() if line.startswith("ItalicAngle:"))
f = TTFont(sys.argv[1])
cm = f.getBestCmap(); hm = f["hmtx"]; o = f["OS/2"]; hh = f["hhea"]; p = f["post"]
w = {int(k): v for k, v in r["widths"].items()}
shared = [c for c in cm if c in w]
diff = [c for c in shared if hm[cm[c]][0] != w[c]]
print(f"{sys.argv[1]}: {len(cm)} chars, shared {len(shared)}, width differences {len(diff)}")
print("Arial Narrow chars missing:", len([c for c in w if c not in cm]), " extra in Argon Narrow:", len([c for c in cm if c not in w]))
chk = {"hhea": ([hh.ascent, hh.descent, hh.lineGap], r["hhea"]),
       "typo": ([o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap], r["typo"]),
       "win": ([o.usWinAscent, o.usWinDescent], r["win"]),
       "useTypo": (bool(o.fsSelection & 128), bool(r["fsSel"] & 128)),
       "avg": (o.xAvgCharWidth, r["avg"]),
       "underline": ([p.underlinePosition, p.underlineThickness], r["underline"]),
       "strike": ([o.yStrikeoutPosition, o.yStrikeoutSize], r["strike"]),
       "italicAngle": (p.italicAngle, angle)}
# All four styles in v2.007 share this repertoire, including the open-only characters.
coverage = hashlib.sha256(repr(sorted(cm.items())).encode()).hexdigest()
complete = (coverage == "8c7df1a4757324fdf2c0602d7934f59d472150b2ab71f1b0cbb55ff4b5d0ed9b"
            and all(t.cmap == cm for t in f["cmap"].tables if t.isUnicode()))
print("v2.007 coverage", "same" if complete else "DIFF")
failed = bool(diff) or not complete
for k, (a, b) in chk.items():
    same = (list(a) == list(b)) if isinstance(a, list) else (a == b)
    failed |= not same
    print(f"  {k:12s} {'same' if same else 'DIFF'}")
sys.exit(int(failed))
