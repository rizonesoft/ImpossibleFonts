"""Small toolkit for adding glyphs and OpenType features to finished TrueType fonts
without touching existing outlines, advance widths, or existing kerning.
Used by the Carbon and Calcium builds (Impossible OS)."""
import copy, ctypes, io, math, os, tempfile
import freetype
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, GlyphComponent
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import Builder as FeaBuilder
from fontTools.feaLib.parser import Parser as FeaParser
from fontTools.ttLib.tables import otTables as ot

# ----------------------------------------------------------------- outlines via FreeType
def ft_contours(path, gname, font, matrix=(1, 0, 0, 1), offset=(0, 0), embolden=(0, 0)):
    """Load glyph `gname` from file `path` in font units, apply 2x2 matrix, embolden
    (total strength x,y in font units; negative thins) and offset. Returns (coords, flags, endpts)."""
    face = freetype.Face(path)
    gid = font.getGlyphID(gname)
    face.load_glyph(gid, freetype.FT_LOAD_NO_SCALE | freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP)
    ol = face.glyph.outline
    a, b, c, d = matrix
    if matrix != (1, 0, 0, 1):
        m = freetype.FT_Matrix(int(round(a * 65536)), int(round(c * 65536)), int(round(b * 65536)), int(round(d * 65536)))
        # FT_Matrix(xx, xy, yx, yy): x' = xx*x + xy*y ; y' = yx*x + yy*y
        freetype.raw.FT_Outline_Transform(ctypes.byref(ol._FT_Outline), ctypes.byref(m))
    if embolden != (0, 0):
        freetype.raw.FT_Outline_EmboldenXY(ctypes.byref(ol._FT_Outline), int(round(embolden[0])), int(round(embolden[1])))
    pts = [(x + offset[0], y + offset[1]) for (x, y) in ol.points]
    flags = [t & 1 for t in ol.tags]
    return pts, flags, list(ol.contours)

def glyph_from_contours(parts):
    """parts: list of (coords, flags, endpts) tuples -> simple glyf Glyph."""
    g = Glyph(); coords = []; flags = []; ends = []
    for pts, fl, ep in parts:
        base = len(coords)
        coords += [(int(round(x)), int(round(y))) for x, y in pts]
        flags += fl
        ends += [e + base for e in ep]
    g.numberOfContours = len(ends)
    g.coordinates = GlyphCoordinates(coords)
    g.flags = bytearray(flags)
    g.endPtsOfContours = ends
    g.program = None
    from fontTools.ttLib.tables import ttProgram
    g.program = ttProgram.Program(); g.program.fromBytecode(b"")
    return g

