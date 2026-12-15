"""Shape text with HarfBuzz (kerning, features) and rasterise with FreeType.
usage: proof.py OUT.png 'FONT|SIZE|features|text' ...   (one argument per line; \\n not supported)
add --hint to render with hinting (FreeType TrueType interpreter)."""
import sys
import uharfbuzz as hb, freetype
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; HINT = "--hint" in sys.argv
specs = [s for s in sys.argv[2:] if s != "--hint"]
try: lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
except Exception: lab = ImageFont.load_default()
rows = []; W = 2000
cache = {}
for spec in specs:
    fp, size, feats, text = spec.split("|", 3); size = float(size)
    if fp not in cache:
        blob = hb.Blob.from_file_path(fp); face = hb.Face(blob); cache[fp] = (face, freetype.Face(fp))
    face, ft = cache[fp]
    font = hb.Font(face); upem = face.upem; font.scale = (upem, upem)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    fd = {}
    for t in feats.split(","):
        t = t.strip()
        if not t: continue
        if "=" in t: k, v = t.split("="); fd[k] = int(v)
        else: fd[t.lstrip("-")] = not t.startswith("-")
    hb.shape(font, buf, fd)
    ft.set_char_size(int(size * 64))
    sc = size / upem
    img = Image.new("L", (W, int(size * 1.55) + 4), 255)
    x = 10.0; base = int(size * 1.12)
    flags = freetype.FT_LOAD_RENDER | (0 if HINT else freetype.FT_LOAD_NO_HINTING)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, flags)
        bm = ft.glyph.bitmap
        if bm.width:
            g = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            gx = int(round(x + pos.x_offset * sc)) + ft.glyph.bitmap_left
            gy = base - ft.glyph.bitmap_top - int(round(pos.y_offset * sc))
            img.paste(0, (gx, gy), g)
        x += (round(pos.x_advance * sc) if HINT else pos.x_advance * sc)
    rows.append(img)
H = sum(r.height for r in rows)
canvas = Image.new("L", (W, H), 255); y = 0
for r in rows: canvas.paste(r, (0, y)); y += r.height
canvas.save(out)
