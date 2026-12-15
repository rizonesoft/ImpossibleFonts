"""Build Manganese Math 1.000 from STIX Two Math 2.12 (SIL OFL 1.1).

Usage: python3 -I build_manganese.py <stix.ttf> <out.ttf> <changes.txt>

What it does (all numbers are documented in docs/README.md):
  1. Renames the font (no "STIX" and no Reserved Font Name "TM Math" anywhere in the names).
  2. Sets layout constants in the MATH table to the values that Cambria Math uses for spacing
     (script sizes, limits, fractions, stacks, radical degree). Values tied to STIX's own glyph
     shapes (axis height, rule thickness, accent heights) stay as STIX has them.
  3. Makes the spacing accents ^ ~ ˆ ˜ ˇ stretch in MathML, like their combining forms already do.
  4. Makes the stacked chemistry arrows ⇄ ⇆ ⇉ ⇇ ⇌ ⇋ stretch, built from STIX's own arrow parts.
  5. Adds 13 subscript letters (U+2090-209C) and ⟊ ⟎ ⟏.
  6. Sets line metrics (hhea/typo) to Cambria Math's line spacing; win metrics stay STIX's.
No outline or MATH variant data is taken from Cambria Math; only the numbers listed in CAMBRIA below.
"""
import sys, copy
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.timeTools import timestampFromString
import pathops

SRC, OUT, LOG = sys.argv[1], sys.argv[2], sys.argv[3]
f = TTFont(SRC)
UPM = f['head'].unitsPerEm
glyf = f['glyf']; hmtx = f['hmtx']
order = list(f.getGlyphOrder())
cmap = f.getBestCmap()
log = []

# ---------------------------------------------------------------- 1. names
VERSION = '1.000'
FAM = 'Manganese Math'; PS = 'ManganeseMath-Regular'
names = {
    0: 'Copyright 2001-2021 The STIX Fonts Project Authors (https://github.com/stipub/stixfonts). Modifications (c) 2026 Rizonetech / Impossible OS.',
    1: FAM, 2: 'Regular', 3: '%s;RZNT;%s' % (VERSION, PS), 4: FAM + ' Regular', 5: 'Version %s' % VERSION, 6: PS,
    8: 'Rizonetech / Impossible OS (based on work by Tiro Typeworks Ltd)',
    9: 'Ross Mills, John Hudson & Paul Hanslow, Tiro Typeworks Ltd; with prior portions MicroPress Inc., and Coen Hoffman. Modifications: Rizonetech / Impossible OS.',
    10: 'Math font for Impossible OS, standing in for Cambria Math. Based on an OFL-licensed math font from the STIX Fonts Project.',
    11: 'https://rizonetech.com', 12: 'https://rizonetech.com',
    13: 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
    14: 'https://openfontlicense.org',
}
f['name'].names = []
for nid, s in names.items():
    f['name'].setName(s, nid, 3, 1, 0x409)
for n in f['name'].names:
    t = n.toUnicode()
    assert 'STIX' not in t.replace('STIX Fonts Project', '') and 'TM Math' not in t, t
os2 = f['OS/2']
os2.achVendID = 'RZNT'; os2.fsType = 0
f['head'].fontRevision = float(VERSION)
f['head'].created = f['head'].modified = timestampFromString('Tue Dec 15 12:00:00 2026')

