#!/usr/bin/env python3
"""Review sheet for Molybdenum: every slot at a few sizes, plus a check box, a radio button and
caption buttons put together from their layers, the way Windows draws them.
Usage: python3 -I sheet_molyb.py FONT.ttf OUT.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
font, out = sys.argv[1], sys.argv[2]
slots = '0123456789Wabcdefghijklmnopqrstuvwxy'
sizes = [11, 13, 16, 20, 24, 32]
W, H = 1500, 120 + len(sizes) * 46 + 150
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
lab = ImageFont.load_default()
d.text((10, 8), 'Molybdenum: slots ' + slots, fill='black', font=lab)
y = 40
for s in sizes:
    f = ImageFont.truetype(font, s, encoding='symb')
    d.text((10, y + 4), f'{s}px', fill='grey', font=lab)
    x = 60
    for ch in slots:
        d.text((x, y), chr(0xF000 + ord(ch)), font=f, fill='black'); x += int(s * 1.25)
    y += max(s + 14, 30)
y += 20
def layer(x, y, size, parts):
    f = ImageFont.truetype(font, size, encoding='symb')
    for ch, col in parts:
        d.text((x, y), chr(0xF000 + ord(ch)), font=f, fill=col)
x = 60
for size in (13, 16, 26, 44):
    # check box: outer frame, inner frame, face, check
    layer(x, y, size, [('g', (255, 255, 255)), ('e', (160, 160, 160)), ('f', (255, 255, 255)),
                       ('c', (64, 64, 64)), ('d', (212, 208, 200)), ('b', 'black')])
    d.rectangle((x - 4, y - 4, x + size + 4, y + size + 4), outline=(230, 230, 230))
    # radio button
    layer(x + size + 30, y, size, [('n', (255, 255, 255)), ('j', (160, 160, 160)), ('k', (255, 255, 255)),
                                   ('l', (64, 64, 64)), ('m', (212, 208, 200)), ('i', 'black')])
    # caption buttons on a grey button face
    bx = x + 2 * size + 60
    for ch in '012rs':
        d.rectangle((bx, y, bx + size, y + size), fill=(212, 208, 200))
        layer(bx, y, size, [(ch, 'black')]); bx += size + 6
    for light, shadow in ('op', 'xy'):
        d.rectangle((bx, y, bx + size, y + size), fill=(212, 208, 200))
        layer(bx, y, size, [(light, 'white'), (shadow, (128, 128, 128))])
        bx += size + 6
    x = bx + 36
d.text((10, H - 30), 'Grey backgrounds and layer colours imitate the classic look; the font itself only draws black shapes.', fill='grey', font=lab)
im.save(out); print('wrote', out)
