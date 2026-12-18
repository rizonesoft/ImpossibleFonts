#!/usr/bin/env python3
"""Build Molybdenum, the Impossible OS stand-in for Marlett (the font Windows draws window
buttons, menu checks, radio buttons, check boxes and scroll arrows with).

Usage: python3 -I build_molybdenum.py OUT.ttf [glyph-table.csv]

Every drawing is new and made here from rectangles, triangles and circles; nothing comes from
Marlett. Placement is checked separately with Windows GDI. The slot list is from public listings of Marlett's characters
(see ../docs/README.md). Each glyph fills a square em, so a font sized to a button's height
fills the button as Marlett does. Cmap: Windows symbol (3,0) at U+F0xx and the Mac (1,0)
mirror at 0xxx, as symbol fonts are built.
"""
import sys, math, csv
import pathops
from fontTools.ttLib import newTable
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4, cmap_format_0

UPM = 2048
E = UPM                     # all glyphs are one em wide and one em tall
U, I, D, X = pathops.PathOp.UNION, pathops.PathOp.INTERSECTION, pathops.PathOp.DIFFERENCE, pathops.PathOp.XOR

def P(x, y): return (x * E, y * E)
def op(a, b, k): return pathops.op(a, b, k, fix_winding=True, keep_starting_points=False)
def union(*ps):
    out = pathops.Path()
    for p in ps: out = op(out, p, U)
    return out

def poly(*pts):
    p = pathops.Path(); pen = p.getPen(); pen.moveTo(P(*pts[0]))
    for q in pts[1:]: pen.lineTo(P(*q))
    pen.closePath(); return p

def rect(x0, y0, x1, y1): return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))

def disk(cx, cy, r):
    k = 0.5522847498 * r; p = pathops.Path(); pen = p.getPen()
    pen.moveTo(P(cx + r, cy))
    pen.curveTo(P(cx + r, cy + k), P(cx + k, cy + r), P(cx, cy + r))
    pen.curveTo(P(cx - k, cy + r), P(cx - r, cy + k), P(cx - r, cy))
    pen.curveTo(P(cx - r, cy - k), P(cx - k, cy - r), P(cx, cy - r))
    pen.curveTo(P(cx + k, cy - r), P(cx + r, cy - k), P(cx + r, cy))
    pen.closePath(); return p

def ring(cx, cy, r0, r1): return op(disk(cx, cy, r0), disk(cx, cy, r1), D)

def stroke(points, w, cap=False):
    """Polyline of width w with mitred joins (square ends when cap)."""
    out = pathops.Path()
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L * w / 2, dx / L * w / 2
        ex, ey = (dx / L * w / 2, dy / L * w / 2) if cap else (0, 0)
        out = op(out, poly((x0 + nx - ex, y0 + ny - ey), (x1 + nx + ex, y1 + ny + ey),
                           (x1 - nx + ex, y1 - ny + ey), (x0 - nx - ex, y0 - ny - ey)), U)
    for (x, y) in points[1:-1]:          # round the inside of each join, square the outside
        out = op(out, disk(x, y, w / 2), U)
    return out

def tri(a, b, c): return poly(a, b, c)
CX = CY = 0.5

G = {}   # code -> (glyph name, Unicode look-alike or '', description, path)
def add(ch, name, uni, desc, path): G[ord(ch)] = (name, uni, desc, path)

# --- caption (title-bar) buttons ------------------------------------------------
add('0', 'minimize', 'U+1F5D5', 'Minimize button', rect(0.15, 0.12, 0.62, 0.24))
add('1', 'maximize', 'U+1F5D6', 'Maximize button',
    op(rect(0.09, 0.18, 0.86, 0.86), rect(0.17, 0.26, 0.78, 0.71), D))
back = op(rect(0.32, 0.40, 0.86, 0.86), rect(0.39, 0.47, 0.79, 0.73), D)
front_outer = rect(0.09, 0.18, 0.63, 0.58)
front = op(front_outer, rect(0.16, 0.25, 0.56, 0.45), D)
add('2', 'restore', 'U+1F5D7', 'Restore button', union(op(back, front_outer, D), front))
add('r', 'close', 'U+1F5D9', 'Close button',
    op(union(stroke([(0.14, 0.14), (0.83, 0.83)], 0.125), stroke([(0.14, 0.83), (0.83, 0.14)], 0.125)),
       rect(0.14, 0.14, 0.83, 0.83), I))
