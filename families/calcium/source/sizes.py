"""Hinted text at 11 to 20 px, all four styles. usage: python3 -I sizes.py TTF_DIR OUT.png"""
import sys, freetype
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:3]
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
txt = 'Handgloves 1,234.56 quick brown fox: Ąę ạặ ƒ ₦'
rows = []
for st in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
    face = freetype.Face(f'{d}/Calcium-{st}.ttf')
    for px in (11, 12, 13, 14, 16, 18, 20):
        face.set_pixel_sizes(0, px)
        h = int(px * 1.6) + 4; W = 900
        im = Image.new('L', (W, h), 255); x = 150; base = int(px * 1.2)
        ImageDraw.Draw(im).text((6, base - 12), f'{st} {px}px', font=lab, fill=110)
        for ch in txt:
            face.load_char(ch, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL)
            g = face.glyph; bm = g.bitmap
            if bm.width and bm.rows:
                gi = Image.frombytes('L', (bm.width, bm.rows), bytes(bm.buffer)) if bm.pitch == bm.width else Image.frombytes('L', (bm.pitch, bm.rows), bytes(bm.buffer)).crop((0, 0, bm.width, bm.rows))
                im.paste(0, (x + g.bitmap_left, base - g.bitmap_top), gi)
            x += g.advance.x >> 6
        rows.append(im)
H = sum(r.height for r in rows); o = Image.new('L', (900, H), 255); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(out)
