"""Render a 9-16 px waterfall of sample text (FreeType, hinted) at 2x pixel zoom.
usage: waterfall.py FONT OUT.png LABEL"""
import sys
from PIL import Image, ImageDraw, ImageFont
if len(sys.argv) < 4: sys.exit(__doc__)
font, out, label = sys.argv[1], sys.argv[2], sys.argv[3]
line3 = sys.argv[4] if len(sys.argv) > 4 else None
text = ['The quick brown fox jumps over the lazy dog. 0123456789',
        'Hamburgefonstiv ÆØÅ æøå ‘quote’ “quote” – — … ½ € £ ¥ ©',
        'Đà Nẵng · Łódź · Ş ş Ţ ţ · ﬁ ﬂ ﬀ · № ₹ ₦ ₵ · ‼ ‛ ‗ ⁿ ℅']
if line3:
    text[2] = line3
rows = []
for px in range(9, 17):
    f = ImageFont.truetype(font, px)
    for t in text:
        rows.append((px, t, f))
H = sum(int(px * 1.7) for px, _, _ in rows) + 30
W = 640
img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
d.text((4, 4), label, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11), fill=90)
y = 24
for px, t, f in rows:
    d.text((28, y), t, font=f, fill=0)
    d.text((2, y), str(px), font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 9), fill=140)
    y += int(px * 1.7)
img = img.resize((W * 2, H * 2), Image.NEAREST)
img.save(out)
