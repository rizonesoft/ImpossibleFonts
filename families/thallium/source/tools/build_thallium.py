"""Build Thallium 1.000 (Impossible OS's Tahoma slot) from DejaVu Sans Condensed 2.37.

usage: python3 build_thallium.py DEJAVU_TTF_DIR TAHOMA_METRICS_DIR OUT_DIR

Stage 1 (dejavu_stage1.py): additions and features on DejaVu's untouched outlines.
Stage 2 (respace.py): every outline moves sideways so the advance widths become Tahoma's, and the line
spacing values become Tahoma's. TAHOMA_METRICS_DIR holds TAHOMA.json and TAHOMABD.json made by msmetrics.py
from your own copy of Tahoma: advance widths per character and line metrics only. Nothing else is read from
Tahoma, and neither the Tahoma files nor the JSON go into the release. Tahoma has no italic, so the obliques
take the upright widths (as Windows does when it slants Tahoma).
"""
import sys, os, datetime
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
DESC = ("Thallium is the Impossible OS condensed humanist sans for documents and interfaces that ask for Tahoma. "
        "It takes Tahoma's character widths and line spacing, so text keeps its line breaks. It is a modified "
        "version of DejaVu Sans Condensed 2.37 (Bitstream Vera licence with DejaVu and Arev additions) with extra "
        "symbols, fraction and figure features, a slashed zero, a clearer I and l (ss01) and fuller obliques.")
CFG = dict(condensed=True, typo_family="Thallium", desc=DESC,
           replace=(("DejaVu Sans Condensed", "Thallium"), ("DejaVuSansCondensed", "Thallium"), ("DejaVu Sans", "Thallium"), ("DejaVuSans", "Thallium")))
STYLES = [  # source, out, upright source for the gap fill, family, name-2 style, typo style, weight, Tahoma metrics
    ("DejaVuSansCondensed.ttf", "Thallium-Regular", None, "Thallium", "Regular", "Regular", 400, "TAHOMA"),
    ("DejaVuSansCondensed-Bold.ttf", "Thallium-Bold", None, "Thallium", "Bold", "Bold", 700, "TAHOMABD"),
    ("DejaVuSansCondensed-Oblique.ttf", "Thallium-Oblique", "DejaVuSansCondensed.ttf", "Thallium", "Italic", "Oblique", 400, "TAHOMA"),
    ("DejaVuSansCondensed-BoldOblique.ttf", "Thallium-BoldOblique", "DejaVuSansCondensed-Bold.ttf", "Thallium", "Bold Italic", "Bold Oblique", 700, "TAHOMABD"),
]

if __name__ == "__main__":
    os.makedirs(f"{OUT}/ttf", exist_ok=True); os.makedirs(f"{OUT}/stage1", exist_ok=True)
    log = [f"Thallium {VERSION} build, {datetime.date.today()}"]
    DEEP = win_split([os.path.join(SRC, st[0]) for st in STYLES], range(0x21, 0x180))  # y extents are DejaVu's own
    for src, out, upf, fam, st2, typo, w, ref in STYLES:
        f, added = build(SRC, CFG, src, out, upf, fam, st2, typo, w, VERSION)
        f.save(f"{OUT}/stage1/{out}.ttf")
        log.append(f"\n{out}\n  stage 1 added: " + "; ".join(f"{k} {len(v)}" for k, v in added.items()))
        before = TTFont(f"{OUT}/stage1/{out}.ttf"); f = TTFont(f"{OUT}/stage1/{out}.ttf")
        tg, conf, refdata = load_targets(f, os.path.join(METRICS, ref + '.json'))
        plan = make_plan(f, tg)
        scaled = plan_scaling(f, plan)
        stats = apply_plan(f, plan)
        apply_scaling(f, plan)
        dL, dR = side_changes(before, f)
        kst = rekern_exact(f, dL, dR)
        set_vertical(f, refdata)
        f['OS/2'].recalcAvgCharWidth(f)
        log.append(f"  widths from {ref}: {len(tg)} glyphs for Tahoma's characters, "
                   f"{sum(1 for r in plan['reason'].values() if r == 'target')} targeted, "
                   f"{sum(1 for r in plan['reason'].values() if r.startswith('inherit'))} follow their base or source glyph, "
                   f"{len(plan['newadv'])} widths changed")
        log.append("  combining marks kept at zero width: " + str(len(plan['skipped'])))
        if conf: log.append(f"  code points sharing a glyph with different Tahoma widths: {conf}")
        log.append("  scaled (symbols that cannot fit otherwise): " + (', '.join(scaled) or 'none'))
        if plan.get('decomposed'): log.append("  composites made simple first: " + ', '.join(plan['decomposed']))
        log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
        log.append("  line metrics (hhea, typo, win): Tahoma's values, USE_TYPO_METRICS off")
        tight = sidebearing_report(before, plan, slack=30)
        log.append(f"  glyphs whose side bearing goes negative by more than 30 units: {len(tight)}: " +
                   ' '.join(g for g, *_ in tight[:200]))
        # Windows (GDI) clips anything outside usWinAscent/usWinDescent. DejaVu's descenders go deeper than
        # Tahoma's, so the Windows descent is made deep enough for every Latin-1 and Latin Extended-A character in every style and the
        # Windows ascent lowered by the same amount: the Windows line height (ascent + descent) stays Tahoma's.
        o2 = f['OS/2']; tot = o2.usWinAscent + o2.usWinDescent
        if DEEP > o2.usWinDescent:
            o2.usWinDescent = DEEP; o2.usWinAscent = tot - DEEP
            i = max(k for k, l in enumerate(log) if 'line metrics' in l)
            log[i] = log[i].replace("line metrics (hhea, typo, win): Tahoma's values", "line metrics: hhea and typo Tahoma's values; win values with the same total, moved down so descenders are not clipped")
        f.save(f"{OUT}/ttf/{out}.ttf")
        print('\n'.join(log[-12:]))
    open(f"{OUT}/build-log.txt", "w").write('\n'.join(log) + '\n')
