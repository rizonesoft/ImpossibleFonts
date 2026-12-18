#!/usr/bin/env python3
"""After ttfautohint: set head flag bit 3 (integer ppem, as hinted fonts should) and write the WOFF2.
Usage: python3 -I finish.py HINTED.ttf OUT.ttf OUT.woff2"""
import sys
from fontTools.ttLib import TTFont
t = TTFont(sys.argv[1], recalcTimestamp=False); t['head'].flags |= 1 << 3
# Independently snapping adjoining layers breaks their common edges.
from fontTools.ttLib.tables.ttProgram import Program
symbols = t["cmap"].getcmap(3, 0).cmap
for ch in "cdefgjklmnopxy":
    glyph = t["glyf"][symbols[0xF000 + ord(ch)]]
    glyph.program = Program()
    glyph.program.fromAssembly(["PUSHB[ ] 0", "SCANCTRL[ ]", "PUSHB[ ] 2", "SCANTYPE[ ]"])
# ttfautohint drops symbol names when a Unicode name table is present.
# Windows registers a symbol cmap only with matching symbol name records.
for record in list(t["name"].names):
    if record.platformID == 3 and record.platEncID == 1:
        t["name"].setName(record.toUnicode(), record.nameID, 3, 0, record.langID)
t['head'].modified = t['head'].created; t.save(sys.argv[2])
t = TTFont(sys.argv[2], recalcTimestamp=False); t.flavor = 'woff2'; t.save(sys.argv[3])
print('wrote', sys.argv[2], sys.argv[3])