# ---------------------------------------------------------------- 2. MATH constants
# Cambria Math values, per em, read from the user's own copy (numbers only).
CAMBRIA = {
    'ScriptPercentScaleDown': 73, 'ScriptScriptPercentScaleDown': 60,
    'DelimitedSubFormulaMinHeight': 1.465, 'DisplayOperatorMinHeight': 1.221,
    'SubscriptShiftDown': 0.204, 'SubscriptTopMax': 0.371, 'SubscriptBaselineDropMin': 0.156,
    'SuperscriptShiftUp': 0.366, 'SuperscriptShiftUpCramped': 0.300, 'SuperscriptBottomMin': 0.117,
    'SuperscriptBaselineDropMax': 0.225, 'SubSuperscriptGapMin': 0.146, 'SuperscriptBottomMaxWithSubscript': 0.374,
    'SpaceAfterScript': 0.042,
    'UpperLimitGapMin': 0.065, 'UpperLimitBaselineRiseMin': 0.244, 'LowerLimitGapMin': 0.065, 'LowerLimitBaselineDropMin': 0.605,
    'StackTopShiftUp': 0.459, 'StackTopDisplayStyleShiftUp': 0.757, 'StackBottomShiftDown': 0.376,
    'StackBottomDisplayStyleShiftDown': 0.669, 'StackGapMin': 0.195, 'StackDisplayStyleGapMin': 0.322,
    'StretchStackTopShiftUp': 0.781, 'StretchStackBottomShiftDown': 0.576,
    'FractionNumeratorShiftUp': 0.586, 'FractionNumeratorDisplayStyleShiftUp': 0.757,
    'FractionDenominatorShiftDown': 0.503, 'FractionDenominatorDisplayStyleShiftDown': 0.669,
    'FractionNumDisplayStyleGapMin': 0.127, 'FractionDenomDisplayStyleGapMin': 0.127,
    'SkewedFractionHorizontalGap': 0.391,
    'OverbarVerticalGap': 0.168, 'UnderbarVerticalGap': 0.168,
    'RadicalVerticalGap': 0.081, 'RadicalDisplayStyleVerticalGap': 0.168,
    'RadicalKernAfterDegree': -0.312, 'RadicalDegreeBottomRaisePercent': 65,
}
MC = f['MATH'].table.MathConstants
for k, v in CAMBRIA.items():
    cur = getattr(MC, k)
    new = v if 'Percent' in k else round(v * UPM)
    old = getattr(cur, 'Value', cur)
    if hasattr(cur, 'Value'):
        cur.Value = new
    else:
        setattr(MC, k, new)
    log.append('MATH %s: %s -> %s' % (k, old, new))

# ---------------------------------------------------------------- helpers
def add_glyph(name, g, adv, lsb=None):
    glyf.glyphs[name] = g
    if name not in order:
        order.append(name)
    if lsb is None:
        g.recalcBounds(glyf) if not g.isComposite() else None
        lsb = getattr(g, 'xMin', 0) if g.numberOfContours else 0
    hmtx.metrics[name] = (adv, lsb)

def composite(parts):
    """parts: list of (glyphName, dx, dy, scale)"""
    g = Glyph(); g.numberOfContours = -1; g.components = []
    for (gn, dx, dy, sc) in parts:
        c = GlyphComponent(); c.glyphName = gn; c.x = round(dx); c.y = round(dy); c.flags = 0x4
        if sc != 1:
            c.transform = [[sc, 0], [0, sc]]
        g.components.append(c)
    return g

gs = lambda: f.getGlyphSet()
def bounds(gn):
    p = BoundsPen(f.getGlyphSet()); f.getGlyphSet()[gn].draw(p); return p.bounds

def outline_glyph(drawfn):
    """drawfn(pen) draws into a pathops path; returns a simple quadratic TT glyph with overlaps removed."""
    path = pathops.Path(); drawfn(path.getPen(glyphSet=f.getGlyphSet()))
    path.simplify()
    tt = TTGlyphPen(None); path.draw(Cu2QuPen(tt, 1.0, reverse_direction=True))
    return tt.glyph()

def emboldened(parts, extra):
    """Draw scaled components and add `extra` units of stroke weight (half on each side)."""
    def draw(pen):
        p = pathops.Path(); pp = p.getPen(glyphSet=f.getGlyphSet())
        for gn, dx, dy, sc in parts:
            f.getGlyphSet()[gn].draw(TransformPen(pp, (sc, 0, 0, sc, dx, dy)))
        p.simplify()
        s = pathops.Path(p); s.stroke(extra, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); s.convertConicsToQuads()
        u = pathops.op(p, s, pathops.PathOp.UNION)
        u.convertConicsToQuads(); u.draw(pen)
    return outline_glyph(draw)

def rect(pen, x0, y0, x1, y1):
    pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()

new_cmap = {}

# ---------------------------------------------------------------- 3. stretchy spacing accents and macrons
MV = f['MATH'].table.MathVariants
hcov = list(MV.HorizGlyphCoverage.glyphs); hcon = list(MV.HorizGlyphConstruction)
def construction_of(gn):
    return hcon[hcov.index(gn)]
def add_horiz(gn, con):
    if gn in hcov:
        hcon[hcov.index(gn)] = con
    else:
        hcov.append(gn); hcon.append(con)

