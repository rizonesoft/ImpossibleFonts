"""Build Francium from verified open inputs with in-memory layout records."""
import sys, os, math, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.misc.fixedTools import otRound
from geom import drop_hinting, scale_x, scale_y, embolden_glyphs, glyph_bounds, stroke_estimate


def stem_width(f, g='l'):
    return stroke_estimate(f, g)
from wgl4 import add_box_and_blocks, borrow, BOX, BLOCKS
from additions import Adder, make_long_s
from display_scripts import GREEK, extend
from common import respace, vertical, set_names, stat, finish, precondense, reload, VERSION, MODIFIED, OFL_DESC, OFL_URL

# ps suffix, legacy family, legacy style, typographic style, metrics, italic, target wght, SX, weight class, width class
STYLES = [
    # Median advance ratio for A-Z and a-z at the family's cap height, both slants.
    ('Book', 'Francium Book', 'Regular', 'Book', 'FRABK', False, 400, 0.92, 400, 5),
    ('BookItalic', 'Francium Book', 'Italic', 'Book Italic', 'FRABKIT', True, 400, 0.92, 400, 5),
    ('Medium', 'Francium Medium', 'Regular', 'Medium', 'FRAMD', False, 560, 0.94, 500, 5),
    ('MediumItalic', 'Francium Medium', 'Italic', 'Medium Italic', 'FRAMDIT', True, 560, 0.93, 500, 5),
    ('Demi', 'Francium Demi', 'Regular', 'Demi', 'FRADM', False, 690, 0.94, 600, 5),
    ('DemiItalic', 'Francium Demi', 'Italic', 'Demi Italic', 'FRADMIT', True, 690, 0.94, 600, 5),
    ('Heavy', 'Francium Heavy', 'Regular', 'Heavy', 'FRAHV', False, 840, 0.94, 800, 5),
    ('HeavyItalic', 'Francium Heavy', 'Italic', 'Heavy Italic', 'FRAHVIT', True, 840, 0.94, 800, 5),
    ('MediumCond', 'Francium Medium Cond', 'Regular', 'Medium Condensed', 'FRAMDCN', False, 450, 0.82, 500, 3),
    ('DemiCond', 'Francium Demi Cond', 'Regular', 'Demi Condensed', 'FRADMCN', False, 640, 0.83, 600, 3),
]
SYMBOLS = [0x2190, 0x2191, 0x2192, 0x2193, 0x2194, 0x2195, 0x21A8, 0x221F, 0x2229, 0x2261, 0x2302, 0x2310, 0x2320,
           0x2321, 0x25A0, 0x25A1, 0x25AA, 0x25AB, 0x25AC, 0x25B2, 0x25BA, 0x25BC, 0x25C4, 0x25CB, 0x25CF, 0x25D8,
           0x25D9, 0x25E6, 0x263A, 0x263B, 0x263C, 0x2640, 0x2642, 0x2660, 0x2663, 0x2665, 0x2666, 0x266A, 0x266B]
COPYRIGHT = ("Copyright 2020 The Libre Franklin Project Authors (https://github.com/impallari/Libre-Franklin). Symbols "
             "from Argon: Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo). "
             "Greek: Copyright 2019 The Commissioner Project Authors (https://github.com/kosbarts/Commissioner). "
             "Modifications (c) 2026 Rizonetech / Impossible OS.")
DESC = ("Francium is a gothic sans derived from Libre Franklin with added box drawing and currency signs. "
        "Greek from Commissioner.")
DESIGNER = 'Pablo Impallari, Rodrigo Fuenzalida (Libre Franklin); Kostas Bartsokas (Commissioner); Impossible OS modifications'
COMMISSIONER = 'Commissioner[FLAR,VOLM,slnt,wght].ttf'
MAKER = 'Rizonetech / Impossible OS (modifications); original by Impallari Type'


