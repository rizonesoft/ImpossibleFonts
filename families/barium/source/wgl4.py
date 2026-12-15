"""WGL4 additions: box drawing and block elements drawn to the font's own cell, plus symbols
borrowed from Argon (OFL, Impossible OS) and characters assembled from the font's own glyphs."""
import pathops
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.misc.fixedTools import otRound
from geom import put_glyph, draw_from, glyph_bounds, embolden_xy, rect_glyph
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

# arms: (up, down, left, right), each None, 'l' (light single) or 'd' (double)
BOX = {
    0x2500: (None, None, 'l', 'l'), 0x2502: ('l', 'l', None, None),
    0x250C: (None, 'l', None, 'l'), 0x2510: (None, 'l', 'l', None), 0x2514: ('l', None, None, 'l'), 0x2518: ('l', None, 'l', None),
    0x251C: ('l', 'l', None, 'l'), 0x2524: ('l', 'l', 'l', None), 0x252C: (None, 'l', 'l', 'l'), 0x2534: ('l', None, 'l', 'l'),
    0x253C: ('l', 'l', 'l', 'l'),
    0x2550: (None, None, 'd', 'd'), 0x2551: ('d', 'd', None, None),
    0x2552: (None, 'l', None, 'd'), 0x2553: (None, 'd', None, 'l'), 0x2554: (None, 'd', None, 'd'),
    0x2555: (None, 'l', 'd', None), 0x2556: (None, 'd', 'l', None), 0x2557: (None, 'd', 'd', None),
    0x2558: ('l', None, None, 'd'), 0x2559: ('d', None, None, 'l'), 0x255A: ('d', None, None, 'd'),
    0x255B: ('l', None, 'd', None), 0x255C: ('d', None, 'l', None), 0x255D: ('d', None, 'd', None),
    0x255E: ('l', 'l', None, 'd'), 0x255F: ('d', 'd', None, 'l'), 0x2560: ('d', 'd', None, 'd'),
    0x2561: ('l', 'l', 'd', None), 0x2562: ('d', 'd', 'l', None), 0x2563: ('d', 'd', 'd', None),
    0x2564: (None, 'l', 'd', 'd'), 0x2565: (None, 'd', 'l', 'l'), 0x2566: (None, 'd', 'd', 'd'),
    0x2567: ('l', None, 'd', 'd'), 0x2568: ('d', None, 'l', 'l'), 0x2569: ('d', None, 'd', 'd'),
    0x256A: ('l', 'l', 'd', 'd'), 0x256B: ('d', 'd', 'l', 'l'), 0x256C: ('d', 'd', 'd', 'd'),
}


def _rects_path(rects):
    p = pathops.Path()
    for x0, y0, x1, y1 in rects:
        if x1 - x0 <= 0 or y1 - y0 <= 0:
            continue
        p.moveTo(x0, y0); p.lineTo(x0, y1); p.lineTo(x1, y1); p.lineTo(x1, y0); p.close()
    return p


def _path_glyph(path):
    pen = TTGlyphPen(None)
    rp = RecordingPen(); path.draw(rp)
    # pathops gives counter-clockwise outers; reverse for TrueType
    from fontTools.pens.reverseContourPen import ReverseContourPen
    rp.replay(ReverseContourPen(pen))
    return pen.glyph()


def box_glyph(arms, W, top, bot, t):
    up, dn, lf, rt = arms
    cx, cy = W / 2.0, (top + bot) / 2.0
    h, g = t / 2.0, t  # half thickness, double-line offset
    keep = []; cut = []
    vdouble = 'd' in (up, dn); hdouble = 'd' in (lf, rt)
    vsingle_both = up == 'l' and dn == 'l'; hsingle_both = lf == 'l' and rt == 'l'
    # horizontal arms
    for side, typ in (('l', lf), ('r', rt)):
        if typ is None:
            continue
        x_edge = 0 if side == 'l' else W
        if typ == 'l':
            if vdouble and not vsingle_both:
                vboth = up == 'd' and dn == 'd'
                reach = (-g + h) if vboth else (g + h)  # tee stops at near line, corner reaches far line
                # direction: toward centre from this side
                end = cx - reach if side == 'l' else cx + reach
                if vboth:
                    end = cx - g + h if side == 'l' else cx + g - h
                else:
                    end = cx + g + h if side == 'l' else cx - g - h
            else:
                end = cx + h if side == 'l' else cx - h
            keep.append((min(x_edge, end), cy - h, max(x_edge, end), cy + h))
        else:
            end = (cx + g + h) if side == 'l' else (cx - g - h)
            if not vdouble and (up or dn):
                end = (cx + h) if side == 'l' else (cx - h)
            for dy in (-g, g):
                keep.append((min(x_edge, end), cy + dy - h, max(x_edge, end), cy + dy + h))
            start = (h if (up == 'l' or dn == 'l') and not vdouble else 0)
            if side == 'l':
                cut.append((-10, cy - g + h, cx - start, cy + g - h))
            else:
                cut.append((cx + start, cy - g + h, W + 10, cy + g - h))
    for side, typ in (('u', up), ('d', dn)):
        if typ is None:
            continue
        y_edge = top if side == 'u' else bot
        if typ == 'l':
            if hdouble and not hsingle_both:
                hboth = lf == 'd' and rt == 'd'
                if hboth:
                    end = cy + g - h if side == 'u' else cy - g + h
                else:
                    end = cy - g - h if side == 'u' else cy + g + h
            else:
                end = cy - h if side == 'u' else cy + h
            keep.append((cx - h, min(y_edge, end), cx + h, max(y_edge, end)))
        else:
            end = (cy - g - h) if side == 'u' else (cy + g + h)
            if not hdouble and (lf or rt):
                end = (cy - h) if side == 'u' else (cy + h)
            for dx in (-g, g):
                keep.append((cx + dx - h, min(y_edge, end), cx + dx + h, max(y_edge, end)))
            start = (h if (lf == 'l' or rt == 'l') and not hdouble else 0)
            if side == 'u':
                cut.append((cx - g + h, cy + start, cx + g - h, top + 10))
            else:
                cut.append((cx - g + h, bot - 10, cx + g - h, cy - start))
    p = _rects_path([tuple(otRound(v) for v in r) for r in keep])
    p.simplify()
    if cut:
        c = _rects_path([tuple(otRound(v) for v in r) for r in cut])
        p = pathops.op(p, c, pathops.PathOp.DIFFERENCE)
    return _path_glyph(p)


