"""Render lines of text with HarfBuzz + FreeType into a PNG for checking.
usage: render_text.py OUT.png SIZE 'fontpath|features|text' ...
"""
import sys
import uharfbuzz as hb, freetype
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

if len(sys.argv) < 4: sys.exit(__doc__)
out, size = sys.argv[1], int(sys.argv[2])
lines = [a.split("|", 2) for a in sys.argv[3:]]
W, pad = 2400, 20
rows = []
for fp, feats, text in lines:
    blob = hb.Blob.from_file_path(fp); face = hb.Face(blob); font = hb.Font(face)
    upem = face.upem; font.scale = (upem, upem)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    fd = {}
    for t in feats.split(","):
        if t: fd[t.strip("-")] = not t.startswith("-")
    hb.shape(font, buf, fd)
    ft = freetype.Face(fp); ft.set_pixel_sizes(0, size)
    sc = size / upem
    img = Image.new("L", (W, int(size * 1.6)), 255)
    x = pad * 1.0; base = int(size * 1.15)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_LIGHT)
        bm = ft.glyph.bitmap
        if bm.width:
            g = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            gx = int(round(x + pos.x_offset * sc)) + ft.glyph.bitmap_left
            gy = base - ft.glyph.bitmap_top - int(round(pos.y_offset * sc))
            img.paste(0, (gx, gy), g)
        x += pos.x_advance * sc
    rows.append(img)
H = sum(r.height for r in rows)
canvas = Image.new("L", (W, H), 255)
y = 0
for r in rows: canvas.paste(r, (0, y)); y += r.height
canvas.save(out)
