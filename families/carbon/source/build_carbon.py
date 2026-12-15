"""Build Carbon (Impossible OS replacement for Calibri) from Carlito.
usage: python3 -I build_carbon.py CARLITO_DIR OUT_DIR
Never changes an existing outline, advance width, or existing kerning value."""
import sys, os, unicodedata, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttkit, symbols, render
from fontTools.ttLib import TTFont

SRC, OUT = sys.argv[1], sys.argv[2]
VERSION = "1.000"
FAMILY, PS = "Carbon", "Carbon"
STYLES = ["Regular", "Italic", "Bold", "BoldItalic"]
STYLE_NAME = {"Regular": "Regular", "Italic": "Italic", "Bold": "Bold", "BoldItalic": "Bold Italic"}
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "build-log.txt"), "w")
def L(*a):
    print(*a); print(*a, file=log)

# ---------------------------------------------------------------- Greek kerning
GREEK_LIKE = {  # glyph: (as FIRST glyph behave like, as SECOND glyph behave like)
    "Α": ("A", "A"), "Β": ("B", "B"), "Γ": ("T", "E"), "Δ": ("A", "A"), "Ε": ("E", "E"), "Ζ": ("Z", "Z"),
    "Η": ("H", "H"), "Θ": ("O", "O"), "Ι": ("I", "I"), "Κ": ("K", "K"), "Λ": ("A", "A"), "Μ": ("M", "M"),
    "Ν": ("N", "N"), "Ξ": ("E", "E"), "Ο": ("O", "O"), "Π": ("H", "H"), "Ρ": ("P", "P"), "Σ": ("E", None),
    "Τ": ("T", "T"), "Υ": ("Y", "Y"), "Φ": ("O", "O"), "Χ": ("X", "X"), "Ψ": (None, None), "Ω": ("O", "O"),
    "α": ("u", "o"), "β": ("b", "b"), "γ": ("v", "v"), "δ": ("o", "o"), "ε": ("c", "c"), "ζ": ("c", "c"),
    "η": ("n", "n"), "θ": ("o", "o"), "ι": ("i", "i"), "κ": ("k", "n"), "λ": ("x", "x"), "μ": ("u", "u"),
    "ν": ("v", "v"), "ξ": ("c", "c"), "ο": ("o", "o"), "π": ("n", "n"), "ρ": ("o", "o"), "σ": ("o", "o"),
    "ς": ("c", "c"), "τ": ("t", "t"), "υ": ("u", "u"), "φ": ("o", "o"), "χ": ("x", "x"), "ψ": ("u", "u"),
    "ω": ("o", "o"),
}
PUNCT = list(".,;:-–—'\"‘’“”«»()[]!?·…/")

def greek_like(ch):
    if ch in GREEK_LIKE: return GREEK_LIKE[ch]
    dec = unicodedata.decomposition(ch).split()
    if dec and not dec[0].startswith("<"):
        base = chr(int(dec[0], 16))
        if base in GREEK_LIKE:
            first, second = GREEK_LIKE[base]
            if ch.isupper(): second = None   # tonos sits outside the left side of capitals
            return (first, second)
    return (None, None)

_HB = {}
def kern_value(path, a, b):
    import uharfbuzz as hb
    if path not in _HB:
        face = hb.Face(hb.Blob.from_file_path(path)); fnt = hb.Font(face); fnt.scale = (face.upem, face.upem); _HB[path] = fnt
    fnt = _HB[path]; out = []
    for k in (True, False):
        buf = hb.Buffer(); buf.add_str(a + b); buf.guess_segment_properties()
        hb.shape(fnt, buf, {"kern": k, "liga": False, "calt": False})
        out.append(buf.glyph_positions)
    if len(out[0]) != 2: return 0
    return out[0][0].x_advance - out[1][0].x_advance

def greek_kerning(path, font):
    cmap = font.getBestCmap()
    greek = [chr(c) for c in list(range(0x386, 0x3D0)) if c in cmap and unicodedata.category(chr(c)).startswith("L")]
    firsts = greek + [p for p in PUNCT if ord(p) in cmap]
    seconds = greek + [p for p in PUNCT if ord(p) in cmap]
    pairs = []
    for a in firsts:
        la = greek_like(a)[0] if a in greek else a
        if la is None: continue
        for b in seconds:
            if a not in greek and b not in greek: continue
            lb = greek_like(b)[1] if b in greek else b
            if lb is None: continue
            if kern_value(path, a, b) != 0: continue     # existing kerning is kept untouched
            v = kern_value(path, la, lb)
            if v != 0:
                pairs.append((cmap[ord(a)], cmap[ord(b)], v, a + b, la + lb))
    return pairs

