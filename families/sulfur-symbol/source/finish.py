#!/usr/bin/env python3
"""After ttfautohint: set head flag bit 3 (integer ppem, as hinted fonts should) and write the WOFF2.
Usage: python3 -I finish.py HINTED.ttf OUT.ttf OUT.woff2"""
import sys
from fontTools.ttLib import TTFont
t = TTFont(sys.argv[1], recalcTimestamp=False); t['head'].flags |= 1 << 3
# Windows needs names for the same encoding as the symbol cmap.
for record in list(t["name"].names):
    if record.platformID == 3 and record.platEncID == 1:
        t["name"].setName(record.toUnicode(), record.nameID, 3, 0, record.langID)
t['head'].modified = t['head'].created; t.save(sys.argv[2])
t = TTFont(sys.argv[2], recalcTimestamp=False); t.flavor = 'woff2'; t.save(sys.argv[3])
print('wrote', sys.argv[2], sys.argv[3])
