"""Add a STAT table (weight + italic axes) to a static RIBBI font.
usage: python3 -I add_stat.py FONT.ttf (rewritten in place)"""
import sys
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildStatTable
f = TTFont(sys.argv[1])
bold = bool(f['head'].macStyle & 1); ital = bool(f['head'].macStyle & 2)
w = 700 if bold else 400
axes = [
    dict(tag='wght', name='Weight', ordering=0, values=[
        dict(value=w, name='Bold' if bold else 'Regular', flags=0 if bold else 2, **({} if bold else {'linkedValue': 700}))]),
    dict(tag='ital', name='Italic', ordering=1, values=[
        dict(value=1 if ital else 0, name='Italic' if ital else 'Roman', flags=0 if ital else 2, **({} if ital else {'linkedValue': 1}))]),
]
buildStatTable(f, axes, elidedFallbackName=2)
f['name'].names = [n for n in f['name'].names if n.platformID != 1]   # Windows/Unicode names only
f.save(sys.argv[1])
