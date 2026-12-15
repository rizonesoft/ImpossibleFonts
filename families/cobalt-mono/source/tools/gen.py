"""Procedural generators for terminal glyphs, driven by Unicode character names.

Each generator takes a metrics context `m` (dict) and returns (contours, needs_boolean).
Contours in font units. Geometry is fixed to the character cell so that glyphs tile
with no gaps from cell to cell and row to row.

m keys: W (advance), B (cell bottom), T (cell top), cx, cy (cell centre),
        lt (light line), hv (heavy line), dg (gap between double lines), ov (overlap past
        cell edge for lines), st (icon stroke), capH, xH
"""
import math
import unicodedata as ud
from kit import rect, poly, ellipse, ring, arcband, sector, stroke, op, union

# ---------------------------------------------------------------- box drawing
W_LIGHT, W_HEAVY, W_DOUBLE = "L", "H", "D"
_DIRS = {"UP": "u", "DOWN": "d", "LEFT": "l", "RIGHT": "r",
         "HORIZONTAL": "lr", "VERTICAL": "ud"}
_WEIGHT = {"LIGHT": "L", "HEAVY": "H", "DOUBLE": "D", "SINGLE": "L"}


def box_arms(name):
    """Parse 'BOX DRAWINGS DOWN LIGHT AND RIGHT HEAVY' -> {'d':'L','r':'H'}"""
    body = name.replace("BOX DRAWINGS ", "")
    parts = body.split(" AND ")
    parsed = []
    for p in parts:
        words = p.split()
        wt = None
        dirs = ""
        for w in words:
            if w in _WEIGHT: wt = _WEIGHT[w]
            elif w in _DIRS: dirs += _DIRS[w]
            else: raise ValueError(name)
        parsed.append([wt, dirs])
    known = [p[0] for p in parsed if p[0]]
    for p in parsed:
        if p[0] is None: p[0] = known[0]
    arms = {}
    for wt, dirs in parsed:
        for d in dirs: arms[d] = wt
    return arms


def _half(t, m):
    return {"L": m["lt"] / 2, "H": m["hv"] / 2, "D": m["dg"] / 2 + m["lt"]}[t]


def box(m, arms):
    W, B, T, cx, cy, ov = m["W"], m["B"], m["T"], m["cx"], m["cy"], m["ov"]
    lt, dg = m["lt"], m["dg"]
    adds, subs = [], []
    horiz = {k: v for k, v in arms.items() if k in "lr"}
    vert = {k: v for k, v in arms.items() if k in "ud"}

    def single(d, t, perp):
        th = lt if t == "L" else m["hv"]
        pdouble = [v for v in perp.values() if v == "D"]
        if pdouble:
            if len(pdouble) == 2:   # pass-through double: stop at the near line
                ext = -(dg / 2 + lt / 2)
            else:                   # corner/terminal double: cover both lines
                ext = dg / 2 + lt
        elif perp:
            ext = max(_half(v, m) for v in perp.values())
        else:
            ext = 0
        if d == "l": adds.extend(rect(-ov, cy - th / 2, cx + ext, cy + th / 2))
        if d == "r": adds.extend(rect(cx - ext, cy - th / 2, W + ov, cy + th / 2))
        if d == "d": adds.extend(rect(cx - th / 2, B - ov, cx + th / 2, cy + ext))
        if d == "u": adds.extend(rect(cx - th / 2, cy - ext, cx + th / 2, T + ov))

    def double(d, perp):
        pd = [v for v in perp.values() if v == "D"]
        if pd:
            eo, eg = dg / 2 + lt, dg / 2
        elif perp:
            e = max(_half(v, m) for v in perp.values()); eo = eg = e
        else:
            eo = eg = 0
        o, g = dg / 2 + lt, dg / 2
        if d == "l":
            adds.extend(rect(-ov, cy - o, cx + eo, cy + o)); subs.extend(rect(-ov - 1, cy - g, cx + eg, cy + g))
        if d == "r":
            adds.extend(rect(cx - eo, cy - o, W + ov, cy + o)); subs.extend(rect(cx - eg, cy - g, W + ov + 1, cy + g))
        if d == "d":
            adds.extend(rect(cx - o, B - ov, cx + o, cy + eo)); subs.extend(rect(cx - g, B - ov - 1, cx + g, cy + eg))
        if d == "u":
            adds.extend(rect(cx - o, cy - eo, cx + o, T + ov)); subs.extend(rect(cx - g, cy - eg, cx + g, T + ov + 1))

    singles = []
    for d, t in arms.items():
        perp = vert if d in "lr" else horiz
        if t == "D": double(d, perp)
        else: singles.append((d, t, perp))
    if subs:
        base = op(adds, subs, "diff")
        adds[:] = []
        for s in singles: single(*s)
        return union(base + adds)
    for s in singles: single(*s)
    return union(adds)


