"""big render of some characters: python3 zoom.py FONT OUT.png TEXT [px]"""
import sys
from PIL import Image, ImageDraw, ImageFont
font, out, text = sys.argv[1:4]; px = int(sys.argv[4]) if len(sys.argv) > 4 else 120
lines = text.split('|')
f = ImageFont.truetype(font, px)
W = max(int(f.getlength(l)) for l in lines) + 40
img = Image.new('L', (W, int(px * 1.5) * len(lines) + 20), 255); d = ImageDraw.Draw(img)
for i, l in enumerate(lines):
    d.text((20, 10 + i * int(px * 1.5)), l, font=f, fill=0)
img.save(out)
