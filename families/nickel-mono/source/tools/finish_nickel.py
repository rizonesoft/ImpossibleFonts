"""Finish Nickel Mono: names, fvar instances, STAT, static instances, hinting, woff2.
Run from the repository root with command -p python3 -I tools/rebuild.py nickel-mono.
STAGE2_DIR holds vf-roman.ttf and vf-italic.ttf from build_nickel.py.
OUT_DIR gets fonts/variable, fonts/ttf, fonts/woff2 (and a throwaway fonts/unhinted)."""
import sys, os, copy, shutil
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib import instancer
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib.removeOverlaps import removeOverlaps
import ttfautohint

from pathlib import Path
import sys
references = METRICS
CELL = references["NickelMono-Regular"]["widths"]["32"]
SRC, OUT = sys.argv[1], sys.argv[2]
FAMILY, PS, VERSION = "Nickel Mono", "NickelMono", "1.002"
VFAMILY, VPS = "Nickel Mono Variable", "NickelMonoVariable"
COPY = ("Copyright 2006 The Inconsolata Project Authors (https://github.com/cyrealtype/Inconsolata). "
        "Copyright 2010, 2012 Adobe Systems Incorporated (http://www.adobe.com/), with Reserved Font Name 'Source'. "
        "The Cyrillic letters come from Source Code Pro. "
        "Modifications (c) 2026 Rizonetech / Impossible OS.")
DESC = ("Nickel Mono is the Impossible OS monospaced font for code and terminals. It is a modified "
        "version of Inconsolata (SIL Open Font License 1.1) with fixed cell widths and matched line spacing, "
        "with redrawn box drawing, block, braille, powerline and legacy computing characters and oblique italics. "
        "Its Cyrillic letters are fitted from Source Code Pro or composed from the Latin ones.")
LIC = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available "
       "with a FAQ at: https://openfontlicense.org")
WEIGHTS = {200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold",
           700: "Bold", 800: "ExtraBold", 900: "Black"}


def base_names(f, fam, sub, full, ps, typo=None):
    n = f["name"]
    keep = [r for r in n.names if r.nameID >= 256]
    n.names = keep
    vals = {0: COPY, 1: fam, 2: sub, 3: f"{VERSION};RZNT;{ps}", 4: full, 5: f"Version {VERSION}", 6: ps,
            8: "Rizonetech / Impossible OS (modifications); Inconsolata by Raph Levien and contributors; "
               "Source Code Pro by Adobe",
            9: "Raph Levien (Inconsolata); Paul D. Hunt (Source Code Pro); Rizonetech (Nickel Mono changes)", 10: DESC, 13: LIC,
            14: "https://openfontlicense.org"}
    if typo:
        vals[16], vals[17] = typo
    for nid, v in vals.items():
        n.setName(v, nid, 3, 1, 0x409)
    o = f["OS/2"]
    o.panose.bFamilyType, o.panose.bProportion = 2, 9   # Latin text, monospaced
    o.achVendID = "RZNT"
    o.xAvgCharWidth = references["NickelMono-Regular"]["avg"]
    f["head"].fontRevision = float(VERSION)
    cr = f.getBestCmap().get(0x0D)
    if cr and not f["glyf"][cr].numberOfContours:
        f["hmtx"][cr] = (0, 0)    # carriage return takes no space, as in Consolas