# ---------------------------------------------------------------- build one style
for st in STYLES:
    src = os.path.join(SRC, f"Carlito-{st}.ttf")
    fe = ttkit.FontEdit(src); f = fe.f; cm = fe.cmap()
    italic = "Italic" in st; bold = "Bold" in st
    os2 = f["OS/2"]; cap = os2.sCapHeight; xh = os2.sxHeight
    g = lambda cp: cm[cp]

    def bbox(n): return fe.bounds(n)
    def comp(name, cp, src_name, dx=0, dy=0, adv=None):
        return fe.composite(name, [(src_name, dx, dy)], adv if adv is not None else fe.adv(src_name), [cp])

    added = []
    # -- hyphens, soft hyphen, leaders
    added += [comp("uni00AD", 0x00AD, g(0x2D)), comp("uni2010", 0x2010, g(0x2D)), comp("uni2011", 0x2011, g(0x2D))]
    per = g(0x2E); pa = fe.adv(per)
    added.append(comp("onedotenleader", 0x2024, per))
    added.append(fe.composite("twodotenleader", [(per, 0, 0), (per, pa, 0)], 2 * pa, [0x2025]))
    added.append(comp("uni2027", 0x2027, g(0xB7)))
    # bullet operator on the maths axis (centre of the minus sign)
    mb = bbox(g(0x2212)); pc = bbox(g(0xB7)); axis = (mb[1] + mb[3]) / 2
    added.append(comp("uni2219", 0x2219, g(0xB7), 0, round(axis - (pc[1] + pc[3]) / 2)))
    # prime: the component used by Carlito's double prime
    sec = f["glyf"][g(0x2033)]
    if sec.isComposite():
        from collections import Counter
        pn = Counter(c.glyphName for c in sec.components).most_common(1)[0][0]
        adv2 = fe.adv(g(0x2033)); comps = [c for c in sec.components if c.glyphName == pn]
        gap = (comps[1].x - comps[0].x) if len(comps) > 1 else 0
        padv = round(adv2 - gap)
        added.append(fe.composite("minute", [(pn, comps[0].x, comps[0].y)], padv, [0x2032]))
    else:
        # Bold Italic: the double prime is drawn; split its two contours
        parts = ttkit.contours_of(f, g(0x2033))
        coords, flags, ends = parts
        first_end = ends[0]
        one = (coords[:first_end + 1], flags[:first_end + 1], [first_end])
        xs = [c[0] for c in coords[:first_end + 1]]; xs2 = [c[0] for c in coords[first_end + 1:]]
        gap = min(xs2) - min(xs)
        padv = round(fe.adv(g(0x2033)) - gap)
        added.append(fe.simple("minute", [one], padv, [0x2032]))
    L(st, "prime advance", padv, "double prime advance", fe.adv(g(0x2033)))

    # -- geometric document symbols, matched to Carlito's existing white square and black circle
    box_src = g(0x25A1); bb = bbox(box_src)
    ring = ttkit.xs_at(f, box_src, (bb[1] + bb[3]) / 2); ring = ring[1] - ring[0]
    disc = bbox(g(0x25CF)); D = disc[2] - disc[0]
    sb = (fe.adv(box_src) - (bb[3] - bb[1])) / 2
    stem = ttkit.xs_at(f, g(ord("H")), cap * 0.25); stem = stem[1] - stem[0]
    bs = bb[3] - bb[1]; bx = (bb[0] + bb[2]) / 2 - bs / 2
    sm = symbols.SymbolMaker(fe, (bx, bb[1], bs), ((disc[0] + disc[2]) / 2, (disc[1] + disc[3]) / 2, D), sb, ring, stem, disc_adv=fe.adv(g(0x25CF)))
    L(st, f"box {bb} ring {ring:.0f} disc {D} sb {sb:.0f} stem {stem:.0f}")
    added.append(sm.square("filledbox", 0x25A0, filled=True))
    added.append(sm.square("uni2610", 0x2610, filled=False))
    added.append(sm.ballot("uni2611", 0x2611, "check"))
    added.append(sm.ballot("uni2612", 0x2612, "x"))
    added.append(sm.tick("uni2713", 0x2713)); added.append(sm.tick("uni2714", 0x2714, heavy=True))
    added.append(sm.cross("uni2717", 0x2717)); added.append(sm.cross("uni2718", 0x2718, heavy=True))
    added.append(sm.triangle("triagup", 0x25B2, "up")); added.append(sm.triangle("triagdn", 0x25BC, "down"))
    added.append(sm.triangle("triagrt", 0x25BA, "right")); added.append(sm.triangle("triaglf", 0x25C4, "left"))
    added.append(sm.star("uni2605", 0x2605, True)); added.append(sm.star("uni2606", 0x2606, False))
    bu = bbox(g(0x2022))
    added.append(sm.triangle("uni2023", 0x2023, "right", scale=(bu[3] - bu[1]) / D * 0.92, adv=fe.adv(g(0x2022)), cy=(bu[1] + bu[3]) / 2, cx=(bu[0] + bu[2]) / 2))

    # -- currency: ruble, Turkish lira, bitcoin, built from Carlito's own letters
    def letter_parts(ch): return [ttkit.contours_of(f, g(ord(ch)))]
    hstem = lambda ch, y: ttkit.xs_at(f, g(ord(ch)), y)[:2]
    bar = ttkit.ys_at(f, g(ord("H")), (bbox(g(ord("H")))[0] + bbox(g(ord("H")))[2]) / 2); bar = bar[1] - bar[0]
    # ruble: P with a bar through the stem below the bowl, and the bowl's lower stroke run out to the left
    P = g(ord("P")); pb_ = bbox(P); s0, s1 = hstem("P", cap * 0.15)
    ys = ttkit.ys_at(f, P, s1 + (pb_[2] - s1) * 0.25)
    bowl_lo, bowl_lo_top = ys[0], ys[1]
    ext = round((s1 - s0) * 0.95)
    d = ttkit.PDraw(); d.parts_in(ttkit.transform_parts(letter_parts("P"), offset=(ext, 0)))
    yb = bowl_lo * 0.45
    d.rect(s0, yb - bar / 2, s1 + ext + (pb_[2] - s1) * 0.45, yb + bar / 2)
    added.append(fe.simple("uni20BD", d.result(), fe.adv(P) + ext, [0x20BD]))
    # bitcoin: B with two short vertical bars above and below
    import math
    slant = math.tan(math.radians(-f["post"].italicAngle))
    B = g(ord("B")); bbB = bbox(B); s0, s1 = hstem("B", cap * 0.5); s0 -= cap * 0.5 * slant; s1 -= cap * 0.5 * slant
    vw = bar * 0.95; h = cap * 0.13
    d = ttkit.PDraw(); d.parts_in(letter_parts("B"))
    for xc in (s0 + (s1 - s0) * 0.55, s1 + (bbB[2] - s1) * 0.32):
        for ya, yb2 in ((bbB[3] - bar, bbB[3] + h), (-h, bar)):
            d.poly([(xc - vw / 2 + ya * slant, ya), (xc - vw / 2 + yb2 * slant, yb2), (xc + vw / 2 + yb2 * slant, yb2), (xc + vw / 2 + ya * slant, ya)])
    added.append(fe.simple("uni20BF", d.result(), fe.adv(B), [0x20BF]))
    # Turkish lira: L with two rising strokes across the stem
    Lg = g(ord("L")); bbL = bbox(Lg); s0, s1 = hstem("L", cap * 0.5)
    sh = round((s1 - s0) * 0.6)
    d = ttkit.PDraw(); d.parts_in(ttkit.transform_parts(letter_parts("L"), offset=(sh, 0)))
    w = bar * 0.95; span = (bbL[2] - s0) * 0.62
    for yc in (cap * 0.36, cap * 0.58):
        d.line((s0 + sh - (s1 - s0) * 0.55, yc - span * 0.16), (s0 + sh + span, yc + span * 0.20), w)
    added.append(fe.simple("uni20BA", d.result(), fe.adv(Lg) + sh, [0x20BA]))

    # -- kerning for new glyphs: punctuation-like copies kern like their source
    for new, src_ in [("uni00AD", g(0x2D)), ("uni2010", g(0x2D)), ("uni2011", g(0x2D)), ("onedotenleader", per), ("uni20BD", P), ("uni20BF", B)]:
        ttkit.inherit_kerning(f, new, left_like=src_, right_like=None if new in ("uni20BD",) else src_)

    # -- Greek kerning: fill pairs that Carlito leaves at zero, from the matching Latin shapes
    pairs = greek_kerning(src, f)
    L(st, "new Greek kerning pairs:", len(pairs))
    for a, b, v, s1_, s2_ in pairs[:12]: L("   ", s1_, v, "(from", s2_ + ")")
    def fq(n): return n if not n[0].isdigit() else "\\" + n
    fea = "lookup GreekKern {\n  lookupflag IgnoreMarks;\n" + "".join(f"  pos {a} {b} {v};\n" for a, b, v, _, _ in pairs) + "} GreekKern;\nfeature kern { lookup GreekKern; } kern;\n"
    fe.add_features(fea, "GPOS", languagesystems="languagesystem DFLT dflt;\nlanguagesystem grek dflt;\n")

    # -- names, version, OS/2
    ttkit.set_names(f, FAMILY if st in ("Regular", "Italic", "Bold", "BoldItalic") else FAMILY, STYLE_NAME[st], PS, VERSION,
        "Modifications (c) 2026 Rizonetech / Impossible OS. Carbon is a Modified Version of Carlito; \"Carlito\" is a Reserved Font Name and is not used in this font's name",
        "Lukasz Dziedzic (Carlito); Carbon changes by Rizonetech / Impossible OS", "Rizonetech / Impossible OS",
        "https://rizonetech.com",
        "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        "https://openfontlicense.org")
    os2.achVendID = "RZNT"
    f["head"].fontRevision = float(VERSION)
    os2.recalcUnicodeRanges(f)
    f["post"].formatType = 3.0
    if "DSIG" in f: del f["DSIG"]
    # ship
    os.makedirs(f"{OUT}/fonts/ttf", exist_ok=True)
    outp = f"{OUT}/fonts/ttf/{PS}-{st}.ttf"
    f.save(outp)
    L(st, "added glyphs:", len(fe.added), " ".join(fe.added))
log.close()
