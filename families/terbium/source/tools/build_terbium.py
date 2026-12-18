"""Build Terbium with the verified style records supplied by tools/sans.py."""
import sys, os, json, datetime, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fira_stage1 import build
from respace import *
from fontTools.ttLib import TTFont
import ttfautohint

FIRA, OUT = sys.argv[1:3]
VERSION = "1.002"
DESC = "Terbium is a humanist sans derived from Fira Sans with additional currency signs and keyboard symbols."
WEIGHTS = [("Thin", 100), ("ExtraLight", 200), ("Light", 300), ("Regular", 400), ("Medium", 500),
           ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800), ("Black", 900)]


def styles():
    for wn, w in WEIGHTS:
        for it in (False, True):
            src = f"FiraSans-{'' if wn == 'Regular' and it else wn}{'Italic' if it else ''}.ttf"
            if wn in ("Regular", "Bold"):
                fam = "Terbium"
                st2 = ("Bold " if wn == "Bold" else "") + ("Italic" if it else "") or "Regular"
                st2 = st2.strip() or "Regular"
                typo = st2
            else:
                fam = f"Terbium {wn}"; st2 = "Italic" if it else "Regular"; typo = f"{wn} Italic" if it else wn
            ps = "Terbium-" + (wn if not (wn == "Regular" and it) else "") + ("Italic" if it else "")
            yield src, fam, st2, typo, ps, w, it


def ligatures(font):
    """ligature glyph -> component glyphs, from every GSUB ligature lookup"""
    out = {}
    for lk in font['GSUB'].table.LookupList.Lookup:
        for st in lk.SubTable:
            t = lk.LookupType
            if t == 7: t, st = st.ExtensionLookupType, st.ExtSubTable
            if t == 4:
                for first, ligs in st.ligatures.items():
                    for L in ligs:
                        out.setdefault(L.LigGlyph, [first] + list(L.Component))
    return out


def targets_for(f, ref_widths):
    """glyph -> target width from per-code-point widths; ligatures get the sum of their parts"""
    cmap = f.getBestCmap(); per = {}
    for cp, w in ref_widths.items():
        g = cmap.get(int(cp))
        if g is not None: per.setdefault(g, []).append(w)
    tg = {g: max(set(ws), key=ws.count) for g, ws in per.items()}
    for lig, parts in ligatures(f).items():
        if lig not in tg and all(p in tg for p in parts):
            tg[lig] = sum(tg[p] for p in parts)
    return tg


if __name__ == "__main__":
    for d in ("stage1", "unhinted", "ttf"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
    refs = {(bold, italic): METRICS["Terbium-" + (("Bold" if bold else "") + ("Italic" if italic else "") or "Regular")]
            for bold in (False, True) for italic in (False, True)}
    log = [f"Terbium {VERSION} build, {datetime.date.today()}"]
    ST = list(styles())
    # stage 1 for every style
    for src, fam, st2, typo, ps, w, it in ST:
        f, added = build(os.path.join(FIRA, src), fam, st2, typo, "Terbium", ps, w, DESC, VERSION)
        f.save(f"{OUT}/stage1/{ps}.ttf")
        log.append(f"\n{ps} (from {src})\n  stage 1 added: " + "; ".join(f"{k} {len(v)}" for k, v in added.items()))
        if "not drawn" in added: log.append("  not drawn: " + ", ".join(added["not drawn"]))
    # width ratios per code point from the four styles Trebuchet MS has
    ratio = {}
    for (bold, it), ref in refs.items():
        ps = "Terbium-" + ("Bold" if bold else ("" if it else "Regular")) + ("Italic" if it else "")
        f = TTFont(f"{OUT}/stage1/{ps}.ttf"); cm = f.getBestCmap(); hm = f['hmtx'].metrics
        ratio[(bold, it)] = {cp: w / hm[cm[int(cp)]][0] for cp, w in ref['widths'].items()
                             if int(cp) in cm and hm[cm[int(cp)]][0] > 0 and w > 0}
    # Windows clips anything below usWinDescent. Fira's descenders go deeper than Trebuchet's, so the Windows
    # descent is made deep enough for every ASCII character in every weight, and the Windows ascent is lowered by
    # the same amount: the line height (ascent + descent) stays exactly Trebuchet's.
    deep = 0
    for _, _, _, _, ps, _, _ in ST:
        g1 = TTFont(f"{OUT}/stage1/{ps}.ttf"); gl = g1['glyf']; c1 = g1.getBestCmap()
        for c in range(0x21, 0x7F):
            gg = gl[c1[c]]
            if gg.numberOfContours: gg.recalcBounds(gl); deep = max(deep, -gg.yMin)
    # stage 2
    for src, fam, st2, typo, ps, w, it in ST:
        before = TTFont(f"{OUT}/stage1/{ps}.ttf"); f = TTFont(f"{OUT}/stage1/{ps}.ttf")
        cm = f.getBestCmap(); hm = f['hmtx'].metrics
        if w in (400, 700):
            widths = refs[(w == 700, it)]['widths']; how = "Trebuchet MS's own widths"
        else:
            t = min(1.0, max(0.0, (w - 400) / 300))
            rR, rB = ratio[(False, it)], ratio[(True, it)]
            widths = {}
            for cp in set(rR) | set(rB):
                g = cm.get(int(cp))
                if g is None or hm[g][0] == 0: continue
                r = rR.get(cp, rB.get(cp)) * (1 - t) + rB.get(cp, rR.get(cp)) * t
                widths[cp] = int(round(hm[g][0] * r))
            how = f"Trebuchet MS's width changes carried over in proportion ({'Regular' if t == 0 else 'Bold' if t == 1 else f'{1-t:.2f} Regular + {t:.2f} Bold'})"
        tg = targets_for(f, widths)
        plan = make_plan(f, tg)
        scaled = plan_scaling(f, plan)
        stats = apply_plan(f, plan)
        apply_scaling(f, plan)
        dL, dR = side_changes(before, f)
        kst = rekern_exact(f, dL, dR)
        set_vertical(f, refs[(w >= 600, it)])
        o2 = f['OS/2']; tot = o2.usWinAscent + o2.usWinDescent
        if deep > o2.usWinDescent:
            o2.usWinDescent = deep; o2.usWinAscent = tot - deep
        f['OS/2'].recalcAvgCharWidth(f)
        log.append(f"\n{ps}\n  widths: {how}; {len(tg)} glyphs targeted, {len(plan['newadv'])} widths changed")
        log.append("  scaled (symbols that cannot fit otherwise): " + (', '.join(scaled) or 'none'))
        if plan.get('decomposed'): log.append("  composites made simple first: " + ', '.join(plan['decomposed']))
        log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
        log.append("  line metrics: hhea and typo Trebuchet MS's values; win values with the same total, moved down "
                   "so ASCII descenders are not clipped; USE_TYPO_METRICS off")
        tight = sidebearing_report(before, plan, slack=30)
        log.append(f"  glyphs whose side bearing goes negative by more than 30 units: {len(tight)}: " +
                   ' '.join(g for g, *_ in tight[:150]))
        f.save(f"{OUT}/unhinted/{ps}.ttf")
        data = ttfautohint.ttfautohint(in_file=f"{OUT}/unhinted/{ps}.ttf", windows_compatibility=True,
                                       hint_composites=True, no_info=True)
        with TTFont(io.BytesIO(data), recalcTimestamp=False) as hinted:
            hinted["head"].flags |= 1 << 3
            hinted.save(f"{OUT}/ttf/{ps}.ttf")