def contours_of(font, gname):
    """Simple (decomposed) contours of a glyph already in `font` (TTFont), as (coords, flags, endpts)."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs = font.getGlyphSet()
    pen = TTGlyphPen(gs)
    gs[gname].draw(pen)
    g = pen.glyph()
    if g.numberOfContours <= 0: return ([], [], [])
    return (list(g.coordinates), list(g.flags), list(g.endPtsOfContours))

def transform_parts(parts, matrix=(1, 0, 0, 1), offset=(0, 0)):
    a, b, c, d = matrix; out = []
    for pts, fl, ep in parts:
        out.append(([(a * x + c * y + offset[0], b * x + d * y + offset[1]) for x, y in pts], fl, ep))
    return out

class Drawing:
    """Collects contours drawn with a cubic/quadratic pen API, returns a quadratic glyf Glyph."""
    def __init__(self):
        self.tt = TTGlyphPen(None)
        self.pen = Cu2QuPen(self.tt, max_err=1.0, reverse_direction=False)
    def poly(self, pts):
        p = self.pen; p.moveTo(pts[0])
        for q in pts[1:]: p.lineTo(q)
        p.closePath()
    def rect(self, x0, y0, x1, y1, cw=True):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]  # clockwise = filled (TrueType)
        self.poly(pts if cw else pts[::-1])
    def circle(self, cx, cy, r, cw=True):
        k = 0.5522847498 * r; p = self.pen
        if cw:
            p.moveTo((cx - r, cy)); p.curveTo((cx - r, cy + k), (cx - k, cy + r), (cx, cy + r))
            p.curveTo((cx + k, cy + r), (cx + r, cy + k), (cx + r, cy)); p.curveTo((cx + r, cy - k), (cx + k, cy - r), (cx, cy - r))
            p.curveTo((cx - k, cy - r), (cx - r, cy - k), (cx - r, cy))
        else:
            p.moveTo((cx - r, cy)); p.curveTo((cx - r, cy - k), (cx - k, cy - r), (cx, cy - r))
            p.curveTo((cx + k, cy - r), (cx + r, cy - k), (cx + r, cy)); p.curveTo((cx + r, cy + k), (cx + k, cy + r), (cx, cy + r))
            p.curveTo((cx - k, cy + r), (cx - r, cy + k), (cx - r, cy))
        p.closePath()
    def stroke_line(self, p0, p1, w, cap_ext=0):
        """filled quad for a straight stroke of width w from p0 to p1."""
        (x0, y0), (x1, y1) = p0, p1
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        x0 -= ux * cap_ext; y0 -= uy * cap_ext; x1 += ux * cap_ext; y1 += uy * cap_ext
        nx, ny = -uy * w / 2, ux * w / 2
        pts = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
        # ensure clockwise
        area = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
        self.poly(pts if area < 0 else pts[::-1])
    def glyph(self):
        g = self.tt.glyph()
        return g
    def parts(self):
        g = self.glyph()
        if g.numberOfContours <= 0: return []
        return [(list(g.coordinates), list(g.flags), list(g.endPtsOfContours))]

def remove_overlaps_glyph(font, glyph):
    """Merge overlapping contours of a simple glyph with skia-pathops (keeps quadratics)."""
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    path = pathops.Path()
    pen = path.getPen()
    glyph.draw(pen, font["glyf"]) if False else None
    tmp = TTGlyphPen(None)
    p = pathops.Path(); ppen = p.getPen()
    # draw glyph contours into pathops path
    coords, flags, ends = glyph.coordinates, glyph.flags, glyph.endPtsOfContours
    from fontTools.pens.pointPen import SegmentToPointPen
    glyph.draw(ppen, font["glyf"])
    p.simplify(fix_winding=True, keep_starting_points=False)
    out = TTGlyphPen(None)
    p.draw(Cu2QuPen(out, max_err=1.0))
    return out.glyph()

# ----------------------------------------------------------------- font editing
UNI_SUBTABLES = ((0, 3), (0, 4), (3, 1), (3, 10))

class FontEdit:
    def __init__(self, path):
        self.path = path
        self.f = TTFont(path)
        self.upm = self.f["head"].unitsPerEm
        self.base_glyphs = list(self.f.getGlyphOrder())
        self.added = []

    def cmap(self): return self.f.getBestCmap()
    def gname(self, cp): return self.cmap().get(cp)
    def adv(self, g): return self.f["hmtx"][g][0]
    def has(self, g): return g in self.f["glyf"].glyphs if hasattr(self.f["glyf"], "glyphs") else g in self.f.getGlyphOrder()

    def unique(self, name):
        order = set(self.f.getGlyphOrder()); n = name; i = 1
        while n in order: n = f"{name}.{i}"; i += 1
        return n

    def add_glyph(self, name, glyph, adv, cps=(), gdef=1, lsb=None):
        f = self.f
        assert name not in f.getGlyphOrder(), name
        order = f.getGlyphOrder() + [name]
        f.setGlyphOrder(order)
        glyf = f["glyf"]; glyf.glyphOrder = order
        glyf[name] = glyph
        glyph.recalcBounds(glyf) if hasattr(glyph, "recalcBounds") else None
        if glyph.isComposite():
            glyph.recalcBounds(glyf)
        x0 = getattr(glyph, "xMin", 0) if glyph.numberOfContours != 0 else 0
        f["hmtx"][name] = (int(round(adv)), x0 if lsb is None else lsb)
        if f["post"].formatType == 2.0:
            pass  # names come from glyph order
        for cp in cps:
            self.map(cp, name)
        if "GDEF" in f and f["GDEF"].table.GlyphClassDef is not None and gdef:
            f["GDEF"].table.GlyphClassDef.classDefs[name] = gdef
        self.added.append(name)
        return name

    def map(self, cp, name):
        for st in self.f["cmap"].tables:
            if (st.platformID, st.platEncID) in UNI_SUBTABLES:
                if st.format == 4 and cp > 0xFFFF: continue
                if st.format in (4, 12, 6, 0) or True:
                    if st.format in (0, 6) : continue
                    st.cmap[cp] = name

    def composite(self, name, comps, adv, cps=(), gdef=1):
        """comps: list of (glyphname, dx, dy) or (glyphname, dx, dy, (a,b,c,d))."""
        g = Glyph(); g.numberOfContours = -1; g.components = []
        for i, c in enumerate(comps):
            gc = GlyphComponent(); gc.glyphName = c[0]; gc.x = int(round(c[1])); gc.y = int(round(c[2]))
            gc.flags = 0x0004 if i == 0 else 0  # ROUND_XY_TO_GRID
            if len(c) > 3 and c[3] != (1, 0, 0, 1):
                a, b, cc, d = c[3]
                gc.transform = [[a, b], [cc, d]]
            g.components.append(gc)
        # USE_MY_METRICS on the first component when advance matches
        if comps and len(comps[0]) == 3 and comps[0][1] == 0 and adv == self.adv(comps[0][0]):
            g.components[0].flags |= 0x0200
        return self.add_glyph(name, g, adv, cps, gdef)

    def simple(self, name, parts, adv, cps=(), gdef=1):
        g = glyph_from_contours(parts) if parts else self.empty()
        return self.add_glyph(name, g, adv, cps, gdef)

    def empty(self):
        g = Glyph(); g.numberOfContours = 0; return g

    def bounds(self, gname):
        g = self.f["glyf"][gname]
        g.recalcBounds(self.f["glyf"])
        if g.numberOfContours == 0: return None
        return g.xMin, g.yMin, g.xMax, g.yMax

    # ------------------------------------------------------------- GSUB merge
    def add_features(self, fea_text, table="GSUB", languagesystems="languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"):
        """Compile fea_text (features only) against the current glyph set into a scratch font,
        then append its lookups/features to this font's existing table, keeping every existing lookup."""
        scratch = TTFont()
        scratch.setGlyphOrder(self.f.getGlyphOrder())
        # feaLib needs a few tables for glyph classes
        scratch["GDEF"] = copy.deepcopy(self.f["GDEF"]) if "GDEF" in self.f else None
        if scratch["GDEF"] is None: del scratch["GDEF"]
        text = languagesystems + fea_text
        fb = FeaBuilder(scratch, io.StringIO(text))
        fb.build(tables=[table])
        new = scratch[table].table
        merge_layout(self.f[table].table, new)