def instance(vf, w):
    f = instantiateVariableFont(vf, {'wght': w}, updateFontNames=False)
    scale_upem(f, 2048)
    drop_hinting(f)
    return f


def stem_at(vf, w):
    return stem_width(instance(vf, w), 'l')


def heavier(vf, target_stem, lo=100, hi=900):
    """wght whose l stem is target_stem (clamped to the axis)"""
    if stem_at(vf, hi) <= target_stem:
        return hi
    for _ in range(14):
        mid = (lo + hi) / 2
        if stem_at(vf, mid) < target_stem:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 1)


def make_static(vfp, w, sx, italic, log, U):
    vf = TTFont(vfp)
    A = instance(vf, w)
    stem_a = stem_width(A, 'l')
    wb = heavier(vf, stem_a / sx)
    B = instance(vf, wb)
    extra = stem_a - stem_width(B, 'l') * sx     # what the axis maximum could not give
    for t in ('STAT', 'fvar', 'gvar', 'avar', 'HVAR', 'MVAR', 'cvar'):
        for F in (A, B):
            if t in F: del F[t]
    scale_x(B, U * sx); scale_y(B, U); scale_y(A, U)
    ga, gb = A['glyf'], B['glyf']
    mism = 0
    for g in B.getGlyphOrder():
        a, b = ga[g], gb[g]
        if b.isComposite() and a.isComposite() and len(a.components) == len(b.components):
            for ca, cb in zip(a.components, b.components):
                cb.y = ca.y
        elif b.numberOfContours > 0 and a.numberOfContours == b.numberOfContours and len(a.coordinates) == len(b.coordinates):
            b.coordinates = GlyphCoordinates([(xb, ya) for (xb, _), (_, ya) in zip(b.coordinates, a.coordinates)])
        elif b.numberOfContours > 0:
            mism += 1
    if italic:
        ang = B['post'].italicAngle
        t = -math.tan(math.radians(ang)) * (1 - sx)   # narrowing flattened the slant: put it back
        for g in B.getGlyphOrder():
            gl = gb[g]
            if gl.numberOfContours > 0 and not gl.isComposite():
                gl.coordinates = GlyphCoordinates([(otRound(x + y * t), y) for x, y in gl.coordinates])
            elif gl.isComposite():
                for c in gl.components:
                    c.x = otRound(c.x + c.y * t)
    for g in B.getGlyphOrder():
        gb[g].recalcBounds(gb)
        if gb[g].numberOfContours != 0:
            B['hmtx'][g] = (B['hmtx'][g][0], gb[g].xMin)
    if extra > 4:
        embolden_glyphs(B, extra, 0, keep_center=False)
        for g in B.getGlyphOrder():
            if gb[g].numberOfContours > 0 and not gb[g].isComposite():
                B['hmtx'][g] = (B['hmtx'][g][0] + otRound(extra), B['hmtx'][g][1])
    log.append(f"  outlines: Libre Franklin wght {w} heights, x from wght {wb} narrowed to {sx:.2f}, all scaled to {U:.4f}"
               + (f"; vertical strokes thickened by {extra:.0f} more units" if extra > 4 else '')
               + (f"; {mism} glyphs kept wght {wb} heights (point structure differs)" if mism else ''))
    B = reload(B)
    return B


