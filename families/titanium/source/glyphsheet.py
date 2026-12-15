"""Render glyphs by name into grid sheets for hand checks.
usage: glyphsheet.py FONT OUTPREFIX [--new BASEFONT] [--cell N] [--cols N] [--per N]
--new BASE: only glyphs not in BASE."""
import sys, math, freetype
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]
font, out = a[0], a[1]
opts = dict(zip(a[2::2], a[3::2]))
cell = int(opts.get('--cell', 64)); cols = int(opts.get('--cols', 24)); per = int(opts.get('--per', 480))
tt = TTFont(font); order = tt.getGlyphOrder()
if '--new' in opts:
    base = set(TTFont(opts['--new']).getGlyphOrder()); names = [g for g in order if g not in base]
else:
    names = order
face = freetype.Face(font); face.set_pixel_sizes(0, int(cell * 0.62))
lab = ImageFont.load_default()
upm = tt['head'].unitsPerEm; asc = tt['hhea'].ascent
for p in range(0, len(names), per):
    chunk = names[p:p+per]; rows = math.ceil(len(chunk)/cols)
    im = Image.new('L', (cols*cell, rows*(cell+12)), 255); d = ImageDraw.Draw(im)
    for i, n in enumerate(chunk):
        x0 = (i % cols)*cell; y0 = (i//cols)*(cell+12)
        d.rectangle([x0, y0, x0+cell-1, y0+cell+11], outline=200)
        gid = tt.getGlyphID(n)
        face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        b = face.glyph.bitmap; adv = face.glyph.advance.x/64
        base_y = y0 + int(cell*0.72)
        ox = x0 + int((cell - adv)/2)
        d.line([x0+2, base_y, x0+cell-3, base_y], fill=225)
        d.line([ox, y0+4, ox, y0+cell-4], fill=235); d.line([ox+adv, y0+4, ox+adv, y0+cell-4], fill=235)
        if b.width:
            g = Image.frombytes('L', (b.width, b.rows), bytes(b.buffer))
            im.paste(0, (ox+face.glyph.bitmap_left, base_y-face.glyph.bitmap_top), g)
        d.text((x0+2, y0+cell), n[:11], fill=90, font=lab)
    im.save(f"{out}-{p//per+1}.png")
print(len(names), 'glyphs')