def box_dash(m, n, heavy, vertical):
    W, B, T, cx, cy = m["W"], m["B"], m["T"], m["cx"], m["cy"]
    th = m["hv"] if heavy else m["lt"]
    out = []
    L = (T - B) if vertical else W
    seg = L / n
    gap = seg * (0.32 if n > 2 else 0.25)
    for i in range(n):
        a, b = i * seg + gap / 2, (i + 1) * seg - gap / 2
        if vertical: out += rect(cx - th / 2, B + a, cx + th / 2, B + b)
        else: out += rect(a, cy - th / 2, b, cy + th / 2)
    return out


def box_arc(m, which):
    """which: 'dr','dl','ul','ur' (Unicode ARC DOWN AND RIGHT etc.)"""
    W, B, T, cx, cy, lt, ov = m["W"], m["B"], m["T"], m["cx"], m["cy"], m["lt"], m["ov"]
    r = W / 2
    out = []
    sx = 1 if "r" in which else -1
    sy = -1 if "d" in which else 1
    ccx, ccy = cx + sx * r, cy + sy * r
    # angle from arc centre back towards the cell centre lines
    a_h = 90 if sy < 0 else 270           # point on horizontal line (y = cy)
    a_v = 180 if sx > 0 else 0            # point on vertical line (x = cx)
    a0, a1 = a_v, a_h
    if abs(a1 - a0) > 180: a1 = a1 - 360 if a1 > a0 else a1 + 360
    out += arcband(ccx, ccy, r, lt, a0, a1)
    # vertical stub from arc end to the cell edge
    if sy < 0: out += rect(cx - lt / 2, B - ov, cx + lt / 2, ccy + 1)
    else: out += rect(cx - lt / 2, ccy - 1, cx + lt / 2, T + ov)
    if sx > 0: out += rect(ccx - 1, cy - lt / 2, W + ov, cy + lt / 2)
    else: out += rect(-ov, cy - lt / 2, ccx + 1, cy + lt / 2)
    return union(out)


def seg_clipped(m, p, q, th, clip=True):
    W, B, T = m["W"], m["B"], m["T"]
    dx, dy = q[0] - p[0], q[1] - p[1]
    l = math.hypot(dx, dy); ex = th
    p2 = (p[0] - dx / l * ex, p[1] - dy / l * ex)
    q2 = (q[0] + dx / l * ex, q[1] + dy / l * ex)
    s = stroke([p2, q2], th)
    return s


def box_diag(m, kind):
    W, B, T, lt = m["W"], m["B"], m["T"], m["lt"]
    out = []
    if kind in ("/", "x"): out += seg_clipped(m, (0, B), (W, T), lt)
    if kind in ("\\", "x"): out += seg_clipped(m, (0, T), (W, B), lt)
    return op(union(out), rect(0, B, W, T), "and")


