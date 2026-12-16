"""Rebuild Silicon with open advances and verified line spacing."""
import sys, os, copy, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.models import VariationModel
from fontTools.varLib import _add_HVAR
from fontTools.varLib.instancer import instantiateVariableFont

import ttfautohint
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.otlLib.builder import buildStatTable
from tgbuild import flatten_nested
import silicon_add

# Preserve creation times by release style.
CREATED = {'Silicon-Italic[opsz,wght]': 3880190900,
 'SiliconBanner-Bold': 3880191147,
 'SiliconBanner-BoldItalic': 3880191152,
 'SiliconBanner-Italic': 3880191125,
 'SiliconBanner-Regular': 3880191119,
 'SiliconBanner-Semibold': 3880191133,
 'SiliconBanner-SemiboldItalic': 3880191138,
 'SiliconDisplay-Bold': 3880191106,
 'SiliconDisplay-BoldItalic': 3880191111,
 'SiliconDisplay-Italic': 3880191083,
 'SiliconDisplay-Regular': 3880191079,
 'SiliconDisplay-Semibold': 3880191091,
 'SiliconDisplay-SemiboldItalic': 3880191097,
 'SiliconHeading-Bold': 3880191066,
 'SiliconHeading-BoldItalic': 3880191071,
 'SiliconHeading-Italic': 3880191045,
 'SiliconHeading-Regular': 3880191039,
 'SiliconHeading-Semibold': 3880191053,
 'SiliconHeading-SemiboldItalic': 3880191058,
 'SiliconSmall-Bold': 3880190937,
 'SiliconSmall-BoldItalic': 3880190942,
 'SiliconSmall-Italic': 3880190914,
 'SiliconSmall-Regular': 3880190909,
 'SiliconSmall-Semibold': 3880190924,
 'SiliconSmall-SemiboldItalic': 3880190929,
 'SiliconSubheading-Bold': 3880191025,
 'SiliconSubheading-BoldItalic': 3880191031,
 'SiliconSubheading-Italic': 3880191001,
 'SiliconSubheading-Regular': 3880190995,
 'SiliconSubheading-Semibold': 3880191011,
 'SiliconSubheading-SemiboldItalic': 3880191017,
 'SiliconText-Bold': 3880190980,
 'SiliconText-BoldItalic': 3880190986,
 'SiliconText-Italic': 3880190956,
 'SiliconText-Regular': 3880190950,
 'SiliconText-Semibold': 3880190965,
 'SiliconText-SemiboldItalic': 3880190972,
 'Silicon[opsz,wght]': 3880190854}
VERSION = '1.001'
FAM = 'Silicon'
SIZES = [('Small', 8.0), ('Text', 11.0), ('Subheading', 16.739), ('Heading', 21.043),
         ('Display', 24.63), ('Banner', 27.5)]
WEIGHTS = [(400, 'Regular'), (600, 'Semibold'), (700, 'Bold')]
COPYRIGHT_ADD = ' Modifications (c) 2026 Rizonetech / Impossible OS.'


def component(name, x, y, scale):
    c = GlyphComponent(); c.glyphName = name; c.x, c.y = int(x), int(y)
    c.flags = 0
    if scale != 1:
        if isinstance(scale, tuple):
            c.transform = [[scale[0], 0], [0, scale[1]]]
        else:
            c.transform = [[scale, 0], [0, scale]]
    return c


def add_to_static(f, items):
    glyf, hm = f['glyf'], f['hmtx'].metrics
    order = f.getGlyphOrder()
    for name, cp, parts, adv in items:
        gl = Glyph(); gl.numberOfContours = -1
        gl.components = [component(*p) for p in parts]
        glyf.glyphs[name] = gl
        order.append(name)
    f.setGlyphOrder(order); glyf.glyphOrder = order
    for name, cp, parts, adv in items:
        gl = glyf[name]; gl.recalcBounds(glyf)
        hm[name] = (adv, gl.xMin)
        for t in f['cmap'].tables:
            if t.isUnicode() and not (cp > 0xFFFF and t.format == 4):
                t.cmap[cp] = name
    if 'GDEF' in f and f['GDEF'].table.GlyphClassDef:
        for name, *_ in items:
            f['GDEF'].table.GlyphClassDef.classDefs[name] = 1