def finish_vf(path, italic):
    f = TTFont(path)
    sub = "Italic" if italic else "Regular"
    ps = f"{VPS}-{sub}"
    base_names(f, VFAMILY, sub, f"{VFAMILY} {sub}".replace(" Regular", ""), ps)
    n = f["name"]
    n.setName(VPS + ("Italic" if italic else ""), 25, 3, 1, 0x409)
    fv = f["fvar"]
    fv.axes[0].axisNameID = n.addMultilingualName({"en": "Weight"}, mac=False)
    fv.instances = []
    for w, wn in WEIGHTS.items():
        inst = NamedInstance()
        style = (wn + " Italic" if wn != "Regular" else "Italic") if italic else wn
        inst.subfamilyNameID = 2 if style in ("Regular", "Italic") else n.addMultilingualName({"en": style}, mac=False)
        inst.postscriptNameID = n.addMultilingualName({"en": f"{VPS}-{style.replace(' ', '')}"}, mac=False)
        inst.coordinates = {"wght": w}
        fv.instances.append(inst)
    axes = [dict(tag="wght", name="Weight",
                 values=[dict(value=w, name=wn, flags=0x2 if w == 400 else 0,
                              **({"linkedValue": 700} if w == 400 else {})) for w, wn in WEIGHTS.items()]),
            dict(tag="ital", name="Italic",
                 values=[dict(value=1 if italic else 0, name="Italic" if italic else "Roman",
                              flags=0 if italic else 0x2, **({} if italic else {"linkedValue": 1}))])]
    buildStatTable(f, axes, elidedFallbackName=2)
    o = f["OS/2"]
    o.usWeightClass = 400
    o.fsSelection = (o.fsSelection & ~(1 | 32 | 64)) | (1 if italic else 64)
    f["head"].macStyle = 2 if italic else 0
    add_notdef(f)
    # U+2800 BRAILLE PATTERN BLANK has no dots, so the generator made no glyph for it; it is an empty
    # cell, so map it to the space glyph (same cell advance) rather than leave it missing
    for t in f["cmap"].tables:
        if t.isUnicode(): t.cmap[0x2800] = t.cmap.get(0x20, "space")
    name_stylistic_sets(f)
    if "prep" not in f:   # smart dropout control, so thin strokes stay visible when the VF renders unhinted
        prep = newTable("prep"); prep.program = ttProgram.Program()
        prep.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"])
        f["prep"] = prep
    n.names = [r for r in n.names if r.platformID == 3]
    n.removeUnusedNames(f)
    return f


SS_NAMES = {"ss01": "Raised asterisk, tilde and caret", "ss02": "Zero without slash", "ss03": "Slanted quotes"}


def name_stylistic_sets(f):
    from fontTools.ttLib.tables import otTables
    for fr in f["GSUB"].table.FeatureList.FeatureRecord:
        if fr.FeatureTag in SS_NAMES:
            fp = otTables.FeatureParamsStylisticSet(); fp.Version = 0
            fp.UINameID = f["name"].addMultilingualName({"en": SS_NAMES[fr.FeatureTag]}, mac=False)
            fr.Feature.FeatureParams = fp


