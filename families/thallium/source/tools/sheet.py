"""Glyph sheet: draw glyphs by name in a grid with baseline/cap guides.
usage: sheet.py OUT.png PX COLS font.ttf[,font2.ttf...] glyph,glyph,...|@new:BASE.ttf"""
import sys, freetype
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
out, px, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fonts = sys.argv[4].split(","); spec = sys.argv[5]
tt = TTFont(fonts[0]); order = tt.getGlyphOrder()
if spec.startswith("@new:"):
    base = set(TTFont(spec[5:]).getGlyphOrder()); names = [g for g in order if g not in base]
elif spec.startswith("@range:"):
    a, b = spec[7:].split("-"); names = order[int(a):int(b)]
else: names = spec.split(",")
idx = {g: i for i, g in enumerate(order)}
upem = tt['head'].unitsPerEm
cw = int(px * 1.25); ch = int(px * 1.55) + 14
rows = (len(names) + cols - 1) // cols
img = Image.new("RGB", (cols * cw * len(fonts), rows * ch), "white"); d = ImageDraw.Draw(img)
lbl = ImageFont.load_default()
faces = [freetype.Face(f) for f in fonts]
idxs = [{g: i for i, g in enumerate(TTFont(f).getGlyphOrder())} for f in fonts]
for f in faces: f.set_pixel_sizes(0, px)
asc = 0.78 * px
for n, g in enumerate(names):
    r, c = divmod(n, cols)
    for k, face in enumerate(faces):
        x0 = (c * len(fonts) + k) * cw; y0 = r * ch
        base = int(y0 + 12 + asc * 1.05)
        d.line([(x0, base), (x0 + cw - 2, base)], fill=(150, 200, 255))
        d.line([(x0, base - int(1409 / upem * px)), (x0 + cw - 2, base - int(1409 / upem * px))], fill=(255, 210, 160))
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=(225, 225, 225))
        d.text((x0 + 2, y0 + 1), g[:22], fill=(120, 120, 120), font=lbl)
        try:
            face.load_glyph(idxs[k][g], freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        except Exception: continue
        bm = face.glyph.bitmap
        advx = face.glyph.advance.x / 64
        ox = x0 + int((cw - advx) / 2)
        d.line([(ox, base - 4), (ox, base + 4)], fill=(255, 0, 0)); d.line([(ox + advx, base - 4), (ox + advx, base + 4)], fill=(255, 0, 0))
        if bm.width:
            gi = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            img.paste((0, 0, 0), (ox + face.glyph.bitmap_left, base - face.glyph.bitmap_top), gi)
img.save(out); print(out, len(names), "glyphs")