def con_from(base_first, src_gn):
    """New construction: base glyph first, then src's larger variants (STIX's own), and src's assembly if any."""
    src = construction_of(src_gn)
    c = ot.MathGlyphConstruction()
    recs = []
    r = ot.MathGlyphVariantRecord(); r.VariantGlyph = base_first; r.AdvanceMeasurement = hmtx[base_first][0]; recs.append(r)
    for v in src.MathGlyphVariantRecord[1:]:
        r = ot.MathGlyphVariantRecord(); r.VariantGlyph = v.VariantGlyph; r.AdvanceMeasurement = v.AdvanceMeasurement; recs.append(r)
    c.MathGlyphVariantRecord = recs; c.VariantCount = len(recs)
    c.GlyphAssembly = copy.deepcopy(src.GlyphAssembly) if src.GlyphAssembly else None
    return c

for spacing, base_first, src in (('asciicircum', 'circumflex', 'uni0302'), ('circumflex', 'circumflex', 'uni0302'),
                                 ('asciitilde', 'tilde', 'uni0303'), ('tilde', 'tilde', 'uni0303'),
                                 ('caron', 'caron', 'uni030C')):
    add_horiz(spacing, con_from(base_first, src))
    log.append('stretchy accent: %s (first size %s, then %s sizes)' % (spacing, base_first, src))

# (A stretchy macron was tried and dropped: in the WebKit test it sat too high above the base.)

# ---------------------------------------------------------------- 4. stacked chemistry arrows
# Each single arrow in STIX stretches as [bar extender, head] (rightward) or [head, bar extender] (leftward).
def parts_of(gn):
    return construction_of(gn).GlyphAssembly.PartRecords
def ink(gn):
    b = bounds(gn); return b
def bar_fill(gn_bar, x_from, x_to, dy, align):
    """Copies of the bar extender covering x_from..x_to at vertical shift dy.
    align='start': first copy starts at x_from (overhang goes right, into the extender's area);
    align='end': last copy ends at x_to (overhang goes left)."""
    w = hmtx[gn_bar][0]; out = []
    if align == 'start':
        x = x_from
        while x < x_to: out.append((gn_bar, x, dy, 1)); x += w - 50
    else:
        x = x_to - w
        while x + w > x_from: out.append((gn_bar, x, dy, 1)); x -= w - 50
    return out

def stacked(top, bot, d, newname_base):
    """top/bot: single-arrow glyph names (each stretchy). d: vertical shift (+d top, -d bottom)."""
    tp, bp = parts_of(top), parts_of(bot)
    t_right = tp[-1].PartFlags == 0   # head last -> points right
    b_right = bp[-1].PartFlags == 0
    t_head = tp[-1] if t_right else tp[0]; b_head = bp[-1] if b_right else bp[0]
    t_ext = [p for p in tp if p.PartFlags][0]; b_ext = [p for p in bp if p.PartFlags][0]
    E = t_ext.glyph; Ew = t_ext.FullAdvance
    parts = []
    eb = bounds(E)   # the bar's own height (y 225..293 in STIX)
    def mk(name, comps, adv, rects=()):
        # Parts keep all ink inside their own advance, because renderers place the
        # extender from the end parts' ink edges. New bar pieces are plain rectangles.
        def draw(pen):
            gsx = f.getGlyphSet()
            for gn, dx, dy, sc in comps:
                gsx[gn].draw(TransformPen(pen, (sc, 0, 0, sc, dx, dy)))
            for x0, x1, dy in rects:
                rect(pen, x0, eb[1] + dy, x1, eb[3] + dy)
        add_glyph(name, outline_glyph(draw), adv, 0)
        return name
    ext = mk(newname_base + '.ext', [(t_ext.glyph, 0, d, 1), (b_ext.glyph, 0, -d, 1)], Ew)
    def rec(gn, start, end, adv, flag):
        p = ot.GlyphPartRecord(); p.glyph = gn; p.StartConnectorLength = start; p.EndConnectorLength = end
        p.FullAdvance = adv; p.PartFlags = flag; return p
    left_heads = [(t_head, d)] if not t_right else []
    left_heads += [(b_head, -d)] if not b_right else []
    right_heads = [(t_head, d)] if t_right else []
    right_heads += [(b_head, -d)] if b_right else []
    seq = []
    if left_heads:
        w = max(h.FullAdvance for h, _ in left_heads)
        comps = [(h.glyph, w - h.FullAdvance, dy, 1) for h, dy in left_heads]
        rects = []
        if len(left_heads) == 1:  # the other arrow's bar runs from this head's tip to the part's edge
            tipx = ink(left_heads[0][0].glyph)[0] + (w - left_heads[0][0].FullAdvance)
            rects.append((tipx, w, d if left_heads[0][1] < 0 else -d))
        g = mk(newname_base + '.l', comps, w, rects)
        seq.append(rec(g, 0, 200, w, 0))
    seq.append(rec(ext, 250, 250, Ew, 1))
    if right_heads:
        w = max(h.FullAdvance for h, _ in right_heads)
        comps = [(h.glyph, 0, dy, 1) for h, dy in right_heads]
        rects = []
        if len(right_heads) == 1:
            tipx = ink(right_heads[0][0].glyph)[2]
            rects.append((0, tipx, d if right_heads[0][1] < 0 else -d))
        g = mk(newname_base + '.r', comps, w, rects)
        seq.append(rec(g, 200, 0, w, 0))
    c = ot.MathGlyphConstruction()
    r = ot.MathGlyphVariantRecord(); r.VariantGlyph = newname_base; r.AdvanceMeasurement = hmtx[newname_base][0]
    c.MathGlyphVariantRecord = [r]; c.VariantCount = 1
    a = ot.GlyphAssembly(); a.ItalicsCorrection = ot.MathValueRecord(); a.ItalicsCorrection.Value = 0
    a.PartRecords = seq; a.PartCount = len(seq); c.GlyphAssembly = a
    add_horiz(newname_base, c)
    return [p.glyph for p in seq]

