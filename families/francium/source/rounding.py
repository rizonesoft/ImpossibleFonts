"""Round the convex corners of TrueType outlines (for Argon Rounded).

Every corner where the filled area turns outward (a right turn in TrueType's clockwise convention) and the two
segments meet at more than MIN_TURN degrees gets a quadratic arc: both segments are shortened by r and the gap
is closed by one quadratic curve whose control point is the old corner. r is the radius asked for, but never
more than a share of either neighbouring segment, so a stroke end as narrow as twice the radius becomes a full
half circle. Concave corners (inside joins) get a smaller radius."""
import math
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.misc.bezierTools import splitQuadraticAtT, calcQuadraticArcLength

MIN_TURN = 28.0


def _segments(glyph, glyfTable):
    """list of contours; contour = list of ('l', p0, p1) or ('q', p0, c, p1)"""
    from fontTools.pens.recordingPen import RecordingPen
    rp = RecordingPen()
    glyph.draw(rp, glyfTable)
    contours = []; cur = None; start = None; last = None
    for op, args in rp.value:
        if op == 'moveTo':
            cur = []; start = last = args[0]
        elif op == 'lineTo':
            p = args[0]
            if p != last:
                cur.append(('l', last, p))
            last = p
        elif op == 'qCurveTo':
            pts = list(args)
            if pts[-1] is None:   # all off-curve contour
                pts = pts[:-1]
                # implied on-curve points; start at midpoint
                n = len(pts)
                mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
                for i in range(n):
                    cur.append(('q', mids[i - 1], pts[i], mids[i]))
                start = last = mids[-1]
                continue
            for c, p in decomposeQuadraticSegment(pts):
                cur.append(('q', last, c, p)); last = p
        elif op == 'curveTo':
            raise ValueError('cubic in TrueType glyph')
        elif op in ('closePath', 'endPath'):
            if cur is not None:
                if last != start:
                    cur.append(('l', last, start))
                if cur:
                    contours.append(cur)
            cur = None
    return contours


def _dir(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return (dx / n, dy / n) if n else (0.0, 0.0)


def _tangent_out(seg):
    if seg[0] == 'l':
        return _dir(seg[1], seg[2])
    d = _dir(seg[1], seg[2])
    return d if d != (0.0, 0.0) else _dir(seg[1], seg[3])


def _tangent_in(seg):
    if seg[0] == 'l':
        return _dir(seg[1], seg[2])
    d = _dir(seg[2], seg[3])
    return d if d != (0.0, 0.0) else _dir(seg[1], seg[3])


def _length(seg):
    if seg[0] == 'l':
        return math.dist(seg[1], seg[2])
    return calcQuadraticArcLength(seg[1], seg[2], seg[3])


def _t_at(seg, dist, from_end=False):
    L = _length(seg)
    if L == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    target = dist if not from_end else L - dist
    for _ in range(30):
        mid = (lo + hi) / 2
        part = splitQuadraticAtT(seg[1], seg[2], seg[3], mid)[0]
        if calcQuadraticArcLength(*part) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _trim(seg, a, b):
    """cut a units off the start and b off the end"""
    if a == 0 and b == 0:
        return seg
    if seg[0] == 'l':
        p0, p1 = seg[1], seg[2]; L = math.dist(p0, p1)
        u, v = a / L, 1 - b / L
        return ('l', (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u),
                (p0[0] + (p1[0] - p0[0]) * v, p0[1] + (p1[1] - p0[1]) * v))
    s = seg
    if b:
        t = _t_at(s, b, from_end=True)
        s = ('q',) + splitQuadraticAtT(s[1], s[2], s[3], t)[0]
    if a:
        t = _t_at(s, a)
        s = ('q',) + splitQuadraticAtT(s[1], s[2], s[3], t)[1]
    return s


def round_contour(segs, r_convex, r_concave, share=0.5, min_turn=MIN_TURN):
    n = len(segs)
    if n < 2:
        return segs, 0
    lens = [_length(s) for s in segs]
    radius = [0.0] * n   # corner k sits between segs[k-1] and segs[k]
    for k in range(n):
        a, b = segs[k - 1], segs[k]
        din, dout = _tangent_in(a), _tangent_out(b)
        cross = din[0] * dout[1] - din[1] * dout[0]
        dot = max(-1.0, min(1.0, din[0] * dout[0] + din[1] * dout[1]))
        turn = math.degrees(math.acos(dot))
        if turn < min_turn:
            continue
        r = r_convex if cross < 0 else r_concave
        if r <= 0:
            continue
        # sharper corners need a shorter cut for the same visual radius; blunt ones a longer one
        half = math.radians(turn) / 2
        cut = r * math.tan(half) if turn < 179 else r
        cut = min(cut, r * 1.6)
        lim_a = lens[k - 1] * (share if a[0] == 'l' else 0.35)
        lim_b = lens[k] * (share if b[0] == 'l' else 0.35)
        radius[k] = max(0.0, min(cut, lim_a, lim_b))
    out = []; count = 0
    for k in range(n):
        s = segs[k]
        a, b = radius[k], radius[(k + 1) % n]
        tot = a + b
        if tot > lens[k] * 0.98 and tot > 0:
            f = lens[k] * 0.98 / tot; a *= f; b *= f
            radius[k] = a; radius[(k + 1) % n] = b
    trimmed = [_trim(segs[k], radius[k], radius[(k + 1) % n]) for k in range(n)]
    for k in range(n):
        if radius[k] > 1:
            corner = segs[k][1]
            prev_end = trimmed[k - 1][-1]
            start = trimmed[k][1]
            out.append(('q', prev_end, corner, start)); count += 1
        out.append(trimmed[k])
    return out, count


def draw_contours(contours):
    pen = TTGlyphPen(None)
    for segs in contours:
        start = segs[0][1]
        pen.moveTo((round(start[0]), round(start[1])))
        for s in segs:
            if s[0] == 'l':
                pen.lineTo((round(s[2][0]), round(s[2][1])))
            else:
                pen.qCurveTo((round(s[2][0]), round(s[2][1])), (round(s[3][0]), round(s[3][1])))
        pen.closePath()
    return pen.glyph()


def round_font(f, r_convex, r_concave=0, glyphs=None, skip=()):
    glyf = f['glyf']; done = 0; corners = 0
    for g in (glyphs or f.getGlyphOrder()):
        if g in skip:
            continue
        gl = glyf[g]
        if gl.isComposite() or gl.numberOfContours <= 0:
            continue
        contours = _segments(gl, glyf)
        new = []; c = 0
        for segs in contours:
            ns, k = round_contour(segs, r_convex, r_concave)
            new.append(ns); c += k
        if c:
            ng = draw_contours(new)
            ng.recalcBounds(glyf)
            glyf[g] = ng; done += 1; corners += c
    # keep lsb = xMin
    hm = f['hmtx']
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if gl.numberOfContours != 0:
            gl.recalcBounds(glyf)
            adv, _ = hm[g]
            hm[g] = (adv, getattr(gl, 'xMin', 0))
    return done, corners
