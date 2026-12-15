"""render glyphs of a font to sheet PNGs: glyph_sheet.py FONT OUTPREFIX [glyph names...] (default: all)"""
import sys, freetype, math
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
if len(sys.argv) < 3: sys.exit(__doc__)
path, out = sys.argv[1], sys.argv[2]
names = sys.argv[3:]
tt = TTFont(path); order = tt.getGlyphOrder()
if names == ['@new']:
    names = [l.strip() for l in open(out + '.list')]
if not names:
    names = order
face = freetype.Face(path)
S = 64  # pixel size of em
upm = tt['head'].unitsPerEm
asc = tt['hhea'].ascent
cell_w, cell_h = 150, 150
cols = 12
lab = ImageFont.load_default()
per = cols * 8
for page in range(math.ceil(len(names) / per)):
    chunk = names[page * per:(page + 1) * per]
    img = Image.new('L', (cols * cell_w, math.ceil(len(chunk) / cols) * cell_h), 255)
    d = ImageDraw.Draw(img)
    face.set_pixel_sizes(0, S)
    for i, n in enumerate(chunk):
        gi = order.index(n)
        x0, y0 = (i % cols) * cell_w, (i // cols) * cell_h
        face.load_glyph(gi, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        bm = face.glyph.bitmap
        adv = tt['hmtx'][n][0] * S / upm
        ox = x0 + 30
        base = y0 + 20 + int(asc * S / upm * 0.9) + 10
        d.line([(ox, y0 + 15), (ox, y0 + 125)], fill=200)
        d.line([(ox + adv, y0 + 15), (ox + adv, y0 + 125)], fill=200)
        d.line([(x0 + 5, base), (x0 + cell_w - 5, base)], fill=220)
        if bm.width:
            g = Image.frombytes('L', (bm.width, bm.rows), bytes(bm.buffer)) if bm.pitch == bm.width else \
                Image.frombytes('L', (bm.width, bm.rows), bytes(bytearray(b for r in range(bm.rows) for b in bm.buffer[r*bm.pitch:r*bm.pitch+bm.width])))
            g = Image.eval(g, lambda v: 255 - v)
            img.paste(g, (int(ox + face.glyph.bitmap_left), base - face.glyph.bitmap_top), Image.eval(g, lambda v: 255 - v))
        d.text((x0 + 3, y0 + cell_h - 14), n[:24], fill=0, font=lab)
    img.save(f'{out}-{page:02d}.png')
print('pages', math.ceil(len(names) / per))