# help: question mark built from a ring, a neck and a dot
qr = ring(0.5, 0.63, 0.27, 0.15)
qtop = op(qr, rect(0, 0.63, 1, 1), I)
qright = op(qr, rect(0.5, 0.50, 1, 0.63), I)
neck = poly((0.455, 0.38), (0.545, 0.38), (0.545, 0.445), (0.67, 0.53), (0.60, 0.585), (0.455, 0.49))
add('s', 'help', 'U+2753', 'Help (?) button', union(qtop, qright, neck, rect(0.44, 0.07, 0.56, 0.20)))

# --- arrows ---------------------------------------------------------------------------
add('3', 'arrowleft', 'U+23F4', 'Scroll arrow left', tri((0.26, 0.50), (0.56, 0.24), (0.56, 0.76)))
add('4', 'arrowright', 'U+23F5', 'Scroll arrow right', tri((0.63, 0.50), (0.37, 0.24), (0.37, 0.76)))
add('5', 'arrowup', 'U+23F6', 'Scroll arrow up', tri((0.50, 0.63), (0.24, 0.37), (0.76, 0.37)))
add('6', 'arrowdown', 'U+23F7', 'Scroll arrow down / drop-down', tri((0.50, 0.37), (0.24, 0.63), (0.76, 0.63)))
add('7', 'arrowdownbar', 'U+2B73', 'Down arrow to bar',
    union(tri((0.50, 0.40), (0.21, 0.76), (0.79, 0.76)), rect(0.27, 0.26, 0.73, 0.33)))
add('8', 'submenuright', 'U+1F782', 'Small right arrow (submenu)', tri((0.40, 0.29), (0.40, 0.71), (0.61, 0.50)))
add('9', 'smalldown', 'U+1F783', 'Small down arrow', tri((0.29, 0.60), (0.71, 0.60), (0.50, 0.39)))
add('w', 'submenuleft', 'U+1F780', 'Small left arrow (submenu, right-to-left)', tri((0.60, 0.29), (0.60, 0.71), (0.39, 0.50)))
add('t', 'spinup', 'U+2BC5', 'Spin button up', tri((0.18, 0.40), (0.76, 0.40), (0.47, 0.72)))
add('u', 'spindown', 'U+2BC6', 'Spin button down', tri((0.18, 0.54), (0.76, 0.54), (0.47, 0.24)))
add('v', 'arrowupdown', 'U+2B0D', 'Up-down arrow',
    union(tri((0.18, 0.60), (0.78, 0.60), (0.48, 0.89)), tri((0.18, 0.40), (0.78, 0.40), (0.48, 0.16)),
          rect(0.45, 0.39, 0.55, 0.61)))

# --- window picture (a plain window, not any company's logo) ------------------------------
add('W', 'window', 'U+1FA9F', 'Window picture',
    op(union(op(rect(0.10, 0.03, 0.90, 0.69), rect(0.165, 0.095, 0.835, 0.54), D), rect(0.10, 0.54, 0.90, 0.69)),
       union(rect(0.20, 0.57, 0.50, 0.66), rect(0.70, 0.57, 0.76, 0.66), rect(0.62, 0.57, 0.68, 0.66)), D))

# --- check marks -------------------------------------------------------------------------
add('a', 'checkheavy', 'U+2714', 'Menu check mark', stroke([(0.22, 0.52), (0.40, 0.33), (0.70, 0.67)], 0.15))
add('b', 'check', 'U+2713', 'Check box check mark', stroke([(0.27, 0.52), (0.42, 0.37), (0.73, 0.68)], 0.10))

# --- check box frame: 15-unit grid; e/f outer ring, c/d inner ring, g face -------------
t = 1 / 15
add('e', 'boxoutertl', 'U+23BE', 'Check box outer frame, top and left',
    union(rect(0, 1 - t, 1 - t, 1), rect(0, t, t, 1)))
