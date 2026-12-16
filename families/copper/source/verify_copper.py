"""Compare Copper to the selected private reference and report counts and character names."""
import os
from fontTools.ttLib import TTFont
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from measure import selected

ttfdir = sys.argv[1]
records = selected("copper")
out = []
for style in ("Regular", "Italic", "Bold", "BoldItalic", "Light", "LightItalic"):
    source = {"Light": "Regular", "LightItalic": "Italic"}.get(style, style)
    R = records["Copper-" + source]
    f = TTFont(os.path.join(ttfdir, f'Copper-{style}.ttf'))
    cm = f.getBestCmap(); hm = f['hmtx']
    have = same = 0; diff = []
    for cp, w in sorted(R['widths'].items(), key=lambda kv: int(kv[0])):
        cp = int(cp)
        if cp not in cm:
            continue
        have += 1
        a = hm[cm[cp]][0]
        if a == w:
            same += 1
        else:
            diff.append(cp)
    v = R; o = f['OS/2']; hh = f['hhea']
    vert_ok = ([hh.ascent, hh.descent, hh.lineGap] == v['hhea'] and
               [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap] == v['typo'] and
               [o.usWinAscent, o.usWinDescent] == v['win'] and bool(o.fsSelection & 0x80) == R['useTypoMetrics'])
    out.append(f"## Copper {style}")
    out.append(f"- Comic Sans MS characters that Copper also has: {have}")
    out.append(f"- same advance width: {same} ({100.0 * same / have:.1f} %)")
    out.append(f"- line spacing (hhea, typo, win, USE_TYPO_METRICS): {'identical' if vert_ok else 'DIFFERENT'}")
    out.append(f"- different width: {len(diff)}")
    out.append("  " + " ".join(f"U+{cp:04X}" for cp in diff))
print("\n".join(out))
