"""Vietnamese, Pinyin and other accented letters for Calcium (built on Caladea).
All new letters are composites of Caladea's own letters and marks, placed with Caladea's own
mark anchors, so the base glyphs are untouched."""
import math, unicodedata
import ttkit

TOP = {0x0300: "gravecomb", 0x0301: "acutecomb", 0x0302: "uni0302", 0x0303: "tildecomb", 0x0304: "uni0304",
       0x0306: "uni0306", 0x0308: "uni0308", 0x030C: "uni030C", 0x0309: "uni0309"}
FIRST = (0x0302, 0x0306, 0x0308)      # marks that sit on the letter when two are stacked

class Marks:
    def __init__(self, fe, path):
        self.fe = fe; self.f = fe.f; self.path = path
        self.slant = math.tan(math.radians(-self.f["post"].italicAngle))
        gpos = self.f["GPOS"].table
        st = gpos.LookupList.Lookup[3].SubTable[0]
        self.mark_anchor = {}
        for i, m in enumerate(st.MarkCoverage.glyphs):
            r = st.MarkArray.MarkRecord[i]; self.mark_anchor[m] = (r.Class, r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate)
        self.base_anchor = {}
        for i, b in enumerate(st.BaseCoverage.glyphs):
            br = st.BaseArray.BaseRecord[i]
            self.base_anchor[b] = [(a.XCoordinate, a.YCoordinate) if a else None for a in br.BaseAnchor]
        self.cm = self.f.getBestCmap(); self.hook_weight = 0.55

    def bounds(self, g): return self.fe.bounds(g)

    # ---------------------------------------------------------------- new marks
    def make_marks(self):
        fe, f = self.fe, self.f
        s = self.slant
        # dot below: Caladea's dot accent, moved under the baseline
        dot = "dotaccent"; db = self.bounds(dot)
        dy = -48 - db[3]
        dx = -(db[0] + db[2]) / 2 - s * ((db[1] + db[3]) / 2 + dy) - (db[2] - db[0]) / 2   # centre on x=-(w/2) at y=0
        fe.composite("dotbelowcomb", [(dot, dx, dy)], 0, [0x0323], gdef=3)
        b = self.bounds("dotbelowcomb"); cy = (b[1] + b[3]) / 2
        self.mark_anchor["dotbelowcomb"] = (9, (b[0] + b[2]) / 2 - cy * s, 0)
        self.dot_depth = b[1]
        # hook above: the curl of Caladea's question mark, scaled down and thickened back to text weight
        ac = self.bounds("acutecomb")
        coords, flags, ends = ttkit.contours_of(f, "question")
        n0 = ends[0] + 1
        hb = (min(c[0] for c in coords[:n0]), min(c[1] for c in coords[:n0]), max(c[0] for c in coords[:n0]), max(c[1] for c in coords[:n0]))
        k = (ac[3] - ac[1]) * 1.05 / (hb[3] - hb[1])
        ymid = hb[1] + (hb[3] - hb[1]) * 0.78
        qx = ttkit.xs_at(f, "question", ymid)
        q_w = min(qx[i + 1] - qx[i] for i in range(0, len(qx) - 1, 2))
        stem = ttkit.xs_at(f, "l", 300); l_w = stem[1] - stem[0]
        want = max(q_w * k, l_w * self.hook_weight)
        emb = max(0.0, want - q_w * k)
        pts, fl, ep = ttkit.ft_contours(self.path, "question", f, matrix=(k, 0, 0, k), embolden=(emb, emb))
        starts = [0] + [e + 1 for e in ep[:-1]]
        best = max(range(len(ep)), key=lambda i: max(y for x, y in pts[starts[i]:ep[i] + 1]) - min(y for x, y in pts[starts[i]:ep[i] + 1]))
        pts, fl = pts[starts[best]:ep[best] + 1], fl[starts[best]:ep[best] + 1]; m = len(pts)
        xs = [x for x, y in pts]; ys = [y for x, y in pts]
        dx = -max(xs); dy = ac[1] - min(ys)
        part = ([(x + dx, y + dy) for x, y in pts], fl, [m - 1])
        fe.simple("hookabovecomb", [part], 0, [0x0309], gdef=3)
        b = self.bounds("hookabovecomb")
        low = [x for (x, y) in part[0] if y < b[1] + 15]
        sx = (min(low) + max(low)) / 2
        self.mark_anchor["hookabovecomb"] = (1, sx - (b[1] - 467) * self.slant, 467)
        acc = self.bounds("acutecomb.case"); up = acc[1] - ac[1]
        fe.composite("hookabovecomb.case", [("hookabovecomb", up * self.slant, up)], 0, [], gdef=3)
        self.mark_anchor["hookabovecomb.case"] = (1, self.mark_anchor["hookabovecomb"][1] + 200 * self.slant, 667)
        self.make_horn()

    def make_horn(self):
        fe, f = self.fe, self.f
        cb = self.bounds("comma")
        k = 1.0
        parts = ttkit.transform_parts([ttkit.contours_of(f, "comma")], (k, 0, 0, k), (0, 0))
        d = ttkit.PDraw(); d.parts_in(parts); parts = d.result()
        xs = [x for p in parts for x, y in p[0]]; ys = [y for p in parts for x, y in p[0]]
        # origin = lower-left end of the tail
        parts = ttkit.transform_parts(parts, (1, 0, 0, 1), (-min(xs), -min(ys)))
        fe.simple("horncomb", parts, 0, [0x031B], gdef=3)
        self.horn_size = (max(xs) - min(xs), max(ys) - min(ys))
        self.horn_case_k = 1.28
        fe.composite("horncomb.case", [("horncomb", 0, 0, (self.horn_case_k, 0, 0, self.horn_case_k))], 0, [], gdef=3)

    # ---------------------------------------------------------------- anchors
    def top_anchor(self, base):
        a = self.base_anchor.get(base)
        if a and a[1]: return a[1]
        b = self.bounds(base); h = 667 if base[:1].isupper() else 467
        return ((b[0] + b[2]) / 2 + (h - (b[1] + b[3]) / 2) * self.slant, h)

    def bottom_anchor(self, base):
        tx, ty = self.top_anchor(base)
        return (tx - ty * self.slant, 0)

    def horn_pos(self, base):
        """offset for the horn (lower-left end of its tail) on o/u/O/U"""
        b = self.bounds(base); f = self.f
        cap = base[:1].isupper(); hk = self.horn_case_k if cap else 1.0
        hw, hh = self.horn_size[0] * hk, self.horn_size[1] * hk
        if base in ("o", "O"):
            y = b[3] - (b[3] - b[1]) * 0.20
            xs = ttkit.xs_at(f, base, y); x = xs[-1] - (xs[-1] - xs[-2]) * 0.60
            return (x, y - hh * 0.08)
        y = b[3] - (b[3] - b[1]) * 0.14
        xs = ttkit.xs_at(f, base, y); x = xs[-1] - (xs[-1] - xs[-2]) * 0.55
        return (x, y - hh * 0.10)

    # ---------------------------------------------------------------- composer
    def mark_for(self, cp, cap):
        n = TOP[cp]
        if n == "uni0309": n = "hookabovecomb"
        return n + ".case" if cap else n

    def place_top(self, base_anchor, mark):
        cls, mx, my = self.mark_anchor[mark]
        return (base_anchor[0] - mx, base_anchor[1] - my)

    def compose(self, ch, name):
        nfd = unicodedata.normalize("NFD", ch)
        base_ch, marks = nfd[0], [ord(m) for m in nfd[1:]]
        cap = base_ch.isupper()
        horn = 0x031B in marks; below = 0x0323 in marks; ced = 0x0327 in marks; comma_b = 0x0326 in marks
        if ced and base_ch in "lLkKnNgGrR":   # Latvian: the cedilla is drawn as a comma below
            ced, comma_b = False, True
        tops = [m for m in marks if m in TOP]
        base = self.cm[ord(base_ch)]
        if base_ch in "ij" and tops: base = "dotlessi" if base_ch == "i" else "uni0237"
        comps = [(base, 0, 0)]
        adv = self.fe.adv(base)
        ta = self.top_anchor(base)
        if horn:
            hx, hy = self.horn_pos(base)
            hk = self.horn_case_k if cap else 1.0
            comps.append(("horncomb.case" if cap else "horncomb", hx, hy))
            hb = (hx, hy, hx + self.horn_size[0] * hk, hy + self.horn_size[1] * hk)
            adv = max(adv, round(hb[2] + 25))
        if below:
            bx, by = self.bottom_anchor(base)
            if base_ch in "yY":
                bx = (self.bounds(base)[0] + self.bounds(base)[2]) / 2 + (0.18 * adv if base_ch == "y" else 0)
            cls, mx, my = self.mark_anchor["dotbelowcomb"]
            comps.append(("dotbelowcomb", bx - mx, by - my))
        if ced or comma_b:
            m = "uni0327" if ced else ("uni0326" if "uni0326" in self.mark_anchor else "uniF6C3")
            cls, mx, my = self.mark_anchor[m]
            a = self.base_anchor.get(base)
            pos = a[cls] if a and a[cls] else self.bottom_anchor(base)
            comps.append((m, pos[0] - mx, pos[1] - my))
        if len(tops) == 1:
            m = self.mark_for(tops[0], cap); dx, dy = self.place_top(ta, m)
            comps.append((m, dx, dy))
        elif len(tops) == 2:
            first, second = tops
            m1 = self.mark_for(first, cap); dx1, dy1 = self.place_top(ta, m1)
            comps.append((m1, dx1, dy1))
            b1 = self.bounds(m1); b1 = (b1[0] + dx1, b1[1] + dy1, b1[2] + dx1, b1[3] + dy1)
            m2 = self.mark_for(second, cap); b2 = self.bounds(m2)
            w1 = b1[2] - b1[0]; h1 = b1[3] - b1[1]
            if first == 0x0302 and second in (0x0301, 0x0300, 0x0309):
                # Vietnamese: tone mark to the upper right of the circumflex
                raise_ = h1 * (0.42 if second != 0x0309 else 0.30)
                y = b1[1] + raise_ - b2[1]
                x = b1[2] - w1 * (0.20 if second == 0x0300 else 0.06) - b2[0] + raise_ * self.slant
                if second == 0x0309: x -= w1 * 0.02
                comps.append((m2, x, y))
            else:
                gap = 28 if not cap else 22
                y = b1[3] + gap - b2[1]
                c1 = (b1[0] + b1[2]) / 2 + ((b1[3] + gap + (b2[3] - b2[1]) / 2) - (b1[1] + b1[3]) / 2) * self.slant
                x = c1 - (b2[0] + b2[2]) / 2
                comps.append((m2, x, y))
        return self.fe.composite(name, comps, adv, [ord(ch)])

def target_chars():
    viet = [chr(c) for c in range(0x1EA0, 0x1EFA)] + ["Ơ", "ơ", "Ư", "ư"]
    pinyin = list("ǍǎǏǐǑǒǓǔǕǖǗǘǙǚǛǜ")
    other = list("ŢţļțȘș")   # l, t and s with comma below are missing in Caladea Italic and Bold Italic
    return viet + pinyin + other
