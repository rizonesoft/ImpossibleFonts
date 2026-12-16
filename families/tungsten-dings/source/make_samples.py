"""Render sample lines for each family (our fonts only). Usage: python3 -I make_samples.py BUILD_DIR OUT_ROOT FAMILY"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
build, root, family = sys.argv[1:]
LAB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
S = [('TungstenDings-Regular', 'Tungsten Dings', 'tungsten-dings', 'tungsten-dings'),
     ('TungstenDings2-Regular', 'Tungsten Dings 2', 'tungsten-dings', 'tungsten-dings-2'),
     ('TungstenDings3-Regular', 'Tungsten Dings 3', 'tungsten-dings', 'tungsten-dings-3'),
     ('RhodiumWeb-Regular', 'Rhodium Web', 'rhodium-web', 'rhodium-web')]
from fontTools.ttLib import TTFont
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from publication import publication

with publication(root) as root:
    for ps, fam, folder, slug in S:
        if family != folder:
            continue
        cm = TTFont(os.path.join(build, 'ttf', ps + '.ttf'))['cmap'].getcmap(3, 0).cmap
        slots = sorted(code - 0xF000 for code in cm if 0xF020 <= code <= 0xF0FF)
        lines = [slots[i:i + 16] for i in range(0, len(slots), 16)]
        d = os.path.join(root, folder, 'samples'); os.makedirs(d, exist_ok=True)
        im = Image.new('RGB', (1800, 40 + len(lines) * 3 * 70), 'white'); dr = ImageDraw.Draw(im)
        dr.text((16, 10), f'{fam} 1.001: every slot, at 16, 24 and 40 px', font=LAB, fill='black')
        y = 48
        for line in lines:
            for col, code in enumerate(line):
                dr.text((16 + col * 110, y), f'0x{code:02X}', font=LAB, fill='#666')
            y += 26
            for size in (16, 24, 40):
                f = ImageFont.truetype(os.path.join(build, 'ttf', ps + '.ttf'), size, encoding='symb')
                for col, code in enumerate(line):
                    dr.text((16 + col * 110, y), chr(0xF000 + code), font=f, fill='black')
                y += size + 12
            y += 8
        im = im.crop((0, 0, 1800, y + 10)); im.save(os.path.join(d, f'{slug}-sample.png'), optimize=True)
        with open(os.path.join(d, f'{slug}-sample.txt'), 'w', encoding='utf-8') as t:
            t.write(f'{fam} symbol slots in hex. Paste the line below each row with the font selected.\n\n')
            for line in lines:
                t.write(' '.join(f'{c:02X}' for c in line) + '\n')
                t.write(''.join(chr(0xF000 + c) for c in line) + '\n')
        print(slug)
