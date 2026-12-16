"""Rebuild Vanadium from the first-stage fonts and verified in-memory measurements."""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from respace import *
from fontTools.ttLib import TTFont
from fontTools.misc.timeTools import timestampNow

VERSION = "1.101"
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
DESC = "Vanadium is the Impossible OS humanist sans with a slashed zero, additional symbols and alternate figures."
DESC_COND = "Vanadium Condensed is the compact humanist sans with additional symbols and fraction features."


def set_version(f, condensed):
    nm = f['name']
    for name_id in (8, 11, 14):
        nm.removeNames(nameID=name_id)
    nm.setName("Rizonetech / Impossible OS", 8, 3, 1, 0x409)
    nm.setName("https://rizonetech.com", 11, 3, 1, 0x409)
    for n in nm.names:
        if n.nameID == 3:
            n.string = f"{VERSION};RZNT;{nm.getDebugName(6)}"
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
            refp = metrics[name]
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
                log.append(f"  code points sharing a glyph with different Verdana widths: {len(conf)}")
            log.append("  scaled (symbols that cannot fit otherwise): " + (', '.join(scaled) or 'none'))
            if plan.get('decomposed'):
                log.append("  composites made simple first: " + ', '.join(plan['decomposed']))
            log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
            log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
            log.append("  Applied reference line metrics")
        else:
            log.append("  unchanged apart from the version (Tahoma stand-in; no Tahoma widths to match)")
        set_version(f, ref is None)
        f.save(os.path.join(out, 'ttf', name + '.ttf'))


if __name__ == '__main__':
    main(sys.argv[1], METRICS, sys.argv[2])