flat = []
for u, top, bot, d in ((0x21C4, 'uni2192', 'uni2190', 153), (0x21C6, 'uni2190', 'uni2192', 153),
                       (0x21C9, 'uni2192', 'uni2192', 153), (0x21C7, 'uni2190', 'uni2190', 153),
                       (0x21CC, 'uni21C0', 'uni21BD', 46), (0x21CB, 'uni21BC', 'uni21C1', 46)):
    gn = cmap[u]
    flat += stacked(top, bot, d, gn)
    log.append('stretchy arrow: U+%04X %s from %s over %s' % (u, chr(u), top, bot))

# ---------------------------------------------------------------- 5. new characters
SUP2INF = -481   # STIX: superior letters sit on y=252, inferior figures on y=-229
SCALE = 0.80; EXTRA = 6.6   # n stem 83 -> 66.4 scaled; designed superior stem 73
designed = {0x2093: 'uni02E3', 0x2095: 'uni02B0', 0x2097: 'uni02E1', 0x2099: 'nsuperior', 0x209B: 'uni02E2'}
scaled = {0x2090: 'a', 0x2091: 'e', 0x2092: 'o', 0x2094: cmap.get(0x0259), 0x2096: 'k', 0x2098: 'm', 0x209A: 'p', 0x209C: 't'}
for u, src in designed.items():
    nm = 'uni%04X' % u
    add_glyph(nm, composite([(src, 0, SUP2INF, 1)]), hmtx[src][0], hmtx[src][1])
    new_cmap[u] = nm; log.append('U+%04X %s: STIX superior %s moved to the subscript position' % (u, chr(u), src))
for u, src in scaled.items():
    nm = 'uni%04X' % u
    g = emboldened([(src, 0, -229 - (0 if src not in ('p',) else 0), SCALE)], EXTRA)
    g.recalcBounds(glyf)
    adv = round(hmtx[src][0] * SCALE + EXTRA)
    # shift so side bearings scale with the letter
    add_glyph(nm, g, adv)
    new_cmap[u] = nm; log.append('U+%04X %s: STIX %s at 80%%, stroke weight raised to match the designed superiors' % (u, chr(u), src))

# ⟊ U+27CA vertical bar with horizontal stroke: STIX ∣ plus a new rule-weight crossbar
bar = cmap[0x2223]; bb = bounds(bar); axis = MC.AxisHeight.Value; rt = MC.FractionRuleThickness.Value
W = 400; cx = W / 2; bw = bb[2] - bb[0]
def draw27CA(pen):
    gsx = f.getGlyphSet(); gsx[bar].draw(TransformPen(pen, (1, 0, 0, 1, cx - (bb[0] + bw / 2), 0)))
    rect(pen, cx - 140, axis - rt / 2, cx + 140, axis + rt / 2)