def _langsys_all(tbl):
    out = []
    for sr in tbl.ScriptList.ScriptRecord:
        if sr.Script.DefaultLangSys is not None: out.append(sr.Script.DefaultLangSys)
        for lr in sr.Script.LangSysRecord: out.append(lr.LangSys)
    return out

def _remap_lookup_refs(lookup, off):
    """Shift lookup indices inside contextual / chaining subtables."""
    for st in lookup.SubTable:
        sub = st.ExtSubTable if hasattr(st, "ExtSubTable") else st
        for attr in ("SubstLookupRecord", "PosLookupRecord"):
            for rec in getattr(sub, attr, []) or []:
                rec.LookupListIndex += off
        for setattr_ in ("ChainSubRuleSet", "ChainSubClassSet", "SubRuleSet", "SubClassSet", "ChainPosRuleSet", "ChainPosClassSet", "PosRuleSet", "PosClassSet"):
            for rs in getattr(sub, setattr_, []) or []:
                if rs is None: continue
                for rule in (getattr(rs, "ChainSubRule", None) or getattr(rs, "ChainSubClassRule", None) or getattr(rs, "SubRule", None) or getattr(rs, "SubClassRule", None) or getattr(rs, "ChainPosRule", None) or getattr(rs, "ChainPosClassRule", None) or getattr(rs, "PosRule", None) or getattr(rs, "PosClassRule", None) or []):
                    for attr in ("SubstLookupRecord", "PosLookupRecord"):
                        for rec in getattr(rule, attr, []) or []:
                            rec.LookupListIndex += off

