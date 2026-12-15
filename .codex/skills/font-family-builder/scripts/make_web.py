"""Make WOFF2 web fonts from TTF/OTF files.

usage: make_web.py OUT_DIR FONT [FONT ...]     (needs fonttools[woff] / brotli)
"""
import sys, os
from fontTools.ttLib import TTFont

if len(sys.argv) < 3:
    sys.exit(__doc__)
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for p in sys.argv[2:]:
    f = TTFont(p); f.flavor = 'woff2'
    q = os.path.join(out, os.path.splitext(os.path.basename(p))[0] + '.woff2')
    f.save(q); print(p, '->', q, os.path.getsize(q), 'bytes')
