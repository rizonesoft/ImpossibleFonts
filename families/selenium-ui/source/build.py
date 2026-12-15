"""Build Selenium UI binaries from the prepared masters.
usage: python3 build.py WORK_DIR OUT_DIR
"""
import sys, os, subprocess, shutil, glob
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor, RuleDescriptor
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.woff2 import compress
import ttfautohint

FAMILY, VF_FAMILY, PS = "Selenium UI", "Selenium UI Variable", "SeleniumUI"
work, out = sys.argv[1], sys.argv[2]
STYLES = [("Light", 300), ("Semilight", 350), ("Regular", 400), ("Semibold", 600), ("Bold", 700)]

def designspace(italic):
    sub = "italic" if italic else "roman"
    ds = DesignSpaceDocument()
    ax = AxisDescriptor(); ax.tag = "wght"; ax.name = "Weight"; ax.minimum, ax.default, ax.maximum = 300, 400, 700
    ds.addAxis(ax)
    for m, w in STYLES:            # 1.100: five masters (Semilight and Semibold carry their own widths)
        s = SourceDescriptor()
        s.path = os.path.abspath(f"{work}/build/{sub}/{PS}-{m}{'Italic' if italic else ''}.ufo")
        s.location = {"Weight": w}
        if m == "Regular":
            s.familyName = VF_FAMILY
            s.copyInfo = s.copyFeatures = s.copyGroups = s.copyLib = True
        ds.addSource(s)
    r = RuleDescriptor(); r.name = "heavy_currency"
    r.conditionSets = [[{"name": "Weight", "minimum": 500, "maximum": 700}]]
    r.subs = [("dollar", "dollar.BRACKET.varAlt01"), ("cent", "cent.BRACKET.varAlt01"), ("oslash", "oslash.BRACKET.varAlt01")]
    ds.addRule(r)
    for st, w in STYLES:
        i = InstanceDescriptor()
        i.familyName = FAMILY
        if italic:
            i.styleName = "Italic" if st == "Regular" else f"{st} Italic"
        else:
            i.styleName = st
        if st in ("Regular", "Bold"):
            i.styleMapFamilyName = FAMILY
            i.styleMapStyleName = ("bold" if st == "Bold" else "regular") if not italic else ("bold italic" if st == "Bold" else "italic")
        else:
            i.styleMapFamilyName = f"{FAMILY} {st}"
            i.styleMapStyleName = "italic" if italic else "regular"
        i.postScriptFontName = f"{PS}-{st if st != 'Regular' or not italic else ''}{'Italic' if italic else ''}".replace("-Italic", "-Italic")
        i.filename = os.path.abspath(f"{work}/build/instances/{i.postScriptFontName}.ufo")
        i.location = {"Weight": w}
        ds.addInstance(i)
    p = f"{work}/build/{PS}-{sub}.designspace"
    ds.write(p)
    return p

def run(cmd):
    print("+", " ".join(cmd)); r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit(1)

if os.path.exists(f"{work}/build/fm"): shutil.rmtree(f"{work}/build/fm")
for italic in (False, True):
    ds = designspace(italic)
    tag = "italic" if italic else "roman"
    run(["fontmake", "-m", ds, "-o", "ttf", "-i", "--output-dir", f"{work}/build/fm/static", "--verbose", "WARNING"])
    run(["fontmake", "-m", ds, "-o", "variable", "--output-path", f"{work}/build/fm/var/{PS}-Variable{'Italic' if italic else ''}.ttf", "--verbose", "WARNING"])

os.makedirs(f"{out}/static", exist_ok=True); os.makedirs(f"{out}/variable", exist_ok=True); os.makedirs(f"{out}/web", exist_ok=True)

def set_name(font, nid, s):
    font["name"].setName(s, nid, 3, 1, 0x409)
    font["name"].removeNames(nameID=nid, platformID=1)

