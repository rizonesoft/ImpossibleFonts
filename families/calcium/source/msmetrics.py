"""Read ONLY advance widths (per code point) and line-spacing values from your own copy of a Cambria style.
usage: python3 -I msmetrics.py CAMBRIA_FILE OUT.json [FONT_INDEX]
CAMBRIA_FILE may be cambria.ttc (index 0 is Cambria Regular; index 1 is Cambria Math) or cambriab.ttf,
cambriai.ttf, cambriaz.ttf. No outline, kerning, hinting or other data is read. Keep the JSON out of releases."""
import sys, json
from fontTools.ttLib import TTFont
idx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
f = TTFont(sys.argv[1], lazy=True, fontNumber=idx) if sys.argv[1].lower().endswith('.ttc') else TTFont(sys.argv[1], lazy=True)
cmap = f.getBestCmap(); hm = f['hmtx'].metrics; os2 = f['OS/2']; hh = f['hhea']
out = {"upm": f['head'].unitsPerEm,
       "widths": {str(cp): hm[g][0] for cp, g in cmap.items()},
       "vert": {"hhea": [hh.ascent, hh.descent, hh.lineGap],
                "typo": [os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap],
                "win": [os2.usWinAscent, os2.usWinDescent], "fsSel": os2.fsSelection},
       "name": f['name'].getDebugName(4), "version": f['name'].getDebugName(5)}
json.dump(out, open(sys.argv[2], 'w'))
print(out['name'], out['version'], out['upm'], len(out['widths']), out['vert'])
