#!/usr/bin/env python3
"""Build Tungsten Dings (1, 2, 3) and Rhodium Web, Impossible OS symbol fonts.

Inputs (all in source/data/):
  <map>.txt            slot -> Unicode character, from Unicode's published Wingdings/Webdings mappings
  slot_metrics.json    per-slot advance width and ink box, plus line metrics, of the font each family stands in for
  overrides.json       hand decisions (new drawings, emboldened duplicates)
Glyph drawings come only from the open-source base fonts (SIL OFL 1.1) given with --bases.

Usage: build_dings.py --bases DIR --data DIR --out DIR [--version 1.000]
"""
import argparse, json, os, datetime, unicodedata, csv
from fontTools.ttLib import TTFont, newTable
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4
import pathops

FAMILIES = {
  'wingdings':  dict(name='Tungsten Dings',   ps='TungstenDings-Regular',  map='wingdings',  stands_for='Wingdings'),
  'wingdings2': dict(name='Tungsten Dings 2', ps='TungstenDings2-Regular', map='wingdings2', stands_for='Wingdings 2'),
  'wingdings3': dict(name='Tungsten Dings 3', ps='TungstenDings3-Regular', map='wingdings3', stands_for='Wingdings 3'),
  'webdings':   dict(name='Rhodium Web',      ps='RhodiumWeb-Regular',     map='webdings',   stands_for='Webdings'),
}
BASES = [  # priority order
  ('notosanssymbols2', 'Noto Sans Symbols 2', 'Copyright 2022 The Noto Project Authors (https://github.com/notofonts/symbols)'),
  ('notosanssymbols',  'Noto Sans Symbols',   'Copyright 2022 The Noto Project Authors (https://github.com/notofonts/symbols)'),
  ('notosansmath',     'Noto Sans Math',      'Copyright 2022 The Noto Project Authors (https://github.com/notofonts/math)'),
  ('notosans',         'Noto Sans',           'Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic)'),
  ('notoemoji',        'Noto Emoji',          'Copyright 2013 Google LLC (https://github.com/googlefonts/noto-emoji)'),
]
VENDOR = 'RZNT'

def load_map(path):
    m = {}
    for tok in open(path).read().replace('\n', '|').split('|'):
        tok = tok.strip()
        if tok:
            a, b = tok.split(); m[int(a, 16)] = int(b, 16)
    return m

def uname(u):
    return ('uni%04X' % u) if u <= 0xFFFF else ('u%05X' % u)

class Bases:
    def __init__(self, d):
        self.f = []
        for key, label, cr in BASES:
            t = TTFont(os.path.join(d, key + '.ttf'))
            self.f.append((key, label, cr, t, t.getGlyphSet(), t.getBestCmap()))
    def record(self, u, prefer=None):
        fs = sorted(self.f, key=lambda x: x[0] != prefer)
        for key, label, cr, t, gs, cm in fs:
            if u in cm:
                p = DecomposingRecordingPen(gs); gs[cm[u]].draw(p)
                return key, cm[u], p
        return None

def bounds(rec):
    bp = BoundsPen(None); rec.replay(bp); return bp.bounds

def embolden(rec, r):
    """Heavier version: union of the shape moved r units in 16 directions (a Minkowski approximation)."""
    import math
    acc = pathops.Path(); rec.replay(acc.getPen())
    for i in range(16):
        a = 2 * math.pi * i / 16
        p = pathops.Path(); tp = TransformPen(p.getPen(), (1, 0, 0, 1, r * math.cos(a), r * math.sin(a))); rec.replay(tp)
        acc = pathops.op(acc, p, pathops.PathOp.UNION)
    out = RecordingPen(); acc.draw(out); return out

def draw_four_pane_window():
    """New drawing: a framed window with four panes (Impossible OS's own 'computer/window' sign)."""
    rec = RecordingPen()
    def rect(x0, y0, x1, y1, cw=True):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)] if cw else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        rec.moveTo(pts[0]); [rec.lineTo(p) for p in pts[1:]]; rec.closePath()
    W, T, M = 1000, 90, 60  # size, frame, mullion half-width
    rect(0, 0, W, W, cw=True)
    c = W / 2
    for (x0, x1) in ((T, c - M), (c + M, W - T)):
        for (y0, y1) in ((T, c - M), (c + M, W - T)):
            rect(x0, y0, x1, y1, cw=False)
    # sill
    rect(-60, -130, W + 60, -40, cw=True)
    return rec