def box_glyph(m, cp):
    name = ud.name(chr(cp))
    if "DASH" in name:
        n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[3]]
        return box_dash(m, n, "HEAVY" in name, "VERTICAL" in name)
    if "ARC" in name:
        w = name.split("ARC ")[1].split(" AND ")
        return box_arc(m, _DIRS[w[0]] + _DIRS[w[1]])
    if "DIAGONAL" in name:
        if "CROSS" in name: return box_diag(m, "x")
        if "UPPER RIGHT TO LOWER LEFT" in name: return box_diag(m, "/")
        return box_diag(m, "\\")
    return box(m, box_arms(name))


# ---------------------------------------------------------------- blocks
_FR = {"ONE EIGHTH": 1, "ONE QUARTER": 2, "TWO EIGHTHS": 2, "THREE EIGHTHS": 3, "HALF": 4, "FIVE EIGHTHS": 5,
       "THREE QUARTERS": 6, "SIX EIGHTHS": 6, "SEVEN EIGHTHS": 7}


def block_glyph(m, cp):
    W, B, T = m["W"], m["B"], m["T"]
    H = T - B
    name = ud.name(chr(cp))
    X = lambda i: W * i / 8.0
    Y = lambda i: B + H * i / 8.0   # i counted from the bottom
    if name == "FULL BLOCK": return rect(0, B, W, T)
    if name.startswith("QUADRANT "):
        out = []
        for q in name[9:].split(" AND "):
            v, h = q.split()
            x0, x1 = (0, W / 2) if h == "LEFT" else (W / 2, W)
            y0, y1 = (m["mid"], T) if v == "UPPER" else (B, m["mid"])
            out += rect(x0, y0, x1, y1)
        return union(out)
    if name.startswith("BLOCK SEXTANT-"):
        out = []
        for d in name.split("-")[1]:
            k = int(d) - 1
            col, row = k % 2, k // 2   # row 0 = top
            out += rect(W / 2 * col, T - H / 3 * (row + 1), W / 2 * (col + 1), T - H / 3 * row)
        return union(out)
    if name.startswith("VERTICAL ONE EIGHTH BLOCK-"):
        i = int(name[-1]); return rect(X(i - 1), B, X(i), T)
    if name.startswith("HORIZONTAL ONE EIGHTH BLOCK-"):
        out = []
        for d in name.split("-")[1]:
            i = int(d); out += rect(0, Y(8 - i), W, Y(9 - i))   # row 1 = top
        return union(out)
    if name.endswith("ONE EIGHTH BLOCK") and " AND " in name:
        # e.g. LEFT AND LOWER ONE EIGHTH BLOCK, UPPER AND LOWER ONE EIGHTH BLOCK
        sides = name.replace(" ONE EIGHTH BLOCK", "").split(" AND ")
        out = []
        for s in sides:
            out += {"LEFT": rect(0, B, X(1), T), "RIGHT": rect(X(7), B, W, T),
                    "UPPER": rect(0, Y(7), W, T), "LOWER": rect(0, B, W, Y(1))}[s]
        return union(out)
    for side in ("UPPER", "LOWER", "LEFT", "RIGHT"):
        if name.startswith(side + " ") and name.endswith(" BLOCK"):
            fr = name[len(side) + 1:-6]
            if fr not in _FR: return None
            n = _FR[fr]
            if side == "LOWER": return rect(0, B, W, (m["mid"] if n == 4 else Y(n)))
            if side == "UPPER": return rect(0, (m["mid"] if n == 4 else Y(8 - n)), W, T)
            if side == "LEFT": return rect(0, B, X(n), T)
            if side == "RIGHT": return rect(X(8 - n), B, W, T)
    return None


# ---------------------------------------------------------------- braille
def braille(m, cp):
    W, B, T = m["W"], m["B"], m["T"]
    H = T - B
    bits = cp - 0x2800
    # dot -> (col, row) ; rows counted from top
    pos = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]
    r = min(W / 2, H / 4) * 0.30
    out = []
    for i, (c, rw) in enumerate(pos):
        if bits & (1 << i):
            x = W / 4 + c * W / 2
            y = T - H / 8 - rw * H / 4
            out += ellipse(x, y, r, r)
    return out


