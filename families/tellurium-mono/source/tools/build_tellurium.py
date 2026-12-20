"""Build Tellurium Mono (variable + statics) from Cascadia Code.
usage: python3 build_tellurium.py BASE_DIR FONTS_DIR REPORT_JSON

What it does, in order:
 1. ligatures become opt-in: every programming-ligature lookup moves from 'calt' to 'dlig'
 2. block elements, sextants, octants and other legacy-computing fills are rescaled from
    Cascadia's tall win cell (-480..2226) to the real line box (-480..1900), so halves and
    thirds are true halves and thirds in a terminal
 3. new glyphs: Powerline, missing legacy-computing glyphs, missing prompt symbols.
    Line-based ones follow the weight axis (gvar), fills are the same at every weight
 4. renamed (the OFL reserves "Cascadia Code"), statics instanced
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib import instancer
import unicodedata as ud
import gen, kit, common
from gen import diag_lines, fills
from kit import rect, poly, stroke, union, op

base, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(out, "variable"), exist_ok=True)
VERSION = "Version 1.001"
COPY = ("Copyright (c) 2019 - Present, Microsoft Corporation, with Reserved Font Name Cascadia Code. "
        "Modifications (c) 2026 Rizonetech / Impossible OS.")
MASTERS = (200, 400, 700)
OLD_T, NEW_T, BOT = 2226, 1900, -480
report = {}


def is_arabic(g):
    return g.startswith(("uni06", "uni07", "uni08", "uniFB", "uniFC", "uniFD", "uniFE")) or g.endswith("ar") \
        or "ar." in g or g.endswith(".ar")


def cov_glyphs(st):
    out = set()
    for a in ("Coverage", "InputCoverage", "BacktrackCoverage", "LookAheadCoverage"):
        v = getattr(st, a, None)
        if v is None: continue
        for c in (v if isinstance(v, list) else [v]):
            out |= set(getattr(c, "glyphs", []) or [])
    if hasattr(st, "mapping"): out |= set(st.mapping)
    if hasattr(st, "ligatures"): out |= set(st.ligatures)
    return out


def input_glyphs(st):
    for a in ("InputCoverage", "Coverage"):
        v = getattr(st, a, None)
        if v is None: continue
        v = v[0] if isinstance(v, list) else v
        if v is not None: return set(getattr(v, "glyphs", []) or [])
    return set()


def split_ligatures(f, log):
    """Move programming ligatures from calt to dlig. Kept in calt: the dcaron contextual
    (the only calt lookup Cascadia Mono keeps) and, for Arabic, the lookups only the Arabic
    calt has (Arabic letter forms, not code ligatures)."""
    gsub = f["GSUB"].table
    LK = gsub.LookupList.Lookup
    recs = [(i, fr) for i, fr in enumerate(gsub.FeatureList.FeatureRecord) if fr.FeatureTag == "calt"]
    common_set = set.intersection(*[set(fr.Feature.LookupListIndex) for _, fr in recs])
    news = []
    for i, fr in recs:
        keep, move = [], []
        for li in fr.Feature.LookupListIndex:
            st0 = LK[li].SubTable[0]
            ig = input_glyphs(st0.ExtSubTable if LK[li].LookupType == 7 else st0)
            if ig == {"dcaron"} or (len(recs) > 1 and li not in common_set):
                keep.append(li)
            else:
                move.append(li)
        fr.Feature.LookupListIndex = keep; fr.Feature.LookupCount = len(keep)
        log.append(dict(calt_index=i, kept=keep, moved=len(move)))
        nf = ot.FeatureRecord(); nf.FeatureTag = "dlig"
        nf.Feature = ot.Feature(); nf.Feature.FeatureParams = None
        nf.Feature.LookupListIndex = move; nf.Feature.LookupCount = len(move)
        news.append((i, nf))
    tracked = [fr for _, fr in recs]
    for k, (_, nf) in enumerate(news):
        cur = gsub.FeatureList.FeatureRecord.index(tracked[k])
        common.append_feature_record(gsub, nf, only_where={cur})


def rescale_blocks(f):
    glyf = f["glyf"]; gv = f["gvar"].variations
    k = (NEW_T - BOT) / (OLD_T - BOT)
    done = []
    for c, n in sorted(f.getBestCmap().items()):
        if not (0x2580 <= c <= 0x259F or 0x1FB00 <= c <= 0x1FBFF or 0x1CC00 <= c <= 0x1CEBF): continue
        g = glyf[n]
        if g.isComposite() or not g.numberOfContours or gv.get(n): continue
        g.expand(glyf)
        if g.yMin < BOT - 1 or g.yMax > OLD_T + 1: continue
        g.coordinates = type(g.coordinates)([(x, round(BOT + (y - BOT) * k)) for x, y in g.coordinates])
        g.recalcBounds(glyf)
        done.append(n)
    return done


def measure(f, loc):
    gs = f.getGlyphSet(location={"wght": loc})
    def bb(n):
        bp = BoundsPen(gs); gs[n].draw(bp); return bp.bounds
    h = bb("uni2500"); lt = h[3] - h[1]; lcy = (h[3] + h[1]) / 2
    return lt, lcy


# --------------------------------------------------------------- Tellurium-only shapes
def thin_powerline(m, cp):
    """cell-safe thin separators drawn as plain polygons, so they can follow the weight axis"""
    W, B, T, cy, lt = m["W"], m["B"], m["T"], m["cy"], m["lt"]
    H = T - B
    if cp in (0xE0B1, 0xE0B3):
        th = math.atan2(cy - B, W)
        hx, vy = lt / math.sin(th), lt / math.cos(th)
        pts = [(0, B), (W, cy), (0, T), (0, T - vy), (W - hx, cy), (0, B + vy)]
        if cp == 0xE0B3: pts = [(W - x, y) for x, y in pts]
        return [kit.orient([(x, y, 1) for x, y in pts])]
    if cp in (0xE0B9, 0xE0BF, 0xE0BB, 0xE0BD):
        ph = math.atan2(H, W); hx = lt / math.sin(ph)
        if cp in (0xE0B9, 0xE0BF): pts = [(0, T), (hx, T), (W, B), (W - hx, B)]     # backslash
        else: pts = [(0, B), (hx, B), (W, T), (W - hx, T)]                         # slash
        return [kit.orient([(x, y, 1) for x, y in pts])]
    if cp in (0xE0B5, 0xE0B7):
        sx = 1 if cp == 0xE0B5 else -1
        x0 = 0 if sx > 0 else W
        kq = 1.0 / math.cos(math.radians(22.5))
        rings = []
        for rx, ry in ((W, H / 2), (W - lt, H / 2 - lt)):
            pts = [(x0, cy - ry, 1)]
            for i in range(4):
                a0 = -90 + 45 * i; am = a0 + 22.5; a1 = a0 + 45
                pts.append((x0 + sx * rx * kq * math.cos(math.radians(am)), cy + ry * kq * math.sin(math.radians(am)), 0))
                pts.append((x0 + sx * rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1)), 1))
            rings.append(pts)
        return [kit.orient(rings[0] + list(reversed(rings[1])))]
    return None


ICONS_NEEDED = "➜✔✘✗⚡⎇⇒⌘⌥⇧⎋⌫★☆⚙✚"
LEGACY_NEW = [0x1FB81] + list(range(0x1FB8C, 0x1FB93)) + [0x1FB94, 0x1FB98, 0x1FB99] + \
    list(range(0x1FB9C, 0x1FBA0)) + list(range(0x1FBA0, 0x1FBB0))


def same_structure(gl):
    a = gl[0]
    for b in gl[1:]:
        if a.numberOfContours != b.numberOfContours or list(a.endPtsOfContours) != list(b.endPtsOfContours): return False
        if [fl & 1 for fl in a.flags] != [fl & 1 for fl in b.flags]: return False
    return True


def build(src, italic):
    f = TTFont(src)
    log = {"ligatures": []}
    split_ligatures(f, log["ligatures"])
    log["rescaled"] = len(rescale_blocks(f))
    W = f["hmtx"]["zero"][0]
    common.ensure_cmap12(f)
    cmap0 = dict(f.getBestCmap())
    hmap = f["HVAR"].table.AdvWidthMap.mapping
    gvar = f["gvar"].variations
    zero_idx = hmap["zero"]
    capH, xH = f["OS/2"].sCapHeight, f["OS/2"].sxHeight
    # stems per master, measured on the roman so symbols match between roman and italic
    roman = TTFont(f"{base}/CascadiaCode[wght].ttf")
    ms = {}
    for w in MASTERS:
        lt, lcy = measure(roman, w)
        gs = roman.getGlyphSet(location={"wght": w}); bp = BoundsPen(gs); gs["bar"].draw(bp)
        st = bp.bounds[2] - bp.bounds[0]
        ms[w] = dict(W=W, B=BOT, T=NEW_T, cx=W / 2, cy=(BOT + NEW_T) / 2, mid=(BOT + NEW_T) / 2, lt=lt, lcy=lcy,
                     hv=lt * 2, dg=lt * 1.2, ov=0, bleed=60, icon_k=0.78, hov=104, st=st, capH=capH, xH=xH)
    log["masters"] = {w: dict(lt=ms[w]["lt"], st=ms[w]["st"]) for w in MASTERS}
    gsets = {w: f.getGlyphSet(location={"wght": w}) for w in MASTERS}
    shade = kit.contours_from_glyphset(gsets[400], cmap0[0x2592])
    block = rect(0, BOT, W, NEW_T)
    added, var_glyphs, flat_glyphs, fallback = [], [], [], []

    def put(cp, maker):
        if cp in cmap0: return
        gname = common.gname_for(f, cp)
        cs = {w: maker(ms[w], gsets[w]) for w in MASTERS}
        if cs[400] is None: print("nothing for", hex(cp)); return
        if all(cs[w] == cs[400] for w in MASTERS):
            g = kit.glyph_from(kit.fix_orientation(union(cs[400])))
            common.add_or_replace(f, gname, g, W, cp); flat_glyphs.append(gname)
        else:
            gl = {w: kit.glyph_from(kit.fix_orientation(cs[w])) for w in MASTERS}
            if not same_structure([gl[w] for w in MASTERS]):
                g = kit.glyph_from(kit.fix_orientation(union(cs[400])))
                common.add_or_replace(f, gname, g, W, cp); fallback.append(gname); flat_glyphs.append(gname)
            else:
                g = gl[400]
                g.flags[0] |= 0x40   # OVERLAP_SIMPLE: contours may overlap, renderers must not cancel them
                common.add_or_replace(f, gname, g, W, cp)
                base_c = list(g.coordinates)
                tv = []
                for w, region in ((200, {"wght": (-1.0, -1.0, 0.0)}), (700, {"wght": (0.0, 1.0, 1.0)})):
                    c = list(gl[w].coordinates)
                    d = [(round(c[i][0] - base_c[i][0]), round(c[i][1] - base_c[i][1])) for i in range(len(c))]
                    d += [(0, 0)] * 4
                    tv.append(TupleVariation(region, d))
                gvar[gname] = tv
                var_glyphs.append(gname)
        hmap[gname] = zero_idx
        added.append(cp)

    # Powerline
    for cp in (0xE0B0, 0xE0B2, 0xE0B4, 0xE0B6, 0xE0B8, 0xE0BA, 0xE0BC, 0xE0BE):
        put(cp, lambda m, gs, cp=cp: gen.powerline(m, cp))
    for cp in (0xE0B1, 0xE0B3, 0xE0B5, 0xE0B7, 0xE0B9, 0xE0BB, 0xE0BD, 0xE0BF):
        put(cp, lambda m, gs, cp=cp: thin_powerline(m, cp))
    for cp in (0xE0A0, 0xE0A2):
        put(cp, lambda m, gs, cp=cp: gen._powerline(m, cp))
    for cp in (0xE0A1, 0xE0A3):
        put(cp, lambda m, gs, cp=cp: gen.powerline_letters(m, cp, gs, cmap0))
    # legacy computing
    for cp in LEGACY_NEW:
        if 0x1FBA0 <= cp <= 0x1FBAF:
            put(cp, lambda m, gs, cp=cp: diag_lines(m, cp))
        elif cp == 0x1FB81:
            put(cp, lambda m, gs, cp=cp: gen.block_glyph(m, cp))
        else:
            put(cp, lambda m, gs, cp=cp: fills(f, m, cp, shade, block))
    # prompt symbols
    for ch in ICONS_NEEDED:
        put(ord(ch), lambda m, gs, ch=ch: gen.icon(m, ord(ch)))

    log.update(added=len(added), variable=len(var_glyphs), flat=len(flat_glyphs), fallback=fallback,
               missing_after=[hex(c) for c in LEGACY_NEW if c not in f.getBestCmap()])
    return f, log, var_glyphs + flat_glyphs


NAME_EXTRA = {
    8: "Rizonetech / Impossible OS (based on Cascadia Code by Microsoft Corporation)",
    9: "Aaron Bell, Mohamad Dakak, Viktoriya Grabowska, Liron Lavi Turkenich (Cascadia Code); "
       "terminal glyphs and changes by Rizonetech / Impossible OS",
    10: "Tellurium Mono is the Impossible OS terminal and console font. It is a Modified Version of "
        "Cascadia Code: ligatures are off unless the app turns on Discretionary Ligatures (dlig), block "
        "elements fit the line, and Powerline and shell prompt symbols are built in.",
    11: "https://rizonetech.com",
    13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
    14: "https://openfontlicense.org"}


def fix_names(f, fam, sub, full, ps, typo_fam=None, typo_sub=None, var_prefix=None):
    extra = dict(NAME_EXTRA); extra[4] = full
    common.set_names(f, fam, sub, ps, VERSION, COPY, typo_fam=typo_fam, typo_sub=typo_sub, extra=extra)
    if var_prefix: f["name"].setName(var_prefix, 25, 3, 1, 0x409)
    for n in f["name"].names:
        assert "ascadia" not in n.toUnicode() or n.nameID in (0, 8, 9, 10), (n.nameID, n.toUnicode())
    f["head"].fontRevision = float(VERSION.split()[1])
    f["OS/2"].achVendID = "RZNT"


variable_files, statics = [], []
all_logs = {}
for src, italic in ((f"{base}/CascadiaCode[wght].ttf", False), (f"{base}/CascadiaCode-Italic[wght].ttf", True)):
    f, log, newnames = build(src, italic)
    sub = "Italic" if italic else "Regular"
    fix_names(f, "Tellurium Mono Variable", sub, f"Tellurium Mono Variable {sub}",
              f"TelluriumMonoVariable-{sub}", var_prefix="TelluriumMonoVariable" + ("Italic" if italic else "Roman"))
    f["OS/2"].recalcUnicodeRanges(f)
    vp = f"{out}/variable/TelluriumMono{'-Italic' if italic else ''}[wght].ttf"
    f.save(vp); variable_files.append(vp)
    all_logs[sub] = log
    print(sub, json.dumps(log)[:900])
    # statics
    for w, wn in ((200, "ExtraLight"), (300, "Light"), (400, "Regular"), (600, "SemiBold"), (700, "Bold")):
        vf = TTFont(vp)
        s = instancer.instantiateVariableFont(vf, {"wght": w})
        removeOverlaps(s, [g for g in newnames if g in s["glyf"].glyphs], removeHinting=True)
        ribbi = wn in ("Regular", "Bold")
        style = (wn + (" Italic" if italic else "")) if wn != "Regular" else ("Italic" if italic else "Regular")
        psn = f"TelluriumMono-{style.replace(' ', '')}"
        full = f"Tellurium Mono {style}"
        if ribbi:
            sub2 = "Bold Italic" if (wn == "Bold" and italic) else ("Bold" if wn == "Bold" else ("Italic" if italic else "Regular"))
            fix_names(s, "Tellurium Mono", sub2, full, psn)
        else:
            fix_names(s, f"Tellurium Mono {wn}", "Italic" if italic else "Regular", full, psn,
                      typo_fam="Tellurium Mono", typo_sub=style)
        os2 = s["OS/2"]; os2.usWeightClass = w
        fs = os2.fsSelection & ~0b1100001   # clear italic, bold, regular
        mac = 0
        if italic: fs |= 1; mac |= 2
        if wn == "Bold": fs |= 0x20; mac |= 1
        # Each non-RIBBI weight is the regular face of its own legacy family.
        if not italic and wn != "Bold": fs |= 0x40
        os2.fsSelection = fs; s["head"].macStyle = mac
        sp = f"{out}/ttf/{psn}.ttf"; os.makedirs(f"{out}/ttf", exist_ok=True)
        s.save(sp); statics.append(sp)
json.dump(all_logs, open(sys.argv[3], "w"), indent=1, default=str)
print("\n".join(variable_files + statics))