def book_marks(font):
    """Fill missing above-mark anchors from round bases of the same height."""
    from copy import deepcopy
    cmap = font.getBestCmap()
    for lookup in font['GPOS'].table.LookupList.Lookup:
        if lookup.LookupType != 4:
            continue
        for table in lookup.SubTable:
            if cmap[0x301] not in table.MarkCoverage.glyphs:
                continue
            names = table.BaseCoverage.glyphs
            records = dict(zip(names, table.BaseArray.BaseRecord, strict=True))
            for letter in 'bdfkpqvxBFPQVX':
                glyph = cmap[ord(letter)]
                if glyph in records:
                    continue
                donor = 'o' if letter in 'pqvx' else 'O'
                record = deepcopy(records[donor])
                delta = (font['hmtx'][glyph][0] - font['hmtx'][donor][0]) / 2
                for anchor in record.BaseAnchor:
                    if anchor:
                        anchor.XCoordinate += otRound(delta)
                        if donor == 'O':
                            # Split the clear space above the cap between the
                            # base and the line edge, leaving room for hinting.
                            mark = cmap[0x301]
                            i = table.MarkCoverage.glyphs.index(mark)
                            origin = table.MarkArray.MarkRecord[i].MarkAnchor
                            gap = (anchor.YCoordinate + glyph_bounds(font, mark)[1]
                                   - origin.YCoordinate - glyph_bounds(font, glyph)[3])
                            anchor.YCoordinate -= max(0, otRound(gap / 2))
                records[glyph] = record
            names[:] = sorted(records, key=font.getGlyphID)
            table.BaseArray.BaseRecord = [records[g] for g in names]
            table.BaseArray.BaseCount = len(names)


def main(src, metrics, out):
    # Libre Franklin capitals stand 1520 units high after conversion to 2048 UPM.
    cap = metrics["Francium-Medium"]["typo"][0]
    U = cap / 1520
    log = [f"Francium {VERSION} build, {datetime.date.today()}"]
    argon = {n: TTFont(os.path.join(src, f'Argon-{n}.ttf')) for n in ('SemiBold', 'Bold')}
    for ps, lfam, lsty, tsty, ref, italic, w, sx, wc, wd in STYLES:
        log.append(f"\nFrancium {tsty} ({'italic' if italic else 'upright'} Libre Franklin, for {ref})")
        vfp = os.path.join(src, 'LibreFranklin-Italic[wght].ttf' if italic else 'LibreFranklin[wght].ttf')
        f = make_static(vfp, w, sx, italic, log, U)
        Adder(f, log).all(sup_ref='uni2077')
        make_long_s(f, log)
        hy = f.getBestCmap().get(0x2D)
        for t in f['cmap'].tables:
            if t.isUnicode() and 0xAD not in t.cmap:
                t.cmap[0xAD] = hy
        log.append("  soft hyphen mapped to the hyphen")
        stem = stem_width(f, 'l')
        src_ar = argon['SemiBold'] if stem < 270 else argon['Bold']
        s = cap / glyph_bounds(src_ar, 'H')[3]
        emb = max(0, round(stem - stem_width(src_ar, 'l') * s))
        borrow(f, src_ar, SYMBOLS, s, embolden=emb, log=log,
               label='Argon ' + ('SemiBold' if src_ar is argon['SemiBold'] else 'Bold') + f" {src_ar['head'].fontRevision:.3f}")
        R = metrics["Francium-" + ps]
        widths = {int(k): v for k, v in R['widths'].items()}
        fallback = f['hmtx'][f.getBestCmap()[0x30]][0]
        cell = {cp: widths.get(cp, fallback) for cp in list(BOX) + BLOCKS}
        top, bot = (R['win'][0], -R['win'][1])
        add_box_and_blocks(f, cell, top, bot, round(stem * 0.5), log)
        rp = metrics["Francium-" + ps]
        precondense(f, rp, stem, log, slant=-math.tan(math.radians(f['post'].italicAngle)) if italic else 0.0)
        respace(f, rp, log)
        if lfam == 'Francium Book':
            book_marks(f)
        # The new letters are fitted into the final line box.
        vertical(f, R, log)
        extend(f, widths, os.path.join(src, COMMISSIONER), GREEK, log)
        set_names(f, legacy_family=lfam, legacy_style=lsty, typo_family='Francium', typo_style=tsty,
                  ps=f'Francium-{ps}', weight=wc, width=wd, italic=italic, copyright=COPYRIGHT, description=DESC,
                  designer=DESIGNER, manufacturer=MAKER, bold_flag=False)
        axes = [('wght', 'Weight', wc, tsty.replace(' Italic', '').replace(' Condensed', ''), False),
                ('wdth', 'Width', 75 if wd == 3 else 100, 'Condensed' if wd == 3 else 'Normal', wd != 3),
                ('ital', 'Italic', 1 if italic else 0, 'Italic' if italic else 'Roman', not italic)]
        # Book is the cut, Regular is its weight. Treating Book as the
        # 400 weight label loses the legacy italic match in DirectWrite.
        if lfam == 'Francium Book':
            axes[0] = ('wght', 'Weight', 400, 'Regular', True)
            axes.insert(2, ('BKST', 'Design', 1, 'Book', False))
        stat(f, axes, link_italic=lfam == 'Francium Book' and not italic)
        finish(f, os.path.join(out), f'Francium-{ps}', log)
    build_variable(src, metrics, out, log, U)


