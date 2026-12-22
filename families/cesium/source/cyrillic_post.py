"""Cesium's Cyrillic, after respacing: kerning, accent anchors, capital spacing and script features.

Adventor has no Cyrillic, so it has no Cyrillic kerning or anchors. Each Cyrillic letter gets those of the Latin letter
whose side (or whole shape) it shares: the gap a kerned Latin pair leaves between its inks is kept for the Cyrillic
pair that has the same sides, so Г А kerns like T A and у . like y . does. Accent anchors (for combining accents such
as the stress mark) are copied from the same model letter, moved to the Cyrillic letter's centre and above
its dots. An acute over і stands on the dotless i, and over ї it composes to the Latin drawing of the same shape.
Works on the respaced font (2048 units per em)."""
import io
import math
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.otlLib.builder import buildCoverage, buildLookup, buildPairPosGlyphs, buildSingleSubstSubtable, buildValue
from fontTools.ttLib.tables import otTables as ot

# side models: (right side model, left side model), Latin characters; a space = no kerning on that side
# The legs of л stand wide at the baseline, so no small Latin letter has its sides. As v it ran into А, Д and Л.
CAP = {
    0x410: 'AA', 0x411: 'BH', 0x412: 'BH', 0x413: 'TH', 0x414: 'AA', 0x415: 'EH', 0x401: 'EH', 0x416: 'KX',
    0x417: 'B ', 0x418: 'HH', 0x419: 'HH', 0x41A: 'KH', 0x41B: 'AA', 0x41C: 'MM', 0x41D: 'HH', 0x41E: 'OO',
    0x41F: 'HH', 0x420: 'PH', 0x421: 'CO', 0x422: 'TT', 0x423: 'YY', 0x424: 'OO', 0x425: 'XX', 0x426: 'HH',
    0x427: 'H ', 0x428: 'HH', 0x429: 'HH', 0x42A: 'BT', 0x42B: 'HH', 0x42C: 'BH', 0x42D: 'O ', 0x42E: 'OH',
    0x42F: 'H ', 0x402: ' T', 0x403: 'TH', 0x404: 'CO', 0x405: 'SS', 0x406: 'II', 0x407: 'II', 0x408: 'JJ',
    0x409: 'BA', 0x40A: 'BH', 0x40B: 'HT', 0x40C: 'KH', 0x40E: 'YY', 0x40F: 'HH', 0x490: 'TH',
}
LOW = {
    0x430: 'aa', 0x431: 'oo', 0x432: 'bn', 0x433: 'rn', 0x434: '  ', 0x435: 'ee', 0x451: 'ee', 0x436: 'kx',
    0x437: '  ', 0x438: 'nn', 0x439: 'nn', 0x43A: 'kn', 0x43B: '  ', 0x43C: 'nn', 0x43D: 'nn', 0x43E: 'oo',
    0x43F: 'nn', 0x440: 'pp', 0x441: 'cc', 0x442: '  ', 0x443: 'yy', 0x444: 'oo', 0x445: 'xx', 0x446: 'nn',
    0x447: 'n ', 0x448: 'nn', 0x449: 'nn', 0x44A: 'b ', 0x44B: 'nn', 0x44C: 'bn', 0x44D: 'o ', 0x44E: 'on',
    0x44F: 'n ', 0x452: ' h', 0x453: 'rn', 0x454: 'co', 0x455: 'ss', 0x456: 'ii', 0x457: 'ii', 0x458: 'jj',
    0x459: 'b ', 0x45A: 'bn', 0x45B: 'nh', 0x45C: 'kn', 0x45E: 'yy', 0x45F: 'nn', 0x491: 'rn',
}
PUNCT = '.,:;!?)]}»«"\'-\u2013\u2014’”“‘'
ANCHOR = {**{cp: 'H' for cp in CAP}, **{cp: 'n' for cp in LOW}}
ANCHOR.update({0x452: 'h', 0x45B: 'h', 0x402: 'T', 0x40B: 'T'})


def _bounds(f, g):
    gs = f.getGlyphSet(); p = BoundsPen(gs); gs[g].draw(p); return p.bounds


def _shaper(f):
    b = io.BytesIO(); f.save(b)
    data = b.getvalue()
    return hb.Font(hb.Face(hb.Blob(data))), data


def _kern(hf, a, b):
    out = []
    for kern in (True, False):
        buf = hb.Buffer(); buf.add_str(a + b); buf.guess_segment_properties()
        hb.shape(hf, buf, {'kern': kern})
        out.append(buf.glyph_positions[0].x_advance + buf.glyph_positions[1].x_offset)
    return out[0] - out[1]


