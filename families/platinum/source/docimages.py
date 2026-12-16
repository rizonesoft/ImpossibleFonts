"""Render the released family beside its open base."""
import sys
from PIL import Image, ImageDraw, ImageFont

B, P, OUT = sys.argv[1:]
INK, MUTE, ACC, BG = (20, 20, 22), (120, 120, 125), (29, 78, 216), (255, 255, 255)
def ui(sz):   # label font
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', sz)

def plain_width(font, text):
    return font.getlength(text, features=['-kern', '-liga'])

# 1. Platinum widths: Pagella and Platinum
text = '“Quotes”, (brackets), 12+7=19 · ½ & ¼ — ‰ ¶ © ™'
sz = 44
img = Image.new('RGB', (1500, 330), BG); d = ImageDraw.Draw(img)
rows = [('TeX Gyre Pagella 2.501 (before)', f'{B}/texgyrepagella-regular.otf'), ('Platinum 1.001 (after)', f'{P}/ttf/Platinum-Regular.ttf')]
x0 = 40; y = 20
for name, path in rows:
    f = ImageFont.truetype(path, sz)
    w = plain_width(f, text)
    d.text((x0, y), name, font=ui(18), fill=MUTE)
    d.text((x0, y + 26), text, font=f, fill=INK, features=['-kern', '-liga'])
    d.rectangle((x0, y + 96, x0 + w, y + 100), fill=MUTE)
    y += 140
img.save(f'{OUT}/platinum-1-widths.png')

# 2. Platinum added characters
text2 = 'ά έ ή ί ό ύ ώ ΐ Ά Ώ  ⁴⁵ ₀₁₂ ⅓ ⅝ ℅ ‼ ‛ ₨ ₣ ŉ ĸ Ŧ ŧ'
img = Image.new('RGB', (1500, 300), BG); d = ImageDraw.Draw(img)
y = 20
for name, path in [('TeX Gyre Pagella 2.501 (before: boxes are missing characters)', f'{B}/texgyrepagella-regular.otf'),
                   ('Platinum 1.001 (after)', f'{P}/ttf/Platinum-Regular.ttf')]:
    d.text((40, y), name, font=ui(18), fill=MUTE)
    d.text((40, y + 26), text2, font=ImageFont.truetype(path, 52), fill=INK)
    y += 135
img.save(f'{OUT}/platinum-2-added-characters.png')
