"""read_metrics.py FONT OUT.json -- read the numbers a metric-compatible font must match: advance widths
per character and the vertical metrics. Run it on your own licensed copy of the original font; the JSON
is a local working file for the verify script and is never shipped."""
import sys, json
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1]); o = f["OS/2"]; h = f["hhea"]; p = f["post"]; cm = f.getBestCmap()
json.dump({"name": f["name"].getDebugName(4), "version": f["name"].getDebugName(5), "upm": f["head"].unitsPerEm,
           "hhea": [h.ascent, h.descent, h.lineGap], "typo": [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap],
           "win": [o.usWinAscent, o.usWinDescent], "fsSelection": o.fsSelection,
           "xHeight": getattr(o, "sxHeight", None), "capHeight": getattr(o, "sCapHeight", None),
           "weight": o.usWeightClass, "avg": o.xAvgCharWidth, "italicAngle": p.italicAngle,
           "underline": [p.underlinePosition, p.underlineThickness], "strike": [o.yStrikeoutPosition, o.yStrikeoutSize],
           "sub": [o.ySubscriptXSize, o.ySubscriptYSize, o.ySubscriptXOffset, o.ySubscriptYOffset],
           "sup": [o.ySuperscriptXSize, o.ySuperscriptYSize, o.ySuperscriptXOffset, o.ySuperscriptYOffset],
           "widths": {str(c): f["hmtx"][g][0] for c, g in cm.items()}}, open(sys.argv[2], "w"))
