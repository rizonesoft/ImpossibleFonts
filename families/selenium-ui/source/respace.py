"""1.100: width matching for Selenium UI.

Gives every character that Selenium UI shares with Segoe UI the advance width that Segoe UI gives it,
in each of the ten styles, without copying anything else from Segoe UI. The target widths are read by
measure_targets.py from the user's own Segoe UI files (only cmap + hmtx); they are not stored in this
repository and the Segoe UI files are never part of a release.

Called from prep.py after all glyphs are built and the italics are slanted, and before kerning is
generated, so kerning and the collision guard work on the new spacing.

How a glyph is fitted to its target width:
  * width grows: the extra space goes to the two sidebearings in proportion to their size;
  * width shrinks: space is taken from the sidebearings, each keeping at least 60% of its size (and
    at least 30 units); only what is left is taken by narrowing the letter itself. Vertical stems keep
    their full width and only the parts between and beside them get narrower, so the letter keeps its
    weight (a plain horizontal condense where a glyph has no clear stems). Arrows left/right, triangles
    and circles scale evenly in both directions instead, and may keep as little as 30% of their
    sidebearings (40 units minimum); ↑ and ↓ narrow like letters, so they keep their height.
    Spacing accents (category Sk/Lm) are simply re-centred; they never change shape.
  * composites keep their components where they are relative to each other; marks that sat exactly
    on an anchor are put back on the (moved) anchor. ľ Ľ ď ť move their apostrophe-caron closer to
    the stem when Segoe UI is narrower there.
  * italics are measured and narrowed in upright (de-slanted) space, so the slant is untouched.
  * a glyph that has to be decomposed in one master is decomposed in all of them, and the in-between
    masters (Semilight, Semibold) are interpolated point by point, so the masters stay compatible.
Combining marks keep zero width (Segoe UI's static fonts give U+0300, U+0301 and in the italics
U+0327, U+0328 a spacing width; copying that would break accented text). Characters Segoe UI does
not have keep Selenium UI's own widths.
"""
import json, os, unicodedata
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.misc.transform import Transform

SYMBOLS = {"arrowright", "arrowleft", "arrowboth", "triagup", "triagrt",
           "triagdn", "triaglf", "blackcircle", "whitecircle", "uni25E6", "checkmark", "ballotx"}
CARON_ALT = {"lcaron", "Lcaron", "dcaron", "tcaron"}
LETTER_FLOOR, LETTER_MIN = 0.6, 30
SYMBOL_FLOOR, SYMBOL_MIN = 0.3, 40
CARON_GAP = 30          # least gap between stem and apostrophe-caron (de-slanted)

def style_name(master, italic):
    if not italic: return master
    return "Italic" if master == "Regular" else master + "Italic"

def load_targets(tdir, master, italic):
    p = os.path.join(tdir, f"segoe_{style_name(master, italic)}.json")
    d = json.load(open(p))
    return {int(k): v for k, v in d["widths"].items()}