def merge_layout(old, new):
    off = len(old.LookupList.Lookup)
    for lk in new.LookupList.Lookup:
        _remap_lookup_refs(lk, off)
        old.LookupList.Lookup.append(lk)
    old.LookupList.LookupCount = len(old.LookupList.Lookup)
    # features
    newfeats = {}
    for fr in new.FeatureList.FeatureRecord:
        newfeats.setdefault(fr.FeatureTag, set()).update(i + off for i in fr.Feature.LookupListIndex)
    existing_tags = {fr.FeatureTag for fr in old.FeatureList.FeatureRecord}
    langsys = _langsys_all(old)
    for tag, idxs in newfeats.items():
        if tag in existing_tags:
            for fr in old.FeatureList.FeatureRecord:
                if fr.FeatureTag == tag:
                    fr.Feature.LookupListIndex = sorted(set(fr.Feature.LookupListIndex) | idxs)
                    fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
        else:
            fr = ot.FeatureRecord(); fr.FeatureTag = tag; fr.Feature = ot.Feature()
            fr.Feature.FeatureParams = None
            fr.Feature.LookupListIndex = sorted(idxs); fr.Feature.LookupCount = len(idxs)
            old.FeatureList.FeatureRecord.append(fr)
            fi = len(old.FeatureList.FeatureRecord) - 1
            for ls in langsys:
                ls.FeatureIndex.append(fi)
    # sort feature records by tag, remap langsys indices
    recs = old.FeatureList.FeatureRecord
    order = sorted(range(len(recs)), key=lambda i: (recs[i].FeatureTag, i))
    remap = {o: n for n, o in enumerate(order)}
    old.FeatureList.FeatureRecord = [recs[i] for i in order]
    old.FeatureList.FeatureCount = len(recs)
    for ls in langsys:
        ls.FeatureIndex = sorted(remap[i] for i in ls.FeatureIndex)
        ls.FeatureCount = len(ls.FeatureIndex)
        if ls.ReqFeatureIndex != 0xFFFF: ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]

# ----------------------------------------------------------------- kerning inheritance
def _pair_subtables(gpos):
    for lk in gpos.LookupList.Lookup:
        for st in lk.SubTable:
            sub = st.ExtSubTable if lk.LookupType == 9 else st
            if (lk.LookupType == 2) or (lk.LookupType == 9 and st.ExtensionLookupType == 2):
                yield sub

def inherit_kerning(font, new, left_like=None, right_like=None):
    """Make glyph `new` kern like `left_like` when it is the FIRST glyph of a pair
    (i.e. its right side) and like `right_like` when it is the SECOND glyph (its left side)."""
    if "GPOS" not in font: return
    gpos = font["GPOS"].table
    for sub in _pair_subtables(gpos):
        if sub.Format == 1:
            cov = sub.Coverage.glyphs
            if left_like and left_like in cov and new not in cov:
                ps = copy.deepcopy(sub.PairSet[cov.index(left_like)])
                cov.append(new); sub.PairSet.append(ps); sub.PairSetCount = len(sub.PairSet)
            if right_like:
                for ps in sub.PairSet:
                    for r in list(ps.PairValueRecord):
                        if r.SecondGlyph == right_like:
                            nr = copy.deepcopy(r); nr.SecondGlyph = new; ps.PairValueRecord.append(nr)
                    ps.PairValueRecord.sort(key=lambda r: font.getGlyphID(r.SecondGlyph))
                    ps.PairValueCount = len(ps.PairValueRecord)
        elif sub.Format == 2:
            cov = sub.Coverage.glyphs
            if left_like and left_like in cov and new not in cov:
                cov.append(new)
                c1 = sub.ClassDef1.classDefs.get(left_like, 0)
                if c1: sub.ClassDef1.classDefs[new] = c1
            if right_like:
                c2 = sub.ClassDef2.classDefs.get(right_like, 0)
                if c2: sub.ClassDef2.classDefs[new] = c2

def sort_coverages(font):
    """Keep every Coverage sorted by glyph ID (needed after appending)."""
    pass

# ----------------------------------------------------------------- naming
def set_names(font, family, style, ps_family, version, copyright_extra, designer, manufacturer, url,
              license_desc, license_url, typo_family=None, typo_style=None, trademark=None):
    nm = font["name"]
    old_copy = nm.getDebugName(0)
    keep = {}
    nm.names = []
    full = family if style == "Regular" else f"{family} {style}"
    ps = f"{ps_family}-{style.replace(' ', '')}"
    rec = {
        0: f"{old_copy}. {copyright_extra}",
        1: family, 2: style,
        3: f"{version};NONE;{ps}",
        4: full, 5: f"Version {version}", 6: ps,
        8: manufacturer, 9: designer, 11: url, 13: license_desc, 14: license_url,
    }
    if typo_family: rec[16] = typo_family
    if typo_style: rec[17] = typo_style
    for nid, s in rec.items():
        nm.setName(s, nid, 3, 1, 0x409)

