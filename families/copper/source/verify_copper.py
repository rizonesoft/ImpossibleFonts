"""Check Copper against Comic Sans MS's advance widths and line spacing.
usage: python3 verify_copper.py <ref_dir> <ttf_dir>   (ref_dir holds the msmetrics.py JSON files; never shipped)
Prints a report: per style, how many of Comic Sans MS's characters Copper has, how many have the same
advance width, and every character that differs (with Copper's width and the difference in percent)."""
import sys, os, json, unicodedata
from fontTools.ttLib import TTFont

PAIRS = [('Regular', 'COMIC'), ('Italic', 'COMICI'), ('Bold', 'COMICBD'), ('BoldItalic', 'COMICZ'),
         ('Light', 'COMIC'), ('LightItalic', 'COMICI')]   # Comic Sans MS has no Light: compared with its Regular and Italic
refdir, ttfdir = sys.argv[1], sys.argv[2]
out = []
for style, ref in PAIRS:
    R = json.load(open(os.path.join(refdir, ref + '.json')))
    f = TTFont(os.path.join(ttfdir, f'Copper-{style}.ttf'))
    cm = f.getBestCmap(); hm = f['hmtx']
    have = same = 0; diff = []
    for cp, w in sorted(R['widths'].items(), key=lambda kv: int(kv[0])):
        cp = int(cp)
        if cp not in cm:
            continue
        have += 1
        a = hm[cm[cp]][0]
        if a == w:
            same += 1
        else:
            diff.append((cp, a, round(100.0 * (w - a) / a)))
    v = R['vert']; o = f['OS/2']; hh = f['hhea']
    vert_ok = ([hh.ascent, hh.descent, hh.lineGap] == v['hhea'] and
               [o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap] == v['typo'] and
               [o.usWinAscent, o.usWinDescent] == v['win'] and not (o.fsSelection & 0x80))
    out.append(f"## Copper {style}")
    out.append(f"- Comic Sans MS characters that Copper also has: {have}")
    out.append(f"- same advance width: {same} ({100.0 * same / have:.1f} %)")
    out.append(f"- line spacing (hhea, typo, win, USE_TYPO_METRICS): {'identical' if vert_ok else 'DIFFERENT'}")
    out.append(f"- different width: {len(diff)}")
    out.append("  " + ' '.join(f"{chr(cp)} U+{cp:04X} ({p:+d} %)" if unicodedata.category(chr(cp))[0] != 'Z'
                               else f"U+{cp:04X} ({p:+d} %)" for cp, a, p in diff))
    out.append('')
print('\n'.join(out))