def kerning(f):
    cm = f.getBestCmap(); hm = f['hmtx']
    hf, _keep = _shaper(f)
    side = {}
    for cp, (r, l) in {**CAP, **LOW}.items():
        side[cp] = (r.strip() or None, l.strip() or None)
    def rsb(g):
        b = _bounds(f, g); return hm[g][0] - b[2]
    def lsb(g):
        return _bounds(f, g)[0]
    sbcache = {}
    def sb(g):
        if g not in sbcache:
            sbcache[g] = (lsb(g), rsb(g))
        return sbcache[g]
    lefts = [(cp, side[cp][0]) for cp in side if side[cp][0]] + [(ord(p), p) for p in PUNCT if ord(p) in cm]
    rights = [(cp, side[cp][1]) for cp in side if side[cp][1]] + [(ord(p), p) for p in PUNCT if ord(p) in cm]
    pairs = {}
    model_kern = {}
    for lc, lm in lefts:
        for rc, rm in rights:
            if lc not in side and rc not in side:
                continue          # punctuation pairs keep Adventor's own kerning
            key = (lm, rm)
            if key not in model_kern:
                model_kern[key] = _kern(hf, lm, rm)
            v = model_kern[key]
            if not v:
                continue
            gL, gR = cm[lc], cm[rc]
            mL, mR = cm[ord(lm)], cm[ord(rm)]
            nv = v + (sb(mL)[1] - sb(gL)[1]) + (sb(mR)[0] - sb(gR)[0])
            nv = int(round(nv))
            if abs(nv) >= 8:
                pairs[(gL, gR)] = (buildValue({'XAdvance': nv}), None)
    gmap = {g: i for i, g in enumerate(f.getGlyphOrder())}
    subs = buildPairPosGlyphs(pairs, gmap)
    lk = buildLookup(subs)
    G = f['GPOS'].table
    G.LookupList.Lookup.append(lk); G.LookupList.LookupCount = len(G.LookupList.Lookup)
    idx = len(G.LookupList.Lookup) - 1
    for fr in G.FeatureList.FeatureRecord:
        if fr.FeatureTag == 'kern':
            fr.Feature.LookupListIndex.append(idx); fr.Feature.LookupCount += 1
    return len(pairs)


def _sorted_by_gid(f, glyphs, recs):
    order = {g: i for i, g in enumerate(f.getGlyphOrder())}
    z = sorted(zip(glyphs, recs), key=lambda t: order[t[0]])
    return [a for a, _ in z], [b for _, b in z]


def anchors(f, cyr_glyphs):
    """add the Cyrillic letters as bases to every mark-to-base lookup, copying the model letter's anchors

    An anchor keeps its place against the middle of the letter, measured along the slope of an oblique style. Over a
    letter with dots or an accent it rises by the extra height."""
    cm = f.getBestCmap(); glyf = f['glyf']
    slope = math.tan(math.radians(-f['post'].italicAngle)); boxes = {}
    def box(g):
        if g not in boxes:
            gs = f.getGlyphSet(); p = BoundsPen(gs)
            gs[g].draw(TransformPen(p, (1, 0, -slope, 1, 0, 0)))
            boxes[g] = p.bounds
        return boxes[g]
    rev = {g: cp for cp, g in cm.items()}
    G = f['GPOS'].table
    added = 0
    for lk in G.LookupList.Lookup:
        for st in lk.SubTable:
            if lk.LookupType == 9:
                if st.ExtensionLookupType != 4:
                    continue
                st = st.ExtSubTable
            elif lk.LookupType != 4:
                continue
            bases = list(st.BaseCoverage.glyphs)
            recs = list(st.BaseArray.BaseRecord)
            have = dict(zip(bases, recs))
            mb_middle = lambda g: (box(g)[1] + box(g)[3]) / 2
            for g in cyr_glyphs:
                if g in have:
                    continue
                gl = glyf[g]
                if gl.isComposite() and len(gl.components) == 1 and gl.components[0].glyphName in have:
                    model = gl.components[0].glyphName; dx = gl.components[0].x; rise = 0
                else:
                    cp = rev.get(g)
                    model = cm.get(ord(ANCHOR.get(cp, 'H')))
                    mb = box(model); gb = box(g)
                    dx = (gb[0] + gb[2]) / 2 - (mb[0] + mb[2]) / 2
                    rise = max(0, gb[3] - mb[3])
                if model not in have:
                    continue
                src = have[model]
                r = ot.BaseRecord()
                r.BaseAnchor = []
                for a in src.BaseAnchor:
                    if a is None:
                        r.BaseAnchor.append(None); continue
                    up = rise if a.YCoordinate > mb_middle(model) else 0
                    n = ot.Anchor(); n.Format = 1
                    n.XCoordinate = int(round(a.XCoordinate + dx + slope * up))
                    n.YCoordinate = int(round(a.YCoordinate + up))
                    r.BaseAnchor.append(n)
                bases.append(g); recs.append(r); added += 1
            bases, recs = _sorted_by_gid(f, bases, recs)
            st.BaseCoverage.glyphs = bases
            st.BaseArray.BaseRecord = recs; st.BaseArray.BaseCount = len(recs)
    return added


STRESSED = {0x457: 0x1E2F, 0x407: 0x1E2E}