# ----------------------------------------------------------------- measuring
from fontTools.pens.basePen import BasePen
class _SegPen(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.segs = []; self.cur = None; self.start = None
    def _moveTo(self, p): self.cur = self.start = p
    def _lineTo(self, p): self.segs.append((*self.cur, *p)); self.cur = p
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur; N = 16
        for i in range(1, N + 1):
            t = i / N; mt = 1 - t
            x = mt**3*p0[0] + 3*mt*mt*t*p1[0] + 3*mt*t*t*p2[0] + t**3*p3[0]
            y = mt**3*p0[1] + 3*mt*mt*t*p1[1] + 3*mt*t*t*p2[1] + t**3*p3[1]
            self._lineTo((x, y))
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur; N = 16
        for i in range(1, N + 1):
            t = i / N; mt = 1 - t
            self._lineTo((mt*mt*p0[0] + 2*mt*t*p1[0] + t*t*p2[0], mt*mt*p0[1] + 2*mt*t*p1[1] + t*t*p2[1]))
    def _closePath(self):
        if self.cur != self.start: self._lineTo(self.start)
    _endPath = _closePath

def segs(font, gname):
    gs = font.getGlyphSet(); p = _SegPen(gs); gs[gname].draw(p); return p.segs
def xs_at(font, gname, y):
    out = []
    for x0, y0, x1, y1 in segs(font, gname):
        if (y0 <= y < y1) or (y1 <= y < y0):
            out.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return sorted(out)
def ys_at(font, gname, x):
    out = []
    for x0, y0, x1, y1 in segs(font, gname):
        if (x0 <= x < x1) or (x1 <= x < x0):
            out.append(y0 + (x - x0) * (y1 - y0) / (x1 - x0))
    return sorted(out)

# ----------------------------------------------------------------- pathops drawing
import pathops
class PDraw:
    """Draw with cubic/line primitives into a skia path; union everything; emit TrueType glyph parts."""
    def __init__(self): self.paths = []
    def _new(self):
        p = pathops.Path(); self.paths.append(p); return p.getPen()
    def poly(self, pts):
        pen = self._new(); pen.moveTo(pts[0])
        for q in pts[1:]: pen.lineTo(q)
        pen.closePath()
    def rect(self, x0, y0, x1, y1): self.poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])
    def circle(self, cx, cy, r):
        k = 0.5522847498 * r; p = self._new()
        p.moveTo((cx - r, cy)); p.curveTo((cx - r, cy + k), (cx - k, cy + r), (cx, cy + r))
        p.curveTo((cx + k, cy + r), (cx + r, cy + k), (cx + r, cy)); p.curveTo((cx + r, cy - k), (cx + k, cy - r), (cx, cy - r))
        p.curveTo((cx - k, cy - r), (cx - r, cy - k), (cx - r, cy)); p.closePath()
    def line(self, p0, p1, w, ext=0):
        (x0, y0), (x1, y1) = p0, p1
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        x0 -= ux * ext; y0 -= uy * ext; x1 += ux * ext; y1 += uy * ext
        nx, ny = -uy * w / 2, ux * w / 2
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    def parts_in(self, parts):
        """add existing TrueType contours (coords, flags, endpts); each part's contours go into ONE
        path so counters (holes) stay holes"""
        from fontTools.pens.pointPen import PointToSegmentPen
        for coords, flags, ends in parts:
            pen = self._new(); pp = PointToSegmentPen(pen); start = 0
            for e in ends:
                pts = coords[start:e + 1]; fl = flags[start:e + 1]; start = e + 1
                pp.beginPath()
                for (x, y), f in zip(pts, fl):
                    pp.addPoint((x, y), segmentType="qcurve" if f & 1 else None)
                pp.endPath()
    def result(self, subtract=()):
        """union of all shapes, minus union of `subtract` PDraws; returns glyph parts list"""
        acc = pathops.Path()
        for p in self.paths:
            acc = pathops.op(acc, p, pathops.PathOp.UNION, fix_winding=True)
        for s in subtract:
            for p in s.paths:
                acc = pathops.op(acc, p, pathops.PathOp.DIFFERENCE, fix_winding=True)
        acc.simplify(fix_winding=True)
        tt = TTGlyphPen(None)
        acc.draw(Cu2QuPen(tt, max_err=0.8, reverse_direction=True))
        g = tt.glyph()
        if g.numberOfContours <= 0: return []
        return [(list(g.coordinates), list(g.flags), list(g.endPtsOfContours))]

def signed_area_parts(parts):
    tot = 0
    for coords, flags, ends in parts:
        s = 0
        for e in ends:
            pts = coords[s:e + 1]; s = e + 1
            tot += sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return tot / 2