# ---- 1.000: overlap removal can leave zero-length segments; drop repeated on-curve points
for p in sorted(glob.glob(f"{work}/build/fm/static/*.ttf")):
    f = TTFont(p); glyf = f["glyf"]; changed = 0
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.isComposite() or g.numberOfContours <= 0: continue
        co, ends, fl = g.getCoordinates(glyf)
        newc, newf, newe, st = [], [], [], 0
        for e in ends:
            pts = [(tuple(co[i]), fl[i] & 1) for i in range(st, e + 1)]
            out_ = []
            for q in pts:
                if out_ and q[1] and out_[-1][1] and q[0] == out_[-1][0]: changed += 1; continue
                out_.append(q)
            while len(out_) > 1 and out_[0][1] and out_[-1][1] and out_[0][0] == out_[-1][0]:
                out_.pop(); changed += 1
            newc += [q[0] for q in out_]; newf += [q[1] for q in out_]; newe.append(len(newc) - 1); st = e + 1
        if len(newc) != len(co):
            from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
            g.coordinates = GlyphCoordinates(newc); g.flags = bytearray(newf); g.endPtsOfContours = newe
            g.program = None if not hasattr(g, "program") else g.program
    # instances do not carry the masters' glyph categories: copy mark classes from the master UFO lib
    import ufoLib2
    src_ufo = sorted(glob.glob(f"{work}/build/*/*.ufo"))[0]
    _u = ufoLib2.Font.open(src_ufo); _ps = _u.lib.get("public.postscriptNames", {})
    cats = {_ps.get(k, k): v for k, v in _u.lib.get("public.openTypeCategories", {}).items()}
    cd = f["GDEF"].table.GlyphClassDef.classDefs
    for gn, c in cats.items():
        if c == "mark" and gn in f.getGlyphOrder() and cd.get(gn) != 3: cd[gn] = 3; changed += 1
    if changed: f.save(p)

# ---- statics: autohint (TrueType instructions for Windows), keep unhinted overlap-free outlines
for p in sorted(glob.glob(f"{work}/build/fm/static/*.ttf")):
    name = os.path.basename(p)
    dst = f"{out}/static/{name}"
    ttfautohint.ttfautohint(in_file=p, out_file=dst, windows_compatibility=True, no_info=True,
                            hinting_range_max=50, increase_x_height=14)
    f = TTFont(dst)
    f["head"].flags |= (1 << 3)
    f.save(dst)

# ---- variable fonts: names, gasp, overlap flags
for p in sorted(glob.glob(f"{work}/build/fm/var/*.ttf")):
    f = TTFont(p)
    italic = "Italic" in p
    set_name(f, 1, VF_FAMILY)
    set_name(f, 2, "Italic" if italic else "Regular")
    set_name(f, 4, f"{VF_FAMILY}{' Italic' if italic else ''}")
    set_name(f, 6, f"{PS}Variable-{'Italic' if italic else 'Regular'}")
    set_name(f, 3, f"1.100;RZNT;{PS}Variable-{'Italic' if italic else 'Regular'}")
    f["name"].removeNames(nameID=16); f["name"].removeNames(nameID=17)
    f["name"].removeNames(nameID=25)
    set_name(f, 25, f"{PS}Variable{'Italic' if italic else ''}")
    gasp = newTable("gasp"); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; f["gasp"] = gasp
    # 1.000: named instances get their own PostScript names (the default one equals name ID 6), the
    # italic default instance points at name ID 2, italic style bits are set, smart dropout control on.
    nm = f["name"]
    for inst in f["fvar"].instances:
        if inst.coordinates["wght"] == 400: inst.subfamilyNameID = 2
        sub = nm.getDebugName(inst.subfamilyNameID).replace(" ", "")
        set_name(f, inst.postscriptNameID, f"{PS}Variable-{sub}")
    o = f["OS/2"]
    o.fsSelection &= ~((1 << 0) | (1 << 5) | (1 << 6))
    o.fsSelection |= (1 << 0) if italic else (1 << 6)
    f["head"].macStyle = 2 if italic else 0
    from fontTools.ttLib.tables import ttProgram
    prep = newTable("prep"); prep.program = ttProgram.Program()
    prep.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"])
    f["prep"] = prep
    glyf = f["glyf"]
    for gn in f.getGlyphOrder():
        g = glyf[gn]
        if g.isComposite():
            g.components[0].flags |= 0x400
        elif g.numberOfContours > 0:
            g.flags[0] |= 0x40
    dst = f"{out}/variable/{PS}-Variable{'Italic' if italic else ''}.ttf"
    f.save(dst)