# ---------------------------------------------------------------- powerline
def powerline(m, cp, gs=None, letter=None):
    out = _powerline(m, cp, gs, letter)
    bl = m.get("bleed", 0)
    if out and bl and cp in (0xE0B0, 0xE0B4, 0xE0B8, 0xE0BC, 0xE0B2, 0xE0B6, 0xE0BA, 0xE0BE):
        # a sliver into the neighbouring cell on the flat side hides the hairline seam between a
        # powerline segment and the coloured cell next to it
        from kit import union
        W, B, T, ov = m["W"], m["B"], m["T"], m["ov"]
        if cp in (0xE0B0, 0xE0B4, 0xE0B8, 0xE0BC): out = union(out + rect(-bl, B - ov, 1, T + ov))
        else: out = union(out + rect(W - 1, B - ov, W + bl, T + ov))
    if out and cp in (0xE0B1, 0xE0B3, 0xE0B5, 0xE0B7, 0xE0B9, 0xE0BB, 0xE0BD, 0xE0BF):
        # thin separators: keep inside the cell (plus the small bleed) so nothing pokes into the next row
        from kit import op
        W, B, T, ov = m["W"], m["B"], m["T"], m["ov"]
        out = op(out, rect(-ov, B - ov, W + ov, T + ov), 'and')
    return out


