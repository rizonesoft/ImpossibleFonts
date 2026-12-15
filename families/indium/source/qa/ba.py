"""Before/after image: rows of 'LABEL|FONT|SIZE|features|text', label drawn at left, cropped to content.
usage: ba.py OUT.png ROW... [--hint]"""
import sys, uharfbuzz as hb, freetype
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; HINT = "--hint" in sys.argv; specs = [s for s in sys.argv[2:] if s != "--hint"]
lab = ImageFont.truetype("/home/user/src/inter-rel/x/extras/ttf/Inter-Medium.ttf", 15)
rows = []; LW = 90
for spec in specs:
    label, fp, size, feats, text = spec.split("|", 4); size = float(size)
    face = hb.Face(hb.Blob.from_file_path(fp)); ft = freetype.Face(fp); font = hb.Font(face)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    fd = {t.strip(): True for t in feats.split(",") if t.strip()}
    hb.shape(font, buf, fd); ft.set_char_size(int(size * 64)); sc = size / face.upem
    h = int(size * 1.5) + 8; img = Image.new("L", (3000, h), 255); d = ImageDraw.Draw(img)
    d.text((8, h // 2 - 9), label, font=lab, fill=110)
    x = LW; base = int(size * 1.1) + 2
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | (0 if HINT else freetype.FT_LOAD_NO_HINTING))
        bm = ft.glyph.bitmap
        if bm.width:
            g = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            img.paste(0, (int(round(x + pos.x_offset * sc)) + ft.glyph.bitmap_left, base - ft.glyph.bitmap_top - int(pos.y_offset * sc)), g)
        x += round(pos.x_advance * sc) if HINT else pos.x_advance * sc
    rows.append((img, int(x) + 16))
W = max(w for _, w in rows); H = sum(i.height for i, _ in rows)
o = Image.new("L", (W, H), 255); y = 0
for i, _ in rows: o.paste(i.crop((0, 0, W, i.height)), (0, y)); y += i.height
o.save(out)