def interpolate_master(F, a, b, t, name):
    """New master between F[a] and F[b] (t=0 -> a). Outlines are exactly what fontmake would
    interpolate, so the shapes of the intermediate weights do not change."""
    import copy, fontMath, ufoLib2
    A, B = F[a], F[b]
    N = ufoLib2.Font()
    N.info = copy.deepcopy(A.info)
    mi = fontMath.MathInfo(A.info) + (fontMath.MathInfo(B.info) - fontMath.MathInfo(A.info)) * t
    mi.extractInfo(N.info)
    N.info.styleName = name
    N.features.text = A.features.text
    N.lib.update(copy.deepcopy(dict(A.lib)))
    lerp = lambda u, v: u + (v - u) * t
    for g in A:
        h = B[g.name]
        ng = N.newGlyph(g.name)
        ng.unicodes = list(g.unicodes)
        ng.width = round(lerp(g.width, h.width))
        ng.lib.update(copy.deepcopy(dict(g.lib)))       # keeps export flags and the like
        # point by point, keeping A's point types, so the new master stays compatible with the others
        assert len(g.contours) == len(h.contours), g.name
        pp = ng.getPointPen()
        for ca, cb in zip(g.contours, h.contours):
            assert len(ca.points) == len(cb.points), g.name
            pp.beginPath()
            for p, q in zip(ca.points, cb.points):
                pp.addPoint((round(lerp(p.x, q.x)), round(lerp(p.y, q.y))), segmentType=p.type, smooth=p.smooth)
            pp.endPath()
        assert [c.baseGlyph for c in g.components] == [c.baseGlyph for c in h.components], g.name
        for ca, cb in zip(g.components, h.components):
            ta, tb = ca.transformation, cb.transformation
            tt = [lerp(x, y) for x, y in zip(ta, tb)]
            pp.addComponent(ca.baseGlyph, Transform(tt[0], tt[1], tt[2], tt[3], round(tt[4]), round(tt[5])))
        hb = {an.name: an for an in h.anchors}
        for an in g.anchors:
            bn = hb.get(an.name, an)
            ng.appendAnchor({"name": an.name, "x": round(lerp(an.x, bn.x)), "y": round(lerp(an.y, bn.y))})
    for k, v in A.groups.items(): N.groups[k] = list(v)
    return N

