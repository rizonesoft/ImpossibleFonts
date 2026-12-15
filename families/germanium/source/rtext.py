"""render lines of text with features: rtext.py OUT.png SIZE 'font|features|text' ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, size = sys.argv[1], int(sys.argv[2])
rows = [a.split('|', 2) for a in sys.argv[3:]]
H = int(size * 1.6); W = 1800
img = Image.new('L', (W, H * len(rows) + 10), 255); d = ImageDraw.Draw(img)
for i, (fp, feats, txt) in enumerate(rows):
    f = ImageFont.truetype(fp, size, layout_engine=ImageFont.Layout.RAQM)
    fl = [x for x in feats.split(',') if x]
    d.text((10, 5 + i * H), txt, font=f, fill=0, features=fl or None)
img.save(out)
