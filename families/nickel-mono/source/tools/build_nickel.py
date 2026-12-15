"""Stage 2: add the terminal set to the three wght masters, set Consolas's vertical metrics, make the
italic (oblique) masters, and build the roman and italic variable fonts.
usage: build_nickel.py STAGE1_DIR OUT_DIR"""
import sys, os, math, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unicodedata as ud
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor, AxisDescriptor, InstanceDescriptor
from fontTools import varLib
import gen, kit, common

S1, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
WEIGHTS = (200, 400, 900)
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from measure import selected
references = selected("nickel-mono")
regular = references["NickelMono-Regular"]
CELL = regular["widths"]["32"]
ASC, DESC, GAP = regular["hhea"]
WIN_ASC, WIN_DESC = regular["win"]
B, T = -WIN_DESC, WIN_ASC
ITALIC_ANGLE = -references["NickelMono-Italic"]["italicAngle"]
UPRIGHT = [(0x2500, 0x259F), (0x2800, 0x28FF), (0x1FB00, 0x1FBFF), (0xE0A0, 0xE0D4)]

def bounds(f, g):
    gs = f.getGlyphSet(); bp = BoundsPen(gs); gs[g].draw(bp); return bp.bounds

def params(f):
    bar = bounds(f, "bar"); stem = bar[2] - bar[0]
    lt = round(stem * 0.6 + 60)
    return dict(W=CELL, B=B, T=T, cx=CELL / 2, cy=(B + T) / 2, mid=(B + T) / 2, lt=lt, hv=round(lt * 1.9),
                dg=round(lt * 1.45), ov=10, bleed=40, st=stem, capH=f["OS/2"].sCapHeight, xH=f["OS/2"].sxHeight,
                icon_k=0.85)

def generate(f, m, only=None):
    """returns {cp: contours} for the whole terminal set, for one master"""
    gs = f.getGlyphSet(); cmap0 = f.getBestCmap(); out = {}
    for cp in range(0x2500, 0x2580):
        out[cp] = gen.box_glyph(m, cp)
    for cp, lvl in ((0x2591, 1), (0x2592, 2), (0x2593, 3)):
        out[cp] = gen.shade_glyph(m, lvl)
    for cp in range(0x2580, 0x25A0):
        if cp in (0x2591, 0x2592, 0x2593): continue
        c = gen.block_glyph(m, cp)
        if c is not None: out[cp] = c
    for cp in range(0x2800, 0x2900):
        out[cp] = gen.braille(m, cp)
    for cp in list(range(0x1FB00, 0x1FB3C)) + list(range(0x1FB70, 0x1FB8C)):
        c = gen.block_glyph(m, cp)
        if c is not None: out[cp] = c
    cell = kit.rect(0, B, CELL, T); shade = gen.shade_glyph(m, 2); m2 = dict(m, lcy=m["cy"], hov=m["ov"])
    for cp in [0x1FB8C, 0x1FB8D, 0x1FB8E, 0x1FB8F, 0x1FB90, 0x1FB91, 0x1FB92, 0x1FB94, 0x1FB98, 0x1FB99,
               0x1FB9C, 0x1FB9D, 0x1FB9E, 0x1FB9F]:
        out[cp] = gen.fills(None, m2, cp, shade, cell)
    for cp in range(0x1FBA0, 0x1FBB0):
        # the strokes' mitres and end caps poke well past the cell (up to 170 units above and below);
        # clip them to the cell plus the usual 10-unit bleed so they never reach into the next line
        ov = m["ov"]
        out[cp] = gen.op(gen.diag_lines(m2, cp), kit.rect(-ov, B - ov, CELL + ov, T + ov), "and")
    for cp in [0xE0A0, 0xE0A2] + list(range(0xE0B0, 0xE0C0)):
        out[cp] = gen.powerline(m, cp)
    for cp in (0xE0A1, 0xE0A3):
        out[cp] = gen.powerline_letters(m, cp, gs, cmap0)
    for ch in gen.ICONS:
        if ord(ch) in cmap0: continue          # keep Inconsolata's own drawing where it has one
        c = gen.icon(m, ord(ch))
        if c is not None: out[ord(ch)] = c
    return {cp: kit.fix_orientation(c) for cp, c in out.items() if c and (only is None or cp == only)}

