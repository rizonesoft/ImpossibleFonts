"""Render a line from a variable font at several design coordinates. usage: vfproof.py OUT.png FONT 'text' 'wght=100,opsz=14' ..."""
import sys, uharfbuzz as hb, freetype
from fontTools.ttLib import TTFont
from PIL import Image
out, fp, text, *coords = sys.argv[1:]
tt = TTFont(fp); axes = [a.axisTag for a in tt["fvar"].axes]
face = hb.Face(hb.Blob.from_file_path(fp)); ft = freetype.Face(fp)
size = 40; rows = []
for c in coords:
    d = {k: float(v) for k, v in (x.split("=") for x in c.split(","))}
    font = hb.Font(face); font.set_variations(d)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(font, buf, {})
    ft.set_var_design_coords([d.get(a, next(x.defaultValue for x in tt["fvar"].axes if x.axisTag == a)) for a in axes])
    ft.set_char_size(size * 64); sc = size / face.upem
    img = Image.new("L", (2000, int(size * 1.6)), 255); x = 10.0; base = int(size * 1.15)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        bm = ft.glyph.bitmap
        if bm.width:
            g = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            img.paste(0, (int(x + pos.x_offset * sc) + ft.glyph.bitmap_left, base - ft.glyph.bitmap_top), g)
        x += pos.x_advance * sc
    rows.append(img)
H = sum(r.height for r in rows); o = Image.new("L", (2000, H), 255); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(out)
