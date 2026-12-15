# Read ONLY advance widths (per code point) and vertical metrics from a reference font.
import sys, json
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1], lazy=True)
cmap = f.getBestCmap(); hm = f['hmtx'].metrics
os2 = f['OS/2']; hh = f['hhea']
out = {"upm": f['head'].unitsPerEm,
 "widths": {str(cp): hm[g][0] for cp, g in cmap.items()},
 "vert": {"hhea": [hh.ascent, hh.descent, hh.lineGap],
          "typo": [os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap],
          "win": [os2.usWinAscent, os2.usWinDescent], "xh": getattr(os2,'sxHeight',None), "cap": getattr(os2,'sCapHeight',None),
          "italicAngle": f['post'].italicAngle, "weight": os2.usWeightClass, "fsSel": os2.fsSelection, "macStyle": f['head'].macStyle},
 "name": f['name'].getDebugName(4), "version": f['name'].getDebugName(5)}
json.dump(out, open(sys.argv[2],'w'))
print(sys.argv[1], out['name'], out['version'], out['upm'], len(out['widths']), out['vert'])
