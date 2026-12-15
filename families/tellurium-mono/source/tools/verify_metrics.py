"""verify_metrics.py BASE.ttf NEW.ttf -> checks advance widths of every base codepoint and glyph, and vertical metrics"""
import sys, json
from fontTools.ttLib import TTFont
a, b = TTFont(sys.argv[1]), TTFont(sys.argv[2])
loc = None
ca, cb = a.getBestCmap(), b.getBestCmap()
diff_cp = [cp for cp in ca if cp not in cb or a["hmtx"][ca[cp]][0] != b["hmtx"][cb[cp]][0]]
diff_g = [g for g in a.getGlyphOrder() if g in b["hmtx"].metrics and a["hmtx"][g][0] != b["hmtx"][g][0]]
missing = [g for g in a.getGlyphOrder() if g not in b["hmtx"].metrics]
vm = lambda f: (f["hhea"].ascent, f["hhea"].descent, f["hhea"].lineGap, f["OS/2"].sTypoAscender, f["OS/2"].sTypoDescender,
                f["OS/2"].sTypoLineGap, f["OS/2"].usWinAscent, f["OS/2"].usWinDescent, f["head"].unitsPerEm, f["post"].isFixedPitch)
newcp = sorted(set(cb) - set(ca))
widths = sorted({b["hmtx"][cb[c]][0] for c in cb})
res = dict(base=sys.argv[1].split("/")[-1], new=sys.argv[2].split("/")[-1], base_codepoints=len(ca), new_codepoints=len(cb),
           added_codepoints=len(newcp), codepoints_with_changed_width=len(diff_cp), glyphs_with_changed_width=len(diff_g),
           base_glyphs_missing=len(missing), vertical_metrics_identical=vm(a) == vm(b), advance_widths_in_new_font=widths,
           PASS=not diff_cp and not diff_g and not missing and vm(a) == vm(b))
print(json.dumps(res))
