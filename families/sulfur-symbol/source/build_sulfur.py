#!/usr/bin/env python3
"""Build Sulfur Symbol, the Impossible OS stand-in for the Symbol font.

Usage:
  python3 -I build_sulfur.py STIXTwoMath-Regular.ttf symbol-slots.csv OUT.ttf [--line-from FONT.ttf] [--log LOG]

* Outlines come only from STIX Two Math (SIL OFL 1.1).
* The slot list and advance widths come from symbol-slots.csv, made from Adobe's public
  Symbol AFM metrics (the Core 14 AFM files, freely redistributable). Every glyph sits at the
  same code as in the Symbol encoding: U+F020-U+F0FE (Windows symbol cmap 3,0) and
  0x20-0xFE (Mac 1,0 mirror), exactly the layout Windows' Symbol uses.
* --line-from: optional path to your own copy of a font whose line spacing should be matched
  (the release was built against Windows' Symbol so lines keep the same height). Only the
  ascent and descent are read; nothing else. Without it, STIX Two's own line spacing is used.
"""
import csv, sys, argparse
import pathops
from fontTools.ttLib import TTFont, newTable
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen, DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen

UPM = 2048
K = UPM / 1000.0

ap = argparse.ArgumentParser()
ap.add_argument('stix'); ap.add_argument('slots'); ap.add_argument('out')
ap.add_argument('--line-from'); ap.add_argument('--log', default=None)
a = ap.parse_args()
LOG = []
def log(*x): LOG.append(' '.join(str(i) for i in x))

src = TTFont(a.stix)
scm = src.getBestCmap(); sgs = src.getGlyphSet(); shm = src['hmtx'].metrics
assert src['head'].unitsPerEm == 1000

# ---- line spacing -------------------------------------------------------
if a.line_from:
    ref = TTFont(a.line_from)
    s = UPM / ref['head'].unitsPerEm
    ASC = round(ref['OS/2'].usWinAscent * s); DESC = round(ref['OS/2'].usWinDescent * s)
    log('line spacing matched to', a.line_from.split('/')[-1])
else:
    ASC = round(src['hhea'].ascent * K); DESC = round(-src['hhea'].descent * K)
    log('line spacing from STIX Two Math')
log('ascent', ASC, 'descent', DESC)

# ---- helpers ------------------------------------------------------------
def path_of(u, dx=0, dy=0, sx=K, sy=K):
    """Source glyph for Unicode u as a pathops Path, scaled to 2048 and moved."""
    g = u if isinstance(u, str) else scm[u]; p = pathops.Path()
    _dec(g, TransformPen(p.getPen(), (sx, 0, 0, sy, dx, dy)))
    return p

def _dec(g, pen):
    rp = DecomposingRecordingPen(sgs); sgs[g].draw(rp); rp.replay(pen)

def bounds(p):
    bp = BoundsPen(None); p.draw(bp); return bp.bounds

def rect(x0, y0, x1, y1):
    p = pathops.Path(); pen = p.getPen()
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return p

def op(a_, b_, kind):
    return pathops.op(a_, b_, kind, fix_winding=True, keep_starting_points=False)

def moved(p, dx, dy=0, sx=1, sy=1):
    q = pathops.Path(); p.draw(TransformPen(q.getPen(), (sx, 0, 0, sy, dx, dy))); return q

def contours(p):
    rp = RecordingPen(); p.draw(rp); out = []; cur = []
    for op_, args in rp.value:
        cur.append((op_, args))
        if op_ in ('closePath', 'endPath'):
            q = pathops.Path(); pen = q.getPen()
            for o, ar in cur: getattr(pen, o)(*ar)
            out.append(q); cur = []
    return out

def to_glyph(p):
    p = pathops.simplify(p, fix_winding=True, keep_starting_points=False)
    pen = TTGlyphPen(None)
    p.draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=False))
    return pen.glyph()

# ---- slots ---------------------------------------------------------------
slots = []
with open(a.slots) as fh:
    for r in csv.DictReader(fh):
        slots.append(dict(code=int(r['code'], 16), name=r['adobe_glyph_name'],
                          uni=int(r['unicode'][2:], 16), adv=round(int(r['adobe_width_per_1000']) * K)))