add_glyph('uni27CA', outline_glyph(draw27CA), W); new_cmap[0x27CA] = 'uni27CA'
# ⟎ ⟏: STIX □ with ∧ / ∨ inside, weight matched to the box
box = cmap[0x25A1]; xb = bounds(box)
for u, op in ((0x27CE, cmap[0x2227]), (0x27CF, cmap[0x2228])):
    ob = bounds(op); sc = 0.68
    dx = (xb[0] + xb[2]) / 2 - sc * (ob[0] + ob[2]) / 2; dy = (xb[1] + xb[3]) / 2 - sc * (ob[1] + ob[3]) / 2
    inner = emboldened([(op, dx, dy, sc)], 8)
    def drawbox(pen, inner=inner):
        f.getGlyphSet()[box].draw(pen)
        inner.draw(pen, glyf)
    nm = 'uni%04X' % u
    add_glyph(nm, outline_glyph(drawbox), hmtx[box][0]); new_cmap[u] = nm
    log.append('U+%04X %s: STIX square with %s inside' % (u, chr(u), op))

# ---------------------------------------------------------------- write tables back
f.setGlyphOrder(order)
glyf.glyphOrder = order
# keep MATH coverage sorted by glyph id, with constructions in the same order
gid = {g: i for i, g in enumerate(order)}
pairs = sorted(zip(hcov, hcon), key=lambda p: gid[p[0]])
MV.HorizGlyphCoverage.glyphs = [p[0] for p in pairs]
MV.HorizGlyphConstruction = [p[1] for p in pairs]; MV.HorizGlyphCount = len(pairs)
for t in f['cmap'].tables:
    if t.isUnicode():
        for u, g in new_cmap.items():
            if t.format in (4,) and u > 0xFFFF: continue
            t.cmap[u] = g
if 'post' in f and f['post'].formatType == 2.0:
    f['post'].extraNames = []; f['post'].mapping = {}
# composite stacked-arrow parts -> simple outlines (no overlaps left for old rasterizers)
for g in flat:
    _gs = f.getGlyphSet()
    glyf.glyphs[g] = outline_glyph(lambda pen, g=g, _gs=_gs: _gs[g].draw(pen))
for g in flat:
    gg = glyf[g]; assert not gg.isComposite(), g
    gg.recalcBounds(glyf); hmtx.metrics[g] = (hmtx[g][0], gg.xMin if gg.numberOfContours else 0)

# ---------------------------------------------------------------- 6. line metrics
hhea = f['hhea']
for name, val in (('ascent', 779), ('descent', -222), ('lineGap', 172)):
    log.append('hhea %s: %s -> %s' % (name, getattr(hhea, name), val)); setattr(hhea, name, val)
log.append('OS/2 typo: %s/%s/%s -> 779/-222/172' % (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap))
os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = 779, -222, 172
os2.ulUnicodeRange2 |= 0  # unchanged blocks
f['head'].checkSumAdjustment = 0
# Decompose composites whose components are scaled or flipped (fontbakery transformed_components)
from fontTools.pens.recordingPen import DecomposingRecordingPen as _DRP
from fontTools.pens.ttGlyphPen import TTGlyphPen as _TTP
_gs=f.getGlyphSet(); _glyf=f['glyf']; _fixed=[]
for _n in f.getGlyphOrder():
    _g=_glyf[_n]
    if _g.isComposite() and any(getattr(c,'transform',None) is not None and [list(r) for r in c.transform]!=[[1,0],[0,1]] for c in _g.components):
        _r=_DRP(_gs); _gs[_n].draw(_r); _p=_TTP(None); _r.replay(_p); _glyf[_n]=_p.glyph(); _fixed.append(_n)
log.append('decomposed %d composites with scaled/flipped components: %s'%(len(_fixed),' '.join(_fixed)))
f.save(OUT)
open(LOG, 'w').write('\n'.join(log) + '\n')
print('glyphs', len(order), 'new cmap', len(new_cmap), 'log lines', len(log))
