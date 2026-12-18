#!/usr/bin/env python3
"""Build Tungsten Dings (1, 2, 3) and Rhodium Web, Impossible OS symbol fonts.

Inputs (all in source/data/):
  <map>.txt            slot -> Unicode character, from Unicode's published Wingdings/Webdings mappings
  overrides.json       hand decisions (new drawings, emboldened duplicates)
Glyph drawings come only from the open-source base fonts (SIL OFL 1.1) given with --bases.

The isolated recipe supplies the requested family and its selected layout record.
"""
import argparse, json, os, datetime, unicodedata, csv
from pathlib import Path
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

def uname(u):
    return ('uni%04X' % u) if u <= 0xFFFF else ('u%05X' % u)

class Bases:
    def __init__(self, folder, family):
        from fontTools.varLib import instancer
        import io
        names = {
            "notosanssymbols2": "NotoSansSymbols2-Regular.ttf",
            "notosanssymbols": "NotoSansSymbols[wght].ttf",
            "notosansmath": "NotoSansMath-Regular.ttf",
            "notosans": "NotoSans[wdth,wght].ttf",
            "notoemoji": "NotoEmoji[wght].ttf",
        }
        self.f = []
        for key, label, cr in BASES:
            if family == "rhodium-web" and key == "notosans":
                continue
            t = TTFont(Path(folder) / names[key])
            if "fvar" in t:
                location = {a.axisTag: 400 if a.axisTag == "wght" else a.defaultValue for a in t["fvar"].axes}
                instancer.instantiateVariableFont(t, location, inplace=True, overlap=instancer.OverlapMode.REMOVE)
                binary = io.BytesIO()
                t.save(binary)
                t = TTFont(binary)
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

def fit(rec, adv, asc, desc):
    """Center an open drawing with a small margin inside its advance and line."""
    gx0, gy0, gx1, gy1 = bounds(rec)
    gw, gh = max(gx1 - gx0, 1), max(gy1 - gy0, 1)
    s = min(adv / gw, (asc + desc) / gh) * 0.96
    cx, cy = adv / 2, (asc - desc) / 2
    dx = cx - s * (gx0 + gx1) / 2
    dy = cy - s * (gy0 + gy1) / 2
    tt = TTGlyphPen(None)
    rec.replay(TransformPen(Cu2QuPen(tt, 1.0, reverse_direction=False), (s, 0, 0, s, dx, dy)))
    return tt.glyph()

def build(fam, args, bases, metrics, overrides, version):
    F = FAMILIES[fam]; M = metrics[fam]; upm = M['upm']
    from measure import dings_map
    slotmap = dings_map(Path(args.data) / (F['map'] + '.txt'), F['map'])
    ov = overrides.get(fam, {})
    order = ['.notdef', 'space']; glyphs = {}; adv = {}; cmap = {}; rows = []; used = set()
    g, w = notdef(upm, M['hhea'][0]); glyphs['.notdef'] = g; adv['.notdef'] = w
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = M['widths']['32']
    cmap[0x20] = cmap[0xF020] = 'space'
    names_used = {}
    for code in range(0x21, 0x100):
        key = '%02X' % code
        if code not in slotmap and not ov.get(key, {}).get("draw"):
            continue
        if str(code) not in M['widths']:
            raise ValueError(f"{fam}: missing required slot {key}")
        advance = M['widths'][str(code)]; o = ov.get(key, {})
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
        glyph = fit(rec, advance, M['hhea'][0], -M['hhea'][1])
        glyphs[gname] = glyph; adv[gname] = advance; order.append(gname)
        cmap[code] = cmap[0xF000 + code] = gname
        if src != 'new drawing': used.add(src)
        rows.append(dict(slot=key, unicode=u, status=status, glyph=gname, source=src, source_glyph=srcg))
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({})
    fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']
    hm = {gn: (adv[gn], glyf[gn].xMin if hasattr(glyf[gn], 'xMin') and glyf[gn].numberOfContours else 0) for gn in order}
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=M['hhea'][0], descent=M['hhea'][1], lineGap=0)
    labels = [b for b in BASES if b[0] in used]
    copyright = '; '.join(sorted({b[2] for b in labels})) + '. Modifications (c) 2026 Rizonetech / Impossible OS.'
    fam_name = F['name']
    names = {
        'copyright': copyright, 'familyName': fam_name, 'styleName': 'Regular',
        'uniqueFontIdentifier': '%s;%s;%s' % (version, VENDOR, F['ps']), 'fullName': fam_name,
        'version': 'Version %s' % version, 'psName': F['ps'],
        'manufacturer': 'Rizonetech / Impossible OS', 'designer': 'Rizonetech / Impossible OS, with drawings from the Noto Project',
        'description': 'Impossible OS symbol font with legacy slot mappings. Drawings from %s.' % ', '.join(b[1] for b in labels),
        'vendorURL': 'https://rizonetech.com', 'designerURL': 'https://rizonetech.com',
        'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
        'licenseInfoURL': 'https://openfontlicense.org',
    }
    fb.setupNameTable(names, mac=False)
    # Windows needs names for the same encoding as the symbol cmap.
    for record in list(fb.font["name"].names):
        if record.platformID == 3 and record.platEncID == 1:
            fb.font["name"].setName(record.toUnicode(), record.nameID, 3, 0, record.langID)
    fb.setupOS2(version=4, achVendID=VENDOR, usWeightClass=400, usWidthClass=5, fsType=0, fsSelection=0x40,
                sTypoAscender=M['hhea'][0], sTypoDescender=M['hhea'][1], sTypoLineGap=0,
                usWinAscent=M['win'][0], usWinDescent=M['win'][1],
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
    ap.add_argument("family", choices=("tungsten-dings", "rhodium-web"))
    a = ap.parse_args()
    bases = Bases(a.bases, a.family)
    from measure import public_map
    metrics = {key: METRICS[info["ps"]] for key, info in FAMILIES.items()
               if (key == "webdings") == (a.family == "rhodium-web")}
    overrides = json.loads(public_map(Path(a.data) / 'overrides.json', 'overrides.json'))
    os.makedirs(a.out, exist_ok=True)
    report = {}
    for fam in metrics:
        font, rows = build(fam, a, bases, metrics, overrides, "1.002")
        if any(row["status"] == "gap" for row in rows):
            raise ValueError("missing public drawing")
        fn = os.path.join(a.out, FAMILIES[fam]['ps'] + '.ttf'); font.save(fn)
        report[fam] = rows
        print(fn, sum(1 for r in rows if r['status'] != 'gap'), 'filled,', sum(1 for r in rows if r['status'] == 'gap'), 'gaps')
    json.dump(report, open(os.path.join(a.out, 'build-report.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