# where the Symbol slot's Unicode value is a private-use code, the STIX drawing used instead
# phi and phi1: Symbol shows the straight-stroke phi at 0x66 and the open (loop) phi at 0x6A.
# Unicode later swapped the reference pictures of U+03C6 and U+03D5, so take each drawing by
# looks, so old documents show what they always showed.
SOURCE = {'trademarkserif': 0x2122, 'integral': 'uni222B.up', 'phi': 0x3D5, 'phi1': 0x3C6}
for s in slots: s['src'] = SOURCE.get(s['name'], s['uni'])
S = {s['name']: s for s in slots}

def centred(u, adv):
    """Source glyph moved so the change in advance is split evenly between both sides."""
    srcadv = shm[u if isinstance(u, str) else scm[u]][0] * K
    return path_of(u, dx=(adv - srcadv) / 2)

glyphs = {}

# ordinary glyphs
SPECIAL = {'space', 'radicalex', 'arrowvertex', 'arrowhorizex', 'registerserif', 'copyrightserif',
           'registersans', 'copyrightsans', 'trademarksans', 'radical'}
PIECES = {'paren': ('parenlefttp', 'parenleftex', 'parenleftbt'),
          'parenR': ('parenrighttp', 'parenrightex', 'parenrightbt'),
          'bracket': ('bracketlefttp', 'bracketleftex', 'bracketleftbt'),
          'bracketR': ('bracketrighttp', 'bracketrightex', 'bracketrightbt'),
          'brace': ('bracelefttp', 'braceex', 'braceleftbt'),
          'braceR': ('bracerighttp', 'braceex', 'bracerightbt'),
          'integral': ('integraltp', 'integralex', 'integralbt')}
piece_names = {n for v in PIECES.values() for n in v} | {'braceleftmid', 'bracerightmid'}

for s in slots:
    n = s['name']
    if n in SPECIAL or n in piece_names: continue
    glyphs[n] = centred(s['src'], s['adv'])

glyphs['space'] = pathops.Path()

# Fit: Symbol's slots are narrower and its line shorter than STIX's display-style drawings in a few
# places. Windows cuts off ink below the descent, and ink far past the advance runs into the next
# character, so those glyphs are scaled down (uniformly, about the baseline) until they fit.
NOFIT = {'fraction'}            # the fraction slash is meant to reach under its neighbours
CONDENSE = {'integral'}         # text integral: narrowed rather than shrunk, keeps its height
LIM_TOP, LIM_BOT = ASC + 40, -DESC - 40   # Symbol itself reaches a little past both
SIDE = 0.035 * UPM              # ink may reach this far past either side of the advance
fitted = []
for s_ in slots:
    n = s_['name']
    if n not in glyphs or n in NOFIT or n == 'space': continue
    p = glyphs[n]; b = bounds(p); adv = s_['adv']; cx = adv / 2
    fy = min(1.0, (LIM_TOP / b[3]) if b[3] > LIM_TOP else 1.0, (LIM_BOT / b[1]) if b[1] < LIM_BOT else 1.0)
    w = b[2] - b[0]; fx = min(1.0, (adv + 2 * SIDE) / w)
    if n in CONDENSE:
        sx_, sy_ = fx, fy
    else:
        sx_ = sy_ = min(fx, fy)
    if sx_ < 0.999 or sy_ < 0.999:
        q = moved(p, -(b[0] + b[2]) / 2); q = moved(q, cx, 0, sx_, sy_)
        glyphs[n] = q; fitted.append((n, round(sx_, 3), round(sy_, 3)))
for f_ in fitted: log('fitted (x scale, y scale)', *f_)

# radical: its top rule must end exactly at the right edge so the extender (0x60) joins it
adv = S['radical']['adv']
p = path_of(0x221A); b = bounds(p)
fr = min(1.0, LIM_BOT / b[1]) if b[1] < LIM_BOT else 1.0
p = moved(p, 0, 0, fr, fr); b = bounds(p)
glyphs['radical'] = moved(p, adv - b[2])
log('radical scaled', round(fr, 3))
rule = src['MATH'].table.MathConstants.RadicalRuleThickness.Value * K * fr
top = b[3]
glyphs['radicalex'] = rect(0, top - rule, S['radicalex']['adv'], top)
log('radical rule', round(top - rule), round(top))

