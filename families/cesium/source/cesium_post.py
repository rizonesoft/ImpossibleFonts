"""Cesium only: changes made after respacing so Cesium sets text like Century Gothic.

1. Century Gothic has no ligatures, so TeX Gyre Adventor's standard ligatures (fi, fl, ff, ffi, ffl, fk, IJ, ij)
   move from the on-by-default liga feature to the optional dlig feature, so default text has Century Gothic's
   line lengths.
2. TeX Gyre Adventor's frac feature only knows the ready-made fractions (1/2, 1/4 ...). It is replaced by a
   contextual one that builds any fraction from numerator and denominator figures, and numr, dnom, sups, subs,
   sinf and ordn are added, as Cesium 1.000 had them.
"""
import math
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables import otTables as ot
from fontlib_ces import merge_fea

DIGITS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']


def _langsystems(table):
    for sr in table.ScriptList.ScriptRecord:
        s = sr.Script
        if s.DefaultLangSys:
            yield s.DefaultLangSys
        for lr in s.LangSysRecord:
            yield lr.LangSys


def _rebuild(table, edit):
    """edit(dict tag -> set of lookup indices) for every language system, then rebuild the FeatureList"""
    fl = table.FeatureList.FeatureRecord
    per = []
    for ls in _langsystems(table):
        assert ls.ReqFeatureIndex == 0xFFFF
        d = {}
        for i in ls.FeatureIndex:
            d.setdefault(fl[i].FeatureTag, set()).update(fl[i].Feature.LookupListIndex)
        edit(d)
        per.append((ls, d))
    keys = sorted({(t, tuple(sorted(v))) for _, d in per for t, v in d.items() if v})
    recs = []
    for t, lks in keys:
        fr = ot.FeatureRecord(); fr.FeatureTag = t; fr.Feature = ot.Feature()
        fr.Feature.FeatureParams = None; fr.Feature.LookupListIndex = list(lks); fr.Feature.LookupCount = len(lks)
        recs.append(fr)
    idx = {k: i for i, k in enumerate(keys)}
    table.FeatureList.FeatureRecord = recs; table.FeatureList.FeatureCount = len(recs)
    for ls, d in per:
        ls.FeatureIndex = sorted(idx[(t, tuple(sorted(v)))] for t, v in d.items() if v)
        ls.FeatureCount = len(ls.FeatureIndex)


def ligatures_to_dlig(f, before):
    """move liga into dlig"""
    gsub = f['GSUB'].table
    ligs = {}
    liga_lookups = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == 'liga'
                    for i in fr.Feature.LookupListIndex}
    for i in liga_lookups:
        lk = gsub.LookupList.Lookup[i]
        assert lk.LookupType == 4
        for st in lk.SubTable:
            for first, lst in st.ligatures.items():
                for lig in lst:
                    ligs[lig.LigGlyph] = [first] + list(lig.Component)

    def edit(d):
        if 'liga' in d:
            d.setdefault('dlig', set()).update(d.pop('liga'))
    _rebuild(gsub, edit)
    # Each ligature keeps its own width: dlig is off unless asked for, so default text has
    # Century Gothic's line lengths, and a ligature padded to the width of its letters would leave a gap.
    out = sorted(ligs)
    # GPOS kerning that mentions a ligature keeps working: kerning is defined on the ligature's own sides
    return out