add('f', 'boxouterbr', 'U+23CC', 'Check box outer frame, bottom and right',
    union(rect(0, 0, 1, t), rect(1 - t, 0, 1, 1)))
add('c', 'boxinnertl', 'U+1FB7D', 'Check box inner frame, top and left',
    union(rect(t, 1 - 2 * t, 1 - 2 * t, 1 - t), rect(t, 2 * t, 2 * t, 1 - t)))
add('d', 'boxinnerbr', 'U+1FB7F', 'Check box inner frame, bottom and right',
    union(rect(t, t, 1 - t, 2 * t), rect(1 - 2 * t, t, 1 - t, 1 - t)))
add('g', 'boxface', 'U+2B1B', 'Check box face', rect(2 * t, 2 * t, 1 - 2 * t, 1 - 2 * t))

# --- radio button: 12-unit grid; j/k outer ring halves, l/m inner ring halves, n face, i dot ---
s = 1 / 12

def bezel(outer, inner, top):
    # Identical vertices on each shared edge, including the diagonal split.
    def arc(radius):
        start = 8 if top else 40
        return [(CX + radius * math.cos((i + 0.35) * math.pi / 32),
                 CY + radius * math.sin((i + 0.35) * math.pi / 32))
                for i in range(start, start + 33)]
    return poly(*arc(outer), *reversed(arc(inner)))

add('j', 'radioouterTL', 'U+25DC', 'Radio button outer ring, top-left half', bezel(0.5, 0.5 - s, True))
add('k', 'radioouterBR', 'U+25DE', 'Radio button outer ring, bottom-right half', bezel(0.5, 0.5 - s, False))
add('l', 'radioinnerTL', 'U+25DC', 'Radio button inner ring, top-left half', bezel(0.5 - s, 0.5 - 2 * s, True))
add('m', 'radioinnerBR', 'U+25DE', 'Radio button inner ring, bottom-right half', bezel(0.5 - s, 0.5 - 2 * s, False))
add('n', 'radioface', 'U+2B24', 'Radio button face', disk(CX, CY, 0.5 - 2 * s))
add('i', 'radiodot', 'U+25CF', 'Radio button dot (selected)', disk(CX, CY, 2 * s))
add('h', 'menubullet', 'U+2022', 'Menu radio bullet', disk(CX, CY, 0.20))

# --- size grip: three ridges in the corner; o light lines, p shadow lines; x/y mirrored -----
def grip(light, mirror):
    out = pathops.Path(); g = 1 / 17
    for k in range(3):
        lo, hi = ((4 * k + 3) * g, (4 * k + 4) * g) if light else ((4 * k + 1) * g, (4 * k + 3) * g)
        # band between the lines (1-x)+y = lo and = hi, i.e. distance from the bottom-right corner
        out = op(out, poly((1 - lo, 0), (1 - hi, 0), (1, hi), (1, lo)), U)
    out = op(out, rect(0, 0, 1, 1), I)
    if mirror:
        q = pathops.Path(); from fontTools.pens.transformPen import TransformPen
        out.draw(TransformPen(q.getPen(), (-1, 0, 0, 1, E, 0))); out = q
    return out
add('o', 'griplight', 'U+1FB9E', 'Size grip, light lines', grip(True, False))
add('p', 'gripshadow', 'U+1FB9E', 'Size grip, shadow lines', grip(False, False))
add('x', 'griplightrtl', 'U+1FB9F', 'Size grip for right-to-left windows, light lines', grip(True, True))
add('y', 'gripshadowrtl', 'U+1FB9F', 'Size grip for right-to-left windows, shadow lines', grip(False, True))

add('q', 'line', 'U+2500', 'Horizontal line', rect(0.33, 0.465, 0.61, 0.535))

# ---------------------------------------------------------------------------------------
def to_glyph(p):
    p = pathops.simplify(p, fix_winding=True, keep_starting_points=False)
    pen = TTGlyphPen(None); p.draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=False)); return pen.glyph()

order = ['.notdef', 'space'] + [G[c][0] for c in sorted(G)]
glyf = {'.notdef': to_glyph(op(rect(0.1, 0.1, 0.9, 0.9), rect(0.17, 0.17, 0.83, 0.83), D)),
        'space': TTGlyphPen(None).glyph()}
