"""Vanadium 1.100: respace Vanadium 1.000 to Verdana's advance widths and line metrics.

usage: python3 build_vanadium_1100.py VANADIUM_1000_TTF_DIR VERDANA_METRICS_DIR OUT_DIR

VERDANA_METRICS_DIR holds VERDANA.json, VERDANAB.json, VERDANAI.json, VERDANAZ.json made by
msmetrics.py from your own copy of Verdana (advance widths per character and line metrics only;
nothing else is read from Verdana, and neither the Verdana files nor the JSON go into the release).
"""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from respace import *
from fontTools.ttLib import TTFont
from fontTools.misc.timeTools import timestampNow

VERSION = "1.100"
STYLES = [  # file, Verdana style whose widths it takes
    ("Vanadium-Regular", "VERDANA"),
    ("Vanadium-Bold", "VERDANAB"),
    ("Vanadium-Oblique", "VERDANAI"),
    ("Vanadium-BoldOblique", "VERDANAZ"),
    ("Vanadium-ExtraLight", "VERDANA"),
    ("VanadiumCondensed-Regular", None),
    ("VanadiumCondensed-Bold", None),
    ("VanadiumCondensed-Oblique", None),
    ("VanadiumCondensed-BoldOblique", None),
]
DESC = ("Vanadium is the Impossible OS humanist sans for documents that ask for Verdana. Its Regular, Bold, "
        "Oblique and Bold Oblique take Verdana's character widths and line spacing, so text keeps its line "
        "breaks. It is a modified version of DejaVu Sans 2.37 (Bitstream Vera licence with DejaVu and Arev "
        "additions) with extra symbols, fraction and figure features, a slashed zero, a clearer I and l (ss01), "
        "and fuller ExtraLight and Oblique styles.")
DESC_COND = ("Vanadium Condensed is the Impossible OS condensed humanist sans, a stand-in for Tahoma. It is a "
             "modified version of DejaVu Sans Condensed 2.37 (Bitstream Vera licence with DejaVu and Arev "
             "additions) with extra symbols and fraction and figure features.")


def set_version(f, condensed):
    nm = f['name']
    for n in nm.names:
        if n.nameID == 3:
            n.string = n.toUnicode().replace('1.000;', VERSION + ';', 1)
        elif n.nameID == 5:
            n.string = 'Version ' + VERSION
        elif n.nameID == 10:
            n.string = DESC_COND if condensed else DESC
    f['head'].fontRevision = float(VERSION)
    f['head'].modified = timestampNow()


def main(src, metrics, out):
    os.makedirs(os.path.join(out, 'ttf'), exist_ok=True)
    log = [f"Vanadium {VERSION} build, {datetime.date.today()}"]
    for name, ref in STYLES:
        f = TTFont(os.path.join(src, name + '.ttf'))
        log.append(f"\n{name}")
        if ref:
            before = TTFont(os.path.join(src, name + '.ttf'))
            refp = os.path.join(metrics, ref + '.json')
            tg, conf, refdata = load_targets(f, refp)
            plan = make_plan(f, tg)
            scaled = plan_scaling(f, plan)
            stats = apply_plan(f, plan)
            apply_scaling(f, plan)
            dL, dR = side_changes(before, f)
            kst = rekern_exact(f, dL, dR)
            set_vertical(f, refdata)
            f['OS/2'].recalcAvgCharWidth(f)
            log.append(f"  widths from {ref}: {len(tg)} glyphs for Verdana's characters, "
                       f"{sum(1 for r in plan['reason'].values() if r == 'target')} targeted, "
                       f"{sum(1 for r in plan['reason'].values() if r.startswith('inherit'))} follow their base or source glyph, "
                       f"{len(plan['newadv'])} widths changed")
            log.append("  combining marks kept at zero width: " + ', '.join(g for g, *_ in plan['skipped']))
            if conf:
                log.append(f"  code points sharing a glyph with different Verdana widths: {conf}")
            log.append("  scaled (symbols that cannot fit otherwise): " + (', '.join(scaled) or 'none'))
            if plan.get('decomposed'):
                log.append("  composites made simple first: " + ', '.join(plan['decomposed']))
            log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
            log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
            v = refdata['vert']
            log.append(f"  line metrics: hhea {v['hhea']}, typo {v['typo']}, win {v['win']}, USE_TYPO_METRICS off")
        else:
            log.append("  unchanged apart from the version (Tahoma stand-in; no Tahoma widths to match)")
        set_version(f, ref is None)
        f.save(os.path.join(out, 'ttf', name + '.ttf'))
    open(os.path.join(out, 'build-log-1.100.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:4])
