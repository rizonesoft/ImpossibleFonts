#!/usr/bin/env python3
"""Draw review sheets for a symbol-encoded font (cmap 3,0).

Usage: python3 -I sheet.py FONT.ttf OUT_PREFIX [--size 64] [--compare OTHER.ttf]
Writes OUT_PREFIX-grid.png (every filled slot with its code), OUT_PREFIX-pieces.png (bracket,
brace and integral pieces stacked one per line at single line spacing) and OUT_PREFIX-text.png
(sample lines from 9 px to 48 px). With --compare, the grid shows the other font beside each
glyph (for private checks only; such sheets are not shipped).
"""
import sys, argparse
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ap = argparse.ArgumentParser(); ap.add_argument('font'); ap.add_argument('out')
ap.add_argument('--size', type=int, default=64); ap.add_argument('--compare'); ap.add_argument('--label', default='')
a = ap.parse_args()
f = TTFont(a.font); cm = f['cmap'].getcmap(3, 0).cmap
codes = sorted(c for c in cm if 0xF020 <= c <= 0xF0FF)
lab = ImageFont.load_default(size=13) if hasattr(ImageFont, 'load_default') else None

def fnt(path, size): return ImageFont.truetype(path, size, encoding='symb')

S = a.size; cols = 16; cw = S * (2 if a.compare else 1) + 40; ch = int(S * 1.6) + 22
rows = (len(codes) + cols - 1) // cols
img = Image.new('L', (cols * cw + 20, rows * ch + 50), 255); d = ImageDraw.Draw(img)
F = fnt(a.font, S); G = fnt(a.compare, S) if a.compare else None
d.text((10, 10), (a.label or a.font.split('/')[-1]) + (' | grey: comparison' if a.compare else ''), fill=0, font=lab)
for i, c in enumerate(codes):
    x = 10 + (i % cols) * cw; y = 40 + (i // cols) * ch
    d.rectangle([x, y, x + cw - 6, y + ch - 6], outline=210)
    d.text((x + 3, y + 2), f'{c - 0xF000:02X}', fill=120, font=lab)
    d.text((x + 10, y + 16), chr(c), fill=0, font=F)
    if G: d.text((x + 10 + S + 10, y + 16), chr(c), fill=150, font=G)
img.save(a.out + '-grid.png')

# stacked pieces: each column is one bracket built from top piece, 3 extenders and bottom piece
stacks = [(0xE6, 0xE7, 0xE8), (0xE9, 0xEA, 0xEB), (0xEC, 0xEF, 0xEE), (0xF3, 0xF4, 0xF5),
          (0xF6, 0xF7, 0xF8), (0xF9, 0xFA, 0xFB), (0xFC, 0xEF, 0xFE), (0x60, 0x60, 0x60)]
P = 48; asc = f['hhea'].ascent; desc = -f['hhea'].descent; upm = f['head'].unitsPerEm
line = P * (asc + desc) / upm
img = Image.new('L', (900, int(line * 9) + 60), 255); d = ImageDraw.Draw(img); FP = fnt(a.font, P)
d.text((10, 10), 'pieces stacked one per line at single spacing; the middle rows use E D/F D for braces', fill=0, font=lab)
for j, (tp, ex, bt) in enumerate(stacks[:7]):
    seq = [tp, ex, ex] + ([0xED if tp == 0xEC else 0xFD] if tp in (0xEC, 0xFC) else [ex]) + [ex, ex, bt]
    for k, cc in enumerate(seq):
        d.text((20 + j * 100, 40 + k * line), chr(0xF000 + cc), fill=0, font=FP)
# radical with its extender, arrows with extenders
d.text((720, 40), chr(0xF0D6) + chr(0xF060) * 3, fill=0, font=FP)
d.text((720, 40 + line * 2), chr(0xF0AC) + chr(0xF0BE) * 2 + chr(0xF0AE), fill=0, font=FP)
for k, cc in enumerate([0xAD, 0xBD, 0xBD, 0xAF]):
    d.text((760, 40 + (k + 3) * line), chr(0xF000 + cc), fill=0, font=FP)
img.save(a.out + '-pieces.png')

# text at several sizes; ASCII letters typed as in an old document using the Symbol font
lines = ['abgdezhqiklmnxoprstufcyw  ABGDEZHQIKLMNXOPRSTUFCYW', 'a + b = g  \xb3 \xa3 \xb9 \xbb \xb4 \xb8 \xb1 \xa5 \xb6 \xd1 \xe5 \xd5 \xf2 \xd6x',
         '\xae \xac \xad \xaf \xab \xde \xdc \xdb \xc5 \xc4 \xc6 \xc7 \xc8 \xcc \xcd \xc9 \xca \xce \xcf \xd0 \xd9 \xda \xd8',
         '\xa7 \xa8 \xa9 \xaa \xe0 \xe1x\xf1 \xd2\xd3\xd4 \xe2\xe3\xe4 \xa0 \xa6 \xc0 \xc1 \xc2 \xc3 \xbc \xb7 \xd7']
sizes = [9, 10, 11, 12, 13, 14, 16, 20, 28, 48]
H = sum((len(lines) if s in (12, 16, 28) else 2) * (int(s * 1.5) + 4) for s in sizes) + 40
img = Image.new('L', (1400, H), 255); d = ImageDraw.Draw(img); y = 10
for s in sizes:
    Fs = fnt(a.font, s)
    for t in (lines if s in (12, 16, 28) else lines[:2]):
        d.text((50, y), ''.join(chr(0xF000 + ord(ch_)) if ch_ != ' ' else chr(0xF020) for ch_ in t), fill=0, font=Fs)
        d.text((5, y), f'{s}px', fill=120, font=lab); y += int(s * 1.5) + 4
img = img.crop((0, 0, 1400, y + 10)); img.save(a.out + '-text.png')
print('wrote', a.out + '-grid.png', a.out + '-pieces.png', a.out + '-text.png')