def fractions_and_figures(f):
    glyf, hm = f['glyf'], f['hmtx']
    sups = [d + '.superior' for d in DIGITS]
    infs = [d + '.inferior' for d in DIGITS]
    for g in sups + infs:
        assert g in glyf.glyphs, g
    for g in sups:
        glyf[g].recalcBounds(glyf)
    ymin = min(glyf[g].yMin for g in sups)
    tan = math.tan(math.radians(-f['post'].italicAngle))
    order = f.getGlyphOrder()
    dnom = []
    for d, s in zip(DIGITS, sups):
        name = d + '.dnom'
        dy = -ymin; dx = round(dy * tan)
        gl = Glyph(); gl.numberOfContours = -1
        c = GlyphComponent(); c.glyphName = s; c.x, c.y = dx, round(dy); c.flags = 0x4 | 0x200
        gl.components = [c]
        glyf.glyphs[name] = gl
        order.append(name)
        hm[name] = (hm[s][0], 0)
        dnom.append(name)
    f.setGlyphOrder(order); glyf.glyphOrder = order
    for n in dnom:
        glyf[n].recalcBounds(glyf); hm[n] = (hm[n][0], glyf[n].xMin)
    if 'GDEF' in f and f['GDEF'].table.GlyphClassDef:
        for n in dnom:
            f['GDEF'].table.GlyphClassDef.classDefs[n] = 1
    # drop Adventor's own frac (ready-made fractions only); ours below replaces it
    _rebuild(f['GSUB'].table, lambda d: d.pop('frac', None))
    fea = """
languagesystem DFLT dflt; languagesystem latn dflt; languagesystem grek dflt;
@digits = [%s];
@numr = [%s];
@dnom = [%s];
@subs = [%s];
feature frac {
  lookup FRAC1 { rsub @digits' [slash fraction uni2215 @numr] by @numr; } FRAC1;
  lookup FRAC2 { sub @numr [slash uni2215]' by fraction; } FRAC2;
  lookup FRAC3 { sub [fraction @dnom] @digits' by @dnom; } FRAC3;
} frac;
feature numr { sub @digits by @numr; } numr;
feature dnom { sub @digits by @dnom; } dnom;
feature sups { sub @digits by @numr; } sups;
feature subs { sub @digits by @subs; } subs;
feature sinf { sub @digits by @subs; } sinf;
feature ordn { sub @digits [A a]' by ordfeminine; sub @digits [O o]' by ordmasculine; sub N o period by numero; } ordn;
""" % (' '.join(DIGITS), ' '.join(sups), ' '.join(dnom), ' '.join(infs))
    merge_fea(f, fea, 'GSUB')
    return dnom


VENDA = {0x1E12: ('D', 'circumflexbelowcmb'), 0x1E13: ('d', 'circumflexbelowcmb'), 0x1E3C: ('L', 'circumflexbelowcmb'),
         0x1E3D: ('l', 'circumflexbelowcmb'), 0x1E4A: ('N', 'circumflexbelowcmb'), 0x1E4B: ('n', 'circumflexbelowcmb'),
         0x1E70: ('T', 'circumflexbelowcmb'), 0x1E71: ('t', 'circumflexbelowcmb')}


def venda(f):
    """Venda letters with circumflex below (Cesium 1.000 had them): a composite of the letter and the combining
    mark, placed where the font's own mark positioning puts it, for apps that draw characters one by one; ccmp
    splits them back into letter + mark so kerning and mark stacking work as for the plain letter."""
    import io
    import uharfbuzz as hb
    b = io.BytesIO(); f.save(b)
    font = hb.Font(hb.Face(hb.Blob(b.getvalue())))
    glyf, hm = f['glyf'], f['hmtx']
    order = f.getGlyphOrder(); added = []
    fea = ["languagesystem DFLT dflt; languagesystem latn dflt;", "feature ccmp {"]
    for cp, (base, mark) in VENDA.items():
        if cp in f.getBestCmap():
            continue
        buf = hb.Buffer(); buf.add_codepoints([ord(base), 0x032D]); buf.guess_segment_properties()
        hb.shape(font, buf, {})
        names = [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos]
        assert names == [base, mark], names
        p0, p1 = buf.glyph_positions
        name = 'uni%04X' % cp
        gl = Glyph(); gl.numberOfContours = -1
        c0 = GlyphComponent(); c0.glyphName = base; c0.x = c0.y = 0; c0.flags = 0x4 | 0x200
        c1 = GlyphComponent(); c1.glyphName = mark; c1.x = p0.x_advance + p1.x_offset; c1.y = p1.y_offset; c1.flags = 0x4
        gl.components = [c0, c1]
        glyf.glyphs[name] = gl; order.append(name)
        hm[name] = (hm[base][0], 0)
        for t in f['cmap'].tables:
            if t.isUnicode():
                t.cmap[cp] = name
        fea.append(f"  sub {name} by {base} {mark};")
        added.append(name)
    f.setGlyphOrder(order); glyf.glyphOrder = order
    for n in added:
        glyf[n].recalcBounds(glyf); hm[n] = (hm[n][0], glyf[n].xMin)
        if 'GDEF' in f and f['GDEF'].table.GlyphClassDef:
            f['GDEF'].table.GlyphClassDef.classDefs[n] = 1
    fea.append("} ccmp;")
    if added:
        merge_fea(f, '\n'.join(fea), 'GSUB')
    return added