def _powerline(m, cp, gs=None, letter=None):
    W, B, T, cy, ov = m["W"], m["B"], m["T"], m["cy"], m["ov"]
    lt = m["lt"]
    st = m["st"]
    if cp == 0xE0B0: return poly([(0, B - ov), (W, cy), (0, T + ov)])
    if cp == 0xE0B2: return poly([(W, B - ov), (0, cy), (W, T + ov)])
    if cp == 0xE0B1: return stroke([(-lt * .2, B - ov), (W - lt * 0.9, cy), (-lt * .2, T + ov)], lt)
    if cp == 0xE0B3: return stroke([(W + lt * .2, B - ov), (lt * 0.9, cy), (W + lt * .2, T + ov)], lt)
    H = T - B
    if cp in (0xE0B4, 0xE0B6):   # solid half circles (ellipse to fill the cell height)
        out = []
        sx = 1 if cp == 0xE0B4 else -1
        x0 = 0 if sx > 0 else W
        k = 1.0 / math.cos(math.radians(22.5))
        pts = [(x0, B - ov, 1)]
        for i in range(4):
            a0 = -90 + 45 * i; am = a0 + 22.5; a1 = a0 + 45
            pts.append((x0 + sx * W * k * math.cos(math.radians(am)), cy + (H / 2 + ov) * k * math.sin(math.radians(am)), 0))
            pts.append((x0 + sx * W * math.cos(math.radians(a1)), cy + (H / 2 + ov) * math.sin(math.radians(a1)), 1))
        from kit import orient
        return [orient(pts)]
    if cp in (0xE0B5, 0xE0B7):   # thin half circles
        sx = 1 if cp == 0xE0B5 else -1
        x0 = 0 if sx > 0 else W
        rx, ry = W - lt / 2 - lt * .2, H / 2 + ov
        outer, inner = [], []
        k = 1.0 / math.cos(math.radians(22.5))
        for (rxx, ryy, lst) in ((rx + lt / 2, ry + lt / 2, outer), (rx - lt / 2, ry - lt / 2, inner)):
            lst.append((x0, cy - ryy, 1))
            for i in range(4):
                a0 = -90 + 45 * i; am = a0 + 22.5; a1 = a0 + 45
                lst.append((x0 + sx * rxx * k * math.cos(math.radians(am)), cy + ryy * k * math.sin(math.radians(am)), 0))
                lst.append((x0 + sx * rxx * math.cos(math.radians(a1)), cy + ryy * math.sin(math.radians(a1)), 1))
        from kit import orient
        return [orient(outer + list(reversed(inner)))]
    # Powerline extra triangles and slashes
    if cp == 0xE0B8: return poly([(0, B - ov), (W + ov, B - ov), (0, T + ov)])        # lower-left
    if cp == 0xE0BA: return poly([(-ov, B - ov), (W, B - ov), (W, T + ov)])           # lower-right
    if cp == 0xE0BC: return poly([(0, B - ov), (0, T + ov), (W + ov, T + ov)])        # upper-left
    if cp == 0xE0BE: return poly([(-ov, T + ov), (W, T + ov), (W, B - ov)])           # upper-right
    if cp in (0xE0B9, 0xE0BF): return stroke([(-lt * .3, T + ov + lt), (W + lt * .3, B - ov - lt)], lt)   # backslash
    if cp in (0xE0BB, 0xE0BD): return stroke([(-lt * .3, B - ov - lt), (W + lt * .3, T + ov + lt)], lt)   # slash
    capH = m["capH"]
    if cp == 0xE0A0:   # version-control branch
        x1, x2 = W * 0.30, W * 0.72
        r = W * 0.10 + st * 0.30          # ring radius grows slower than the stroke, so bold stays open
        rw = st * 0.80
        yb, yt = capH * -0.02 + r, capH * 1.02 - r
        ym = capH * 0.40
        out = []
        out += ring(x1, yb, r, rw) + ring(x1, yt, r, rw) + ring(x2, yt, r, rw)
        out += rect(x1 - st / 2, yb + r, x1 + st / 2, yt - r)
        out += stroke([(x2, yt - r), (x2, ym + (x2 - x1) * 0.55), (x1 + st * 0.2, ym - st * 0.2)], st)
        return out
    if cp == 0xE0A2:   # padlock
        out = []
        bw, bh = W * 0.70, capH * 0.52
        x0 = (W - bw) / 2
        out += rect(x0, 0, x0 + bw, bh)
        r = bw * 0.30
        out += arcband(W / 2, bh + capH * 0.18, r, st, 0, 180)
        out += rect(W / 2 - r - st / 2, bh - 2, W / 2 - r + st / 2, bh + capH * 0.18 + 1)
        out += rect(W / 2 + r - st / 2, bh - 2, W / 2 + r + st / 2, bh + capH * 0.18 + 1)
        out += ellipse(W / 2, bh * 0.55, st * 0.55, st * 0.55, hole=True)
        return out
    return None


def powerline_letters(m, cp, gs, cmap):
    """E0A1 'LN' (line number) and E0A3 'CN' (column number), built from the font's own capitals."""
    from kit import contours_from_glyphset
    a, b = ("L", "N") if cp == 0xE0A1 else ("C", "N")
    W, capH = m["W"], m["capH"]
    s = 0.52
    ga, gb = cmap[ord(a)], cmap[ord(b)]
    out = contours_from_glyphset(gs, ga, (s, 0, 0, s, -W * s * 0.10, capH * (1 - s) + capH * 0.02))
    out += contours_from_glyphset(gs, gb, (s, 0, 0, s, W * (1 - s) + W * s * 0.10, -capH * 0.02))
    return out


