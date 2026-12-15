"""Calcium 1.100 metric check.
usage: python3 -I check_1100.py FONTS_DIR METRICS_DIR
Per style: units per em, line spacing, Windows clipping, widths against Cambria (where that style's JSON is
present), default figures tabular, pnum/tnum, glyph count."""
import sys, os, json
from fontTools.ttLib import TTFont
import uharfbuzz as hb
STY = {"Regular": "CAMBRIA", "Bold": "CAMBRIAB", "Italic": "CAMBRIAI", "BoldItalic": "CAMBRIAZ"}
fd, md = sys.argv[1:3]
for s, rn in STY.items():
    p = os.path.join(fd, f'Calcium-{s}.ttf'); f = TTFont(p)
    hh, o = f['hhea'], f['OS/2']; cm = f.getBestCmap(); hm = f['hmtx'].metrics; gl = f['glyf']
    print(f"Calcium-{s} {f['name'].getDebugName(5)}: {len(f.getGlyphOrder())} glyphs, {len(cm)} characters, {f['head'].unitsPerEm} units per em")
    print(f"  line spacing: hhea {hh.ascent}/{hh.descent}/{hh.lineGap}, typo {o.sTypoAscender}/{o.sTypoDescender}/{o.sTypoLineGap}, "
          f"win {o.usWinAscent}/{o.usWinDescent}, USE_TYPO_METRICS {'on' if o.fsSelection & 128 else 'off'}")
    ymax = ymin = 0; over = []
    for g in f.getGlyphOrder():
        G = gl[g]
        if G.numberOfContours == 0: continue
        G.recalcBounds(gl); ymax = max(ymax, G.yMax); ymin = min(ymin, G.yMin)
        if G.yMax > o.usWinAscent or -G.yMin > o.usWinDescent: over.append(g)
    print(f"  tallest outline {ymax}, deepest {ymin}; outlines outside the Windows line box: {' '.join(over) or 'none'}")
    rp = os.path.join(md, rn + '.json')
    if os.path.exists(rp):
        ref = json.load(open(rp)); v = ref['vert']
        same_v = [hh.ascent, hh.descent, hh.lineGap] == v['hhea'] and [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap] == v['typo'] and [o.usWinAscent, o.usWinDescent] == v['win']
        marks = {g for g, c in f['GDEF'].table.GlyphClassDef.classDefs.items() if c == 3}
        sh = [int(c) for c in ref['widths'] if int(c) in cm]
        eq = [c for c in sh if hm[cm[c]][0] == ref['widths'][str(c)]]
        zm = [c for c in sh if c not in eq and cm[c] in marks and hm[cm[c]][0] == 0]
        bad = [c for c in sh if c not in eq and c not in zm]
        print(f"  against {ref['name']} {ref['version']}: line spacing {'identical' if same_v else 'DIFFERENT'}; "
              f"{len(sh)} shared characters, {len(eq)} same width, {len(zm)} combining marks kept at zero width, "
              f"{len(bad)} different{': ' + ' '.join(f'U+{c:04X}' for c in bad) if bad else ''}")
    else:
        print(f"  no {rn}.json: widths not compared (Cambria {s} not available); line spacing taken from Cambria Regular")
    hf = hb.Font(hb.Face(hb.Blob.from_file_path(p))); names = f.getGlyphOrder()
    def run(feats):
        b = hb.Buffer(); b.add_str('0123456789'); b.guess_segment_properties(); hb.shape(hf, b, feats)
        return [names[i.codepoint] for i in b.glyph_infos], [q.x_advance for q in b.glyph_positions]
    d, t, pn = run({}), run({'tnum': True}), run({'pnum': True})
    print(f"  figures: default widths {sorted(set(d[1]))} (tabular: {len(set(d[1])) == 1}); with tnum {sorted(set(t[1]))}; "
          f"with pnum {pn[1]} ({pn[0][0]}...)")
