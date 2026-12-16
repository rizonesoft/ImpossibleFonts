"""Indium 1.000: make Inter 4.1's legibility alternates the default shapes, rename to Indium.

usage: freeze.py IN.ttf OUT.ttf

What it does (to each font, static or variable):
  * Defaults: capital I with serifs (Inter cv08), lower-case l with tail (cv05) and open digits
    (flat-top 3, open 4 6 9; ss01) become what you get when you type. Done by pointing the cmap at the
    alternate glyphs and swapping the two glyph names everywhere in GSUB, so every other feature
    (fractions, superiors, tabular figures, case, locl, ccmp, contextual rules...) keeps working on the
    new default glyphs. GPOS and GDEF are untouched, so each glyph keeps its own spacing, kerning and
    mark anchors.
  * The old features now switch back: cv08 gives Inter's plain I, cv05 the plain l, ss01 / cv02 cv03
    cv04 cv09 the original digits. Their names in the font are updated to say so. Other sets (ss02,
    ss04: disambiguation) no longer undo the new defaults.
  * Accented capital I with serifs (Ï Í Ì ...) get the kerning class of the plain-serif I where Inter had
    left them out; three.numr.ss01 gets three.numr's kerning; capital-spacing (cpsp) covers the alternates.
  * Names: Inter -> Indium in every name record except the copyright notice and licence; trademark record
    removed; version 1.000; vendor RZNT; modification notice added.
"""
import sys, io, re, copy
from fontTools.ttLib import TTFont

src, dst = sys.argv[1], sys.argv[2]
f = TTFont(src)
order = set(f.getGlyphOrder())
gsub = f["GSUB"].table

FREEZE = ("cv05", "cv08", "ss01")
RESTORE = {"cv05", "cv08", "ss01", "cv02", "cv03", "cv04", "cv09"}
KEEP_BOTH = {"aalt", "salt"}

def lookups_of(tag):
    out = []
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag: out += fr.Feature.LookupListIndex
    return sorted(set(out))

def single_maps(li):
    lk = gsub.LookupList.Lookup[li]
    for st in lk.SubTable:
        st = getattr(st, "ExtSubTable", st)
        if hasattr(st, "mapping"): yield st

M = {}
for tag in FREEZE:
    for li in lookups_of(tag):
        for st in single_maps(li): M.update(st.mapping)
# Inter gives serif forms only to the polytonic Greek capital iotas, not to plain Ι, Ί or Ϊ.
# Making some Greek iotas serifed by default and others not would be worse than either, so
# Greek stays exactly as Inter draws it, and the Greek entries leave cv08.
rev = {g: u for u, g in f.getBestCmap().items()}
GREEK = {k for k in M if 0x0370 <= rev.get(k, 0) <= 0x03FF or 0x1F00 <= rev.get(k, 0) <= 0x1FFF}
for k in GREEK: del M[k]
for li in lookups_of("cv08"):
    for st in single_maps(li):
        for k in GREEK & set(st.mapping): del st.mapping[k]
vals = list(M.values())
assert len(vals) == len(set(vals)), "alternate used twice"
assert not (set(M) & set(vals)), "chained alternates"
SW = dict(M); SW.update({v: k for k, v in M.items()})

# ---- 1. swap names inside GSUB (through its XML form, which names every glyph reference)
buf = io.StringIO()
from fontTools.misc.xmlWriter import XMLWriter
w = XMLWriter(buf, newlinestr="\n")
w.begintag("GSUB"); w.newline(); f["GSUB"].toXML(w, f); w.endtag("GSUB"); w.newline()
xml = buf.getvalue()
def sw(name): return SW.get(name, name)
def repl(m):
    attr, val = m.group(1), m.group(2)
    if attr == "components": new = ",".join(sw(x) for x in val.split(","))
    elif attr == "out" and "," in val: new = ",".join(sw(x) for x in val.split(","))
    else: new = sw(val)
    return f'{attr}="{new}"'
xml = re.sub(r'^<\?xml[^>]*\?>\s*', '', xml)
xml2 = re.sub(r'\b(value|in|out|glyph|components)="([^"]*)"', repl, xml)
from fontTools.misc import xmlReader
from fontTools.ttLib import newTable
del f["GSUB"]
reader = xmlReader.XMLReader(io.StringIO('<?xml version="1.0" encoding="UTF-8"?>\n<ttFont>\n' + xml2 + "</ttFont>\n"), f)
reader.read()
gsub = f["GSUB"].table