def structure(c):
    return [len(x) for x in c]

def compatible(cs):
    a = cs[0]
    if any(structure(c) != structure(a) for c in cs[1:]): return False
    # corresponding points must stay near each other, otherwise interpolation twists the outline
    for c in cs[1:]:
        for ca, cb in zip(a, c):
            for p, q in zip(ca, cb):
                if abs(p[0] - q[0]) > 260 or abs(p[1] - q[1]) > 260: return False
    return True

def in_upright(cp):
    return any(a <= cp <= b for a, b in UPRIGHT)

masters = {w: TTFont(f"{S1}/master-{w}.ttf") for w in WEIGHTS}
P = {w: params(masters[w]) for w in WEIGHTS}
G = {w: generate(masters[w], P[w]) for w in WEIGHTS}
report = dict(params={w: P[w] for w in WEIGHTS}, weight_invariant=[], varying=0)
upright_glyphs = set()
cps = sorted(G[400])
def regenerate_with_overlaps(cp):
    """second try for glyphs whose boolean union came out with different structures per weight:
    keep the pieces as overlapping contours (the static fonts remove the overlaps later)"""
    ou, gu = kit.union, gen.union
    kit.union = gen.union = (lambda cs: list(cs))
    try:
        res = []
        for w in WEIGHTS:
            full = generate_one(masters[w], P[w], cp)
            res.append(full)
        return res
    finally:
        kit.union, gen.union = ou, gu

def generate_one(f, m, cp):
    return generate(f, m, only=cp).get(cp)

overlapping = set()
for cp in cps:
    cs = [G[w].get(cp) for w in WEIGHTS]
    if any(c is None for c in cs) or not compatible(cs):
        cs2 = regenerate_with_overlaps(cp)
        if all(c is not None for c in cs2) and compatible(cs2):
            cs = cs2; overlapping.add(cp)
    if any(c is None for c in cs) or not compatible(cs):
        cs = [G[400][cp]] * 3
        report["weight_invariant"].append(f"U+{cp:04X}")
    else:
        report["varying"] += 1
    for w, c in zip(WEIGHTS, cs):
        f = masters[w]
        gname = common.gname_for(f, cp)
        common.ensure_cmap12(f)
        gl = kit.glyph_from(c)
        if cp in overlapping and gl.numberOfContours > 0:
            gl.flags[0] |= 0x40      # OVERLAP_SIMPLE: tells macOS to render the overlapping pieces as one shape
        common.add_or_replace(f, gname, gl, CELL, cp)
        if in_upright(cp): upright_glyphs.add(gname)
# Inconsolata's own glyphs in the upright ranges (none outside box/blocks expected) stay upright too
for cp, g in masters[400].getBestCmap().items():
    if in_upright(cp): upright_glyphs.add(g)

# Consolas's underline and strikeout (Regular and Bold), carried to the other weights in proportion
bold = references["NickelMono-Bold"]
UL = {400: regular["underline"], 700: bold["underline"]}
ST = {400: regular["strike"], 700: bold["strike"]}
def lerp(tab, w, i):
    a, b = tab[400][i], tab[700][i]; return round(a + (b - a) * (w - 400) / 300)

for w, f in masters.items():
    h, o, post = f["hhea"], f["OS/2"], f["post"]
    h.ascent, h.descent, h.lineGap = ASC, DESC, GAP
    o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = ASC, DESC, GAP
    o.usWinAscent, o.usWinDescent = WIN_ASC, WIN_DESC
    o.fsSelection &= ~(1 << 7)       # Consolas does not set USE_TYPO_METRICS; typo and hhea are equal anyway
    o.xAvgCharWidth = CELL
    post.underlinePosition, post.underlineThickness = lerp(UL, w, 0), max(40, lerp(UL, w, 1))
    o.yStrikeoutPosition, o.yStrikeoutSize = lerp(ST, w, 0), max(40, lerp(ST, w, 1))
    post.isFixedPitch = 1
    o.panose.bProportion = 9
    f.save(f"{OUT}/roman-{w}.ttf")

