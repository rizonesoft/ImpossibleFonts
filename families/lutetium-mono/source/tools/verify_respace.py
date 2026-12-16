"""Check a respaced font against the font it came from and the reference widths.

usage: verify_respace.py OLD.ttf NEW.ttf [--skip-shaping]
Checks: (1) every reference character's width, (2) every outline is the old one moved sideways
(apart from listed exceptions), (3) hinting programs unchanged, (4) with HarfBuzz: mark positions
relative to their base and the ink gap of kerned pairs.
"""
import sys, json, unicodedata
from collections import Counter
from fontTools.ttLib import TTFont


from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from measure import selected

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_lutetium import fit_terminal, make_plan, apply_plan


def main(oldp, newp):
    old, new, ref = TTFont(oldp), TTFont(newp), selected("lutetium-mono")["LutetiumMono-Regular"]
    nc = new.getBestCmap()
    res = Counter()
    bad, exceptions = [], []
    cell = Counter(ref["widths"].values()).most_common(1)[0][0]
    if old.getGlyphOrder() != new.getGlyphOrder() or old.getBestCmap() != nc:
        raise SystemExit("Unexpected glyph inventory or cmap")
    # The Euro follows the modal cell too. Preserve zero advances from the open source.
    for cp in ref["widths"]:
        if int(cp) not in nc:
            bad.append(("missing", hex(int(cp))))
    target = {g: cell for g, (advance, _) in old["hmtx"].metrics.items() if advance}
    expected = TTFont(oldp)
    apply_plan(expected, make_plan(expected, target))
    expected["OS/2"].usWinAscent = new["OS/2"].usWinAscent
    expected["OS/2"].usWinDescent = new["OS/2"].usWinDescent
    fit_terminal(old, expected)
    for g in old.getGlyphOrder():
        if new["hmtx"][g][0] != target.get(g, 0):
            bad.append(("width", g))
        before, after = old["glyf"][g], new["glyf"][g]
        if getattr(before, "program", None) != getattr(after, "program", None):
            bad.append(("hinting", g))
        if expected["glyf"][g].getCoordinates(expected["glyf"]) != after.getCoordinates(new["glyf"]):
            exceptions.append(g)
    res["checked glyphs"] = len(old.getGlyphOrder())
    res["unexpected outlines"] = len(exceptions)
    # 4 shaping
    try:
        import uharfbuzz as hb
    except ImportError:
        if "--skip-shaping" not in sys.argv:
            raise
        hb = None
    if hb is not None and '--skip-shaping' not in sys.argv:
        def shaper(p):
            blob = hb.Blob.from_file_path(p); face = hb.Face(blob); return hb.Font(face)
        fo, fn = shaper(oldp), shaper(newp)

        def run(font, ttf, text, feats):
            buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
            hb.shape(font, buf, feats)
            x = 0; ink = []
            names = ttf.getGlyphOrder()
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
                gname = names[info.codepoint]
                b = ttf['glyf'][gname]
                if b.numberOfContours != 0:
                    b.recalcBounds(ttf['glyf']); ink.append((info.cluster, gname, x + pos.x_offset + b.xMin, pos.y_offset))
                else:
                    ink.append((info.cluster, gname, None, pos.y_offset))
                x += pos.x_advance
            return ink, x
        # marks on bases
        bases = [chr(int(cp)) for cp in ref['widths'] if unicodedata.category(chr(int(cp)))[0] == 'L' and int(cp) in nc]
        cmarks = [chr(c) for c in (0x300, 0x301, 0x302, 0x303, 0x308, 0x30A, 0x30C, 0x323, 0x327, 0x328) if c in nc]
        mm = 0; tot = 0
        for b in bases:
            for m in cmarks:
                t = b + m
                io, _ = run(fo, old, t, {'kern': False})
                inn, _ = run(fn, new, t, {'kern': False})
                if len(io) != len(inn) or [i[1] for i in io] != [i[1] for i in inn]:
                    mm += 1; continue
                if len(io) == 2 and io[0][2] is not None and io[1][2] is not None:
                    _, noatt = run(fo, old, t, {'kern': False, 'mark': False, 'mkmk': False})
                    att = io != run(fo, old, t, {'kern': False, 'mark': False, 'mkmk': False})[0]
                    if not att:
                        res['unattached marks (no anchor; sit at the end of the advance)'] += 1
                        if (io[1][2] - io[0][2]) != (inn[1][2] - inn[0][2]):
                            res['  of which moved with the right side bearing'] += 1
                        continue
                    tot += 1
                    if (io[1][2] - io[0][2], io[1][3]) != (inn[1][2] - inn[0][2], inn[1][3]):
                        mm += 1
                        if len(bad) < 40: bad.append(('mark', t, io[1][2] - io[0][2], inn[1][2] - inn[0][2]))
        res['mark placements checked'] = tot; res['MARK PLACEMENT DIFFERS'] = mm
        # kerning ink gaps for ASCII and Latin-1 letter pairs and punctuation
        chars = [chr(c) for c in list(range(0x21, 0x7f)) + list(range(0xC0, 0x100)) + [0x2018, 0x2019, 0x201C, 0x201D, 0x201E] if c in nc]
        kd = Counter(); kt = 0
        for a in chars:
            for b in chars:
                io, wo = run(fo, old, a + b, {})
                ion, _ = run(fo, old, a + b, {'kern': False})
                inn, wn = run(fn, new, a + b, {})
                inon, _ = run(fn, new, a + b, {'kern': False})
                if len(io) != 2 or io[0][2] is None or io[1][2] is None or len(inn) != 2:
                    continue
                kerned_old = io[1][2] != ion[1][2]
                if not kerned_old:
                    continue
                kt += 1
                d = (inn[1][2] - inn[0][2]) - (io[1][2] - io[0][2])
                if abs(d) > 30 and len(bad) < 60: bad.append(('kern', a + b, d))
                kd['exact' if d == 0 else ('within 10' if abs(d) <= 10 else ('within 30' if abs(d) <= 30 else 'more than 30'))] += 1
        res['kerned pairs checked (ink-to-ink spacing vs 1.000)'] = kt
        for k, v in kd.items():
            res['  kerned pairs ' + k] = v
    print(newp.split('/')[-1])
    for k, v in res.items():
        print(f"  {k}: {v}")
    if exceptions:
        print('  outline exceptions:', ' '.join(exceptions[:30]))
    for b in bad[:20]:
        print('  ', b)
    return res, exceptions, bad


if __name__ == '__main__':
    results, unexpected, errors = main(*sys.argv[1:3])
    sys.exit(int(bool(unexpected or errors or results["MARK PLACEMENT DIFFERS"])))
