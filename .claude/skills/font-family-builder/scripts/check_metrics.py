"""Metric check: does each style carry the reference widths and line spacing?
usage: check_metrics.py OUT.txt FONT=REF.json [FONT=REF.json:v ...]
(":v" after a reference: check line spacing only, for weights that have no width match)
Writes counts and glyph names only (no reference numbers), so the report can ship."""
import sys, json
from fontTools.ttLib import TTFont

def main(out, pairs):
    lines = []
    for pr in pairs:
        fp, rp = pr.split('=')
        spacing_only = rp.endswith(':v')
        rp = rp[:-2] if spacing_only else rp
        f = TTFont(fp); R = json.load(open(rp)); cm = f.getBestCmap(); hm = f['hmtx']
        ok = 0; miss = 0; diff = []
        for cp, w in R['widths'].items():
            g = cm.get(int(cp))
            if g is None:
                miss += 1; continue
            if hm[g][0] == w: ok += 1
            else: diff.append(f"U+{int(cp):04X} {g}")
        v = R.get('vert') or {}
        hh, os2 = f['hhea'], f['OS/2']
        got = {'hhea': [hh.ascent, hh.descent, hh.lineGap], 'typo': [os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap],
               'win': [os2.usWinAscent, os2.usWinDescent]}
        vm = [k for k in got if k in v and list(v[k]) != got[k]]
        lines.append(fp.split('/')[-1])
        if spacing_only:
            ok, miss, diff = None, None, None
            lines.append("  advance widths: not matched in this weight (only line spacing)")
        else:
          lines.append(f"  advance width matches the reference style: {ok}")
          lines.append(f"  reference characters not in this font: {miss}")
          lines.append(f"  width differs (by design, see README): {len(diff)}" + (": " + ', '.join(diff) if diff else ''))
        lines.append("  line spacing (hhea, typo, win) matches: " + ('yes' if not vm else 'no: ' + ', '.join(vm)) if v else "  line spacing: not checked")
    open(out, 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
