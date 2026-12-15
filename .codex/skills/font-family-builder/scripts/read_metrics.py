"""Read ONLY advance widths (per code point) and vertical metrics from a reference font.

usage: read_metrics.py REFERENCE_FONT [REFERENCE_FONT ...] --out DIR
Writes DIR/<FILE-STEM-UPPERCASE>.json for each font, e.g. ARIAL.json, ARIALBD.json.

This is the ONLY script that may open a proprietary reference font (a licensed copy on the build
machine). It reads numbers, never outlines, kerning, hinting or names beyond the full name.
The JSON files are private working data: keep them out of every release, zip, repo and report,
and delete them when the family is finished. Reports that ship should give counts and glyph names
only (see check_metrics.py).
"""
import sys, os, json, argparse
from fontTools.ttLib import TTFont


def read(path):
    f = TTFont(path, lazy=True, fontNumber=0)
    cmap = f.getBestCmap() or {}
    hm = f['hmtx'].metrics
    os2 = f['OS/2']; hh = f['hhea']
    return {
        "upm": f['head'].unitsPerEm,
        "widths": {str(cp): hm[g][0] for cp, g in cmap.items()},
        "vert": {"hhea": [hh.ascent, hh.descent, hh.lineGap],
                 "typo": [os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap],
                 "win": [os2.usWinAscent, os2.usWinDescent],
                 "xh": getattr(os2, 'sxHeight', None), "cap": getattr(os2, 'sCapHeight', None),
                 "useTypoMetrics": bool(os2.fsSelection & (1 << 7)),
                 "italicAngle": f['post'].italicAngle, "weight": os2.usWeightClass, "width": os2.usWidthClass,
                 "fsSel": os2.fsSelection, "macStyle": f['head'].macStyle,
                 "underline": [f['post'].underlinePosition, f['post'].underlineThickness]},
        "name": f['name'].getDebugName(4), "version": f['name'].getDebugName(5),
        "symbol_cmap": any(t.platformID == 3 and t.platEncID == 0 for t in f['cmap'].tables),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('fonts', nargs='+'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for p in a.fonts:
        d = read(p)
        stem = os.path.splitext(os.path.basename(p))[0].upper()
        q = os.path.join(a.out, stem + '.json')
        json.dump(d, open(q, 'w'))
        print(f"{p}: {d['name']} {d['version']} upm {d['upm']}, {len(d['widths'])} code points -> {q}")
    print('Reminder: these JSON files are private working data. Never ship them; delete them when done.')


if __name__ == '__main__':
    main()
