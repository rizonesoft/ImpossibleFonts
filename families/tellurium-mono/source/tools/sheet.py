"""sheet.py FONT OUT.png SIZE COLS [wght] -- codepoints read from stdin (hex, whitespace separated)
Draws each glyph in its own cell box (advance x line height) so joins and cell fit are visible."""
import sys
from PIL import Image, ImageDraw, ImageFont
fp, out, size, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
wght = float(sys.argv[5]) if len(sys.argv) > 5 else None
cps = [int(x, 16) for x in sys.stdin.read().split()]
f = ImageFont.truetype(fp, size)
if wght: f.set_variation_by_axes([wght])
asc, desc = f.getmetrics()
adv = f.getlength("0")
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 9)
cw, ch = int(adv) + 30, asc + desc + 14
rows = (len(cps) + cols - 1) // cols
img = Image.new("RGB", (cols * cw + 10, rows * ch + 10), "white"); d = ImageDraw.Draw(img)
for i, cp in enumerate(cps):
    x, y = 5 + (i % cols) * cw, 5 + (i // cols) * ch
    d.text((x, y), f"{cp:04X}", font=lab, fill=(150, 150, 150))
    gx, gy = x + 2, y + 12
    d.rectangle([gx, gy, gx + adv, gy + asc + desc], outline=(255, 170, 170))
    d.text((gx, gy), chr(cp), font=f, fill="black")
img.save(out); print(out, img.size)