# ---- 2. features other than the restore ones must not turn the new defaults back
feats_of = {}
for fr in gsub.FeatureList.FeatureRecord:
    for li in fr.Feature.LookupListIndex: feats_of.setdefault(li, set()).add(fr.FeatureTag)
removed = 0
newdef, olddef = set(M.values()), set(M.keys())
for li, tags in feats_of.items():
    if tags & RESTORE or tags <= KEEP_BOTH:
        if (tags & RESTORE) and (tags - RESTORE - KEEP_BOTH):
            print("WARNING shared lookup", li, tags)
        continue
    for st in single_maps(li):
        for k in [k for k, v in st.mapping.items() if k in newdef and v in olddef]:
            del st.mapping[k]; removed += 1

# ---- 3. cmap: typed characters get the new default glyphs
for t in f["cmap"].tables:
    for cp, g in list(t.cmap.items()):
        if g in M: t.cmap[cp] = M[g]


# ---- 3b. precomposed glyphs typed directly (vulgar fractions and the like) are built from
# components such as three.dnom; point those components at the new default shapes too,
# so ¾ matches 3/4 with frac. Where the new shape is wider or narrower, it is centred in the old
# slot, so the fraction bar and the other figure stay where they were.
comp_fixed = []
if "glyf" in f:
    glyf = f["glyf"]; hmtx = f["hmtx"].metrics
    # Only the vulgar fractions. Other composites that reuse these parts must keep the plain
    # shapes: Cyrillic Ze is built from the digit three, Roman numerals and Cyrillic Yeru from I,
    # and so on, and none of them should change.
    FRAC = set(range(0xBC, 0xBF)) | set(range(0x2150, 0x2160)) | {0x2189}
    encoded = {g for u, g in f.getBestCmap().items() if u in FRAC}
    for g in sorted(encoded):
        if g in M or g in M.values(): continue
        gl = glyf[g]
        if not gl.isComposite(): continue
        hit = False
        for c in gl.components:
            if c.glyphName in M:
                d = hmtx[c.glyphName][0] - hmtx[M[c.glyphName]][0]
                c.glyphName = M[c.glyphName]; c.x += int(round(d / 2)); hit = True
        if hit: comp_fixed.append(g)
print("composites repointed:", " ".join(comp_fixed))

# ---- 4. GPOS gaps for alternates Inter never kerned
gpos = f["GPOS"].table
def root(alt):
    if alt.endswith(".1") and alt.startswith(("I", "uni")) and "I.1" in order and M.get("I") == "I.1":
        base = [k for k, v in M.items() if v == alt][0]
        if base != "I" and (base.startswith("I") or base in ("uni0197", "uni1E2E", "uni1E2C", "uni01CF", "uni0208",
                                                           "uni020A", "uni1EC8", "uni1ECA", "uni0406", "uni0407")):
            return "I.1"
    return [k for k, v in M.items() if v == alt][0]
added = 0
for lk in gpos.LookupList.Lookup:
    # an alternate that Inter already kerns anywhere in this lookup keeps exactly Inter's kerning
    known = set()
    for st in lk.SubTable:
        st = getattr(st, "ExtSubTable", st)
        if type(st).__name__ == "PairPos":
            known.update(st.Coverage.glyphs)
            if st.Format == 2: known.update(st.ClassDef2.classDefs)
            else: known.update(pvr.SecondGlyph for ps in st.PairSet for pvr in ps.PairValueRecord)
    for st in lk.SubTable:
        st = getattr(st, "ExtSubTable", st)
        kind = type(st).__name__
        if kind == "PairPos" and st.Format == 2:
            for alt in M.values():
                if alt in known: continue
                r = root(alt)
                if alt in st.Coverage.glyphs or r not in st.Coverage.glyphs: pass
                else:
                    st.Coverage.glyphs.append(alt)
                    if r in st.ClassDef1.classDefs: st.ClassDef1.classDefs[alt] = st.ClassDef1.classDefs[r]
                    added += 1
                if alt not in st.ClassDef2.classDefs and r in st.ClassDef2.classDefs:
                    st.ClassDef2.classDefs[alt] = st.ClassDef2.classDefs[r]; added += 1
        if kind == "SinglePos" and st.Format == 2:   # cpsp
            gl = st.Coverage.glyphs
            for alt in M.values():
                r = root(alt) if root(alt) in gl else [k for k, v in M.items() if v == alt][0]
                if alt not in gl and r in gl:
                    i = gl.index(r); gl.append(alt); st.Value.append(copy.deepcopy(st.Value[i])); st.ValueCount += 1
                    added += 1
        if kind == "SinglePos" and st.Format == 1:
            pass  # one value for all covered glyphs; nothing to copy

