"""Barium 1.000: Barlow, Barlow Semi Condensed and Barlow Condensed (SIL OFL 1.1) made into the fifteen Bahnschrift
styles that come with Windows, each with that style's advance widths and Bahnschrift's line spacing.

usage: python3 build_barium.py SOURCE_DIR METRICS_DIR OUT_DIR

SOURCE_DIR: barlow/, barlowsemicondensed/, barlowcondensed/ (static TTFs) and argon/Argon-*.ttf (for currency signs)
METRICS_DIR: BAHN-<style>.json made by msmetrics.py from your own copy of Bahnschrift, one per named style (advance
widths per character and line metrics only; nothing else is read from Bahnschrift, and neither its file nor the
JSON is released).

Bahnschrift is based on DIN 1451. The usual open DIN revival, D-DIN, could not be had in a usable form (the only
copy found is a 231-character web conversion that still carries its reserved names), so Barium starts from Barlow,
an open DIN-like grotesk with the same three widths.
"""
import sys, os, json, statistics, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from geom import drop_hinting, transform_outlines, glyph_bounds, stroke_estimate
from wgl4 import borrow
from additions import Adder, barium_extras
from common import respace, vertical, set_names, stat, finish, precondense, VERSION
from respace import load_targets

# style, weight class, and per width: (Barlow static, stroke factor). The Barlow weight and the factor that thins or
# thickens its strokes were picked by setting each style beside Bahnschrift in side-by-side renders.
WEIGHTS = [('Light', 300, {'': ('Regular', 0.98), 'SemiCondensed': ('Regular', 0.97), 'Condensed': ('Regular', 0.96)}),
           ('SemiLight', 350, {'': ('Regular', 1.14), 'SemiCondensed': ('Regular', 1.12), 'Condensed': ('Regular', 1.09)}),
           ('Regular', 400, {'': ('Medium', 0.98), 'SemiCondensed': ('Medium', 0.97), 'Condensed': ('Medium', 0.94)}),
           ('SemiBold', 600, {'': ('SemiBold', 0.97), 'SemiCondensed': ('SemiBold', 0.92), 'Condensed': ('Medium', 1.05)}),
           ('Bold', 700, {'': ('Bold', 0.92), 'SemiCondensed': ('SemiBold', 1.02), 'Condensed': ('SemiBold', 0.97)})]
WIDTHS = [('', 'barlow', 'Barlow', 5, 100), ('SemiCondensed', 'barlowsemicondensed', 'BarlowSemiCondensed', 4, 87.5),
          ('Condensed', 'barlowcondensed', 'BarlowCondensed', 3, 75)]
CURRENCY = [0x20A0, 0x20A1, 0x20A2, 0x20A4, 0x20A5, 0x20A6, 0x20A7, 0x20A8, 0x20A9, 0x20AA, 0x20AB, 0x20AD, 0x20AE,
            0x20AF, 0x20B0, 0x20B1, 0x20B2, 0x20B3, 0x20B4, 0x20B5, 0x20B6, 0x20B7, 0x20B8, 0x20B9, 0x20BB, 0x20BC,
            0x20BE, 0x20BF]
COPYRIGHT = ("Copyright 2017 The Barlow Project Authors (https://github.com/jpt/barlow). Currency signs from Argon: "
             "Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo). Modifications (c) 2026 "
             "Rizonetech / Impossible OS.")
DESC = ("Barium is the Impossible OS DIN-style sans serif for documents that ask for Bahnschrift. Each of its fifteen "
        "styles has the advance widths of the Bahnschrift style of the same name and Bahnschrift's line spacing, so "
        "text keeps its line breaks. It is a modified version of Barlow (SIL Open Font License 1.1) with more "
        "currency signs and a few letters added.")
DESIGNER = 'Jeremy Tribby (Barlow); Impossible OS modifications'
MAKER = 'Rizonetech / Impossible OS (modifications); original by Jeremy Tribby'


