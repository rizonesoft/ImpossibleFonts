"""Write the web version of a finished TTF.
usage: python3 -I make_woff2.py FONT.ttf OUT.woff2"""
import sys
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1])
f.flavor = "woff2"
f.save(sys.argv[2])