# Coverage tables must stay in glyph-id order (OTS and some renderers reject them otherwise).
# The renaming above can leave them out of order; re-sort each, together with any list that
# runs parallel to it.
gid = {g: i for i, g in enumerate(f.getGlyphOrder())}
PARALLEL = {("SinglePos", 2): "Value", ("PairPos", 1): "PairSet",
            ("ChainContextSubst", 1): "ChainSubRuleSet", ("ChainContextPos", 1): "ChainPosRuleSet",
            ("ContextSubst", 1): "SubRuleSet", ("ContextPos", 1): "PosRuleSet"}
fixed_cov = 0
def sort_cov(cov, owner=None, par=None):
    global fixed_cov
    key = [gid[g] for g in cov.glyphs]
    if key == sorted(key): return
    idx = sorted(range(len(key)), key=key.__getitem__)
    cov.glyphs = [cov.glyphs[i] for i in idx]
    if par:
        lst = getattr(owner, par); setattr(owner, par, [lst[i] for i in idx])
    fixed_cov += 1
for tag in ("GSUB", "GPOS"):
    for lk in f[tag].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, "ExtSubTable", st)
            kind, fmt = type(st).__name__, getattr(st, "Format", None)
            for attr in ("Coverage", "InputCoverage", "BacktrackCoverage", "LookAheadCoverage"):
                c = getattr(st, attr, None)
                if c is None: continue
                if isinstance(c, list):          # format 3: each coverage is a set, order free
                    for one in c: sort_cov(one)
                elif attr == "Coverage":
                    if (kind, fmt) in PARALLEL: sort_cov(c, st, PARALLEL[(kind, fmt)])
                    elif kind in ("MarkBasePos", "MarkLigPos", "MarkMarkPos", "CursivePos") or fmt == 1 and kind not in ("SingleSubst", "MultipleSubst", "AlternateSubst", "LigatureSubst", "SinglePos"):
                        key = [gid[g] for g in c.glyphs]
                        if key != sorted(key): raise SystemExit(f"unsorted coverage in {tag} {kind} {fmt}; not handled")
                    else: sort_cov(c)
# ---- 5. names
nm = f["name"]
LABELS = {"Lower-case L with tail": "Plain lower-case l (original)",
          "Upper-case i with serif": "Plain capital I (original)",
          "Open digits": "Closed digits (original)",
          "Open four": "Closed four", "Open six": "Closed six", "Open nine": "Closed nine",
          "Flat-top three": "Round-top three"}
for r in list(nm.names):
    s = r.toUnicode()
    if r.nameID == 7: nm.removeNames(nameID=7); continue
    if r.nameID in (0, 12, 13, 14): continue
    if r.nameID >= 256 and s in LABELS: r.string = LABELS[s]; continue
    s2 = s.replace("Inter", "Indium").replace("RSMS", "RZNT")
    if r.nameID == 3: s2 = re.sub(r"^[0-9.]+;git-[0-9a-f]+;", "1.000;", s2)
    if r.nameID == 5: s2 = "Version 1.000"
    if s2 != s: r.string = s2
nm.removeNames(platformID=1)
for r in nm.names:
    if r.nameID == 0: r.string = r.toUnicode().rstrip(".") + ". Modifications (c) 2026 Rizonetech / Impossible OS."
nm.setName("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org", 13, 3, 1, 0x409)
nm.setName("https://openfontlicense.org", 14, 3, 1, 0x409)
nm.setName("Rizonetech / Impossible OS", 8, 3, 1, 0x409)
nm.setName("Rasmus Andersson; Indium changes by Rizonetech / Impossible OS", 9, 3, 1, 0x409)
nm.setName("Indium is a modified version of an open-source typeface by Rasmus Andersson (SIL OFL 1.1), made for Impossible OS. Capital I with "
           "serifs, l with a tail and open digits are the default shapes, so I, l, 1 and | never look alike.",
           10, 3, 1, 0x409)
nm.removeNames(nameID=11)
for r in nm.names:
    assert "Inter" not in r.toUnicode() or r.nameID in (0, 13, 14), (r.nameID, r.toUnicode())
f["OS/2"].achVendID = "RZNT"
f["head"].fontRevision = 1.0
f.save(dst)
print(f"{dst}: {fixed_cov} coverages re-sorted, {len(M)} defaults swapped, {removed} reverse mappings removed, {added} GPOS entries added")