def block_glyph(cp, W, top, bot):
    cy = otRound((top + bot) / 2); cx = otRound(W / 2)
    if cp == 0x2588: r = [(0, bot, W, top)]
    elif cp == 0x2580: r = [(0, cy, W, top)]
    elif cp == 0x2584: r = [(0, bot, W, cy)]
    elif cp == 0x258C: r = [(0, bot, cx, top)]
    elif cp == 0x2590: r = [(cx, bot, W, top)]
    else:
        # shades: a grid of square cells; light 25%, medium 50%, dark 75%
        n = 4; u = W / n; rows = max(2, otRound((top - bot) / u)); v = (top - bot) / rows
        r = []
        for j in range(rows):
            for i in range(n):
                on = {0x2591: (i % 2 == 0 and j % 2 == 0), 0x2592: ((i + j) % 2 == 0),
                      0x2593: not (i % 2 == 1 and j % 2 == 1)}[cp]
                if on:
                    r.append((otRound(i * u), otRound(bot + j * v), otRound((i + 1) * u), otRound(bot + (j + 1) * v)))
        p = _rects_path(r); p.simplify()
        return _path_glyph(p)
    return rect_glyph(r)


BLOCKS = [0x2580, 0x2584, 0x2588, 0x258C, 0x2590, 0x2591, 0x2592, 0x2593]


def add_box_and_blocks(f, widths, top, bot, t, log, only=None):
    """widths: code point -> advance (from the reference font's widths, so the cells tile)"""
    cmap = f.getBestCmap(); added = []
    for cp, arms in BOX.items():
        if cp in cmap or (only and cp not in only):
            continue
        W = widths.get(cp)
        if W is None:
            continue
        put_glyph(f, f'uni{cp:04X}', box_glyph(arms, W, top, bot, t), W, cp); added.append(cp)
    for cp in BLOCKS:
        if cp in cmap or (only and cp not in only):
            continue
        W = widths.get(cp)
        if W is None:
            continue
        put_glyph(f, f'uni{cp:04X}', block_glyph(cp, W, top, bot), W, cp); added.append(cp)
    log.append(f"  box drawing and block elements drawn to the cell: {len(added)} " + ''.join(chr(c) for c in added))
    return added


def borrow(f, src, cps, scale, dy=0, embolden=0, log=None, label='Argon'):
    """copy glyphs for code points from src (an Argon TTFont) scaled; keeps src advance scaled"""
    scmap = src.getBestCmap(); cmap = f.getBestCmap(); added = []
    for cp in cps:
        if cp in cmap or cp not in scmap:
            continue
        sg = scmap[cp]
        gl = draw_from(src, sg, (scale, 0, 0, scale, 0, dy))
        adv = otRound(src['hmtx'][sg][0] * scale)
        if embolden and gl.numberOfContours > 0:
            new = embolden_xy(list(gl.coordinates), gl.endPtsOfContours, embolden, embolden)
            xmin = min(p[0] for p in new)
            ox = min(p[0] for p in gl.coordinates)
            new = [(x - (xmin - ox), y - otRound(embolden / 2)) for x, y in new]
            gl.coordinates = GlyphCoordinates(new)
        name = f'uni{cp:04X}' if cp <= 0xFFFF else f'u{cp:05X}'
        put_glyph(f, name, gl, adv, cp); added.append(cp)
    if log is not None:
        log.append(f"  symbols taken from {label} (scaled x{scale:.3f}" + (f", emboldened {embolden}" if embolden else '') + f"): {len(added)} " + ''.join(chr(c) for c in added))
    return added
