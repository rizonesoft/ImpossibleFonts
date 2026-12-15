"""usage: docimages.py BASE_DIR PLATINUM_OUT_DIR OUT_DIR PALATINO_METRICS_DIR GOLD_OUT_DIR
Before/after pictures for the Platinum and Gold docs. Palatino Linotype is never drawn: only its
advance-width total (from the measured widths) is shown, as a marker line."""
import sys, json
from PIL import Image, ImageDraw, ImageFont
B, P, OUT, MS = sys.argv[1:5]       # base dir, plout dir, out dir, msjson dir
INK, MUTE, ACC, BG = (20, 20, 22), (120, 120, 125), (29, 78, 216), (255, 255, 255)
def ui(sz):   # label font
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', sz)

def plain_width(font, text):
    return font.getlength(text, features=['-kern', '-liga'])

# 1. Platinum widths: Pagella vs Platinum vs Palatino Linotype's advance total
text = '“Quotes”, (brackets), 12+7=19 · ½ & ¼ — ‰ ¶ © ™'
sz = 44
ms = json.load(open(f'{MS}/PALA.json')); scale = sz / ms['upm']
pal = sum(ms['widths'][str(ord(c))] for c in text) * scale
img = Image.new('RGB', (1500, 330), BG); d = ImageDraw.Draw(img)
rows = [('TeX Gyre Pagella 2.501 (before)', f'{B}/texgyrepagella-regular.otf'), ('Platinum 1.000 (after)', f'{P}/ttf/Platinum-Regular.ttf')]
x0 = 40; y = 20
for name, path in rows:
    f = ImageFont.truetype(path, sz)
    w = plain_width(f, text)
    d.text((x0, y), name, font=ui(18), fill=MUTE)
    d.text((x0, y + 26), text, font=f, fill=INK, features=['-kern', '-liga'])
    d.rectangle((x0, y + 96, x0 + w, y + 100), fill=MUTE)
    d.text((x0 + w + 10, y + 86), f'{w:.0f} px', font=ui(16), fill=MUTE)
    y += 140
d.line((x0 + pal, 10, x0 + pal, 300), fill=ACC, width=2)
d.text((x0 + pal + 8, 300), f'Palatino Linotype: {pal:.0f} px (from its advance widths)', font=ui(16), fill=ACC)
img.save(f'{OUT}/platinum-1-widths.png')

# 2. Platinum added characters
text2 = 'ά έ ή ί ό ύ ώ ΐ Ά Ώ  ⁴⁵ ₀₁₂ ⅓ ⅝ ℅ ‼ ‛ ₨ ₣ ŉ ĸ Ŧ ŧ'
img = Image.new('RGB', (1500, 300), BG); d = ImageDraw.Draw(img)
y = 20
for name, path in [('TeX Gyre Pagella 2.501 (before: boxes are missing characters)', f'{B}/texgyrepagella-regular.otf'),
                   ('Platinum 1.000 (after)', f'{P}/ttf/Platinum-Regular.ttf')]:
    d.text((40, y), name, font=ui(18), fill=MUTE)
    d.text((40, y + 26), text2, font=ImageFont.truetype(path, 52), fill=INK)
    y += 135
img.save(f'{OUT}/platinum-2-added-characters.png')

# 3. Gold added characters and the Bold Italic
G = sys.argv[5]
img = Image.new('RGB', (1500, 520), BG); d = ImageDraw.Draw(img)
y = 20
for name, path, txt in [('EB Garamond 1.003 Italic (before: boxes are missing characters)', f'{B}/EBGaramond-Italic[wght].ttf', '‛quoted’  ‗  x¹ x⁴ x⁹  ᴀ ᴄ ᴅ ʙ ʜ  a‧b'),
                        ('Gold 1.000 Italic (after)', f'{G}/ttf/Gold-Italic.ttf', '‛quoted’  ‗  x¹ x⁴ x⁹  ᴀ ᴄ ᴅ ʙ ʜ  a‧b')]:
    d.text((40, y), name, font=ui(18), fill=MUTE)
    d.text((40, y + 26), txt, font=ImageFont.truetype(path, 56), fill=INK)
    y += 140
d.text((40, y), 'Gold 1.000 Bold Italic, a true italic at weight 700 (Garamond has no Bold Italic, so Windows slants the Bold)', font=ui(18), fill=MUTE)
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
