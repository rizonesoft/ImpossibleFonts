"""Before/after comparison images: label column + shaped text rows."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render
from PIL import Image, ImageDraw, ImageFont
def pair(rows, out, width=1500, px=40, label_w=150):
    """rows: list of (label, fontpath, text, features)"""
    lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15) if __import__('os').path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default()
    ims = []
    for label, path, text, feats in rows:
        im = render.text_image([(path, text, px, feats, False)], width - label_w)
        row = Image.new('L', (width, im.size[1]), 255); row.paste(im, (label_w, 0))
        ImageDraw.Draw(row).text((8, im.size[1] // 2 - 8), label, fill=110, font=lab)
        ims.append(row)
    H = sum(i.size[1] for i in ims) + 6 * len(ims)
    o = Image.new('L', (width, H), 255); y = 0; d = ImageDraw.Draw(o)
    for i, r in enumerate(ims):
        o.paste(r, (0, y)); y += r.size[1] + 6
        if i % 2 == 1 and i < len(ims) - 1: d.line([(0, y - 3), (width, y - 3)], fill=215)
    o.save(out)
