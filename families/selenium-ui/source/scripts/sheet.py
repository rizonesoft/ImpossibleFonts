"""Glyph sheets: every glyph of a font in a grid, with name labels, baseline/x-height/cap lines.
usage: sheet.py FONT OUTPREFIX [--cols 14] [--cell 150] [--per 182] [--only name1,name2]"""
import sys, argparse, math
import freetype
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
ap = argparse.ArgumentParser(); ap.add_argument("font"); ap.add_argument("out")
ap.add_argument("--cols", type=int, default=14); ap.add_argument("--cell", type=int, default=150)
ap.add_argument("--per", type=int, default=182); ap.add_argument("--only", default="")
ap.add_argument("--start", type=int, default=0)
a = ap.parse_args()
tt = TTFont(a.font); order = tt.getGlyphOrder(); upem = tt["head"].unitsPerEm
os2 = tt["OS/2"]; xh = getattr(os2, "sxHeight", 0) or 0; ch = getattr(os2, "sCapHeight", 0) or 0
rev = {}
for cp, gn in tt.getBestCmap().items(): rev.setdefault(gn, cp)
names = order[a.start:]
if a.only: names = [n for n in a.only.split(",") if n in order]
ft = freetype.Face(a.font)
C = a.cell; size = int(C * 0.45)
ft.set_char_size(size * 64)
sc = size / upem
try: lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
except Exception: lab = ImageFont.load_default()
pages = [names[i:i + a.per] for i in range(0, len(names), a.per)]
for pi, page in enumerate(pages):
    rows = math.ceil(len(page) / a.cols)
    img = Image.new("L", (a.cols * C, rows * C), 255); d = ImageDraw.Draw(img)
    for k, gn in enumerate(page):
        cx, cy = (k % a.cols) * C, (k // a.cols) * C
        base = cy + int(C * 0.68)
        d.rectangle([cx, cy, cx + C - 1, cy + C - 1], outline=200)
        gid = tt.getGlyphID(gn)
        ft.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        adv = ft.glyph.advance.x / 64
        x0 = cx + (C - adv) / 2
        for yy, col in ((0, 150), (xh, 215), (ch, 215)):
            if yy or col == 150:
                y = base - int(yy * sc); d.line([cx + 2, y, cx + C - 3, y], fill=col)
        d.line([x0, cy + 14, x0, cy + C - 14], fill=225); d.line([x0 + adv, cy + 14, x0 + adv, cy + C - 14], fill=225)
        bm = ft.glyph.bitmap
        if bm.width:
            g = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            img.paste(0, (int(x0) + ft.glyph.bitmap_left, base - ft.glyph.bitmap_top), g)
        label = gn if len(gn) <= 22 else gn[:21] + "…"
        d.text((cx + 3, cy + 2), label, fill=90, font=lab)
        if gn in rev: d.text((cx + 3, cy + C - 13), "U+%04X" % rev[gn], fill=130, font=lab)
    img.save(f"{a.out}-{pi + 1:02d}.png")
print(len(pages), "pages", len(names), "glyphs")
