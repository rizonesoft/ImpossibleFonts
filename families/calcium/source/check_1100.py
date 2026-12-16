"""Check released Calcium styles against the selected measurements."""
import os
from fontTools.ttLib import TTFont
import uharfbuzz as hb
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from measure import selected
fd = sys.argv[1]
records = selected("calcium")
for s in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
    p = os.path.join(fd, f'Calcium-{s}.ttf'); f = TTFont(p)
    hh, o = f['hhea'], f['OS/2']; cm = f.getBestCmap(); hm = f['hmtx'].metrics; gl = f['glyf']
    print(f"Calcium-{s} {f['name'].getDebugName(5)}: {len(f.getGlyphOrder())} glyphs, {len(cm)} characters, {f['head'].unitsPerEm} units per em")
    print("  Checking line metrics")
    ymax = ymin = 0; over = []
    for g in f.getGlyphOrder():
        G = gl[g]
        if G.numberOfContours == 0: continue
        G.recalcBounds(gl); ymax = max(ymax, G.yMax); ymin = min(ymin, G.yMin)
        if G.yMax > o.usWinAscent or -G.yMin > o.usWinDescent: over.append(g)
    print(f"  tallest outline {ymax}, deepest {ymin}; outlines outside the Windows line box: {' '.join(over) or 'none'}")
    ref = v = records["Calcium-" + s]
    same_v = [hh.ascent, hh.descent, hh.lineGap] == v['hhea'] and [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap] == v['typo'] and [o.usWinAscent, o.usWinDescent] == v['win'] and bool(o.fsSelection & 128) == v['useTypoMetrics']
    marks = {g for g, c in f['GDEF'].table.GlyphClassDef.classDefs.items() if c == 3}
    sh = [int(c) for c in ref['widths'] if int(c) in cm]
    eq = [c for c in sh if hm[cm[c]][0] == ref['widths'][str(c)]]
    zm = [c for c in sh if c not in eq and cm[c] in marks and hm[cm[c]][0] == 0]
    bad = [c for c in sh if c not in eq and c not in zm]
    print(f"  against the selected reference: line spacing {'identical' if same_v else 'DIFFERENT'}; "
          f"{len(sh)} shared characters, {len(eq)} same width, {len(zm)} combining marks kept at zero width, "
          f"{len(bad)} different{': ' + ' '.join(f'U+{c:04X}' for c in bad) if bad else ''}")
    hf = hb.Font(hb.Face(hb.Blob.from_file_path(p))); names = f.getGlyphOrder()
    def run(feats):
        b = hb.Buffer(); b.add_str('0123456789'); b.guess_segment_properties(); hb.shape(hf, b, feats)
        return [names[i.codepoint] for i in b.glyph_infos], [q.x_advance for q in b.glyph_positions]
    d, t, pn = run({}), run({'tnum': True}), run({'pnum': True})
    print("  tabular defaults", len(set(d[1])) == 1, "tnum", d[1] == t[1], "proportional", len(set(pn[1])) > 1)
