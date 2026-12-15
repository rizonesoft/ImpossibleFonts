"""small_sizes.py OUT.png TEXT FONT... -- hinted rendering at 9 to 16 px, one block per font."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, text, fonts = sys.argv[1], sys.argv[2], sys.argv[3:]
sizes = (9, 10, 11, 12, 13, 14, 16)
H = sum(s + 6 for s in sizes) * len(fonts) + 10
img = Image.new("L", (1100, H), 255); d = ImageDraw.Draw(img); y = 5
for fp in fonts:
    for px in sizes:
        d.text((5, y), f"{px}px {text}", font=ImageFont.truetype(fp, px), fill=0); y += px + 6
img.save(out)
