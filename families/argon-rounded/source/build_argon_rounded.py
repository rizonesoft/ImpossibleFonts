"""Argon Rounded 1.000: Argon 1.100 (Impossible OS, from Arimo, SIL OFL 1.1) with rounded corners and stroke ends.

usage: python3 build_argon_rounded.py ARGON_DIR METRICS_DIR OUT_DIR

ARGON_DIR: Argon-{Regular,Medium,SemiBold,Bold}.ttf 1.100 (in source/argon)
METRICS_DIR: ARLRDBD.json made by msmetrics.py from your own copy of Arial Rounded MT Bold (advance widths per
character and line metrics only; nothing else is read from it, and neither its file nor the JSON is released).
Without METRICS_DIR (pass -) the fonts keep Argon's widths and line spacing.
"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from geom import drop_hinting, stem_width
from rounding import round_font
from common import respace, vertical, set_names, stat, finish, VERSION

STYLES = [  # file, legacy family, legacy style, typographic style, weight
    ('Regular', 'Argon Rounded', 'Regular', 'Regular', 400),
    ('Medium', 'Argon Rounded Medium', 'Regular', 'Medium', 500),
    ('SemiBold', 'Argon Rounded SemiBold', 'Regular', 'SemiBold', 600),
    ('Bold', 'Argon Rounded Bold', 'Regular', 'Bold', 700),
]
COPYRIGHT = ("Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo). Modifications (c) 2026 "
             "Rizonetech / Impossible OS.")
DESC = ("Argon Rounded is the Impossible OS rounded sans serif for documents that ask for Arial Rounded MT Bold. It is "
        "Argon (a modified Arimo, SIL Open Font License 1.1) with rounded corners and stroke ends, in four weights. "
        "Argon Rounded Bold has Arial Rounded MT Bold's advance widths for every character the two share, and the "
        "family uses Arial Rounded MT Bold's line spacing.")


def main(src, metrics, out):
    log = [f"Argon Rounded {VERSION} build, {datetime.date.today()}"]
    for fn, lfam, lsty, tsty, wt in STYLES:
        f = TTFont(os.path.join(src, f'Argon-{fn}.ttf'))
        drop_hinting(f)
        for t in ('STAT',):
            if t in f: del f[t]
        log.append(f"\nArgon Rounded {tsty} (from Argon {fn} 1.100)")
        stem = stem_width(f, 'l')
        r = round(stem * 0.5)
        done, corners = round_font(f, r, r_concave=max(10, round(stem * 0.06)))
        log.append(f"  stem of l {stem}: outer corners rounded with radius up to {r}, inner corners up to "
                   f"{max(10, round(stem * 0.06))}; {corners} corners in {done} glyphs")
        if metrics != '-':
            ref = os.path.join(metrics, 'ARLRDBD.json')
            if fn == 'Bold':
                plan, R = respace(f, ref, log, keep=('pi',))
                log.append("  advance widths: Arial Rounded MT Bold's for every character it has")
            else:
                from respace import load_targets
                R = load_targets(f, ref)[2]
                log.append("  advance widths: Argon's (Arial's at Regular and Bold, Argon's own between)")
            vertical(f, R, log)
        ps = f'ArgonRounded-{fn}'
        set_names(f, legacy_family=lfam, legacy_style=lsty, typo_family='Argon Rounded', typo_style=tsty, ps=ps,
                  weight=wt, italic=False, copyright=COPYRIGHT, description=DESC, bold_flag=False,
                  designer='Steve Matteson (Arimo); rounded by Impossible OS',
                  manufacturer='Rizonetech / Impossible OS (modifications); original by Steve Matteson')
        if fn == 'Regular':
            pass
        stat(f, [('wght', 'Weight', wt, tsty, wt == 400)])
        finish(f, out, ps, log)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'build-log.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:4])
