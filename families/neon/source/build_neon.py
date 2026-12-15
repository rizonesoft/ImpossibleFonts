"""Build Neon 1.000 (Impossible OS colour emoji) from Google's open-source emoji fonts.

Usage: python3 -I build_neon.py <colrv1.ttf> <cbdt.ttf> <mono-variable.ttf> <workdir> <fontsdir>

Inputs (all SIL OFL 1.1, from github.com/googlefonts/noto-emoji 2D/fonts and google/fonts ofl/notoemoji):
  colrv1.ttf   the COLRv1 colour font (vector)
  cbdt.ttf     the CBDT/CBLC colour font (bitmap)
  mono.ttf     the monochrome variable emoji font (wght 300-700)

What it does
  1. Renames everything (the base's family name is a Google trademark).
  2. Neon-Regular.ttf (COLRv1): every colour glyph that has a monochrome design gets that design as
     its glyf outline, so renderers without COLRv1 draw a black-and-white emoji instead of nothing.
  3. Adds text-presentation glyphs (char + U+FE0E) through the cmap format 14 table.
  4. Neon-Bitmap.ttf: the CBDT build, renamed, with a format 4 cmap added for older Windows code.
"""
import sys, emoji, uharfbuzz as hb
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.varLib.instancer import instantiateVariableFont

VERSION = 1.000
COPY_SUFFIX = " Modifications (c) 2026 Rizonetech / Impossible OS."

def shaper(path):
    blob = hb.Blob.from_file_path(path); face = hb.Face(blob); font = hb.Font(face)
    def shape(seq):
        buf = hb.Buffer(); buf.add_str(seq); buf.guess_segment_properties()
        hb.shape(font, buf, {})
        g = [i.codepoint for i in buf.glyph_infos]
        return g[0] if len(g) == 1 and g[0] != 0 else None
    return shape

def set_names(f, ps, full, desc, copyright_base):
    name = f['name']
    name.names = []
    recs = {
        0: copyright_base + COPY_SUFFIX,
        1: "Neon", 2: "Regular", 3: f"{VERSION:.3f};RZNT;{ps}", 4: full,
        5: f"Version {VERSION:.3f}", 6: ps,
        8: "Rizonetech / Impossible OS (modifications); original by Google",
        9: "Google emoji team (original artwork)",
        10: desc,
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
    }
    for i, s in recs.items():
        name.setName(s, i, 3, 1, 0x409)
    f['head'].fontRevision = VERSION
    f['OS/2'].achVendID = 'RZNT'
    f['OS/2'].fsType = 0

