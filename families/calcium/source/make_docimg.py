"""Docs images for Calcium 1.100. usage: python3 -I make_docimg.py OLD_TTF_DIR NEW_TTF_DIR OUT_DIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, beforeafter, freetype
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
old, new, out = sys.argv[1:4]
S = ['Regular', 'Bold', 'Italic', 'BoldItalic']
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
txt = 'Each style of Cambria sets text a little wider than Caladea. With the widths matched, documents keep their line breaks.'
# 7: widths, every style at 22 px, 1.000 against 1.100
rows = []
for st in S:
    rows += [(f'{st} 1.000', f'{old}/Calcium-{st}.ttf', txt, {}), (f'{st} 1.100', f'{new}/Calcium-{st}.ttf', txt, {})]
beforeafter.pair(rows, f'{out}/7-cambria-widths.png', width=1700, px=22, label_w=170)
# 8: figures
fig = '1,111.10  2,048.00  9,876.54  10.01  4.44'
rows = []
for s in ('Regular', 'Bold'):
    rows += [(f'{s} 1.000', f'{old}/Calcium-{s}.ttf', fig, {}), (f'{s} 1.100', f'{new}/Calcium-{s}.ttf', fig, {}),
             (f'{s} 1.100 pnum', f'{new}/Calcium-{s}.ttf', fig, {'pnum': True})]
beforeafter.pair(rows, f'{out}/8-figures.png', width=1300, px=40, label_w=190)
# 10: line spacing, Windows line pitch (win ascent + descent), two columns
def para(path, px, w, nlines=5):
    f = TTFont(path); upm = f['head'].unitsPerEm; o = f['OS/2']
    pitch = (o.usWinAscent + o.usWinDescent) * px / upm
    words = ('Calcium 1.100 spaces its lines like Cambria on Windows, so a page of text in Word holds the same '
             'number of lines and breaks to the next page at the same place as it would with Cambria itself.').split()
    infos = []
    lines = []; cur = ''
    face = freetype.Face(path)
    def width(s):
        i, p, u = render.shape(path, s, {}); return sum(q.x_advance for q in p) * px / u
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if width(t) > w - 20 and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur)
    H = int(pitch * len(lines) + px)
    im = Image.new('L', (w, H), 255); d = ImageDraw.Draw(im)
    for k, ln in enumerate(lines):
        base = o.usWinAscent * px / upm + k * pitch
        d.line([(0, int(base)), (w, int(base))], fill=230)
        li = render.text_image([(path, ln, px, {}, False)], w)
        im.paste(li.crop((0, 0, w, li.size[1])), (0, int(base - (int(px * 1.15) + 2))), Image.eval(li, lambda v: 255 - v))
    return im, pitch, len(lines)
W = 620
a, pa, na = para(f'{old}/Calcium-Regular.ttf', 22, W)
b, pb, nb = para(f'{new}/Calcium-Regular.ttf', 22, W)
H = max(a.size[1], b.size[1]) + 34
o = Image.new('L', (2 * W + 60, H), 255); d = ImageDraw.Draw(o)
d.text((10, 6), f'1.000: line pitch {pa/22:.3f} em', fill=90, font=lab)
d.text((W + 50, 6), f'1.100: line pitch {pb/22:.3f} em (Cambria)', fill=90, font=lab)
o.paste(a, (10, 30)); o.paste(b, (W + 50, 30)); o.save(f'{out}/10-line-spacing.png')
print('done')
