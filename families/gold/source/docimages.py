"""Render the released family beside its open base."""
import sys
from PIL import Image, ImageDraw, ImageFont

B, P, OUT = sys.argv[1:]
INK, MUTE, ACC, BG = (20, 20, 22), (120, 120, 125), (29, 78, 216), (255, 255, 255)
def ui(sz):   # label font
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', sz)

# 3. Gold added characters and the Bold Italic
G = P
img = Image.new('RGB', (1500, 520), BG); d = ImageDraw.Draw(img)
y = 20
for name, path, txt in [('EB Garamond 1.003 Italic (before: boxes are missing characters)', f'{B}/EBGaramond-Italic[wght].ttf', '‛quoted’  ‗  x¹ x⁴ x⁹  ᴀ ᴄ ᴅ ʙ ʜ  a‧b'),
                        ('Gold 1.001 Italic (after)', f'{G}/ttf/Gold-Italic.ttf', '‛quoted’  ‗  x¹ x⁴ x⁹  ᴀ ᴄ ᴅ ʙ ʜ  a‧b')]:
    d.text((40, y), name, font=ui(18), fill=MUTE)
    d.text((40, y + 26), txt, font=ImageFont.truetype(path, 56), fill=INK)
    y += 140
d.text((40, y), 'Gold 1.001 Bold Italic, a true italic at weight 700 (Garamond has no Bold Italic, so Windows slants the Bold)', font=ui(18), fill=MUTE)
d.text((40, y + 26), 'Quietly flowing rivers, 1984', font=ImageFont.truetype(f'{G}/ttf/Gold-BoldItalic.ttf', 64), fill=INK)
img.save(f'{OUT}/gold-1-added-characters.png')

# 4. Gold weights
img = Image.new('RGB', (1500, 620), BG); d = ImageDraw.Draw(img)
y = 16
for st in ['Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold']:
    for it in ('', 'Italic'):
        fn = f'Gold-{st}{it}.ttf' if not (st == 'Regular' and it) else 'Gold-Italic.ttf'
        f = ImageFont.truetype(f'{G}/ttf/{fn}', 40)
        x = 40 if not it else 760
        d.text((x, y), f'{st} {it}'.strip(), font=ui(14), fill=MUTE)
        d.text((x, y + 16), 'Quietly flowing rivers, 1984', font=f, fill=INK)
    y += 118
img.save(f'{OUT}/gold-2-styles.png')
