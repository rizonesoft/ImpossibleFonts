"""Download the Noto bases from google/fonts and make static, overlap-free copies at weight 400.
Usage: python3 -I get_bases.py BASES_DIR   (needs fontTools, skia-pathops and network access)"""
import sys, os, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
R = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FILES = {
    'notosanssymbols2': 'notosanssymbols2/NotoSansSymbols2-Regular.ttf',
    'notosanssymbols': 'notosanssymbols/NotoSansSymbols%5Bwght%5D.ttf',
    'notosansmath': 'notosansmath/NotoSansMath-Regular.ttf',
    'notosans': 'notosans/NotoSans%5Bwdth,wght%5D.ttf',
    'notoemoji': 'notoemoji/NotoEmoji%5Bwght%5D.ttf',
}
d = sys.argv[1]; inst = os.path.join(d, 'inst'); os.makedirs(inst, exist_ok=True)
for key, path in FILES.items():
    raw = os.path.join(d, key + '.ttf')
    urllib.request.urlretrieve(R + path, raw)
    urllib.request.urlretrieve(R + key + '/OFL.txt', os.path.join(d, key + '_OFL.txt'))
    f = TTFont(raw)
    if 'fvar' in f:
        loc = {a.axisTag: (400 if a.axisTag == 'wght' else a.defaultValue) for a in f['fvar'].axes}
        f = instancer.instantiateVariableFont(f, loc, overlap=instancer.OverlapMode.REMOVE)
    f.save(os.path.join(inst, key + '.ttf'))
    print(key, f['name'].getDebugName(5))