class Fitter:
    def __init__(self, f, targets, italic, tan, c, log):
        self.f, self.T, self.italic, self.tan, self.c, self.log = f, targets, italic, tan, c, log
        self.desl = Transform(1, 0, -tan, 1, c * tan, 0) if italic else Transform()

    # de-slanted bounds of the full (decomposed) outline
    def bounds(self, name, extra=None):
        bp = BoundsPen(self.f)
        g = self.f[name]
        g.draw(TransformPen(bp, self.desl))
        return bp.bounds

    def map_x(self, x, y, s, cx, dx, sy=1.0, cy=0.0):
        """apply condense/scale about (cx, cy) in de-slanted space plus shift dx; returns slanted point"""
        if self.italic: xd = x - (y - self.c) * self.tan
        else: xd = x
        y2 = cy + sy * (y - cy)
        xd2 = cx + s * (xd - cx) + dx
        return (xd2 + (y2 - self.c) * self.tan if self.italic else xd2), y2

    def run(self):
        f, T = self.f, self.T
        old_w = {g.name: g.width for g in f}
        old_anchor = {g.name: {a.name: (a.x, a.y) for a in g.anchors} for g in f}
        old_comp = {g.name: [(c.baseGlyph, tuple(c.transformation)) for c in g.components] for g in f}
        cmap = {u: g.name for g in f for u in g.unicodes}
        target = {}
        for g in f:
            if not g.unicodes: continue
            u = g.unicodes[0]
            if unicodedata.category(chr(u)) in ("Mn", "Me"): continue
            ws = {T[v] for v in g.unicodes if v in T}
            if not ws: continue
            if len(ws) > 1: self.log.append(f"conflict {g.name} {sorted(ws)}")
            target[g.name] = T[u] if u in T else sorted(ws)[0]
        for g in f:     # same-width variants follow their base
            if g.name in target or "." not in g.name: continue
            base = g.name.split(".")[0]
            sfx = g.name[len(base):]
            # heavy alternates (swapped in from weight 500) always take the base's width; case forms do when they had it
            if base in target and (".BRACKET" in sfx or (sfx.startswith(".case") and old_w[g.name] == old_w[base])):
                target[g.name] = target[base]
        self.target = target
        self.shift = {}      # name -> horizontal shift of the glyph's centre (what composites compensate)
        done = set()
        order = []
        def visit(n):
            if n in done: return
            done.add(n)
            for c in f[n].components: visit(c.baseGlyph)
            order.append(n)
        for g in f: visit(g.name)
        stats = {"shifted": 0, "condensed": 0, "scaled": 0, "caron": 0, "decomposed": 0}
        self.stats = stats
        self.decomposed = set()
        for n in order:
            g = f[n]
            if g.components: self.fit_composite(g, old_w, old_anchor, old_comp)
            else: self.fit_simple(g, old_w[n])
        # marks put back on their anchors where they sat exactly on one before
        for n in order:
            g = f[n]
            if len(g.components) < 2: continue
            base = g.components[0].baseGlyph
            ob = old_anchor.get(base, {})
            for i, c in enumerate(g.components[1:], 1):
                mk = old_anchor.get(c.baseGlyph, {})
                o0 = old_comp[n][0][1]; oc = old_comp[n][i][1]
                for an, (mx, my) in mk.items():
                    if not an.startswith("_") or an[1:] not in ob: continue
                    bx, by = ob[an[1:]]
                    if abs(o0[4] + bx - mx - oc[4]) <= 2 and abs(o0[5] + by - my - oc[5]) <= 2:
                        nb = {a.name: (a.x, a.y) for a in f[base].anchors}[an[1:]]
                        nm = {a.name: (a.x, a.y) for a in f[c.baseGlyph].anchors}[an]
                        t0 = g.components[0].transformation
                        tt = c.transformation
                        c.transformation = Transform(tt[0], tt[1], tt[2], tt[3],
                                                     round(t0[4] + nb[0] - nm[0]), round(t0[5] + nb[1] - nm[1]))
                    break
        return stats

    def plan(self, l, r, delta, kind):
        """return (dl, s_needed) : dl = change of the left sidebearing; rem = ink to remove"""
        if delta >= 0 or kind == "accent":
            if kind == "accent" or l <= 0 or r <= 0: share = 0.5
            else: share = l / (l + r)
            return delta * share, 0.0
        need = -delta
        fl, mn = (SYMBOL_FLOOR, SYMBOL_MIN) if kind == "symbol" else (LETTER_FLOOR, LETTER_MIN)
        rl = max(0.0, l - max(fl * l, mn)) if l > mn else 0.0
        rr = max(0.0, r - max(fl * r, mn)) if r > mn else 0.0
        if need <= rl + rr:
            return -need * (rl / (rl + rr)), 0.0
        return -rl, need - rl - rr

    def kind(self, g):
        if g.name in SYMBOLS: return "symbol"
        if g.unicodes and unicodedata.category(chr(g.unicodes[0])) in ("Sk", "Lm") and g.unicodes[0] > 0x7F:
            return "accent"
        return "letter"

    def stem_map(self, g, b, rem):
        r = self._stem_map(g, b, rem, self.italic)
        if r is None and self.italic:
            # some symbols stay upright in the obliques: look for upright stems too
            bp = BoundsPen(self.f); g.draw(bp)
            r = self._stem_map(g, bp.bounds, rem, False)
            if r: return r[0], r[1], True
        return (r[0], r[1], False) if r else None

    def _stem_map(self, g, b, rem, italic):
        """Narrow a glyph by `rem` units while keeping its vertical stems at full width: only the parts
        between and beside the stems get narrower. Returns (F, k) with F(x) = new distance from the left
        edge of the ink, in de-slanted space, or None when the glyph has no clear vertical stems."""
        desl = (lambda x, y: x - (y - self.c) * self.tan) if italic else (lambda x, y: x)
        bb = BoundsPen(self.f); g.draw(bb)
        if not bb.bounds: return None
        H = bb.bounds[3] - bb.bounds[1]
        segs = []
        for ct in g.contours:
            pts = ct.points; n = len(pts)
            for i in range(n):
                p, q = pts[i - 1], pts[i]
                if p.type is None or q.type not in ("line",): continue
                x1, x2 = desl(p.x, p.y), desl(q.x, q.y)
                dy = q.y - p.y
                if abs(dy) >= 0.3 * H and abs(x2 - x1) <= max(8, 0.05 * abs(dy)):
                    segs.append(((x1 + x2) / 2, min(p.y, q.y), max(p.y, q.y), 1 if dy > 0 else -1))
        ink = b[2] - b[0]
        iv = []
        for i, (xa, ya0, ya1, da) in enumerate(segs):
            best = None
            for j, (xb, yb0, yb1, db) in enumerate(segs):
                if j == i or db == da or xb <= xa: continue
                if min(ya1, yb1) - max(ya0, yb0) < 0.3 * H: continue
                if xb - xa > 0.45 * ink: continue
                if best is None or xb < best: best = xb
            if best is not None: iv.append((xa, best))
        if not iv: return None
        iv.sort(); merged = [list(iv[0])]
        for a_, b_ in iv[1:]:
            if a_ <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b_)
            else: merged.append([a_, b_])
        P = sum(b_ - a_ for a_, b_ in merged)
        if P >= ink - 1: return None
        k = (ink - rem - P) / (ink - P)
        if k < 0.45: return None
        x0 = b[0]
        brk = [(max(a_, x0), min(b_, b[2])) for a_, b_ in merged]
        def F(x):
            # rate 1 inside stems, k elsewhere; extends linearly beyond the ink (control points)
            if x <= x0: return k * (x - x0)
            out, cur = 0.0, x0
            for a_, b_ in brk:
                if x <= a_: return out + k * (x - cur)
                out += k * (a_ - cur); cur = a_
                if x <= b_: return out + (x - cur)
                out += b_ - cur; cur = b_
            return out + k * (x - cur)
        return F, k

    def fit_simple(self, g, W):
        n = g.name
        if n not in self.target:
            self.shift[n] = 0.0; return
        Tw = self.target[n]
        if Tw == W:
            self.shift[n] = 0.0; return
        b = self.bounds(n)
        if b is None:
            g.width = Tw; self.shift[n] = 0.0; return
        l, r = b[0], W - b[2]
        kind = self.kind(g)
        dl, rem = self.plan(l, r, Tw - W, kind)
        ink = b[2] - b[0]; cx = (b[0] + b[2]) / 2; cy = 0.0
        s = sy = 1.0
        fx = None
        if rem > 0:
            s = (ink - rem) / ink
            if kind == "symbol":
                sy = s; bb = BoundsPen(self.f); g.draw(bb); cy = (bb.bounds[1] + bb.bounds[3]) / 2
                self.stats["scaled"] += 1
                self.log.append(f"scale {n} {s:.3f}")
            else:
                fx = self.stem_map(g, b, rem)
                self.stats["condensed"] += 1
                self.log.append(f"condense {n} {s:.3f}" + (f" (stems kept, rest {fx[1]:.3f})" if fx else ""))
        x0 = l + dl          # new left edge of the ink
        slanted = self.italic
        if fx:
            F = fx[0]
            if fx[2]:
                # upright glyph in an oblique: map in its own space, keeping the de-slanted left edge where planned
                slanted = False
                bp = BoundsPen(self.f); g.draw(bp); ub = bp.bounds
                x0u = ub[0] + (x0 - b[0])
                mp = lambda xd: x0u + F(xd)
            else:
                mp = lambda xd: x0 + F(xd)
        else:
            mp = lambda xd: x0 + s * (xd - b[0])
        def tr(x, y):
            xd = x - (y - self.c) * self.tan if slanted else x
            y2 = cy + sy * (y - cy)
            xd2 = mp(xd)
            return (xd2 + (y2 - self.c) * self.tan if slanted else xd2), y2
        for ct in g.contours:
            for p in ct.points:
                x, y = tr(p.x, p.y); p.x, p.y = round(x), round(y)
        for a in g.anchors:
            x, y = tr(a.x, a.y); a.x, a.y = round(x), round(y)
        dx = mp(cx) - cx
        g.width = Tw
        self.shift[n] = dx    # the centre cx maps to cx + dx
        self.stats["shifted"] += 1

    def fit_composite(self, g, old_w, old_anchor, old_comp):
        n = g.name; W = old_w[n]
        # 1) undo the bases' own shifts so the composite looks as before
        for c in g.components:
            tt = c.transformation
            c.transformation = Transform(tt[0], tt[1], tt[2], tt[3], round(tt[4] - self.shift.get(c.baseGlyph, 0.0)), tt[5])
        if n not in self.target or self.target[n] == W:
            self.shift[n] = 0.0
            return
        Tw = self.target[n]
        b = self.bounds(n)
        if b is None:
            g.width = Tw; self.shift[n] = 0.0; return
        l, r = b[0], W - b[2]
        delta = Tw - W
        kind = self.kind(g)
        dl, rem = self.plan(l, r, delta, kind)
        if rem > 0 and n in CARON_ALT:
            # move the apostrophe-caron towards the stem first
            base, car = g.components[0], g.components[1]
            bb = BoundsPen(self.f); self.f[base.baseGlyph].draw(TransformPen(bb, self.desl))
            stem_r = bb.bounds[2] + base.transformation[4]
            cb = BoundsPen(self.f); self.f[car.baseGlyph].draw(TransformPen(cb, self.desl))
            car_l = cb.bounds[0] + car.transformation[4]
            room = max(0.0, car_l - stem_r - CARON_GAP)
            mv = min(room, rem)
            tt = car.transformation
            car.transformation = Transform(tt[0], tt[1], tt[2], tt[3], round(tt[4] - mv), tt[5])
            self.stats["caron"] += 1
            self.log.append(f"caron {n} moved {mv:.0f}, rsb takes {rem - mv:.0f}")
            b = self.bounds(n); r = W - b[2]
            dl, rem = self.plan(l, r, delta, kind)
            if rem > 0:      # what is still missing comes off the right side (the caron may overhang)
                rem = 0.0
        if rem > 0:
            # decompose and narrow like a simple glyph
            rp = DecomposingRecordingPen(self.f); g.draw(rp)
            g.clearContours(); g.clearComponents()
            rp.replay(g.getPen())
            self.stats["decomposed"] += 1
            self.decomposed.add(n)
            self.fit_simple(g, W)
            return
        dx = dl
        for ct in g.contours:
            for p in ct.points: p.x = round(p.x + dx)
        for c in g.components:
            tt = c.transformation
            c.transformation = Transform(tt[0], tt[1], tt[2], tt[3], round(tt[4] + dx), tt[5])
        for a in g.anchors: a.x = round(a.x + dx)
        g.width = Tw
        self.shift[n] = dx
        self.stats["shifted"] += 1

