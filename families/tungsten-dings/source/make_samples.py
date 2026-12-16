"""Render sample lines for each family (our fonts only). Usage: python3 -I make_samples.py BUILD_DIR OUT_ROOT FAMILY"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
build, root, family = sys.argv[1:]
LAB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
S = [('TungstenDings-Regular', 'Tungsten Dings', 'tungsten-dings', 'tungsten-dings'),
     ('TungstenDings2-Regular', 'Tungsten Dings 2', 'tungsten-dings', 'tungsten-dings-2'),
     ('TungstenDings3-Regular', 'Tungsten Dings 3', 'tungsten-dings', 'tungsten-dings-3'),
     ('RhodiumWeb-Regular', 'Rhodium Web', 'rhodium-web', 'rhodium-web')]
LINES = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz', '0123456789 !"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~',
         ''.join(chr(c) for c in range(0xA1, 0xC0)), ''.join(chr(c) for c in range(0xC0, 0xE0)), ''.join(chr(c) for c in range(0xE0, 0x100))]
from fontTools.ttLib import TTFont
for ps, fam, folder, slug in S:
    if family != folder:
        continue
    cm = TTFont(os.path.join(build, 'ttf', ps + '.ttf'))['cmap'].getcmap(3, 0).cmap
    lines = [''.join(c for c in l if c == ' ' or 0xF000 + ord(c) in cm) for l in LINES]
    d = os.path.join(root, folder, 'samples'); os.makedirs(d, exist_ok=True)
    im = Image.new('RGB', (1800, 40 + len(LINES) * 3 * 70), 'white'); dr = ImageDraw.Draw(im)
    dr.text((16, 10), f'{fam} 1.001: every key, at 16, 24 and 40 px', font=LAB, fill='black')
    y = 48
    for line in lines:
        dr.text((16, y), 'Typed: ' + line[:60], font=LAB, fill='#666'); y += 26
        for size in (16, 24, 40):
            f = ImageFont.truetype(os.path.join(build, 'ttf', ps + '.ttf'), size, encoding='symb')
            dr.text((16, y), ''.join(chr(0xF000 + ord(c)) if c != ' ' else ' ' for c in line), font=f, fill='black'); y += size + 12
        y += 8
    im = im.crop((0, 0, 1800, y + 10)); im.save(os.path.join(d, f'{slug}-sample.png'), optimize=True)
    with open(os.path.join(d, f'{slug}-sample.txt'), 'w', encoding='utf-8') as t:
        t.write(f'Type these keys with {fam} selected to see every symbol (lines 4 to 6 are the Alt+0161 to Alt+0255 keys):\n\n' + '\n'.join(lines) + '\n')
    print(slug)