def notdef(upm, asc):
    p = TTGlyphPen(None); w = int(upm * 0.5); h = int(asc * 0.7); t = int(upm * 0.05)
    for (x0, y0, x1, y1, cw) in ((t, 0, w - t, h, True), (2 * t, t, w - 2 * t, h - t, False)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)] if cw else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()
    return p.glyph(), w

def fit(rec, box, adv, asc, desc):
    """Place a drawing in a slot. Where its shape is close to the slot's ink box, scale it to fit inside that box.
    Where the shapes differ a lot, match the ink area instead, kept inside the advance width and the line.
    Either way it is centred on the slot's ink box."""
    gx0, gy0, gx1, gy1 = bounds(rec)
    bx0, by0, bx1, by1 = box
    gw, gh = max(gx1 - gx0, 1), max(gy1 - gy0, 1)
    bw, bh = max(bx1 - bx0, 1), max(by1 - by0, 1)
    s = min(bw / gw, bh / gh)
    ar = (gw / gh) / (bw / bh)
    if ar > 1.35 or ar < 1 / 1.35:
        s = min((bw * bh / (gw * gh)) ** 0.5, (adv * 0.96) / gw, (asc + desc) * 0.96 / gh, max(bw, bh) / max(gw, gh))
    cx = (bx0 + bx1) / 2; cy = (by0 + by1) / 2
    w2 = gw * s / 2; h2 = gh * s / 2
    cx = min(max(cx, w2 + adv * 0.02), adv * 0.98 - w2) if gw * s < adv else adv / 2
    cy = min(max(cy, -desc + h2), asc - h2)
    dx = cx - s * (gx0 + gx1) / 2
    dy = cy - s * (gy0 + gy1) / 2
    tt = TTGlyphPen(None)
    rec.replay(TransformPen(Cu2QuPen(tt, 1.0, reverse_direction=False), (s, 0, 0, s, dx, dy)))
    return tt.glyph(), s

