"""Gold 1.000 checks: every glyph EB Garamond already had keeps its advance width and outline at each weight;
lists what Gold adds, and prints the line metrics against Garamond's (from msmetrics JSON, if given)."""
import sys, json, io
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
base, gold = sys.argv[1], sys.argv[2]
ms = sys.argv[3:]
WEIGHTS = [(400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')]
for italic in (False, True):
    src = f"{base}/EBGaramond{'-Italic' if italic else ''}[wght].ttf"
    for w, wn in WEIGHTS:
        name = f"Gold-{wn}{'Italic' if italic else ''}" if not (italic and w == 400) else 'Gold-Italic'
        e = instantiateVariableFont(TTFont(src), {'wght': w})
        b = io.BytesIO(); e.save(b); b.seek(0); e = TTFont(b)   # saved instance: coordinates rounded, as in Gold's statics
        g = TTFont(f'{gold}/ttf/{name}.ttf')
        eo, go = set(e.getGlyphOrder()), set(g.getGlyphOrder())
        wd = [n for n in eo if e['hmtx'][n][0] != g['hmtx'][n][0]]
        egs, ggs = e.getGlyphSet(), g.getGlyphSet()
        od = []
        for n in eo:
            a = DecomposingRecordingPen(egs); egs[n].draw(a)
            b = DecomposingRecordingPen(ggs); ggs[n].draw(b)
            if a.value != b.value:
                od.append(n)
        ec, gc = e.getBestCmap(), g.getBestCmap()
        newcp = sorted(set(gc) - set(ec))
        remap = [c for c in ec if gc.get(c) != ec[c]]
        print(f"{name}: {len(eo)} EB Garamond glyphs, advance widths changed: {len(wd)}, outlines changed: {len(od)}"
              f"{' ' + str(od[:5]) if od else ''}; new glyphs: {sorted(go - eo)}; new characters: {len(newcp)} "
              f"({' '.join(f'U+{c:04X}' for c in newcp)}); characters remapped: {len(remap)}")
v = TTFont(f'{gold}/ttf/Gold-Regular.ttf')
u = v['head'].unitsPerEm
print(f"\nGold line metrics (UPM {u}): hhea {v['hhea'].ascent}/{v['hhea'].descent}/{v['hhea'].lineGap}, "
      f"typo {v['OS/2'].sTypoAscender}/{v['OS/2'].sTypoDescender}/{v['OS/2'].sTypoLineGap}, "
      f"win {v['OS/2'].usWinAscent}/{v['OS/2'].usWinDescent}, USE_TYPO_METRICS {'on' if v['OS/2'].fsSelection & 128 else 'off'}; "
      f"line height {(v['hhea'].ascent - v['hhea'].descent + v['hhea'].lineGap) / u:.4f} em (hhea/typo), "
      f"{(v['OS/2'].usWinAscent + v['OS/2'].usWinDescent) / u:.4f} em (win)")
for m in ms:
    d = json.load(open(m)); vt = d['vert']; U = d['upm']
    h = vt['hhea']
    print(f"{d['name']} {d['version']}: hhea {h}, typo {vt['typo']}, win {vt['win']}; line height "
          f"{(h[0] - h[1] + h[2]) / U:.4f} em (hhea), {(vt['win'][0] + vt['win'][1]) / U:.4f} em (win)")