# arrow extenders: a stem/shaft that continues the arrows across lines or along a row
up = glyphs['arrowup']; ub = bounds(up)
# stem of the up arrow: slice just below the head
mid = (ub[1] + ub[3]) / 2
band = op(up, rect(ub[0], ub[1] + 1, ub[2], mid), pathops.PathOp.INTERSECTION)
bb = bounds(band)
glyphs['arrowvertex'] = rect(bb[0], -DESC, bb[2], ASC)
log('arrowvertex stem x', round(bb[0]), round(bb[2]))
rt = glyphs['arrowright']; rb = bounds(rt)
band = op(rt, rect(rb[0], rb[1], rb[0] + (rb[2] - rb[0]) * 0.3, rb[3]), pathops.PathOp.INTERSECTION)
bb = bounds(band)
glyphs['arrowhorizex'] = rect(0, bb[1], S['arrowhorizex']['adv'], bb[3])
# the shafts of the left and right arrows run to the edge of the cell, so an arrow followed by
# extenders (0xBE) reads as one long arrow with no gaps
for n, side in (('arrowleft', 'right'), ('arrowright', 'left')):
    p = glyphs[n]; b = bounds(p); adv = S[n]['adv']
    x0, x1 = (b[2] - 40, adv) if side == 'right' else (0, b[0] + 40)
    glyphs[n] = op(p, rect(x0, bb[1], x1, bb[3]), pathops.PathOp.UNION)
log('arrowhorizex shaft y', round(bb[1]), round(bb[3]))

# ---- circled R / C, serif and sans ---------------------------------------
cp = path_of(0xA9); cs = contours(cp)
cs.sort(key=lambda q: -(bounds(q)[2] - bounds(q)[0]))
ring = op(cs[0], cs[1], pathops.PathOp.XOR)
rb_ = bounds(ring); rcx = (rb_[0] + rb_[2]) / 2; rcy = (rb_[1] + rb_[3]) / 2
inner = bounds(cs[1])
def circled(letter_u, adv, letter_scale):
    r_ = moved(ring, adv / 2 - rcx)
    lp = path_of(letter_u, sx=K * letter_scale, sy=K * letter_scale)
    lb = bounds(lp)
    lp = moved(lp, adv / 2 - (lb[0] + lb[2]) / 2, rcy - (lb[1] + lb[3]) / 2)
    return op(r_, lp, pathops.PathOp.UNION)
glyphs['copyrightserif'] = centred(0xA9, S['copyrightserif']['adv'])
glyphs['registerserif'] = circled(0x52, S['registerserif']['adv'], 0.62)
glyphs['copyrightsans'] = circled(0x1D5A2, S['copyrightsans']['adv'], 0.62)
glyphs['registersans'] = circled(0x1D5B1, S['registersans']['adv'], 0.62)
# trademark sans: sans T and M sized and placed like the serif trademark
tm = glyphs['trademarkserif']; tb = bounds(tm)
h = tb[3] - tb[1]
T = path_of(0x1D5B3); M = path_of(0x1D5AC)
Tb = bounds(T); sc = h / (Tb[3] - Tb[1])
T = path_of(0x1D5B3, sx=K * sc, sy=K * sc); M = path_of(0x1D5AC, sx=K * sc, sy=K * sc)
Tb = bounds(T); Mb = bounds(M)
gap = h * 0.08
total = (Tb[2] - Tb[0]) + gap + (Mb[2] - Mb[0])
adv = S['trademarksans']['adv']; x0 = (adv - total) / 2
T = moved(T, x0 - Tb[0], tb[1] - Tb[1])
M = moved(M, x0 + (Tb[2] - Tb[0]) + gap - Mb[0], tb[1] - Mb[1])
glyphs['trademarksans'] = op(T, M, pathops.PathOp.UNION)