# ---------------------------------------------------------------- icons used by shell prompts
def icon(m, cp):
    W, capH, st = m["W"], m["capH"], m["st"]
    # icon box: centred on the cell, height ~ cap height
    h = capH * 0.92
    y0 = capH * 0.04
    w = min(W * 0.86, h)
    x0 = (W - w) / 2
    P = lambda u, v: (x0 + u * w, y0 + v * h)
    c = chr(cp)
    hv = st * 1.9
    if c in "☆⌫⇧⇒⇐⇔⎇⌥⎋◇▷◁◯◉⏎✓✗":
        st = st * m.get("icon_k", 1.0)   # outline symbols: lighter than a letter stem so they stay open
    if c == "✓": return stroke([P(.05, .50), P(.38, .14), P(.98, .88)], st)
    if c == "✔": return stroke([P(.06, .50), P(.38, .16), P(.96, .86)], hv)
    if c == "✗": return stroke([P(.10, .10), P(.90, .90)], st) + stroke([P(.10, .90), P(.90, .10)], st)
    if c == "✘": return stroke([P(.10, .10), P(.90, .90)], hv) + stroke([P(.10, .90), P(.90, .10)], hv)
    if c == "✚":
        a = hv / 2
        return rect(W / 2 - a, P(0, .08)[1], W / 2 + a, P(0, .92)[1]) + rect(P(.08, 0)[0], y0 + h / 2 - a, P(.92, 0)[0], y0 + h / 2 + a)
    if c == "❯": return stroke([P(.22, .06), P(.80, .50), P(.22, .94)], hv)
    if c == "➜":
        ym = y0 + h * 0.5
        return rect(P(0, 0)[0], ym - hv * 0.42, P(.55, 0)[0], ym + hv * 0.42) + poly([P(.42, .12), P(1.0, .5), P(.42, .88)])
    if c in "⇒⇐⇔":
        ym = y0 + h * 0.5; g = st * 1.1
        out = []
        xl, xr = P(0, 0)[0], P(1, 0)[0]
        if c == "⇒": l0, l1 = xl, P(.80, 0)[0]
        elif c == "⇐": l0, l1 = P(.20, 0)[0], xr
        else: l0, l1 = P(.20, 0)[0], P(.80, 0)[0]
        out += rect(l0, ym + g / 2, l1, ym + g / 2 + st) + rect(l0, ym - g / 2 - st, l1, ym - g / 2)
        if c in "⇒⇔": out += stroke([P(.62, .78), P(.98, .5), P(.62, .22)], st)
        if c in "⇐⇔": out += stroke([P(.38, .78), P(.02, .5), P(.38, .22)], st)
        return out
    if c == "⚡":
        return poly([P(.62, 1.0), P(.18, .44), P(.48, .44), P(.36, 0.0), P(.84, .58), P(.54, .58), P(.70, 1.0)])
    if c == "⎇":
        return stroke([P(0, .28), P(.36, .28), P(.64, .76), P(1, .76)], st) + stroke([P(.56, .28), P(1, .28)], st)
    if c == "⌥":
        return stroke([P(0, .76), P(.34, .76), P(.66, .24), P(1, .24)], st) + stroke([P(.60, .76), P(1, .76)], st)
    if c == "⇧":
        return stroke([P(.30, .06), P(.30, .50), P(.04, .50), P(.50, .96), P(.96, .50), P(.70, .50), P(.70, .06)], st, closed=True)
    if c == "⌫":
        return stroke([P(.30, .14), P(.98, .14), P(.98, .86), P(.30, .86), P(.02, .5)], st, closed=True) + \
            stroke([P(.48, .34), P(.80, .66)], st) + stroke([P(.48, .66), P(.80, .34)], st)
    if c == "⎋":
        cxx, cyy = P(.56, .44)
        r = w * 0.36
        return arcband(cxx, cyy, r, st, 135, 135 - 315) + stroke([P(.06, .94), P(.40, .60)], st) + \
            poly([P(.02, .98), P(.02, .66), P(.34, .98)])
    if c == "⌘":
        a = w * 0.17; r = w * 0.15
        st = min(st, r * 1.1)      # keep the four loops open at heavy weights
        cxx, cyy = W / 2, y0 + h / 2
        out = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                ccx, ccy = cxx + sx * (a + r), cyy + sy * (a + r)
                # 3/4 loop: open toward the centre
                base = math.degrees(math.atan2(-sy, -sx))
                out += arcband(ccx, ccy, r, st, base + 45, base + 315)
        out += rect(cxx - a - st / 2, cyy - a - r - 1, cxx - a + st / 2, cyy + a + r + 1)
        out += rect(cxx + a - st / 2, cyy - a - r - 1, cxx + a + st / 2, cyy + a + r + 1)
        out += rect(cxx - a - r - 1, cyy - a - st / 2, cxx + a + r + 1, cyy - a + st / 2)
        out += rect(cxx - a - r - 1, cyy + a - st / 2, cxx + a + r + 1, cyy + a + st / 2)
        return out
    if c in "★☆":
        cxx, cyy = W / 2, y0 + h * 0.46
        R = w * 0.52; r = R * 0.40
        pts = []
        for i in range(10):
            a = math.radians(90 - 36 * i)
            rr = R if i % 2 == 0 else r
            pts.append((cxx + rr * math.cos(a), cyy + rr * math.sin(a)))
        if c == "★": return poly(pts)
        return stroke(pts, st * (0.9 if m.get("icon_k", 1.0) == 1.0 else 0.7), closed=True)
    if c == "⚙":
        cxx, cyy = W / 2, y0 + h / 2
        R1, R0 = w * 0.50, w * 0.37
        pts = []
        n = 8
        for i in range(n):
            a = 360.0 / n * i
            for da, rr in ((-11, R1), (11, R1), (11 + 6, R0), (360.0 / n - 17, R0)):
                t = math.radians(-(a + da))
                pts.append((cxx + rr * math.cos(t), cyy + rr * math.sin(t)))
        return poly(pts) + ellipse(cxx, cyy, w * 0.16, w * 0.16, hole=True)
    if c == "⏎":
        return stroke([P(.92, .86), P(.92, .40), P(.12, .40)], st) + poly([P(.0, .40), P(.30, .64), P(.30, .16)])
    if c in "◆◇":
        pts = [P(.5, .98), P(.98, .5), P(.5, .02), P(.02, .5)]
        return poly(pts) if c == "◆" else stroke(pts, st, closed=True)
    if c in "▶▷◀◁":
        if c in "▶▷": pts = [P(.10, .96), P(.96, .5), P(.10, .04)]
        else: pts = [P(.90, .96), P(.04, .5), P(.90, .04)]
        return poly(pts) if c in "▶◀" else stroke(pts, st, closed=True)
    if c == "◉":
        r = w * 0.48; cxx, cyy = W / 2, y0 + h / 2
        return ring(cxx, cyy, r - st / 2, st) + ellipse(cxx, cyy, r * 0.48, r * 0.48)
    if c == "◯":
        r = w * 0.50; return ring(W / 2, y0 + h / 2, r - st / 2, st)
    if c == "⏵": return poly([P(.20, .80), P(.86, .5), P(.20, .20)])
    if c == "⏴": return poly([P(.80, .80), P(.14, .5), P(.80, .20)])
    return None


