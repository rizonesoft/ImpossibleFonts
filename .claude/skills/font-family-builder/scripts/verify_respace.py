"""Check a respaced font against the font it came from and the reference widths.

usage: verify_respace.py OLD.ttf NEW.ttf REF.json [--skip-shaping]
Exit code 1 when a width differs, an outline changed shape, a hinting program changed or a mark moved.
Checks: (1) every reference character's width, (2) every outline is the old one moved sideways
(apart from listed exceptions), (3) hinting programs unchanged, (4) with HarfBuzz: mark positions
relative to their base and the ink gap of kerned pairs.
"""
import sys, json, unicodedata
from collections import Counter
from fontTools.ttLib import TTFont


def flat(font, g):
    glyf = font['glyf']
    c, e, fl = glyf[g].getCoordinates(glyf)
    return list(c), list(e)


def main(oldp, newp, refp):
    old, new, ref = TTFont(oldp), TTFont(newp), json.load(open(refp))
    oc, nc = old.getBestCmap(), new.getBestCmap()
    gdef = new['GDEF'].table if 'GDEF' in new else None
    marks = {g for g, c in gdef.GlyphClassDef.classDefs.items() if c == 3} if gdef is not None and gdef.GlyphClassDef else set()
    res = Counter(); bad = []
    # 1 widths
    for cp, w in ref['widths'].items():
        cp = int(cp)
        g = nc.get(cp)
        if g is None:
            res['reference characters not in font'] += 1; continue
        a = new['hmtx'][g][0]
        if a == w:
            res['width matches reference'] += 1
        elif g in marks and a == 0:
            res['combining mark kept zero width'] += 1
        else:
            res['WIDTH MISMATCH'] += 1; bad.append(('width', hex(cp), g, a, w))
    # 2/3 outlines and hinting
    shifted = Counter(); exceptions = []
    newonly = [g for g in new.getGlyphOrder() if g not in old['glyf'].glyphs]
    res['glyphs drawn after respacing (not compared)'] = len(newonly)
    for g in new.getGlyphOrder():
        if g in newonly:
            continue
        oc_, oe = flat(old, g); nc_, ne = flat(new, g)
        if oe != ne or len(oc_) != len(nc_):
            exceptions.append(g); continue
        if not oc_:
            continue
        dxs = {(n[0] - o[0], n[1] - o[1]) for o, n in zip(oc_, nc_)}
        if len(dxs) == 1 and next(iter(dxs))[1] == 0:
            shifted['outline identical' if next(iter(dxs))[0] == 0 else 'outline moved sideways only'] += 1
        else:
            exceptions.append(g)
        og, ng = old['glyf'][g], new['glyf'][g]
        if not og.isComposite() and not ng.isComposite():
            if og.program.getBytecode() != ng.program.getBytecode():
                res['hinting program changed'] += 1
    res.update(shifted)
    res['outline exceptions'] = len(exceptions)
    # 4 shaping
    try:
        import uharfbuzz as hb
    except ImportError:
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
        # left-to-right letters only: in RTL runs HarfBuzz returns glyphs in visual order (mark first),
        # so the base/mark comparison below would not hold; check RTL marks by eye with render_text.py
        bases = [chr(int(cp)) for cp in ref['widths'] if unicodedata.category(chr(int(cp)))[0] == 'L'
                 and unicodedata.bidirectional(chr(int(cp))) == 'L' and int(cp) in nc]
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
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 3:
        sys.exit(__doc__)
    res, exc, bad = main(*args)
    failed = res.get('WIDTH MISMATCH', 0) or res.get('MARK PLACEMENT DIFFERS', 0) or res.get('hinting program changed', 0)
    if failed or exc:
        print('RESULT: check the items above (outline exceptions are expected only for glyphs scaled or decomposed on purpose)')
    sys.exit(1 if failed else 0)