def add_glyphs(vf, log):
    """add silicon_add's composites to the variable font, with gvar deltas worked out from every master"""
    axes = [a.axisTag for a in vf['fvar'].axes]
    rng = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in vf['fvar'].axes}
    # the masters are the corners and edges of the design space: every region in gvar peaks at -1, 0 or 1
    peaks = set()
    for vs in vf['gvar'].variations.values():
        for v in vs:
            peaks.add(tuple(sorted((k, p[1]) for k, p in v.axes.items())))
    locs = [{}] + [dict(p) for p in sorted(peaks)]
    masters = []
    for loc in locs:
        user = {a: (rng[a][1] if loc.get(a, 0) == 0 else rng[a][0] if loc[a] < 0 else rng[a][2]) for a in axes}
        m = instantiateVariableFont(copy.deepcopy(vf), user, inplace=False)
        masters.append(m)
    per = [silicon_add.compute(m) for m in masters]
    names = [x[0] for x in per[0]]
    for p in per[1:]:
        assert [x[0] for x in p] == names and all(len(a[2]) == len(b[2]) for a, b in zip(p, per[0]))
    for m, items in zip(masters, per):
        add_to_static(m, items)
    add_to_static(vf, per[0])
    model = VariationModel(locs, axisOrder=axes)
    gvar = vf['gvar']
    for i, name in enumerate(names):
        vals = []
        for items in per:
            nm, cp, parts, adv = items[i]
            vals.append(GlyphCoordinates([(p[1], p[2]) for p in parts] + [(0, 0), (adv, 0), (0, 0), (0, 0)]))
        deltas = model.getDeltas(vals)
        tv = []
        for d, sup in zip(deltas, model.supports):
            if not sup:
                continue
            coords = [(round(x), round(y)) for x, y in d]
            if any(c != (0, 0) for c in coords):
                tv.append(TupleVariation(dict(sup), coords))
        gvar.variations[name] = tv
    del vf['HVAR']
    _add_HVAR(vf, model, masters, axes)
    log.append(f"  added {len(names)} composites: " + ' '.join(f"{n} U+{c:04X}" for n, c, *_ in per[0]))
    return names


def set_vertical(f, record):
    upm = f['head'].unitsPerEm

    def scaled(field):
        return [round(v * upm / record['upm']) for v in record[field]]

    os2, hh = f['OS/2'], f['hhea']
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = scaled('typo')
    hh.ascent, hh.descent, hh.lineGap = scaled('hhea')
    os2.usWinAscent, os2.usWinDescent = scaled('win')
    os2.fsSelection = (os2.fsSelection & ~128) | (128 if record['useTypoMetrics'] else 0)


def rename(f, style, ps, family=None, typo_family=None, typo_sub=None, full=None):
    nm = f['name']
    old = nm.getDebugName(0)
    copyright = old if COPYRIGHT_ADD.strip() in old else old + COPYRIGHT_ADD
    for r in list(nm.names):
        s = r.toUnicode()
        if r.nameID in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 25):
            nm.removeNames(nameID=r.nameID)
            continue
        if 'Source' in s:
            s = s.replace('SourceSerif4Roman', 'Silicon').replace('SourceSerif4Italic', 'SiliconItalic') \
                 .replace('SourceSerif4', 'Silicon').replace('Source Serif 4', 'Silicon')
            assert 'Source' not in s, s
            r.string = s
    family = family or FAM
    desc = ("Silicon is the Impossible OS serif derived from an Adobe design by Frank Griesshammer "
            "(Open Font License). It adds characters and static families at six optical sizes.")
    rec = {0: copyright, 1: family, 2: style, 3: f'{VERSION};RZNT;{ps}', 4: full or f'{family} {style}',
           5: f'Version {VERSION}', 6: ps, 8: 'Rizonetech / Impossible OS (modifications); Adobe (original design)',
           9: 'Frank Griesshammer (original design); Impossible OS modifications', 10: desc,
           11: 'https://rizonetech.com',
           13: 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available '
               'with a FAQ at: https://openfontlicense.org',
           14: 'https://openfontlicense.org'}
    if typo_family:
        rec[16] = typo_family
    if typo_sub:
        rec[17] = typo_sub
    for i, s in rec.items():
        nm.setName(s, i, 3, 1, 0x409)
    for r in nm.names:
        assert r.nameID == 0 or 'Source' not in r.toUnicode(), r
    os2 = f['OS/2']; os2.achVendID = 'RZNT'; os2.fsType = 0
    f['head'].fontRevision = float(VERSION)
    f['head'].created = f['head'].modified = CREATED[ps if family != FAM else ('Silicon-Italic[opsz,wght]' if style == 'Italic' else 'Silicon[opsz,wght]')]


def fix_instance_ps(vf):
    """Italic instance PostScript names as Silicon-<Weight>Italic, the default one as Silicon-Italic (= name ID 6)."""
    for r in vf['name'].names:
        if r.nameID >= 256:
            t = r.toUnicode()
            if t.startswith('SiliconItalic-'):
                rest = t.split('-', 1)[1]
                r.string = 'Silicon-Italic' if rest == 'Regular' else f'Silicon-{rest}Italic'


def drop_mac_names(f):
    """Keep only the Windows name records (the Mac ones are a leftover nothing reads)."""
    f['name'].names = [r for r in f['name'].names if r.platformID != 1]


def decompose_scaled(f):
    """Static fonts: draw glyphs that use scaled or mirrored components as plain outlines, so hinting treats them like
    any other. Contours of a mirrored component are reversed so every outline keeps the TrueType direction."""
    glyf, gs = f['glyf'], f.getGlyphSet()
    done = []
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if gl.isComposite() and any(hasattr(c, 'transform') for c in gl.components):
            pen = TTGlyphPen(None)
            for c in gl.components:
                (a, b), (cc, d) = c.transform if hasattr(c, 'transform') else ((1, 0), (0, 1))
                tp = TransformPen(pen, (a, b, cc, d, c.x, c.y))
                rp = DecomposingRecordingPen(gs); gs[c.glyphName].draw(rp)
                rp.replay(ReverseContourPen(tp) if a * d - b * cc < 0 else tp)
            ng = pen.glyph(); ng.coordinates.toInt(); ng.recalcBounds(glyf)
            glyf[g] = ng
            done.append(g)
    return done