def names(wname, wid):
    """Bahnschrift-style names: (legacy family, legacy style, typographic style, ps suffix, bold link)"""
    if wname == 'Bold':
        lfam = 'Barium' + (f' {wid}' if wid else ''); lsty = 'Bold'; bold = True
    elif wname == 'Regular':
        lfam = 'Barium' + (f' {wid}' if wid else ''); lsty = 'Regular'; bold = False
    else:
        lfam = f'Barium {wname}' + (f' {wid}' if wid else ''); lsty = 'Regular'; bold = False
    tsty = ' '.join(x for x in (wname if wname != 'Regular' or not wid else '', wid) if x) or 'Regular'
    ps = 'Barium-' + (wname if wname != 'Regular' or not wid else '') + wid
    return lfam, lsty, tsty, ps, bold


def main(src, metrics, out):
    log = [f"Barium {VERSION} build, {datetime.date.today()}"]
    argon = {n: TTFont(os.path.join(src, 'argon', f'Argon-{n}.ttf')) for n in ('Regular', 'Medium', 'SemiBold', 'Bold')}
    for wid, folder, prefix, wdc, wdv in WIDTHS:
        for wname, wc, pick in WEIGHTS:
            bw, fac = pick[wid]
            lfam, lsty, tsty, ps, bold = names(wname, wid)
            ref = os.path.join(metrics, 'BAHN-' + (wname if wname != 'Regular' or not wid else '') + wid + '.json')
            log.append(f"\nBarium {tsty} (from {prefix}-{bw}, for Bahnschrift {wname} {wid})".rstrip(" )") + ")")
            f = TTFont(os.path.join(src, folder, f'{prefix}-{bw}.ttf'))
            drop_hinting(f); scale_upem(f, 2048)
            if 'STAT' in f: del f['STAT']
            stem = stroke_estimate(f, 'l')
            if abs(fac - 1) > 0.005:
                d = stem * (fac - 1)
                transform_outlines(f, 1.0, 1.0, d, d * 0.75)
                log.append(f"  strokes {'thickened' if d > 0 else 'thinned'} by {abs(d):.0f} units (x{fac})")
                stem = stroke_estimate(f, 'l')
            if metrics != '-':
                tg, _, R = load_targets(f, ref)
                cm = f.getBestCmap(); hm = f['hmtx']
                rat = statistics.median(tg[cm[c]] / hm[cm[c]][0] for c in list(range(0x41, 0x5B)) + list(range(0x61, 0x7B)))
                if rat < 0.98:
                    sx = max(0.85, rat)
                    transform_outlines(f, sx, 1.0, stem * (1 - sx), 0)
                    log.append(f"  narrowed to {sx:.3f} (median letter width ratio {rat:.3f}), vertical strokes "
                               f"thickened by {stem * (1 - sx):.0f} units to keep their weight")
            barium_extras(f, log)
            ar = argon['Regular'] if stem < 150 else argon['Medium'] if stem < 200 else argon['SemiBold'] if stem < 260 else argon['Bold']
            sc = glyph_bounds(f, 'H')[3] / glyph_bounds(ar, 'H')[3]
            emb = round(stroke_estimate(f, 'l') - stroke_estimate(ar, 'l') * sc)
            borrow(f, ar, CURRENCY, sc, embolden=max(0, emb), log=log, label=f"Argon 1.100 ({ar['name'].getDebugName(2) if ar['name'].getDebugName(17) is None else ar['name'].getDebugName(17)})")
            if metrics != '-':
                precondense(f, ref, stroke_estimate(f, 'l'), log)
                respace(f, ref, log)
                vertical(f, R, log)
            set_names(f, legacy_family=lfam, legacy_style=lsty, typo_family='Barium', typo_style=tsty, ps=ps,
                      weight=wc, width=wdc, italic=False, copyright=COPYRIGHT, description=DESC, designer=DESIGNER,
                      manufacturer=MAKER, bold_flag=bold, full=lfam if lsty == 'Regular' else f'{lfam} {lsty}')
            stat(f, [('wght', 'Weight', wc, wname, wname == 'Regular'),
                     ('wdth', 'Width', wdv, wid or 'Normal', not wid)])
            finish(f, out, ps, log)
    open(os.path.join(out, 'build-log.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:4])