# ---- 1.100: vertical metrics are Segoe UI's (ascent 2210, descent 514, typo 1491/-431/269, typo metrics
# not preferred), so lines and baselines fall where they do with Segoe UI. prep.py keeps every glyph inside
# them (the comma below was shortened); this stops the build if anything would be clipped.
ALL = glob.glob(f"{out}/static/*.ttf") + glob.glob(f"{out}/variable/*.ttf")
ymax = max(TTFont(p)["head"].yMax for p in ALL); ymin = min(TTFont(p)["head"].yMin for p in ALL)
ASC, DESC = 2210, 514
assert ymax <= ASC and -ymin <= DESC, (ymax, ymin)
for p in ALL:
    f = TTFont(p); o = f["OS/2"]; h = f["hhea"]
    o.usWinAscent, o.usWinDescent = ASC, DESC
    o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = 1491, -431, 269
    h.ascent, h.descent, h.lineGap = ASC, -DESC, 0
    o.fsSelection &= ~(1 << 7)
    if o.version < 4: o.version = 4
    f.save(p)
print("vertical metrics", ASC, DESC)

# ---- 1.000: STAT for the statics (weight + italic), so apps group the family correctly
from fontTools.otlLib.builder import buildStatTable
WEIGHTS = [(300, "Light"), (350, "Semilight"), (400, "Regular"), (600, "Semibold"), (700, "Bold")]
for p in glob.glob(f"{out}/static/*.ttf"):
    f = TTFont(p)
    wv = f["OS/2"].usWeightClass; it = bool(f["head"].macStyle & 2)
    wname = dict(WEIGHTS)[wv]
    axes = [dict(tag="wght", name="Weight", values=[dict(value=wv, name=wname, flags=0x2 if wv == 400 else 0,
                                                       **({"linkedValue": 700} if wv == 400 else {}))]),
            dict(tag="ital", name="Italic", values=[dict(value=1 if it else 0, name="Italic" if it else "Roman",
                                                        flags=0 if it else 0x2, **({} if it else {"linkedValue": 1}))])]
    buildStatTable(f, axes, elidedFallbackName=2)
    f.save(p)

for p in glob.glob(f"{out}/variable/*.ttf"):
    f = TTFont(p); it = "Italic" in os.path.basename(p)
    wvals = [dict(value=v, name=n, flags=0x2 if v == 400 else 0, **({"linkedValue": 700} if v == 400 else {}))
             for v, n in WEIGHTS]
    axes = [dict(tag="wght", name="Weight", values=wvals),
            dict(tag="ital", name="Italic", values=[dict(value=1 if it else 0, name="Italic" if it else "Roman",
                                                        flags=0 if it else 0x2, **({} if it else {"linkedValue": 1}))])]
    buildStatTable(f, axes, elidedFallbackName=2)
    f.save(p)

for p in glob.glob(f"{out}/static/*.ttf") + glob.glob(f"{out}/variable/*.ttf"):
    f = TTFont(p); f["name"].removeNames(platformID=1); f.save(p)

for p in glob.glob(f"{out}/static/*.ttf") + glob.glob(f"{out}/variable/*.ttf"):
    compress(p, f"{out}/web/{os.path.basename(p)[:-4]}.woff2")
print("done")