def int_bounds(f):
    """Round component offsets and glyph bounds to whole units (the instancer can leave them as floats)."""
    glyf = f['glyf']
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if gl.isComposite():
            for c in gl.components:
                c.x, c.y = round(c.x), round(c.y)
            gl.recalcBounds(glyf)
        for a in ('xMin', 'yMin', 'xMax', 'yMax'):
            if hasattr(gl, a):
                setattr(gl, a, int(round(getattr(gl, a))))


def main(src, out):
    log = [f"Silicon {VERSION} build, {datetime.date.today()}, from Source Serif 4.004"]
    os.makedirs(os.path.join(out, 'variable'), exist_ok=True)
    os.makedirs(os.path.join(out, 'ttf'), exist_ok=True)
    os.makedirs(os.path.join(out, 'unhinted'), exist_ok=True)
    vfs = {}
    for it, fn in ((False, 'SourceSerif4[opsz,wght].ttf'), (True, 'SourceSerif4-Italic[opsz,wght].ttf')):
        vf = TTFont(os.path.join(src, fn))
        log.append(f"\nSilicon {'Italic' if it else 'Roman'} (variable)")
        add_glyphs(vf, log)
        variable = 'Silicon-Italic[opsz,wght]' if it else 'Silicon[opsz,wght]'
        set_vertical(vf, METRICS[variable])
        log.append("  Applied reference line metrics")
        if 'DSIG' in vf:
            del vf['DSIG']
        ps = 'Silicon-Italic' if it else 'Silicon-Regular'
        rename(vf, 'Italic' if it else 'Regular', ps)
        fix_instance_ps(vf)
        drop_mac_names(vf)
        vf['name'].removeUnusedNames(vf) if hasattr(vf['name'], 'removeUnusedNames') else None
        p = os.path.join(out, 'variable', 'Silicon-Italic[opsz,wght].ttf' if it else 'Silicon[opsz,wght].ttf')
        vf.save(p)
        vfs[it] = p
    for size, opsz in SIZES:
        for wt, wname in WEIGHTS:
            for it in (False, True):
                vf = TTFont(vfs[it])
                st = instantiateVariableFont(vf, {'wght': wt, 'opsz': opsz}, inplace=False, updateFontNames=False)
                for t in ('STAT', 'fvar', 'avar'):
                    if t in st:
                        del st[t]
                dec = decompose_scaled(st)
                flat = flatten_nested(st)
                int_bounds(st)
                fam = f'{FAM} {size}'
                if wt == 600:
                    legacy_fam = f'{fam} Semibold'; style = 'Italic' if it else 'Regular'
                    typo_sub = 'Semibold Italic' if it else 'Semibold'
                else:
                    legacy_fam = fam
                    style = ('Bold ' if wt == 700 else '') + ('Italic' if it else '') or 'Regular'
                    style = style.strip()
                    typo_sub = None
                full_style = (typo_sub or style)
                ps = f"Silicon{size}-{full_style.replace(' ', '')}"
                rename(st, style, ps, family=legacy_fam, typo_family=fam if wt == 600 else None, typo_sub=typo_sub,
                       full=f'{fam} {full_style}' if full_style != 'Regular' else fam)
                st['name'].removeUnusedNames(st)
                os2 = st['OS/2']; os2.usWeightClass = wt
                bd = wt == 700
                sel = os2.fsSelection & ~(1 | 32 | 64)
                sel |= (1 if it else 0) | (32 if bd else 0) | (64 if not it and not bd else 0)
                os2.fsSelection = sel
                set_vertical(st, METRICS[ps])
                st['head'].macStyle = (1 if bd else 0) | (2 if it else 0)
                wv = dict(value=wt, name={400: 'Regular', 600: 'Semibold', 700: 'Bold'}[wt])
                if wt == 400: wv.update(flags=0x2, linkedValue=700)
                iv = dict(value=1, name='Italic') if it else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
                buildStatTable(st, [dict(tag='wght', name='Weight', values=[wv]),
                                    dict(tag='ital', name='Italic', values=[iv])], elidedFallbackName=2, macNames=False)
                drop_mac_names(st)
                unh = os.path.join(out, 'unhinted', ps + '.ttf'); st.save(unh)
                data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                               default_script='latn', fallback_script='latn', no_info=True)
                hp = os.path.join(out, 'ttf', ps + '.ttf'); open(hp, 'wb').write(data)
                h = TTFont(hp); h['head'].flags |= 1 << 3; h.save(hp)
        log.append(f"static {FAM} {size}: scaled or mirrored components drawn out as outlines (list from Bold Italic; the other styles are similar): {', '.join(dec) or 'none'}; "
                   f"nested components flattened: {len(flat)} glyphs")


if __name__ == '__main__':
    main(*sys.argv[1:3])
