#!/usr/bin/env python3
"""Write mapping tables, sample text and sample images for Sulfur Symbol or Molybdenum.
Usage: python3 -I make_docs.py sulfur|molybdenum FONT.ttf SLOTS.csv FAMILY_DIR"""
import sys, csv, os, unicodedata
from PIL import Image, ImageDraw, ImageFont
which, font, slots, out = sys.argv[1:5]
rows = list(csv.DictReader(open(slots, encoding='utf-8')))
def cell(s): return s.replace('|', '\\|').replace('*', '\\*').replace('`', '\\`').replace('_', '\\_') if s.strip() else '(space)'
os.makedirs(f'{out}/docs', exist_ok=True); os.makedirs(f'{out}/samples', exist_ok=True)
if which == 'sulfur':
    slug, fam = 'sulfur-symbol', 'Sulfur Symbol'
    with open(f'{out}/docs/{slug}-mapping.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['slot', 'type', 'symbol_code_point', 'unicode', 'character', 'adobe_glyph_name', 'width_per_1000'])
        for r in rows:
            k = int(r['code'], 16); w.writerow([r['code'], chr(k), r['symbol_pua'], r['unicode'], r['character'], r['adobe_glyph_name'], r['adobe_width_per_1000']])
    md = [f'# {fam}: slot map', '',
          'Each row is one Symbol slot. Type the character in the "Type" column with Sulfur Symbol selected (or use the symbol code point) '
          'to get the symbol. "Unicode" is the standard character it stands for; U+F6xx and U+F8xx values are the private-use codes '
          'Adobe and Apple give to pieces that have no standard character (bracket and arrow extenders, serif and sans ® © ™). '
          'Slots and widths come from Adobe\'s published Symbol font metrics (the Core 14 AFM). Slots 0x7F to 0x9F are empty in Symbol and here.', '',
          '| Slot | Type | Symbol code point | Unicode | Character | Adobe name | Width (1/1000 em) |', '|---|---|---|---|---|---|---|']
    for r in rows:
        k = int(r['code'], 16)
        md.append(f"| {r['code']} | {cell(chr(k))} | {r['symbol_pua']} | {r['unicode']} | {cell(r['character'])} | {r['adobe_glyph_name']} | {r['adobe_width_per_1000']} |")
    open(f'{out}/docs/{slug}-mapping.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    keys = [''.join(chr(c) for c in range(a, b)) for a, b in ((0x41, 0x5B), (0x61, 0x7B), (0x30, 0x3A))]
    keys.append(''.join(chr(c) for c in range(0x20, 0x7F) if not chr(c).isalnum()).strip())
    keys += [''.join(chr(c) for c in range(a, b)) for a, b in ((0xA1, 0xC0), (0xC0, 0xE0), (0xE0, 0xF0), (0xF1, 0xFF))]
    keys[-2:] = [keys[-2] + keys[-1]]   # 0xF0 is empty in Symbol, so it is left out
    txt = ('Type these keys with Sulfur Symbol selected to see every symbol (lines 5 to 7 are the Alt+0161 to Alt+0254 keys; '
           'line 5 starts after Alt+0160, which is the euro sign € in Sulfur Symbol; Alt+0240 is empty in Symbol and is left out):\n\n' + '\n'.join(keys) + '\n')
else:
    slug, fam = 'molybdenum', 'Molybdenum'
    import shutil; shutil.copy(slots, f'{out}/docs/{slug}-mapping.csv')
    md = [f'# {fam}: slot map', '',
          'Each row is one Marlett slot. Type the character in the "Type" column with Molybdenum selected (or use the symbol code point). '
          '"Looks like" is the nearest standard Unicode character, for reference only: Molybdenum maps only the symbol code points, as Marlett does. '
          'The slot list comes from public descriptions of Marlett (see README.md); every drawing is new. Every glyph is one em wide and fills the em '
          'from the baseline up, so a 13 px font fills a 13 px button.', '',
          '| Slot | Type | Symbol code point | What it is | Looks like |', '|---|---|---|---|---|']
    for r in rows:
        u = r['unicode_look_alike']; ch = chr(int(u[2:], 16))
        md.append(f"| {r['code']} | {cell(r['character'])} | {r['symbol_pua']} | {r['what_it_is']} | {u} {ch} |")
    md += ['', 'Slots not listed are empty, as in Marlett: a Windows program asks only for the characters above.']
    open(f'{out}/docs/{slug}-mapping.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    keys = ['0123456789', 'W', 'abcdefghijklmnopqrstuvwxy']
    txt = 'Type these keys with Molybdenum selected to see every symbol:\n\n' + '\n'.join(keys) + '\n'
open(f'{out}/samples/{slug}-sample.txt', 'w', encoding='utf-8').write(txt)
# sample image: each line of keys in Inter-like label font and then in the symbol font
size = 34
LAB = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'   # any font with Latin-1 for the key labels
lab = ImageFont.truetype(LAB, 13) if os.path.exists(LAB) else ImageFont.load_default()
f = ImageFont.truetype(font, size, encoding='symb')
H = 30 + len(keys) * (size * 2 + 10) + size; W = 40 + max(len(k) for k in keys) * int(size * 1.1)
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
d.text((20, 8), f'{fam}: the keys below, typed in {fam}', fill=(90, 90, 90), font=lab)
y = 30
for k in keys:
    d.text((20, y), k, fill=(120, 120, 120), font=lab)
    d.text((20, y + 18), ''.join(chr(0xF000 + ord(c)) for c in k), font=f, fill='black')
    y += size * 2 + 10
im.save(f'{out}/samples/{slug}-sample.png'); print('docs and samples written for', fam)
