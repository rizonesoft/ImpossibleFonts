"""Rendering helpers: glyph sheets and shaped text samples (uharfbuzz + freetype)."""
import sys, math, freetype, uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
LABEL = ImageFont.load_default()

def raster(face, gid, px, hinting=False):
    face.set_pixel_sizes(0, px)
    flags = freetype.FT_LOAD_RENDER | (freetype.FT_LOAD_DEFAULT if hinting else freetype.FT_LOAD_NO_HINTING)
    face.load_glyph(gid, flags)
    b = face.glyph.bitmap
    img = Image.new("L", (max(b.width,1), max(b.rows,1)), 0)
    if b.width and b.rows:
        img = Image.frombytes("L", (b.width, b.rows), bytes(b.buffer)) if b.pitch == b.width else Image.frombytes("L",(b.width,b.rows),bytes(bytearray(b.buffer)))
    return img, face.glyph.bitmap_left, face.glyph.bitmap_top, face.glyph.advance.x/64

def sheet(path, out, names=None, px=40, cols=20, title=""):
    tt = TTFont(path); order = tt.getGlyphOrder()
    rev = {}
    for c, g in tt.getBestCmap().items(): rev.setdefault(g, c)
    if names is None: names = order
    face = freetype.Face(path)
    cw, ch = int(px*2.2), int(px*2.4)
    rows = math.ceil(len(names)/cols)
    img = Image.new("L", (cols*cw, rows*ch+20), 255); d = ImageDraw.Draw(img)
    d.text((4,4), title, fill=0, font=LABEL)
    upm = tt["head"].unitsPerEm; asc = tt["hhea"].ascent
    for i, n in enumerate(names):
        gid = order.index(n)
        x0, y0 = (i%cols)*cw, (i//cols)*ch+20
        base = y0 + int(px*1.35)
        adv = tt["hmtx"][n][0]*px/upm
        ox = x0 + int((cw-adv)/2)
        d.line([(ox, base),(ox+adv, base)], fill=200)
        d.line([(ox, base-int(px*1.1)),(ox, base+int(px*0.35))], fill=225); d.line([(ox+adv, base-int(px*1.1)),(ox+adv, base+int(px*0.35))], fill=225)
        g, l, t, _ = raster(face, gid, px)
        inv = Image.eval(g, lambda v: 255-v)
        img.paste(inv, (ox+l, base-t), g)
        lab = (f"{rev[n]:04X}" if n in rev else n)[:14]
        d.text((x0+2, y0+ch-14), lab, fill=90, font=LABEL)
        d.rectangle([x0, y0, x0+cw-1, y0+ch-1], outline=230)
    img.save(out)

def shape(path, text, features=None, px=24):
    blob = hb.Blob.from_file_path(path); face = hb.Face(blob); font = hb.Font(face)
    upm = face.upem; font.scale = (upm, upm)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return buf.glyph_infos, buf.glyph_positions, upm

def text_image(lines, width=1400, bg=255):
    """lines: list of (fontpath, text, px, features, hinting) -> image"""
    rows = []
    for path, text, px, feats, hinting in lines:
        infos, poss, upm = shape(path, text, feats)
        face = freetype.Face(path)
        h = int(px*1.6)+4
        im = Image.new("L", (width, h), bg)
        x = 6.0; base = int(px*1.15)+2
        for inf, pos in zip(infos, poss):
            g, l, t, _ = raster(face, inf.codepoint, px, hinting)
            gx = x + pos.x_offset*px/upm; gy = base - pos.y_offset*px/upm
            if g.size[0] > 1:
                im.paste(Image.eval(g, lambda v: 255-v), (int(round(gx))+l, int(round(gy))-t), g)
            x += pos.x_advance*px/upm
            if x > width: break
        rows.append(im)
    out = Image.new("L", (width, sum(r.size[1] for r in rows)), bg)
    y = 0
    for r in rows: out.paste(r, (0, y)); y += r.size[1]
    return out
