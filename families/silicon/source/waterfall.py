"""Render a 9-16 px waterfall of sample text with FreeType (hinted, grey AA), at 2x pixel zoom so hinting is visible."""
import sys
from PIL import Image, ImageDraw, ImageFont
font, out, label = sys.argv[1], sys.argv[2], sys.argv[3]
text = ['The quick brown fox jumps over the lazy dog. 0123456789',
        'Hamburgefonstiv ÆØÅ æøå ‘quote’ “quote” – — … ½ € £ ¥ ©',
        'Ελληνικά ά έ ή ί ό ύ ώ · Đà Nẵng · Łódź · Ş ş Ţ ţ ‛ ‗ ₨']
rows = []
for px in range(9, 17):
    f = ImageFont.truetype(font, px)
    for t in text:
        rows.append((px, t, f))
H = sum(int(px * 1.6) for px, _, _ in rows) + 30
W = 620
img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
lf = ImageFont.load_default()
d.text((4, 4), label, fill=0, font=lf)
y = 22
for px, t, f in rows:
    d.text((4, y + 2), f'{px}', fill=128, font=lf)
    d.text((30, y), t, fill=0, font=f)
    y += int(px * 1.6)
img = img.resize((W * 2, H * 2), Image.NEAREST)
img.save(out)
