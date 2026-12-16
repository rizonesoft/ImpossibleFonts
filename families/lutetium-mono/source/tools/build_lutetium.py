"""Build the four monospaced styles using the selected family record and verified DejaVu inputs."""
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

VERSION = "1.001"
DESC = ("Lutetium Mono is the Impossible OS monospaced sans for terminals, code and documents. "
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

def fit_terminal(before, font):
    """Extend joining edges only when the target grid exceeds the original ink."""
    glyf, metrics = font["glyf"], font["hmtx"]
    o = font["OS/2"]
    for name in ("underscore", "bar"):
        glyph = glyf[name]
        glyph.recalcBounds(glyf)
        dy = -o.usWinDescent - glyph.yMin
        if dy > 0:
            if glyph.yMax + dy > o.usWinAscent:
                raise ValueError(f"{name} cannot fit inside the line box")
            glyph.coordinates.translate((0, dy))
            glyph.recalcBounds(glyf)

    cmap = before.getBestCmap()
    block = before["glyf"][cmap[0x2588]]
    for cp in range(0x2500, 0x25A0):
        # The three stippled shades have intentional gaps between dots.
        if cp not in cmap or cp in (0x2591, 0x2592, 0x2593):
            continue
        name = cmap[cp]
        source, glyph = before["glyf"][name], glyf[name]
        if glyph.isComposite():
            continue
        glyph.recalcBounds(glyf)
        width = metrics[name][0]
        left = min(glyph.xMin, 0) if source.xMin <= 0 else glyph.xMin
        right = max(glyph.xMax, width) if source.xMax >= before["hmtx"][name][0] else glyph.xMax
        top = max(glyph.yMax, o.usWinAscent) if source.yMax >= block.yMax else glyph.yMax
        bottom = min(glyph.yMin, -o.usWinDescent) if source.yMin <= block.yMin else glyph.yMin
        if (left, right, top, bottom) == (glyph.xMin, glyph.xMax, glyph.yMax, glyph.yMin):
            continue
        edges_x = {glyph.xMin: left, glyph.xMax: right}
        edges_y = {glyph.yMin: bottom, glyph.yMax: top}
        for index, (x, y) in enumerate(glyph.coordinates):
            glyph.coordinates[index] = (edges_x.get(x, x), edges_y.get(y, y))
        glyph.recalcBounds(glyf)
        metrics[name] = (width, glyph.xMin)


if __name__ == "__main__":
    SRC, OUT = sys.argv[1:]
    os.makedirs(f"{OUT}/ttf", exist_ok=True); os.makedirs(f"{OUT}/stage1", exist_ok=True)
    ref = METRICS["LutetiumMono-Regular"]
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
            i = max(k for k, l in enumerate(log) if 'line metrics' in l)
            log[i] = log[i].replace("line metrics (hhea, typo, win): Lucida Console's values", "line metrics: hhea and typo Lucida Console's values; win values with the same total, moved down so descenders are not clipped")
        fit_terminal(before, f)
        f.save(f"{OUT}/ttf/{out}.ttf")
        print('\n'.join(log[-6:]))
    open(f"{OUT}/build-log.txt", "w").write('\n'.join(log) + '\n')