def add_notdef(f):
    """Inconsolata's .notdef is empty; draw the usual hollow box so missing characters show."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    p = TTGlyphPen(None); x0, x1, y0, y1, t = 150, 976, -200, 1500, 90
    for (a, b, c, d), cw in (((x0, y0, x1, y1), True), ((x0 + t, y0 + t, x1 - t, y1 - t), False)):
        pts = [(a, b), (a, d), (c, d), (c, b)] if cw else [(a, b), (c, b), (c, d), (a, d)]
        p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()
    g = p.glyph(); g.recalcBounds(f["glyf"])
    f["glyf"][".notdef"] = g
    f["hmtx"][".notdef"] = (CELL, g.xMin)
    if "gvar" in f and ".notdef" in f["gvar"].variations: del f["gvar"].variations[".notdef"]


def flatten_nested(f):
    """Components that point to other composites (nested) are replaced by that composite's own
    components, so every composite is one level deep (some rasterisers mishandle nested ones)."""
    glyf = f["glyf"]; changed = True
    while changed:
        changed = False
        for gn in f.getGlyphOrder():
            g = glyf[gn]
            if not g.isComposite(): continue
            new = []
            for c in g.components:
                sub = glyf[c.glyphName]
                if sub.isComposite() and hasattr(c, "x") and not hasattr(c, "transform") and \
                        all(hasattr(sc, "x") and not hasattr(sc, "transform") for sc in sub.components):
                    for sc in sub.components:
                        nc = copy.deepcopy(sc); nc.x += c.x; nc.y += c.y
                        nc.flags = sc.flags & ~0x200      # USE_MY_METRICS only valid on the original
                        new.append(nc)
                    changed = True
                else:
                    new.append(c)
            g.components = new


def static(vf, w, italic):
    s = instancer.instantiateVariableFont(copy.deepcopy(vf), {"wght": w}, updateFontNames=False)
    for t in ("STAT",):
        if t in s: del s[t]
    removeOverlaps(s)
    flatten_nested(s)
    wn = WEIGHTS[w]
    ribbi = w in (400, 700)
    style = (("Italic" if w == 400 else f"{wn} Italic") if italic else wn)
    ps = f"{PS}-{style.replace(' ', '')}"
    if ribbi:
        sub = ("Bold " if w == 700 else "") + ("Italic" if italic else "")
        sub = sub.strip() or "Regular"
        full = f"{FAMILY} {sub}".replace(" Regular", "")
        base_names(s, FAMILY, sub, full, ps)
    else:
        sub = "Italic" if italic else "Regular"
        base_names(s, f"{FAMILY} {wn}", sub, f"{FAMILY} {style}", ps, typo=(FAMILY, style))
    n = s["name"]
    n.names = [r for r in n.names if r.platformID == 3]
    n.removeUnusedNames(s)
    o = s["OS/2"]
    o.usWeightClass = w
    sel = o.fsSelection & ~(1 | 32 | 64)
    if italic: sel |= 1
    if w == 700: sel |= 32
    if not italic and w != 700: sel |= 64
    o.fsSelection = sel
    s["head"].macStyle = (1 if w == 700 else 0) | (2 if italic else 0)
    axes = [dict(tag="wght", name="Weight", values=[dict(value=w, name=wn, flags=0x2 if w == 400 else 0,
                                                         **({"linkedValue": 700} if w == 400 else {}))]),
            dict(tag="ital", name="Italic", values=[dict(value=1 if italic else 0, name="Italic" if italic else "Roman",
                                                        flags=0 if italic else 0x2, **({} if italic else {"linkedValue": 1}))])]
    buildStatTable(s, axes, elidedFallbackName=2)
    n.names = [r for r in n.names if r.platformID == 3]
    return s, ps


CELL_RANGES = [(0x2500, 0x259F), (0x2800, 0x28FF), (0x1FB00, 0x1FBFF), (0xE0A0, 0xE0D4)]


def unhint_cells(f):
    """Box drawing, blocks, braille, legacy computing and powerline glyphs fill the whole line from
    winDescent to winAscent. ttfautohint's Windows-compatibility mode squashes such outlines to nothing,
    so these glyphs ship without glyph instructions: they are only scaled, which keeps them on the cell."""
    from fontTools.ttLib.tables import ttProgram
    for c, g in f.getBestCmap().items():
        if any(a <= c <= b for a, b in CELL_RANGES) and f["glyf"][g].numberOfContours > 0:
            p = ttProgram.Program(); p.fromBytecode(b"")
            f["glyf"][g].program = p


if __name__ == "__main__":
    for d in ("variable", "ttf", "woff2", "unhinted"):
        os.makedirs(f"{OUT}/fonts/{d}", exist_ok=True)
    for italic in (False, True):
        vf = finish_vf(f"{SRC}/vf-{'italic' if italic else 'roman'}.ttf", italic)
        vpath = f"{OUT}/fonts/variable/{PS}{'-Italic' if italic else ''}[wght].ttf"
        vf.save(vpath)
        vf = TTFont(vpath)
        w2 = copy.deepcopy(vf); w2.flavor = "woff2"
        w2.save(f"{OUT}/fonts/woff2/{PS}-Variable{'Italic' if italic else ''}.woff2")
        for w in WEIGHTS:
            s, ps = static(vf, w, italic)
            up = f"{OUT}/fonts/unhinted/{ps}.ttf"
            s.save(up)
            hp = f"{OUT}/fonts/ttf/{ps}.ttf"
            ttfautohint.ttfautohint(in_file=up, out_file=hp, windows_compatibility=True, hint_composites=True,
                                    no_info=True, default_script="latn", fallback_script="none",
                                    hinting_range_max=50)
            h = TTFont(hp)
            h["head"].flags |= 1 << 3
            unhint_cells(h)
            h.save(hp)
            h.flavor = "woff2"
            h.save(f"{OUT}/fonts/woff2/{ps}.woff2")
            print("built", ps)
    shutil.rmtree(f"{OUT}/fonts/unhinted")
