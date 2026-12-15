import sys
from fontTools.ttLib import TTFont
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from build_vanadium import STYLES
DJ, OUT = sys.argv[1], sys.argv[2]
tot = 0
for st in STYLES:
    a = TTFont(f"{DJ}/{st[0]}"); b = TTFont(f"{OUT}/fonts/ttf/{st[1]}.ttf")
    ga, gb = a['glyf'], b['glyf']
    adv = [g for g in a.getGlyphOrder() if a['hmtx'][g] != b['hmtx'][g]]
    out = [g for g in a.getGlyphOrder() if ga[g].compile(ga) != gb[g].compile(gb)]
    cma, cmb = a.getBestCmap(), b.getBestCmap()
    cmd = [c for c in cma if cmb.get(c) != cma[c]]
    kern = a['GPOS'].compile(a) == b['GPOS'].compile(b)
    ha, hb_ = dict(vars(a['hhea'])), dict(vars(b['hhea']))
    for d_ in (ha, hb_): d_.pop('numberOfHMetrics', None); d_.pop('tableTag', None)
    tabs = (['hhea'] if {k: v for k, v in ha.items() if not k.startswith('_')} != {k: v for k, v in hb_.items() if not k.startswith('_')} else []) + [t for t in ('fpgm', 'prep', 'cvt ', 'gasp', 'kern') if t in a and a[t].compile(a) != b[t].compile(b)]
    print(f"{st[1]}: glyphs {len(a.getGlyphOrder())}->{len(b.getGlyphOrder())}, cmap {len(cma)}->{len(cmb)}, "
          f"changed adv {len(adv)}, changed outline/hints {len(out)}, cmap changed {len(cmd)}, GPOS same {kern}, other tables changed {tabs}")
    tot += len(adv) + len(out) + len(cmd) + (not kern) + len(tabs)
print("TOTAL PROBLEMS", tot)
