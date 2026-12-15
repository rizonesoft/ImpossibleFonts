"""Build Cobalt Mono from Cousine.  usage: python3 build_cobalt.py BASE_DIR OUT_DIR"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
import unicodedata as ud
import gen, kit, common

base, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
STYLES = [("Regular", "Regular"), ("Italic", "Italic"), ("Bold", "Bold"), ("BoldItalic", "Bold Italic")]
VERSION = "Version 1.001"
COPY = ("Copyright 2026 The Cousine Project Authors (https://github.com/googlefonts/cousine). "
        "Modifications (c) 2026 Rizonetech / Impossible OS.")
report = {}

for fn, sub in STYLES:
    f = TTFont(f"{base}/Cousine-{fn}.ttf")
    W = f["hmtx"]["zero"][0]
    orig_adv = {g: f["hmtx"][g][0] for g in f.getGlyphOrder()}
    gs = f.getGlyphSet()
    bar = gs["bar"]; from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs); bar.draw(bp); stem = bp.bounds[2] - bp.bounds[0]
    B, T = f["hhea"].descent, f["hhea"].ascent
    m = dict(W=W, B=B, T=T, cx=W / 2, cy=(B + T) / 2, mid=(B + T) / 2, lt=145, hv=290, dg=215, ov=10, bleed=40,
             st=stem, capH=f["OS/2"].sCapHeight, xH=f["OS/2"].sxHeight)
    common.ensure_cmap12(f)
    cmap0 = dict(f.getBestCmap())
    added, replaced, newnames = [], [], []

    def put(cp, contours, force=False):
        gname = common.gname_for(f, cp)
        existed = cp in cmap0
        if existed and not force: return
        g = kit.glyph_from(kit.fix_orientation(contours))
        common.add_or_replace(f, gname, g, W, cp)
        newnames.append(gname)
        (replaced if existed else added).append(cp)

    # box drawing: whole block, regenerated so every glyph shares one geometry
    for cp in range(0x2500, 0x2580):
        put(cp, gen.box_glyph(m, cp), force=True)
    # block elements. Cousine's own shades leave a 98-unit strip at the cell bottom, so stacked
    # rows show a seam; they are redrawn as dot patterns that divide the cell exactly.
    for cp, lvl in ((0x2591, 1), (0x2592, 2), (0x2593, 3)):
        put(cp, gen.shade_glyph(m, lvl), force=True)
    for cp in range(0x2580, 0x25A0):
        if cp in (0x2591, 0x2592, 0x2593): continue
        c = gen.block_glyph(m, cp)
        if c is None: print("no block", hex(cp)); continue
        put(cp, c, force=True)
    for cp in range(0x2800, 0x2900):
        put(cp, gen.braille(m, cp))
    for cp in list(range(0x1FB00, 0x1FB3C)) + list(range(0x1FB70, 0x1FB8C)):
        c = gen.block_glyph(m, cp)
        if c is None: print("skip legacy", hex(cp), ud.name(chr(cp), "")); continue
        put(cp, c)
    # legacy computing fills, triangular shades and diagonals (as in Tellurium Mono).
    cell = kit.rect(0, B, W, T)
    shade = gen.shade_glyph(m, 2)
    m2 = dict(m, lcy=m["cy"], hov=m["ov"])
    for cp in [0x1FB8C, 0x1FB8D, 0x1FB8E, 0x1FB8F, 0x1FB90, 0x1FB91, 0x1FB92, 0x1FB94, 0x1FB98, 0x1FB99,
               0x1FB9C, 0x1FB9D, 0x1FB9E, 0x1FB9F]:
        put(cp, gen.fills(None, m2, cp, shade, cell))
    for cp in range(0x1FBA0, 0x1FBB0):
        put(cp, gen.diag_lines(m2, cp))
    for cp in [0xE0A0, 0xE0A2] + list(range(0xE0B0, 0xE0C0)):
        put(cp, gen.powerline(m, cp))
    for cp in (0xE0A1, 0xE0A3):
        put(cp, gen.powerline_letters(m, cp, gs, cmap0))
    for ch in gen.ICONS:
        c = gen.icon(m, ord(ch))
        if c is None: print("no icon", ch); continue
        put(ord(ch), c)

    # ---- zero variants. Cousine's zero already carries a centre dot (kept as default).
    # 'zero' feature -> slashed zero; 'ss01' -> plain zero (Courier New look, for documents)
    zc = kit.contours_from_glyphset(gs, "zero")
    assert len(zc) == 3, len(zc)
    zc_sorted = sorted(zc, key=lambda c: abs(kit._area(c)), reverse=True)
    outer, counter, mark = zc_sorted
    xs = [p[0] for p in counter]; ys = [p[1] for p in counter]
    icx, icy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    cw, ch = max(xs) - min(xs), max(ys) - min(ys)
    slant = math.tan(math.radians(-f["post"].italicAngle))
    zplain = [outer, counter]
    sw = stem * 0.80
    p0 = (icx - cw * 0.62, icy - ch * 0.62)
    p1 = (icx + cw * 0.62, icy + ch * 0.62)
    p0 = (p0[0] + (p0[1] - icy) * slant, p0[1]); p1 = (p1[0] + (p1[1] - icy) * slant, p1[1])
    bar_ = kit.stroke([p0, p1], sw)
    bar_ = kit.op(bar_, [outer], "and")
    zslash = kit.union(zplain + bar_)
    for nm, c in (("zero.slash", zslash), ("zero.plain", zplain)):
        common.add_or_replace(f, nm, kit.glyph_from(kit.fix_orientation(c)), W)
        newnames.append(nm)
    common.add_single_subst_feature(f, "zero", {"zero": "zero.slash"})
    common.add_single_subst_feature(f, "ss01", {"zero": "zero.plain"}, ui_name="Plain zero")

    removeOverlaps(f, newnames, removeHinting=True)

    # ---- names and metadata
    ps = f"CobaltMono-{fn}"
    common.set_names(f, "Cobalt Mono", sub, ps, VERSION, COPY, extra={
        8: "Rizonetech / Impossible OS (based on Cousine by Monotype Imaging Inc.)",
        9: "Steve Matteson (Cousine); terminal glyphs and changes by Rizonetech / Impossible OS",
        10: "Cobalt Mono is the Impossible OS monospaced font with unchanged base advances. "
            "It is built on Cousine and adds complete box drawing, block elements, Braille, sextants, "
            "Powerline and shell prompt symbols.",
        11: "https://rizonetech.com",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org"})
    f["head"].fontRevision = float(VERSION.split()[1])
    f["OS/2"].achVendID = "RZNT"
    f["OS/2"].recalcUnicodeRanges(f)
    # ---- checks
    bad = [g for g, a in orig_adv.items() if f["hmtx"][g][0] != a]
    neww = {f["hmtx"][g][0] for g in f.getGlyphOrder() if g not in orig_adv}
    assert not bad, bad
    assert neww <= {W}, neww
    p = f"{out}/{ps}.ttf"
    f.save(p)
    report[fn] = dict(added=len(added), replaced=len(replaced), glyphs=len(f.getGlyphOrder()),
                      cmap=len(f.getBestCmap()), new_widths=sorted(neww), stem=stem)
    print(fn, report[fn])
json.dump(report, open(sys.argv[3] if len(sys.argv) > 3 else f"{out}/build-report.json", "w"), indent=1)