# ---- bracket, brace and integral pieces -----------------------------------
# Pieces stack one per text line: each one fills the line from -DESC to ASC, so a top piece,
# any number of extenders and a bottom piece on consecutive lines (single spacing) join up.
LINE = rect(-10000, -DESC, 10000, ASC)
def stem_x(p, at_bottom):
    b = bounds(p); h_ = b[3] - b[1]
    y0, y1 = (b[1], b[1] + max(h_ * 0.005, 4)) if at_bottom else (b[3] - max(h_ * 0.005, 4), b[3])
    s_ = op(p, rect(b[0] - 1, y0, b[2] + 1, y1), pathops.PathOp.INTERSECTION)
    sb = bounds(s_); return (sb[0] + sb[2]) / 2, sb[2] - sb[0]

def piece_group(tp, ex, bt):
    adv = S[tp]['adv']
    ptp = path_of(S[tp]['uni']); pbt = path_of(S[bt]['uni']); pex = path_of(S[ex]['uni'])
    # top: hook at the top of the line, stem cut at the bottom of the line
    b = bounds(ptp); ptp = moved(ptp, 0, ASC - b[3])
    b = bounds(pbt); pbt = moved(pbt, 0, -DESC - b[1])
    ptp = op(ptp, LINE, pathops.PathOp.INTERSECTION); pbt = op(pbt, LINE, pathops.PathOp.INTERSECTION)
    # centre the group on the top piece's ink, then line the other stems up with it
    b = bounds(ptp); dx = adv / 2 - (b[0] + b[2]) / 2
    ptp = moved(ptp, dx)
    cx, w = stem_x(ptp, True)
    c2, _ = stem_x(pbt, False); pbt = moved(pbt, cx - c2)
    eb = bounds(pex); ec = (eb[0] + eb[2]) / 2
    # centre the whole stack (top and bottom pieces together); braces put the stem in the middle
    # of the cell, because the Symbol encoding has one brace extender for both braces
    if tp.startswith('brace'):
        dx2 = adv / 2 - cx
    else:
        ub = bounds(op(ptp, pbt, pathops.PathOp.UNION)); dx2 = adv / 2 - (ub[0] + ub[2]) / 2
    ptp = moved(ptp, dx2); pbt = moved(pbt, dx2); cx += dx2
    pex = rect(cx - w / 2, -DESC, cx + w / 2, ASC)
    log(tp, 'stem centre', round(cx), 'width', round(w), '(STIX extender width', round(eb[2] - eb[0]), ')')
    return ptp, pex, pbt, cx

for key, (tp, ex, bt) in PIECES.items():
    a1, a2, a3, cx = piece_group(tp, ex, bt)
    glyphs[tp] = a1; glyphs[bt] = a3
    if ex not in glyphs: glyphs[ex] = a2
# brace middles: point centred on the line, cut to the line, stems lined up with the extender
for n, ref in (('braceleftmid', 'bracelefttp'), ('bracerightmid', 'bracerighttp')):
    p = path_of(S[n]['uni']); b = bounds(p)
    p = moved(p, 0, (ASC - DESC) / 2 - (b[1] + b[3]) / 2)
    p = op(p, LINE, pathops.PathOp.INTERSECTION)
    c1, _ = stem_x(p, True); c0, _ = stem_x(glyphs[ref], True)
    glyphs[n] = moved(p, c0 - c1)
# braceex is shared by both braces: centre it on the left brace stem (as in the Symbol encoding,
# where one extender serves both); check right brace stems line up too
cl, _ = stem_x(glyphs['bracelefttp'], True); cr, _ = stem_x(glyphs['bracerighttp'], True)
log('brace stems left/right', round(cl), round(cr))

# ---- assemble the font ------------------------------------------------------
order = ['.notdef'] + [s['name'] for s in slots]
glyf = {}
nd = op(rect(100, 0, 900, 1400), rect(200, 100, 800, 1300), pathops.PathOp.DIFFERENCE)
glyf['.notdef'] = to_glyph(nd)
metrics = {'.notdef': (1000, 100)}
over = []
for s in slots:
    n = s['name']; g = to_glyph(glyphs[n]); glyf[n] = g
    b = bounds(glyphs[n]) if n != 'space' else (0, 0, 0, 0)
    metrics[n] = (s['adv'], round(b[0]))
    if n != 'space':
        if b[0] < -0.05 * UPM or b[2] > s['adv'] + 0.05 * UPM:
            over.append((n, round(b[0]), round(b[2] - s['adv'])))
        if b[3] > ASC or b[1] < -DESC:
            log('ink past line', n, round(b[1]), round(b[3]))