metrics = {'.notdef': (E, round(0.1 * E)), 'space': (E, 0)}
for c in sorted(G):
    n, u, d, p = G[c]; glyf[n] = to_glyph(p)
    bp = BoundsPen(None); p.draw(bp); metrics[n] = (E, round(bp.bounds[0]))

fb = FontBuilder(UPM, isTTF=True)
fb.setupGlyphOrder(order); fb.setupCharacterMap({}); fb.setupGlyf(glyf); fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=E, descent=0, lineGap=0)
fb.setupNameTable({
    'copyright': 'Copyright 2026 Rizonetech / Impossible OS.',
    'familyName': 'Molybdenum', 'styleName': 'Regular', 'uniqueFontIdentifier': '1.001;RZNT;Molybdenum-Regular',
    'fullName': 'Molybdenum Regular', 'version': 'Version 1.001', 'psName': 'Molybdenum-Regular',
    'manufacturer': 'Rizonetech / Impossible OS', 'designer': 'Rizonetech / Impossible OS',
    'description': 'Interface symbol font for Impossible OS, standing in for Marlett: window buttons, menu checks, radio buttons, check boxes, scroll arrows and size grips in the same slots. All drawings are new.',
    'vendorURL': 'https://rizonetech.com', 'designerURL': 'https://rizonetech.com',
    'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
    'licenseInfoURL': 'https://openfontlicense.org'}, mac=False)
fb.setupOS2(sTypoAscender=E, sTypoDescender=0, sTypoLineGap=0, usWinAscent=E, usWinDescent=0,
            achVendID='RZNT', fsType=0, version=4, fsSelection=0x40 | 0x80, usWeightClass=400, usWidthClass=5,
            ulCodePageRange1=1 << 31, ulCodePageRange2=0, ulUnicodeRange1=0, ulUnicodeRange2=0, ulUnicodeRange3=0,
            ulUnicodeRange4=0, sxHeight=0, sCapHeight=0, usDefaultChar=0, usBreakChar=0x20, usMaxContext=0,
            usFirstCharIndex=0xF020, usLastCharIndex=0xF000 + max(G))
fb.setupPost(keepGlyphNames=True, underlinePosition=-round(0.1 * E), underlineThickness=round(0.05 * E))
f = fb.font
from fontTools.ttLib.tables.O_S_2f_2 import Panose
pn = Panose(); pn.bFamilyType = 5
for k in ('bSerifStyle', 'bWeight', 'bProportion', 'bContrast', 'bStrokeVariation', 'bArmStyle', 'bLetterForm', 'bMidline', 'bXHeight'):
    setattr(pn, k, 0)
pn.bProportion = 3   # pictorial family: Spacing 3 = every glyph the same width
f['OS/2'].panose = pn; f['OS/2'].xAvgCharWidth = E; f['post'].isFixedPitch = 1
c = newTable('cmap'); c.tableVersion = 0
t3 = cmap_format_4(4); t3.platformID, t3.platEncID, t3.language = 3, 0, 0
t3.cmap = {0xF020: 'space', **{0xF000 + k: G[k][0] for k in G}}
t1 = cmap_format_0(0); t1.platformID, t1.platEncID, t1.language = 1, 0, 0
t1.cmap = {i: '.notdef' for i in range(256)}; t1.cmap[0x20] = 'space'
for k in G: t1.cmap[k] = G[k][0]
c.tables = [t1, t3]; f['cmap'] = c
f['head'].fontRevision = 1.001; f['head'].created = f['head'].modified = 3880180800
gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; f['gasp'] = gasp
f.save(sys.argv[1])
if len(sys.argv) > 2:
    with open(sys.argv[2], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['code', 'character', 'symbol_pua', 'glyph_name', 'what_it_is', 'unicode_look_alike'])
        for k in sorted(G):
            n, u, d, _ = G[k]; w.writerow([f'0x{k:02X}', chr(k), f'U+F0{k:02X}', n, d, u])
print('wrote', sys.argv[1], len(order), 'glyphs')