def decompose(f, names):
    for n in names:
        g = f[n]
        if not g.components: continue
        rp = DecomposingRecordingPen(f); g.draw(rp)
        g.clearContours(); g.clearComponents()
        rp.replay(g.getPen())

def respace(F, masters, tdir, italic, tan):
    import copy
    # A glyph that has to be narrowed in one master is decomposed in every master, so the
    # masters stay compatible. A dry run finds them; glyphs whose structure already differs
    # between masters (some are components in one weight, outlines in another) go with them.
    def struct(g): return ([c.baseGlyph for c in g.components], len(g.contours))
    need = set()
    ref = F[masters[0]]
    for n in ref.keys():
        if len({repr(struct(F[m][n])) for m in masters}) > 1: need.add(n)
    while True:
        found = set()
        for m in masters:
            trial = copy.deepcopy(F[m])
            decompose(trial, need)
            fi = Fitter(trial, load_targets(tdir, m, italic), italic, tan, F[m].info.xHeight / 2, [])
            fi.run()
            found |= fi.decomposed
        if found <= need: break
        need |= found
    print(f"decomposed in all masters: {len(need)}")
    for m in masters: decompose(F[m], need)
    report = {}
    for m in masters:
        log = []
        c = F[m].info.xHeight / 2       # the obliques are slanted about half the x-height
        T = load_targets(tdir, m, italic)
        st = Fitter(F[m], T, italic, tan, c, log).run()
        report[m] = (st, log)
        print(f"respace {style_name(m, italic)}: {st}")
        for line in log: print("   ", line)
    return report

def check(F, masters, tdir, italic):
    bad = []
    for m in masters:
        T = load_targets(tdir, m, italic)
        for g in F[m]:
            for u in g.unicodes:
                if u in T and unicodedata.category(chr(u)) not in ("Mn", "Me") and g.width != T[u]:
                    bad.append((style_name(m, italic), g.name, g.width, T[u]))
    return bad