def build_variable(src, metrics, out, log, U):
    """Francium Variable: Libre Franklin's design space and widths, scaled like the statics, renamed"""
    for vfn, outn in (('LibreFranklin[wght].ttf', 'FranciumVariable[wght].ttf'),
                      ('LibreFranklin-Italic[wght].ttf', 'FranciumVariable-Italic[wght].ttf')):
        f = TTFont(os.path.join(src, vfn))
        scale_upem(f, round(2048 * U))
        f['head'].unitsPerEm = 2048
        drop_hinting(f)
        cm = f.getBestCmap()
        for t in f['cmap'].tables:
            if t.isUnicode():
                if 0xAD not in t.cmap: t.cmap[0xAD] = cm[0x2D]
                for cp, g in ((0xFB00, 'f_f'), (0xFB03, 'f_f_i'), (0xFB04, 'f_f_l')):
                    if cp not in t.cmap and g in f.getGlyphOrder(): t.cmap[cp] = g
        R = metrics["Francium-Medium"]
        from respace import set_vertical
        set_vertical(f, R)
        letters = []
        extend(f, {}, os.path.join(src, COMMISSIONER), GREEK, letters)
        nm = f['name']
        for r in list(nm.names):
            s = r.toUnicode()
            if r.nameID in (0, 7, 8, 9, 10, 11, 12, 13, 14):
                continue
            s2 = s.replace('Libre Franklin', 'Francium Variable').replace('LibreFranklin', 'FranciumVariable')
            if r.nameID == 3:
                s2 = f"{VERSION};RZNT;" + s2.split(';')[-1]
            if r.nameID == 5:
                s2 = f'Version {VERSION}'
            r.string = s2
        for i, s in ((0, COPYRIGHT), (8, MAKER), (9, DESIGNER), (10, DESC), (11, 'https://rizonetech.com'), (13, OFL_DESC), (14, OFL_URL)):
            nm.removeNames(nameID=i)
            nm.setName(s, i, 3, 1, 0x409)
        for i in (7, 12):
            nm.removeNames(nameID=i)
        nm.names = [r for r in nm.names if r.platformID == 3]
        f['OS/2'].achVendID = 'RZNT'; f['OS/2'].fsType = 0
        f['head'].fontRevision = float(VERSION)
        f.recalcTimestamp = False
        f['head'].modified = MODIFIED
        os.makedirs(os.path.join(out, 'variable'), exist_ok=True)
        p = os.path.join(out, 'variable', outn); f.save(p)
        from fontTools.ttLib.woff2 import compress
        os.makedirs(os.path.join(out, 'woff2'), exist_ok=True)
        compress(p, os.path.join(out, 'woff2', outn.replace('.ttf', '.woff2')))
        log.append(f"\n{outn}: Libre Franklin's design space (wght 100-900) and widths, scaled to {U:.4f}, renamed, "
                   "Franklin Gothic's line spacing, soft hyphen and ff/ffi/ffl ligature code points mapped; unhinted")
        log.extend(letters)


if __name__ == '__main__':
    main(sys.argv[1], METRICS, sys.argv[2])
