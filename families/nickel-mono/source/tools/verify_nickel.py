"""Check Nickel Mono against Consolas metrics read from a JSON file of numbers only
(advance widths per character and vertical metrics; no outlines).
usage: python3 verify_nickel.py FONT.ttf REFERENCE_STYLE"""
import sys, json
from fontTools.ttLib import TTFont

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from measure import selected
references = selected("nickel-mono")
f = TTFont(sys.argv[1]); ref = references["NickelMono-" + sys.argv[2]]
cm = f.getBestCmap(); hm = f["hmtx"]; o = f["OS/2"]; hh = f["hhea"]
rw = {int(k): v for k, v in ref["widths"].items()}
shared = [c for c in rw if c in cm]
diff = [(c, hm[cm[c]][0], rw[c]) for c in shared if hm[cm[c]][0] != rw[c]]
advs = {}
for c, g in cm.items():
    advs.setdefault(hm[g][0], 0); advs[hm[g][0]] += 1
print(f"{sys.argv[1].split('/')[-1]}: {len(cm)} chars, shared with Consolas {len(shared)}, width differences {len(diff)}")
mine = dict(hhea=[hh.ascent, hh.descent, hh.lineGap], typo=[o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap],
            win=[o.usWinAscent, o.usWinDescent], useTypo=bool(o.fsSelection & 128), avg=o.xAvgCharWidth,
            underline=[f["post"].underlinePosition, f["post"].underlineThickness],
            strike=[o.yStrikeoutPosition, o.yStrikeoutSize], italicAngle=f["post"].italicAngle)
theirs = dict(hhea=ref["hhea"], typo=ref["typo"], win=ref["win"], useTypo=bool(ref["fsSel"] & 128), avg=ref["avg"],
              underline=ref["underline"], strike=ref["strike"], italicAngle=ref["italicAngle"])
for k in mine:
    print(f"  {k:11s} {'same' if mine[k] == theirs[k] else 'DIFFERENT'}")
missing = sorted(set(rw) - set(cm))
print(f"  Consolas characters not in this font: {len(missing)}")
# glyphs that reach past the Windows clipping box
gl = f["glyf"]; clip = 0
for g in f.getGlyphOrder():
    gg = gl[g]
    if gg.numberOfContours and (gg.yMax > o.usWinAscent or gg.yMin < -o.usWinDescent): clip += 1
print(f"  glyphs reaching past winAscent/winDescent: {clip}")