ICONS = "✓✔✗✘✚❯➜⇒⇐⇔⚡⎇⌥⇧⌫⎋⌘★☆⚙⏎◆◇▶▷◀◁◉◯⏵⏴"


# ---- legacy computing fills and diagonals (shared by Cobalt Mono and Tellurium Mono)
def diag_lines(m, cp):
    """1FBA0..1FBAE light diagonals between the cell's edge midpoints, 1FBAF"""
    W, B, T, lcy, lt = m["W"], m["B"], m["T"], m["lcy"], m["lt"]
    U, D, L, R = (W / 2, T), (W / 2, B), (0, lcy), (W, lcy)
    e = lt * 0.5
    seq = {0x1FBA0: [[U, L]], 0x1FBA1: [[U, R]], 0x1FBA2: [[L, D]], 0x1FBA3: [[R, D]],
           0x1FBA4: [[U, L, D]], 0x1FBA5: [[U, R, D]], 0x1FBA6: [[L, D, R]], 0x1FBA7: [[L, U, R]],
           0x1FBA8: [[U, L], [R, D]], 0x1FBA9: [[U, R], [L, D]],
           0x1FBAA: [[U, R, D, L]], 0x1FBAB: [[U, L, D, R]], 0x1FBAC: [[L, U, R, D]], 0x1FBAD: [[R, U, L, D]]}
    if cp in seq:
        o = []
        for s in seq[cp]: o += stroke(s, lt, cap=e)
        return o
    if cp == 0x1FBAE: return stroke([U, R, D, L], lt, closed=True)
    if cp == 0x1FBAF:
        ov = m["hov"]; h = (T - B) / 6
        return rect(-ov, lcy - lt / 2, W + ov, lcy + lt / 2) + rect(W / 2 - lt / 2, lcy - h, W / 2 + lt / 2, lcy + h)
    return None


