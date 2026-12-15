"""Compress each TTF given to WOFF2 next to OUT_DIR. Usage: python3 -I make_woff2.py OUT_DIR font.ttf [...]"""
import sys, os
from fontTools.ttLib import TTFont
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for p in sys.argv[2:]:
    f = TTFont(p); f.flavor = 'woff2'; f.save(os.path.join(out, os.path.basename(p)[:-4] + '.woff2'))
