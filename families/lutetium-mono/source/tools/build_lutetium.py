"""Build Lutetium Mono 1.000 (Impossible OS's Lucida Console slot) from DejaVu Sans Mono 2.37.

usage: python3 build_lutetium.py DEJAVU_TTF_DIR LUCON_METRICS_DIR OUT_DIR

Stage 1 (dejavu_stage1.py): additions and features on DejaVu's untouched outlines.
Stage 2: every character cell becomes Lucida Console's width (one unit wider than DejaVu Sans Mono's)
and the line spacing values become Lucida Console's. LUCON_METRICS_DIR holds LUCON.json made by msmetrics.py
from your own copy of Lucida Console (advance widths and line metrics only). Nothing else is read from it,
and neither the font nor the JSON goes into the release. Lucida Console has no bold or italic, so all
four styles take the same cell, as Windows does when it emboldens or slants it.
"""
import sys, os, datetime, json
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dejavu_stage1 import build
from respace import *
from fontTools.ttLib import TTFont

def win_split(paths, cps):
    """Deepest descender among the given characters, across all the given fonts."""
    deep = 0
    for p in paths:
        t = TTFont(p); gl = t['glyf']; cm = t.getBestCmap()
        for c in cps:
            if c in cm:
                gg = gl[cm[c]]
                if gg.numberOfContours: gg.recalcBounds(gl); deep = max(deep, -gg.yMin)
    return deep

SRC, METRICS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
VERSION = "1.000"
DESC = ("Lutetium Mono is the Impossible OS monospaced sans for terminals, code and documents that ask for "
        "Lucida Console. It takes Lucida Console's cell width and line spacing, so columns and line breaks stay put. "
        "It is a modified version of DejaVu Sans Mono 2.37 (Bitstream Vera licence with DejaVu and Arev additions) "
        "with extra symbols, fraction and figure features and fuller obliques.")
CFG = dict(mono=True, condensed=False, typo_family="Lutetium Mono", desc=DESC,
           replace=(("DejaVu Sans Mono", "Lutetium Mono"), ("DejaVuSansMono", "LutetiumMono"),
                    ("DejaVu Sans", "Lutetium Mono"), ("DejaVuSans", "LutetiumMono")))
STYLES = [
    ("DejaVuSansMono.ttf", "LutetiumMono-Regular", None, "Lutetium Mono", "Regular", "Regular", 400),
    ("DejaVuSansMono-Bold.ttf", "LutetiumMono-Bold", None, "Lutetium Mono", "Bold", "Bold", 700),
    ("DejaVuSansMono-Oblique.ttf", "LutetiumMono-Oblique", "DejaVuSansMono.ttf", "Lutetium Mono", "Italic", "Oblique", 400),
    ("DejaVuSansMono-BoldOblique.ttf", "LutetiumMono-BoldOblique", "DejaVuSansMono-Bold.ttf", "Lutetium Mono", "Bold Italic", "Bold Oblique", 700),
]

if __name__ == "__main__":
    os.makedirs(f"{OUT}/ttf", exist_ok=True); os.makedirs(f"{OUT}/stage1", exist_ok=True)
    ref = json.load(open(os.path.join(METRICS, 'LUCON.json')))
    cell = Counter(ref['widths'].values()).most_common(1)[0][0]
    log = [f"Lutetium Mono {VERSION} build, {datetime.date.today()}"]
    DEEP = win_split([os.path.join(SRC, st[0]) for st in STYLES], [c for c in range(0x41, 0x7B) if chr(c).isalpha()])  # y extents are DejaVu's own
    for src, out, upf, fam, st2, typo, w in STYLES:
        f, added = build(SRC, CFG, src, out, upf, fam, st2, typo, w, VERSION)
        f.save(f"{OUT}/stage1/{out}.ttf")
        log.append(f"\n{out}\n  stage 1 added: " + "; ".join(f"{k} {len(v)}" for k, v in added.items()))
        before = TTFont(f"{OUT}/stage1/{out}.ttf"); f = TTFont(f"{OUT}/stage1/{out}.ttf")
        hm = f['hmtx'].metrics
        tg = {g: cell for g in f.getGlyphOrder() if hm[g][0] != 0}
        plan = make_plan(f, tg)
        stats = apply_plan(f, plan)
        # combining marks are drawn inside the cell in DejaVu Sans Mono (they are not zero width); widen
        # their cell too, outline and anchors unmoved, so every non-empty glyph has the same advance
        marks_widened = 0
        for g, (a, l) in list(f['hmtx'].metrics.items()):
            if a and a != cell:
                f['hmtx'].metrics[g] = (cell, l); marks_widened += 1
        if 'GPOS' in f:
            dL, dR = side_changes(before, f); kst = rekern_exact(f, dL, dR)
        else:
            kst = {}
        set_vertical(f, ref)
        f['OS/2'].recalcAvgCharWidth(f)
        f['hhea'].advanceWidthMax = cell
        f['post'].isFixedPitch = 1
        widths = Counter(v[0] for v in f['hmtx'].metrics.values())
        log.append(f"  cell width: Lucida Console's, {len(plan['newadv'])} glyphs widened; every glyph now one width apart from {sum(v for k, v in widths.items() if k == 0)} empty zero-width glyph(s): {len([k for k in widths if k]) == 1}")
        log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append(f"  combining marks given the same cell (outlines and anchors unmoved): {marks_widened}")
        if kst: log.append("  kerning/mark positions: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
        log.append("  line metrics (hhea, typo, win): Lucida Console's values, USE_TYPO_METRICS off")
        # Windows (GDI) clips anything outside usWinAscent/usWinDescent. DejaVu's descenders go deeper than
        # Lucida Console's, so the Windows descent is made deep enough for the letters A to Z and a to z in every style and the
        # Windows ascent lowered by the same amount: the Windows line height (ascent + descent) stays Lucida Console's.
        o2 = f['OS/2']; tot = o2.usWinAscent + o2.usWinDescent
        if DEEP > o2.usWinDescent:
            o2.usWinDescent = DEEP; o2.usWinAscent = tot - DEEP
            # the underscore is the one ASCII character that would lose half its thickness: raise it to fit
            gl = f['glyf']; us = gl['underscore']
            if us.numberOfContours > 0:
                us.recalcBounds(gl)
                if -us.yMin > DEEP:
                    dy = -DEEP - us.yMin
                    us.coordinates.translate((0, dy)); us.recalcBounds(gl)
                    log.append(f"  underscore raised to sit inside the Windows descent")
            i = max(k for k, l in enumerate(log) if 'line metrics' in l)
            log[i] = log[i].replace("line metrics (hhea, typo, win): Lucida Console's values", "line metrics: hhea and typo Lucida Console's values; win values with the same total, moved down so descenders are not clipped")
        f.save(f"{OUT}/ttf/{out}.ttf")
        print('\n'.join(log[-6:]))
    open(f"{OUT}/build-log.txt", "w").write('\n'.join(log) + '\n')