def build(fam, args, bases, metrics, overrides, version):
    F = FAMILIES[fam]; M = metrics[fam]; upm = M['upm']
    slotmap = load_map(os.path.join(args.data, F['map'] + '.txt'))
    ov = overrides.get(fam, {})
    order = ['.notdef', 'space']; glyphs = {}; adv = {}; cmap = {}; rows = []; used = set()
    g, w = notdef(upm, M['ascent']); glyphs['.notdef'] = g; adv['.notdef'] = w
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = M['slots']['20']['adv']
    cmap[0x20] = cmap[0xF020] = 'space'
    names_used = {}
    for code in range(0x21, 0x100):
        key = '%02X' % code
        if key not in M['slots']:
            continue  # the original leaves this slot empty, so do we
        sm = M['slots'][key]; o = ov.get(key, {})
        u = slotmap.get(code)
        if o.get('draw') == 'four_pane_window':
            rec, src, srcg, status = draw_four_pane_window(), 'new drawing', 'four-pane window', 'new'
            gname = 'window.fourpane'
        elif u is None:
            rows.append(dict(slot=key, status='gap')); continue
        else:
            r = bases.record(u, o.get('prefer'))
            if r is None:
                rows.append(dict(slot=key, unicode=u, status='gap')); continue
            src, srcg, rec = r; status = 'base'
            gname = uname(u)
            if o.get('embolden'):
                rec = embolden(rec, o['embolden']); status = 'base, emboldened'
        if gname in names_used:
            gname = '%s.s%s' % (gname, key)
        names_used[gname] = 1
        glyph, s = fit(rec, sm['box'], sm['adv'], M['ascent'], -M['descent'])
        glyphs[gname] = glyph; adv[gname] = sm['adv']; order.append(gname)
        cmap[code] = cmap[0xF000 + code] = gname
        if src != 'new drawing': used.add(src)
        rows.append(dict(slot=key, unicode=u, status=status, glyph=gname, source=src, source_glyph=srcg, scale=round(s, 3)))
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({})
    fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']
    hm = {gn: (adv[gn], glyf[gn].xMin if hasattr(glyf[gn], 'xMin') and glyf[gn].numberOfContours else 0) for gn in order}
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=M['ascent'], descent=M['descent'], lineGap=0)
    labels = [b for b in BASES if b[0] in used]
    copyright = '; '.join(sorted({b[2] for b in labels})) + '. Modifications (c) 2026 Rizonetech / Impossible OS.'
    fam_name = F['name']
    names = {
        'copyright': copyright, 'familyName': fam_name, 'styleName': 'Regular',
        'uniqueFontIdentifier': '%s;%s;%s' % (version, VENDOR, F['ps']), 'fullName': fam_name + ' Regular' if False else fam_name,
        'version': 'Version %s' % version, 'psName': F['ps'],
        'manufacturer': 'Rizonetech / Impossible OS', 'designer': 'Rizonetech / Impossible OS, with drawings from the Noto Project',
        'description': 'Impossible OS symbol font. Puts each symbol at the code point %s uses, so documents that use %s by code show the same symbols. Drawings from %s.' % (F['stands_for'], F['stands_for'], ', '.join(b[1] for b in labels)),
        'vendorURL': 'https://rizonetech.com', 'designerURL': 'https://rizonetech.com',
        'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
        'licenseInfoURL': 'https://openfontlicense.org',
    }
    fb.setupNameTable(names, mac=False)
    fb.setupOS2(version=4, achVendID=VENDOR, usWeightClass=400, usWidthClass=5, fsType=0, fsSelection=0x40,
                sTypoAscender=M['ascent'], sTypoDescender=M['descent'], sTypoLineGap=0,
                usWinAscent=M['winAscent'], usWinDescent=M['winDescent'],
                ulCodePageRange1=1 << 31, ulCodePageRange2=0,
                ulUnicodeRange1=0, ulUnicodeRange2=1 << (60 - 32), ulUnicodeRange3=0, ulUnicodeRange4=0,
                usFirstCharIndex=0xF020, usLastCharIndex=0xF000 + max(c for c in cmap if c < 0x100),
                sxHeight=0, sCapHeight=0, usDefaultChar=0, usBreakChar=0x20, usMaxContext=0)
    os2 = fb.font['OS/2']
    for i, k in enumerate(['bFamilyType', 'bSerifStyle', 'bWeight', 'bProportion', 'bContrast', 'bStrokeVariation', 'bArmStyle', 'bLetterForm', 'bMidline', 'bXHeight']):
        setattr(os2.panose, k, [5, 0, 0, 0, 0, 0, 0, 0, 0, 0][i])  # Latin Pictorial, other values "any"
    fb.setupPost(formatType=2.0, keepGlyphNames=True)
    fb.setupHead(unitsPerEm=upm, fontRevision=float(version))
    fb.font['head'].created = fb.font['head'].modified = int((datetime.datetime(2026, 12, 15) - datetime.datetime(1904, 1, 1)).total_seconds())
    fb.setupMaxp()
    # Symbol-encoded cmap (3,0): U+F020-U+F0FF as Windows expects, plus the U+0020-U+00FF mirror.
    st = cmap_format_4(4); st.platformID, st.platEncID, st.language = 3, 0, 0; st.cmap = dict(sorted(cmap.items()))
    t = newTable('cmap'); t.tableVersion = 0; t.tables = [st]; fb.font['cmap'] = t
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; fb.font['gasp'] = gasp
    fb.font['head'].flags |= (1 << 3)  # integer ppem
    from fontTools.ttLib.tables import ttProgram
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]'])  # smart dropout control
    fb.font['prep'] = prep
    fb.font.recalcBBoxes = True
    return fb.font, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bases', required=True); ap.add_argument('--data', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--version', default='1.000'); ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    bases = Bases(a.bases)
    metrics = json.load(open(os.path.join(a.data, 'slot_metrics.json')))
    overrides = json.load(open(os.path.join(a.data, 'overrides.json')))
    os.makedirs(a.out, exist_ok=True)
    report = {}
    for fam in (a.only or FAMILIES):
        font, rows = build(fam, a, bases, metrics, overrides, a.version)
        fn = os.path.join(a.out, FAMILIES[fam]['ps'] + '.ttf'); font.save(fn)
        report[fam] = rows
        print(fn, sum(1 for r in rows if r['status'] != 'gap'), 'filled,', sum(1 for r in rows if r['status'] == 'gap'), 'gaps')
    json.dump(report, open(os.path.join(a.out, 'build-report.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
