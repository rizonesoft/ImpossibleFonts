"""Font plumbing shared by the Cobalt Mono and Tellurium Mono builds."""
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable


def ensure_cmap12(font):
    cmap = font["cmap"]
    have = {(t.platformID, t.platEncID) for t in cmap.tables}
    best = font.getBestCmap()
    if (3, 10) not in have:
        t = CmapSubtable.newSubtable(12); t.platformID, t.platEncID, t.language = 3, 10, 0
        t.cmap = dict(best); cmap.tables.append(t)
    if (0, 4) not in have:
        t = CmapSubtable.newSubtable(12); t.platformID, t.platEncID, t.language = 0, 4, 0
        t.cmap = dict(best); cmap.tables.append(t)
    cmap.tables.sort(key=lambda t: (t.platformID, t.platEncID, t.language))


def map_cp(font, cp, gname):
    for t in font["cmap"].tables:
        if not t.isUnicode(): continue
        if t.format in (4, 6, 0) and cp > 0xFFFF: continue
        if t.format == 0 and cp > 0xFF: continue
        if t.format == 14: continue
        t.cmap[cp] = gname


def add_or_replace(font, gname, glyph, width, cp=None):
    glyf = font["glyf"]
    order = font.getGlyphOrder()
    if gname not in glyf.glyphs:
        order = list(order) + [gname]
        font.setGlyphOrder(order)
        glyf.glyphOrder = order
        if "GDEF" in font and font["GDEF"].table.GlyphClassDef is not None:
            font["GDEF"].table.GlyphClassDef.classDefs[gname] = 1
    glyph.program = None
    if hasattr(glyph, "program"):
        from fontTools.ttLib.tables import ttProgram
        glyph.program = ttProgram.Program(); glyph.program.fromBytecode(b"")
    glyf[gname] = glyph
    glyph.recalcBounds(glyf)
    lsb = glyph.xMin if getattr(glyph, "numberOfContours", 0) else 0
    font["hmtx"][gname] = (width, lsb)
    if cp is not None:
        map_cp(font, cp, gname)


def gname_for(font, cp):
    n = font.getBestCmap().get(cp)
    if n: return n
    return ("uni%04X" % cp) if cp <= 0xFFFF else ("u%05X" % cp)


def _ensure_langsys_feature(table, feat_index_new_tag_pairs):
    pass


def add_single_subst_feature(font, tag, mapping, ui_name=None):
    """Append a SingleSubst lookup + feature `tag` to every script/langsys in GSUB."""
    gsub = font["GSUB"].table
    lk = ot.Lookup(); lk.LookupType = 1; lk.LookupFlag = 0
    st = ot.SingleSubst(); st.mapping = dict(mapping); st.Format = 2
    lk.SubTable = [st]; lk.SubTableCount = 1
    gsub.LookupList.Lookup.append(lk); gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    li = len(gsub.LookupList.Lookup) - 1
    fr = ot.FeatureRecord(); fr.FeatureTag = tag
    fr.Feature = ot.Feature(); fr.Feature.LookupListIndex = [li]; fr.Feature.LookupCount = 1
    fr.Feature.FeatureParams = None
    if ui_name:
        nid = font["name"].addMultilingualName({"en": ui_name}, font, minNameID=256, mac=False)
        fp = ot.FeatureParamsStylisticSet(); fp.Version = 0; fp.UINameID = nid
        fr.Feature.FeatureParams = fp
    append_feature_record(gsub, fr)
    return li


def append_feature_record(gsub, fr, only_where=None):
    """Add a feature record and keep the FeatureList sorted by tag.
    only_where: optional set of OLD feature indices; the new feature is added only to the
    LangSys tables that already use one of them (default: every LangSys).
    Feature indices in LangSys tables and in FeatureVariations are remapped."""
    fl = gsub.FeatureList
    old = list(fl.FeatureRecord)
    new = old + [fr]
    newidx = len(new) - 1
    order = sorted(range(len(new)), key=lambda i: (new[i].FeatureTag, i))
    remap = {o: n for n, o in enumerate(order)}
    fl.FeatureRecord = [new[i] for i in order]; fl.FeatureCount = len(new)
    for sr in gsub.ScriptList.ScriptRecord:
        lss = [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]
        for ls in lss:
            if ls is None: continue
            add = only_where is None or any(i in only_where for i in ls.FeatureIndex)
            idx = [remap[i] for i in ls.FeatureIndex] + ([remap[newidx]] if add else [])
            ls.FeatureIndex = sorted(set(idx)); ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF: ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]
    fv = getattr(gsub, "FeatureVariations", None)
    if fv is not None:
        for rec in fv.FeatureVariationRecord:
            for sub in rec.FeatureTableSubstitution.SubstitutionRecord:
                sub.FeatureIndex = remap[sub.FeatureIndex]
    return remap[newidx]


def set_names(font, fam, sub, ps, version_str, copyright_, typo_fam=None, typo_sub=None, extra=None):
    name = font["name"]
    name.names = [n for n in name.names if n.platformID == 3 and n.nameID >= 256] if False else \
        [n for n in name.names if n.platformID == 3 and n.nameID >= 256]
    rec = {0: copyright_, 1: fam, 2: sub, 3: f"{version_str.split()[1]};RZNT;{ps}", 4: f"{fam} {sub}".replace(" Regular", "") if sub != "Regular" else f"{fam} Regular",
           5: version_str, 6: ps}
    if typo_fam: rec[16] = typo_fam
    if typo_sub: rec[17] = typo_sub
    if extra: rec.update(extra)
    for k, v in rec.items():
        name.setName(v, k, 3, 1, 0x409)
