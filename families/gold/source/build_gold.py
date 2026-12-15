"""Gold 1.000: EB Garamond 1.003 (SIL OFL 1.1) renamed and extended for Impossible OS, with Garamond's line spacing.

usage: python3 build_gold.py EBGARAMOND_DIR OUT_DIR

EBGARAMOND_DIR: EBGaramond[wght].ttf and EBGaramond-Italic[wght].ttf from Google Fonts (version 1.003).
Widths are EB Garamond's own: matching Monotype Garamond's widths would change the shape of the letters' spacing
too much (see docs/README.md). Only Garamond's line spacing figures are used, written in below as numbers.
Writes OUT/variable, OUT/unhinted (statics), OUT/ttf (statics hinted with ttfautohint) and OUT/build-log.txt.
"""
import sys, os, io, math, datetime
import ttfautohint
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.otlLib.builder import buildStatTable
from fontTools.misc.timeTools import timestampNow

VERSION = "1.000"
UPM = 1000
# Monotype Garamond 2.40 line metrics at 2048 units: hhea 1765/-539/0, win 1765/539, line = 1.125 em
LINE_ASC, LINE_DESC = round(1765 * UPM / 2048), -round(539 * UPM / 2048)   # 862, -263
# Windows clipping box: tall enough for Windows-1252 and Latin Extended-A at every weight (measured: 886 / -317)
WIN_ASC, WIN_DESC = 890, 320
WEIGHTS = [(400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')]
COPYRIGHT = ("Copyright 2017 The EB Garamond Project Authors (https://github.com/octaviopardo/EBGaramond12). "
             "Modifications (c) 2026 Rizonetech / Impossible OS.")
DESC = ("Gold is the Impossible OS old-style serif for documents that ask for Garamond. It is a modified version of "
        "EB Garamond 1.003 (SIL OFL 1.1) with Garamond's line spacing, fuller italic character coverage, a few added "
        "characters, hinted static styles and the classic Regular, Italic, Bold and Bold Italic style links. "
        "Its character widths are EB Garamond's own, not Garamond's.")
LIC = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a "
       "FAQ at: https://openfontlicense.org")
# italic: characters the roman has that the italic lacks, given the italic's own glyph for them
ITALIC_EXTRA = {0x1D00: 'a.sc', 0x1D04: 'c.sc', 0x1D05: 'd.sc', 0x1D0A: 'j.sc', 0x1D0B: 'k.sc', 0x1D0F: 'o.sc',
                0x1D18: 'p.sc', 0x1D1C: 'u.sc', 0x1D20: 'v.sc', 0x1D21: 'w.sc', 0x1D22: 'z.sc', 0x0299: 'b.sc',
                0x029C: 'h.sc', 0x2027: 'periodcentered'}


def norm_hvar_delta(f, g):
    vs = f['HVAR'].table.VarStore
    assert f['HVAR'].table.AdvWidthMap is None
    return vs.VarData[0].Item[f.getGlyphID(g)][0]


def point_deltas(f, g):
    v = f['gvar'].variations.get(g, [])
    assert len(v) <= 1
    return v[0].coordinates if v else None


def add_composite(f, name, comps, cp, adv_from):
    """comps: list of (glyph, transform 2x2 or None, (x0,y0) at wght 400, (x1,y1) at wght 800)"""
    glyf, hm = f['glyf'], f['hmtx']
    gl = Glyph(); gl.numberOfContours = -1; gl.components = []
    for src, tr, p0, p1 in comps:
        c = GlyphComponent(); c.glyphName = src; c.x, c.y = p0; c.flags = 0x4   # ROUND_XY_TO_GRID
        if tr is not None:
            c.transform = tr
        gl.components.append(c)
    order = f.getGlyphOrder() + [name]
    f.setGlyphOrder(order); glyf.glyphOrder = order
    glyf.glyphs[name] = gl
    gl.recalcBounds(glyf)
    hm.metrics[name] = (hm[adv_from][0], gl.xMin)
    advd = norm_hvar_delta(f, adv_from)
    coords = [(p1[0] - p0[0], p1[1] - p0[1]) for _, _, p0, p1 in comps] + [(0, 0), (advd, 0), (0, 0), (0, 0)]
    f['gvar'].variations[name] = [TupleVariation({'wght': (0.0, 1.0, 1.0)}, coords)]
    vd = f['HVAR'].table.VarStore.VarData[0]
    vd.Item.append([advd]); vd.ItemCount = len(vd.Item)
    if f['GDEF'].table.GlyphClassDef:
        f['GDEF'].table.GlyphClassDef.classDefs[name] = 1
    for t in f['cmap'].tables:
        if t.isUnicode():
            t.cmap[cp] = name
    return name


def glyph_points(f, g, loc):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs = f.getGlyphSet(location={'wght': loc})
    from fontTools.pens.boundsPen import BoundsPen
    pts = []
    p = DecomposingRecordingPen(gs); gs[g].draw(p)
    for op, args in p.value:
        pts += list(args)
    return pts


def add_outline_glyph(f, name, draw, cp, adv_from):
    """Add a simple (outline) glyph to the variable font. draw(pen, loc) draws it at wght loc;
    the point deltas are taken as the difference between wght 800 and wght 400, which the
    font's single variation region reproduces exactly."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    glyf, hm = f['glyf'], f['hmtx']
    gs = {}
    for loc in (400, 800):
        pen = TTGlyphPen(None)
        draw(pen, loc)
        gs[loc] = pen.glyph()
    g0, g1 = gs[400], gs[800]
    c0, c1 = g0.coordinates, g1.coordinates
    assert len(c0) == len(c1) and list(g0.endPtsOfContours) == list(g1.endPtsOfContours)
    order = f.getGlyphOrder() + [name]
    f.setGlyphOrder(order); glyf.glyphOrder = order
    glyf.glyphs[name] = g0
    g0.recalcBounds(glyf)
    hm.metrics[name] = (hm[adv_from][0], g0.xMin)
    advd = norm_hvar_delta(f, adv_from)
    coords = [(round(b[0] - a[0]), round(b[1] - a[1])) for a, b in zip(c0, c1)] + [(0, 0), (advd, 0), (0, 0), (0, 0)]
    f['gvar'].variations[name] = [TupleVariation({'wght': (0.0, 1.0, 1.0)}, coords)]
    vd = f['HVAR'].table.VarStore.VarData[0]
    vd.Item.append([advd]); vd.ItemCount = len(vd.Item)
    if f['GDEF'].table.GlyphClassDef:
        f['GDEF'].table.GlyphClassDef.classDefs[name] = 1
    for t in f['cmap'].tables:
        if t.isUnicode():
            t.cmap[cp] = name
    return name


def quotereversed(f, italic):
    """U+201B: the right single quote mirrored, drawn as its own outline (a flipped component
    hints badly and reverses the contour direction); in the italic it is sheared back so it
    keeps the italic slant"""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    from fontTools.pens.boundsPen import BoundsPen
    q = f.getBestCmap()[0x2019]
    k = 2 * math.tan(math.radians(12.0)) if italic else 0.0

    def draw(pen, loc):
        gset = f.getGlyphSet(location={'wght': loc})
        rec = DecomposingRecordingPen(gset); gset[q].draw(rec)
        bp = BoundsPen(gset); gset[q].draw(bp); xmin = bp.bounds[0]
        tb = BoundsPen(None); rec.replay(TransformPen(tb, (-1, 0, k, 1, 0, 0)))
        dx = xmin - tb.bounds[0]
        rec.replay(TransformPen(ReverseContourPen(pen), (-1, 0, k, 1, dx, 0)))
    return add_outline_glyph(f, 'quotereversed', draw, 0x201B, q)


def underscoredbl(f):
    u = f.getBestCmap()[0x5F]
    return add_composite(f, 'underscoredbl', [(u, None, (0, -108), (0, -108)), (u, None, (0, 0), (0, 0))], 0x2017, u)


def rename(f, style_is_italic):
    nm = f['name']
    for n in list(nm.names):
        s = n.toUnicode()
        if n.nameID == 0:
            n.string = COPYRIGHT
        elif n.nameID in (8,):
            n.string = 'Rizonetech / Impossible OS (modifications); Georg Duffner (original EB Garamond design)'
        elif n.nameID == 9:
            n.string = 'Georg Duffner and Octavio Pardo (EB Garamond); Impossible OS modifications'
        elif n.nameID in (11, 12):
            n.string = 'https://rizonetech.com' if n.nameID == 11 else 'https://github.com/octaviopardo/EBGaramond12'
        elif n.nameID == 13:
            n.string = LIC
        elif n.nameID == 3:
            n.string = f"{VERSION};RZNT;" + s.split(';')[-1].replace('EBGaramond', 'Gold')
        elif n.nameID == 5:
            n.string = f"Version {VERSION}"
        else:
            n.string = s.replace('EB Garamond', 'Gold').replace('EBGaramond', 'Gold')
    nm.setName(DESC, 10, 3, 1, 0x409)
    os2 = f['OS/2']
    os2.achVendID = 'RZNT'; os2.fsType = 0
    f['head'].fontRevision = float(VERSION)
    f['head'].created = f['head'].modified = timestampNow()


def set_vertical(f):
    hh, os2 = f['hhea'], f['OS/2']
    hh.ascent, hh.descent, hh.lineGap = LINE_ASC, LINE_DESC, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = LINE_ASC, LINE_DESC, 0
    os2.usWinAscent, os2.usWinDescent = WIN_ASC, WIN_DESC
    os2.fsSelection |= 1 << 7   # USE_TYPO_METRICS stays on
    if 'MVAR' in f:
        recs = [r for r in f['MVAR'].table.ValueRecord if r.ValueTag not in ('hasc', 'hdsc', 'hlgp', 'hcla', 'hcld')]
        f['MVAR'].table.ValueRecord = recs; f['MVAR'].table.ValueRecordCount = len(recs)


def static_names(s, fam_style, italic, weight):
    """RIBBI linking: Regular/Italic/Bold/Bold Italic in family Gold; other weights in family 'Gold <Weight>'"""
    wname = dict(WEIGHTS)[weight]
    ribbi = weight in (400, 700)
    fam = 'Gold' if ribbi else f'Gold {wname}'
    sub = ('Bold' if weight == 700 else 'Regular') if ribbi else 'Regular'
    if italic:
        sub = 'Italic' if sub == 'Regular' else 'Bold Italic'
    typo_sub = (wname if not (weight == 400 and italic) else '') + (' Italic' if italic else '')
    typo_sub = typo_sub.strip() or 'Regular'
    if weight == 400 and not italic:
        typo_sub = 'Regular'
    ps = 'Gold-' + (wname if weight != 400 or not italic else '') + ('Italic' if italic else '')
    nm = s['name']
    keep = {0, 5, 8, 9, 10, 11, 12, 13, 14}
    nm.names = [n for n in nm.names if n.nameID in keep]
    full = 'Gold ' + typo_sub
    for i, v in {1: fam, 2: sub, 3: f"{VERSION};RZNT;{ps}", 4: full, 6: ps}.items():
        nm.setName(v, i, 3, 1, 0x409)
    if not ribbi:
        nm.setName('Gold', 16, 3, 1, 0x409); nm.setName(typo_sub, 17, 3, 1, 0x409)
    os2 = s['OS/2']
    os2.usWeightClass = weight
    sel = os2.fsSelection & ~(1 | 32 | 64)
    bold = weight == 700
    sel |= (1 if italic else 0) | (32 if bold else 0) | (64 if (not italic and not bold) else 0)
    os2.fsSelection = sel
    s['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    return ps


def main(src, out):
    log = [f"Gold {VERSION} build, {datetime.date.today()}"]
    for fn, italic in (('EBGaramond[wght].ttf', False), ('EBGaramond-Italic[wght].ttf', True)):
        f = TTFont(os.path.join(src, fn)); f.ensureDecompiled()
        cmap = f.getBestCmap()
        order = set(f.getGlyphOrder())
        added = []
        if italic:
            # glyphs the italic already has but does not map; names follow the roman's glyph names
            r = TTFont(os.path.join(src, 'EBGaramond[wght].ttf')).getBestCmap()
            extra = {cp: g for cp, g in r.items() if cp not in cmap and g in order}
            extra.update({cp: g for cp, g in ITALIC_EXTRA.items() if cp not in cmap and g in order})
            for t in f['cmap'].tables:
                if t.isUnicode():
                    for cp, g in extra.items():
                        if cp <= 0xFFFF or t.format == 12:
                            t.cmap[cp] = g
            log.append(f"{fn}: {len(extra)} characters mapped to the italic's own glyphs: " +
                       ' '.join(f'U+{cp:04X}->{g}' for cp, g in sorted(extra.items())))
        else:
            added.append(underscoredbl(f))
        added.append(quotereversed(f, italic))
        log.append(f"{fn}: glyphs added: " + ', '.join(added))
        set_vertical(f)
        rename(f, italic)
        f['maxp'].recalc(f) if hasattr(f['maxp'], 'recalc') else None
        vname = 'Gold-Italic[wght].ttf' if italic else 'Gold[wght].ttf'
        os.makedirs(os.path.join(out, 'variable'), exist_ok=True)
        vp = os.path.join(out, 'variable', vname)
        f.save(vp)
        log.append(f"  saved {vname}")
        for w, wn in WEIGHTS:
            vf = TTFont(vp)
            s = instantiateVariableFont(vf, {'wght': w}, updateFontNames=False)
            ps = static_names(s, wn, italic, w)
            # a static STAT naming this font's own place on the weight and italic axes
            del s['STAT']
            wv = dict(value=w, name=wn)
            if w == 400: wv.update(flags=0x2, linkedValue=700)
            iv = dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
            buildStatTable(s, [dict(tag='wght', name='Weight', values=[wv]), dict(tag='ital', name='Italic', values=[iv])],
                           elidedFallbackName=2, macNames=False)
            b = io.BytesIO(); s.save(b); b.seek(0); s = TTFont(b)
            unh = os.path.join(out, 'unhinted', ps + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
            s.save(unh)
            hp = os.path.join(out, 'ttf', ps + '.ttf'); os.makedirs(os.path.dirname(hp), exist_ok=True)
            data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                           default_script='latn', fallback_script='latn', no_info=True)
            open(hp, 'wb').write(data)
            h = TTFont(hp); h['head'].flags |= 1 << 3; h.save(hp)
            log.append(f"  static {ps}: instanced at wght {w}, hinted")
    log.append(f"line metrics: hhea and typo {LINE_ASC}/{LINE_DESC}/0 (Garamond's 1.125 em line), "
               f"win {WIN_ASC}/{WIN_DESC}, USE_TYPO_METRICS on")
    open(os.path.join(out, 'build-log.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:3])