def finish(f, outlines=True):
    # U+00A0 no-break space -> space glyph (Segoe UI Emoji maps it too; avoids a fallback hop)
    for t in f['cmap'].tables:
        if t.format in (4, 12) and 0x20 in t.cmap: t.cmap.setdefault(0xA0, t.cmap[0x20])
    # older Windows code reads only a (3,1) format 4 table: add one for the BMP code points if missing
    if not any(t.format == 4 for t in f['cmap'].tables):
        from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
        full = f.getBestCmap(); t4 = CmapSubtable.newSubtable(4)
        t4.platformID, t4.platEncID, t4.language = 3, 1, 0
        t4.cmap = {cp: gn for cp, gn in full.items() if cp <= 0xFFFF}
        f['cmap'].tables.insert(1, t4)
    if not outlines: return
    # Windows clipping box: cover every outline and every COLRv1 clip box, line spacing unchanged
    from fontTools.ttLib.tables import ttProgram
    glyf = f['glyf']; ymax, ymin = 0, 0
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.numberOfContours: ymax = max(ymax, g.yMax); ymin = min(ymin, g.yMin)
    cl = f['COLR'].table.ClipList
    for box in cl.clips.values():
        ymax = max(ymax, box.yMax); ymin = min(ymin, box.yMin)
    f['OS/2'].usWinAscent = max(f['OS/2'].usWinAscent, int(ymax))
    f['OS/2'].usWinDescent = max(f['OS/2'].usWinDescent, -int(ymin))
    # smart dropout control and gasp for unhinted outlines
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]'])
    f['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; f['gasp'] = gasp

def main(colr_p, cbdt_p, mono_p, out, fonts):
    # ---------- mono designs ----------
    mono = instantiateVariableFont(TTFont(mono_p), {'wght': 400})
    mono_path = out + '/_mono400.ttf'; mono.save(mono_path)
    mono = TTFont(mono_path); mgs = mono.getGlyphSet(); mupm = mono['head'].unitsPerEm
    c = TTFont(colr_p); cupm = c['head'].unitsPerEm
    scale = cupm / mupm
    sc, sm = shaper(colr_p), shaper(mono_path)
    corder, morder = c.getGlyphOrder(), mono.getGlyphOrder()

    seqs = set(emoji.EMOJI_DATA.keys())
    for cp in c.getBestCmap(): seqs.add(chr(cp))
    pairs = {}
    for s in seqs:
        for v in (s, s.replace('️', '')):
            gc = sc(v); gm = sm(v)
            if gc is not None and gm is not None:
                pairs.setdefault(corder[gc], morder[gm])
    colr_bases = set(r.BaseGlyph for r in c['COLR'].table.BaseGlyphList.BaseGlyphPaintRecord)
    glyf, hmtx = c['glyf'], c['hmtx']

    def mono_glyph(mname, adv_c):
        rec = DecomposingRecordingPen(mgs); mgs[mname].draw(rec)
        adv_m = mono['hmtx'][mname][0] * scale
        dx = (adv_c - adv_m) / 2
        tt = TTGlyphPen(None); rec.replay(TransformPen(tt, (scale, 0, 0, scale, dx, 0)))
        g = tt.glyph(); g.recalcBounds(glyf); return g

    filled = 0
    for cname, mname in sorted(pairs.items()):
        if cname not in colr_bases or glyf[cname].numberOfContours != 0: continue
        adv = hmtx[cname][0]; g = mono_glyph(mname, adv)
        if g.numberOfContours == 0: continue
        glyf[cname] = g; hmtx[cname] = (adv, getattr(g, 'xMin', 0)); filled += 1

    # ---------- text presentation (U+FE0E) ----------
    cmap14 = [t for t in c['cmap'].tables if t.format == 14][0]
    emoji_vs = cmap14.uvsDict.get(0xFE0F, [])
    best = c.getBestCmap(); inv = {}
    text_maps = []; order = list(corder)
    for base, _ in emoji_vs:
        cname = best.get(base)
        if cname is None or cname not in pairs: continue
        tname = cname + '.text'
        g = mono_glyph(pairs[cname], hmtx[cname][0])
        if g.numberOfContours == 0: continue
        order.append(tname); glyf.glyphs[tname] = g
        hmtx[tname] = (hmtx[cname][0], getattr(g, 'xMin', 0))
        if 'vmtx' in c: c['vmtx'][tname] = c['vmtx'][cname]
        text_maps.append((base, tname))
    c.setGlyphOrder(order); glyf.glyphOrder = order
    cmap14.uvsDict[0xFE0E] = text_maps
    set_names(c, 'Neon-Regular', 'Neon',
        'Neon is the Impossible OS colour emoji font (COLRv1 vector, with monochrome outlines and text-style '
        'variants). A modified version of Google\'s open-source colour emoji font, SIL OFL 1.1.',
        c['name'].getDebugName(0))
    finish(c)
    c.save(fonts + '/ttf/Neon-Regular.ttf')
    print(f'pairs {len(pairs)}, colour glyphs given monochrome outlines {filled} of {len(colr_bases)}, '
          f'text-style variants {len(text_maps)} of {len(emoji_vs)}')

    # ---------- bitmap build ----------
    b = TTFont(cbdt_p)
    set_names(b, 'Neon-Bitmap', 'Neon',
        'Neon Bitmap is the CBDT (PNG bitmap) build of Neon, the Impossible OS colour emoji font, for systems '
        'without COLRv1 support. Install it instead of Neon-Regular.ttf, not beside it. SIL OFL 1.1.',
        b['name'].getDebugName(0))
    finish(b, outlines=False)
    b.save(fonts + '/bitmap/Neon-Bitmap.ttf')
    import os; os.remove(mono_path)

if __name__ == '__main__':
    main(*sys.argv[1:])