for o_ in over: log('ink overhang (left, right past advance)', *o_)

fb = FontBuilder(UPM, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap({})
fb.setupGlyf(glyf)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=ASC, descent=-DESC, lineGap=0)
names = {
    'copyright': 'Copyright 2001-2021 The STIX Fonts Project Authors (https://github.com/stipub/stixfonts). Modifications (c) 2026 Rizonetech / Impossible OS.',
    'familyName': 'Sulfur Symbol', 'styleName': 'Regular',
    'uniqueFontIdentifier': '1.000;RZNT;SulfurSymbol-Regular',
    'fullName': 'Sulfur Symbol Regular', 'version': 'Version 1.000', 'psName': 'SulfurSymbol-Regular',
    'manufacturer': 'Rizonetech / Impossible OS (based on work by Tiro Typeworks Ltd)',
    'designer': 'Ross Mills, John Hudson & Paul Hanslow, Tiro Typeworks Ltd; with prior portions MicroPress Inc., and Coen Hoffman. Modifications: Rizonetech / Impossible OS.',
    'description': 'Symbol font for Impossible OS, standing in for Symbol: Greek letters and mathematical signs in the same slots. Based on an OFL-licensed math font from the STIX Fonts Project.',
    'vendorURL': 'https://rizonetech.com', 'designerURL': 'https://rizonetech.com',
    'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
    'licenseInfoURL': 'https://openfontlicense.org',
}
fb.setupNameTable(names, mac=False)
fb.setupOS2(sTypoAscender=ASC, sTypoDescender=-DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=DESC,
            achVendID='RZNT', fsType=0, version=4, fsSelection=0x40 | 0x80, usWeightClass=400, usWidthClass=5,
            ulCodePageRange1=1 << 31, ulCodePageRange2=0, ulUnicodeRange1=0, ulUnicodeRange2=0,
            ulUnicodeRange3=0, ulUnicodeRange4=0, sxHeight=round(src['OS/2'].sxHeight * K),
            sCapHeight=round(src['OS/2'].sCapHeight * K), usDefaultChar=0, usBreakChar=0x20,
            usMaxContext=0, usFirstCharIndex=0xF020, usLastCharIndex=0xF0FE)
fb.setupPost(keepGlyphNames=True, underlinePosition=-round(0.1 * UPM), underlineThickness=round(0.05 * UPM))
fb.setupDummyDSIG = None
f = fb.font
# PANOSE: Latin pictorial (5), as symbol fonts use
from fontTools.ttLib.tables.O_S_2f_2 import Panose
pn = Panose(); pn.bFamilyType = 5
for k in ('bSerifStyle', 'bWeight', 'bProportion', 'bContrast', 'bStrokeVariation', 'bArmStyle', 'bLetterForm', 'bMidline', 'bXHeight'):
    setattr(pn, k, 0)
pn.bProportion = 2   # pictorial family: Spacing 2 = proportional
f['OS/2'].panose = pn
f['OS/2'].xAvgCharWidth = round(sum(m[0] for k, m in metrics.items() if k != '.notdef') / len(slots))
# cmap: Windows symbol (3,0) at U+F0xx and the Mac (1,0) mirror at 0xxx, as symbol fonts are built
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4, cmap_format_0
c = newTable('cmap'); c.tableVersion = 0
t3 = cmap_format_4(4); t3.platformID, t3.platEncID, t3.language = 3, 0, 0
t3.cmap = {0xF000 + s['code']: s['name'] for s in slots}
t1 = cmap_format_0(0); t1.platformID, t1.platEncID, t1.language = 1, 0, 0
t1.cmap = {i: '.notdef' for i in range(256)}
for s in slots: t1.cmap[s['code']] = s['name']
c.tables = [t1, t3]
f['cmap'] = c
f['head'].fontRevision = 1.0
f['head'].created = f['head'].modified = 3880180800  # 15 Dec 2026, fixed for reproducible builds
gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; f['gasp'] = gasp
f.save(a.out)
if a.log:
    open(a.log, 'w').write('\n'.join(LOG) + '\n')
print('\n'.join(LOG))
print('wrote', a.out, len(order), 'glyphs')