def fills(f, m, cp, shade, block):  # f unused, kept for call compatibility
    """legacy-computing fills built from the base font's own medium shade, clipped to the cell"""
    W, B, T, mid = m["W"], m["B"], m["T"], m["mid"]
    inv = op(block, shade, "diff")
    L, Rr, Up, Dn = rect(0, B, W / 2, T), rect(W / 2, B, W, T), rect(0, mid, W, T), rect(0, B, W, mid)
    if cp == 0x1FB8C: return op(shade, L, "and")
    if cp == 0x1FB8D: return op(shade, Rr, "and")
    if cp == 0x1FB8E: return op(shade, Up, "and")
    if cp == 0x1FB8F: return op(shade, Dn, "and")
    if cp == 0x1FB90: return inv
    if cp == 0x1FB91: return union(Up + op(inv, Dn, "and"))
    if cp == 0x1FB92: return union(op(inv, Up, "and") + Dn)
    if cp == 0x1FB94: return union(op(inv, L, "and") + Rr)
    tri = {0x1FB9C: [(0, T), (W, T), (0, B)], 0x1FB9D: [(0, T), (W, T), (W, B)],
           0x1FB9E: [(W, T), (W, B), (0, B)], 0x1FB9F: [(0, T), (0, B), (W, B)]}
    if cp in tri: return op(shade, poly(tri[cp]), "and")
    if cp in (0x1FB98, 0x1FB99):
        # four diagonal bands per cell; the pattern repeats exactly from cell to cell
        H = T - B; n = 4; bands = []
        for k in range(-n, n + 1):
            a0, a1 = k / n, k / n + 0.5 / n
            if cp == 0x1FB98:   # upper left to lower right: lines of constant x/W + (y-B)/H
                p = [(a0 * W, B), (a1 * W, B), (a1 * W - W, B + H), (a0 * W - W, B + H)]
                p = [(x + W, y) for x, y in p]
            else:                # upper right to lower left: constant x/W - (y-B)/H
                p = [(a0 * W, B), (a1 * W, B), (a1 * W + W, B + H), (a0 * W + W, B + H)]
            bands += poly(p)
        return op(union(bands), block, "and")
    return None




def shade_glyph(m, level):
    """Dot shades on a 12 x 24 grid (near-square dots) that divides the cell exactly, so shades tile with no seam
    across rows and columns. level 1 = light (1/4), 2 = medium (1/2, checkerboard), 3 = dark (3/4)."""
    W, B, T = m["W"], m["B"], m["T"]
    cols, rows = 12, 24; cw, chh = W / cols, (T - B) / rows
    dots = []
    for i in range(rows):       # rows, from the bottom
        for j in range(cols):      # columns
            if level == 2: on = (i + j) % 2 == 0
            else: on = (j - 2 * (i % 2)) % 4 == 0
            if on: dots += rect(j * cw, B + i * chh, (j + 1) * cw, B + (i + 1) * chh)
    if level == 3:
        return op(rect(0, B, W, T), union(dots), "diff")
    return union(dots)
