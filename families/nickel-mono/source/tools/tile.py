"""tile.py FONT OUT.png [wght] -- render text from stdin as a terminal would: fixed rows of ascent+descent, at several sizes."""
import sys
from PIL import Image, ImageDraw, ImageFont
fp, out = sys.argv[1], sys.argv[2]
wght = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "-" else None
sizes = [int(s) for s in (sys.argv[4].split(",") if len(sys.argv) > 4 else ["12", "14", "16", "32"])]
text = sys.stdin.read().rstrip("\n").split("\n")
blocks = []
for s in sizes:
    f = ImageFont.truetype(fp, s)
    if wght: f.set_variation_by_axes([wght])
    a, d = f.getmetrics(); blocks.append((f, a + d, s))
Wd = int(max(f.getlength(max(text, key=len)) for f, _, _ in blocks)) * 1 + 40
Ht = sum(lh * len(text) + 24 for _, lh, _ in blocks) + 10
img = Image.new("L", (len(sizes) and Wd, Ht), 255); dr = ImageDraw.Draw(img)
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
y = 5
for f, lh, s in blocks:
    dr.text((5, y), f"{s}px", font=lab, fill=120); y += 14
    for line in text:
        x = 5
        for chh in line:   # place each char on the cell grid, like a terminal
            dr.text((x, y), chh, font=f, fill=0); x += f.getlength("0")
        y += lh
    y += 10
img.save(out); print(out, img.size)