def stressed(f):
    """An acute replaces the dot of і, as Unicode asks, and stands above the two dots of ї and Ї.

    ї and Ї compose to the drawings that Latin has for the same shapes. і becomes the dotless i, whose anchor holds the
    accent where it stands over other letters. Latin í has it further to the left in the bold styles."""
    cm = f.getBestCmap()
    G = f['GSUB'].table
    ccmp = {i for r in G.FeatureList.FeatureRecord if r.FeatureTag == 'ccmp' for i in r.Feature.LookupListIndex}
    [table] = [getattr(st, 'ExtSubTable', st) for i in ccmp for st in G.LookupList.Lookup[i].SubTable
               if getattr(st, 'ExtSubTable', st).LookupType == 4]
    for cp, whole in STRESSED.items():
        lig = ot.Ligature()
        lig.LigGlyph, lig.Component, lig.CompCount = cm[whole], [cm[0x301]], 2
        table.ligatures[cm[cp]] = [lig]
    swap = buildLookup([buildSingleSubstSubtable({cm[0x456]: cm[0x131]})])
    rule = ot.ChainContextSubst()
    rule.Format, order = 3, f.getReverseGlyphMap()
    rule.BacktrackCoverage, rule.BacktrackGlyphCount = [], 0
    rule.InputCoverage, rule.InputGlyphCount = [buildCoverage([cm[0x456]], order)], 1
    rule.LookAheadCoverage, rule.LookAheadGlyphCount = [buildCoverage([cm[0x301]], order)], 1
    act = ot.SubstLookupRecord()
    act.SequenceIndex, act.LookupListIndex = 0, len(G.LookupList.Lookup)
    rule.SubstLookupRecord, rule.SubstCount = [act], 1
    G.LookupList.Lookup += [swap, buildLookup([rule])]
    G.LookupList.LookupCount = len(G.LookupList.Lookup)
    for r in G.FeatureList.FeatureRecord:
        if r.FeatureTag == 'ccmp':
            r.Feature.LookupListIndex.append(act.LookupListIndex + 1)
            r.Feature.LookupCount = len(r.Feature.LookupListIndex)


def capital_spacing(f):
    """the cpsp feature (extra space between capitals) for the Cyrillic capitals too"""
    cm = f.getBestCmap()
    caps = [cm[cp] for cp in CAP if cp in cm]
    G = f['GPOS'].table
    n = 0
    for fr in G.FeatureList.FeatureRecord:
        if fr.FeatureTag != 'cpsp':
            continue
        for i in fr.Feature.LookupListIndex:
            lk = G.LookupList.Lookup[i]
            for st in lk.SubTable:
                if lk.LookupType == 1 and st.Format == 1:
                    have = set(st.Coverage.glyphs)
                    new = [g for g in caps if g not in have]
                    order = {g: k for k, g in enumerate(f.getGlyphOrder())}
                    st.Coverage.glyphs = sorted(list(have) + new, key=order.get)
                    n += len(new)
    return n


def script_features(f):
    """Give the Cyrillic script every feature of the default script.

    TeX Gyre Adventor lists the size feature alone for it in GPOS and nine features in GSUB, so kerning, accents and
    figure styles never reached Cyrillic text. The record of the default script replaces one with the same tag, because
    a shaper takes only one of the two."""
    for tag in ('GSUB', 'GPOS'):
        t = f[tag].table
        features = t.FeatureList.FeatureRecord
        scripts = {r.ScriptTag: r.Script for r in t.ScriptList.ScriptRecord}
        default = scripts['DFLT'].DefaultLangSys.FeatureIndex
        shared = {features[i].FeatureTag for i in default}
        script = scripts['cyrl']
        for lang in (script.DefaultLangSys, *(r.LangSys for r in script.LangSysRecord)):
            own = [i for i in lang.FeatureIndex if features[i].FeatureTag not in shared]
            lang.FeatureIndex = sorted([*own, *default])
            lang.FeatureCount = len(lang.FeatureIndex)


def tidy(f, cyr_glyphs):
    # drop zero-length segments (repeated on-curve points) left by the outline maths
    glyf = f['glyf']; n = 0
    for g in cyr_glyphs:
        gl = glyf[g]
        if gl.isComposite() or gl.numberOfContours <= 0:
            continue
        coords, ends, flags = gl.getCoordinates(glyf)
        pts, fl, newends, start = [], [], [], 0
        for e in ends:
            c = list(zip(coords[start:e + 1], flags[start:e + 1])); start = e + 1
            out = []
            for i, (pt, fg) in enumerate(c):
                if out and (fg & 1) and (out[-1][1] & 1) and tuple(out[-1][0]) == tuple(pt):
                    n += 1; continue
                out.append((pt, fg))
            while len(out) > 1 and (out[0][1] & 1) and (out[-1][1] & 1) and tuple(out[0][0]) == tuple(out[-1][0]):
                out.pop(); n += 1
            pts += [p for p, _ in out]; fl += [x for _, x in out]; newends.append(len(pts) - 1)
        from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
        import array
        gl.coordinates = GlyphCoordinates(pts); gl.flags = array.array('B', fl); gl.endPtsOfContours = newends
        gl.recalcBounds(glyf)
    return n


def finish(f, cyr_glyphs):
    tidy(f, cyr_glyphs)
    a = anchors(f, cyr_glyphs)
    stressed(f)
    c = capital_spacing(f)
    k = kerning(f)
    script_features(f)
    return k, a, c