# ---------------------------------------------------------------- italic (oblique) masters
t = math.tan(math.radians(ITALIC_ANGLE))
def skew_font(f, yc):
    glyf = f["glyf"]; dx0 = -t * yc
    for g in f.getGlyphOrder():
        if g in upright_glyphs: continue
        gl = glyf[g]
        if gl.isComposite():
            for c in gl.components:
                if g in upright_glyphs: continue
                # the component glyph is skewed itself; its offset moves with the skew of its origin
                c.x = round(c.x + t * c.y)
            # composite origin shift is carried by the components' own shift
        elif gl.numberOfContours > 0:
            coords = gl.coordinates
            for i in range(len(coords)):
                x, y = coords[i]
                coords[i] = (round(x + t * y + dx0), y)
    for g in f.getGlyphOrder():
        glyf[g].recalcBounds(glyf)
        if glyf[g].numberOfContours != 0:
            f["hmtx"][g] = (f["hmtx"][g][0], glyf[g].xMin)
    # GPOS anchors: same shear
    gp = f["GPOS"].table
    def fix(a):
        if a is None: return
        a.XCoordinate = round(a.XCoordinate + t * a.YCoordinate + dx0)
    for L in gp.LookupList.Lookup:
        for st in L.SubTable:
            if L.LookupType == 9: st = st.ExtSubTable
            if hasattr(st, "MarkArray"):
                for r in st.MarkArray.MarkRecord: fix(r.MarkAnchor)
            if hasattr(st, "BaseArray"):
                for r in st.BaseArray.BaseRecord:
                    for a in r.BaseAnchor: fix(a)
            if hasattr(st, "Mark2Array"):
                for r in st.Mark2Array.Mark2Record:
                    for a in r.Mark2Anchor: fix(a)
            if hasattr(st, "LigatureArray"):
                for la in st.LigatureArray.LigatureAttach:
                    for cr in la.ComponentRecord:
                        for a in cr.LigatureAnchor: fix(a)
    f["post"].italicAngle = -ITALIC_ANGLE
    f["hhea"].caretSlopeRise, f["hhea"].caretSlopeRun = 2048, round(2048 * t)
    f["hhea"].caretOffset = 0
    o = f["OS/2"]; o.fsSelection = (o.fsSelection | 1) & ~(1 << 6)
    f["head"].macStyle |= 2

# composites: a composite's components are skewed in their own glyphs, so the composite's offset needs only t*y;
# but the pivot shift dx0 is already inside each component, so nothing else to add.
YC = 468      # half the x-height at Regular: keeps lowercase centred in the cell
for w in WEIGHTS:
    f = TTFont(f"{OUT}/roman-{w}.ttf")
    skew_font(f, YC)
    f.save(f"{OUT}/italic-{w}.ttf")

# ---------------------------------------------------------------- variable fonts
def build_vf(kind):
    ds = DesignSpaceDocument()
    a = AxisDescriptor(); a.tag, a.name, a.minimum, a.default, a.maximum = "wght", "Weight", 200, 400, 900
    ds.addAxis(a)
    for w in WEIGHTS:
        s = SourceDescriptor(); s.path = os.path.abspath(f"{OUT}/{kind}-{w}.ttf"); s.location = {"Weight": w}
        s.name = f"{kind}-{w}"
        if w == 400: s.copyInfo = s.copyLib = s.copyGroups = s.copyFeatures = True
        ds.addSource(s)
    vf, _, _ = varLib.build(ds, exclude=["STAT"])
    vf.save(f"{OUT}/vf-{kind}.ttf")
    return vf

for kind in ("roman", "italic"):
    build_vf(kind)
report["upright_glyphs"] = len(upright_glyphs); report["overlapping"] = [f"U+{c:04X}" for c in sorted(overlapping)]
json.dump(report, open(f"{OUT}/stage2-report.json", "w"), indent=1)
print("varying", report["varying"], "invariant", len(report["weight_invariant"]), report["weight_invariant"][:40])
