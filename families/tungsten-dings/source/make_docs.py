"""Write mapping tables, coverage, gaps and review sheets for the Tungsten Dings / Rhodium Web builds.
Only our own fonts are rendered. Usage: python3 -I make_docs.py BUILD_DIR OUT_ROOT FAMILY"""
import sys, os, json, csv, unicodedata
from PIL import Image, ImageDraw, ImageFont

build, root, family = sys.argv[1:]
report = json.load(open(os.path.join(build, 'build-report.json')))
FAM = {
    'wingdings':  ('Tungsten Dings',   'TungstenDings-Regular',  'Wingdings',   'tungsten-dings', 'tungsten-dings'),
    'wingdings2': ('Tungsten Dings 2', 'TungstenDings2-Regular', 'Wingdings 2', 'tungsten-dings', 'tungsten-dings-2'),
    'wingdings3': ('Tungsten Dings 3', 'TungstenDings3-Regular', 'Wingdings 3', 'tungsten-dings', 'tungsten-dings-3'),
    'webdings':   ('Rhodium Web',      'RhodiumWeb-Regular',     'Webdings',    'rhodium-web',    'rhodium-web'),
}
SRC = {'notosanssymbols2': 'Noto Sans Symbols 2', 'notosanssymbols': 'Noto Sans Symbols',
       'notosansmath': 'Noto Sans Math', 'notosans': 'Noto Sans', 'notoemoji': 'Noto Emoji', 'new drawing': 'new drawing'}

def uname(u):
    if u is None: return ''
    try: return unicodedata.name(chr(u))
    except ValueError: return ''

LAB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
LABB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from publication import publication

with publication(root) as root:
    for key, (fam, ps, orig, folder, slug) in FAM.items():
        if folder != family:
            continue
        rows = report[key]
        docs = os.path.join(root, folder, 'docs'); os.makedirs(docs, exist_ok=True)
        review = os.path.join(docs, 'checks', 'review'); os.makedirs(review, exist_ok=True)
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
        from measure import slots_for
        origslots = sorted(slots_for(folder, ps))
        filled = {int(r['slot'], 16): r for r in rows}
        # mapping CSV
        with open(os.path.join(docs, f'{slug}-mapping.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['slot', 'symbol_code_point', 'unicode', 'unicode_name', 'glyph', 'source_font', 'source_glyph', 'status'])
            for r in rows:
                s = int(r['slot'], 16); u = r['unicode']
                w.writerow([f'0x{s:02X}', f'U+F0{s:02X}', f'U+{u:04X}' if u else '', uname(u), r['glyph'],
                            SRC.get(r['source'], r['source']), r['source_glyph'], r['status']])
        # readable mapping
        with open(os.path.join(docs, f'{slug}-mapping.md'), 'w') as f:
            f.write(f'# {fam}: slot map\n\nEach row is one {orig} slot. Type the character in the first column with {fam} selected '
                    f'(or use the symbol code point) to get the symbol. "Unicode" is the standard character it stands for.\n\n')
            f.write('| Slot | Type | Symbol code point | Unicode | Name | Drawn from |\n|---|---|---|---|---|---|\n')
            for r in rows:
                s = int(r['slot'], 16); u = r['unicode']
                ch = chr(s)
                typed = {0x7C: '\\|', 0x60: '`` ` ``', 0x20: 'space'}.get(s, ch if s < 0x7F or s >= 0xA1 else f'Alt+0{s}')
                if ch == '*': typed = '\\*'
                if ch == '_': typed = '\\_'
                if ch in '<>': typed = '&lt;' if ch == '<' else '&gt;'
                src = SRC.get(r['source'], r['source']) + (' (emboldened)' if 'embold' in r['status'] else '')
                name = uname(u).title() if u else 'Four-pane window'
                if len(name) > 48:
                    name = f"See U+{u:04X} in the CSV"
                f.write(f"| 0x{s:02X} | {typed} | U+F0{s:02X} | {'U+%04X' % u if u else 'null'} | {name} | {src} |\n")
        # coverage + gaps
        missing = [s for s in origslots if s not in filled and s != 0x20]
        with open(os.path.join(docs, f'{slug}-coverage.txt'), 'w') as f:
            f.write(f'{fam} 1.002 against {orig}\n')
            f.write(f'Slots that hold a glyph in {orig}: {len(origslots)} (including the space)\n')
            f.write(f'Filled in {fam}: {len(filled) + 1} (including the space)\n')
            f.write(f'Gaps: {len(missing)}\n')
            from collections import Counter
            c = Counter(SRC.get(r["source"], r["source"]) for r in rows)
            f.write('Drawn from: ' + ', '.join(f'{k} {v}' for k, v in c.most_common()) + '\n')
        with open(os.path.join(docs, f'{slug}-gaps.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['slot', 'symbol_code_point', 'note'])
            for s in missing: w.writerow([f'0x{s:02X}', f'U+F0{s:02X}', 'not filled'])
        # review sheets: our glyphs only
        fnt = ImageFont.truetype(os.path.join(build, 'ttf', ps + '.ttf'), 64, encoding='symb')
        cols, cw, ch_ = 8, 150, 150
        per = 48
        for page in range((len(rows) + per - 1) // per):
            chunk = rows[page * per:(page + 1) * per]
            nrows = (len(chunk) + cols - 1) // cols
            im = Image.new('RGB', (cols * cw, 40 + nrows * ch_), 'white'); d = ImageDraw.Draw(im)
            d.text((10, 8), f'{fam} 1.002, review sheet {page + 1}', font=LABB, fill='black')
            for i, r in enumerate(chunk):
                s = int(r['slot'], 16); x = (i % cols) * cw; y = 40 + (i // cols) * ch_
                d.rectangle([x, y, x + cw - 1, y + ch_ - 1], outline='#ccc')
                d.text((x + 40, y + 12), chr(0xF000 + s), font=fnt, fill='black')
                u = r['unicode']
                d.text((x + 4, y + 112), f"0x{s:02X}  {'U+%04X' % u if u else 'new'}", font=LAB, fill='#333')
                d.text((x + 4, y + 127), (uname(u) or 'FOUR-PANE WINDOW').lower()[:21], font=LAB, fill='#666')
            im.save(os.path.join(review, f'{slug}-review-{page + 1:02d}.png'), optimize=True)
        print(fam, len(filled) + 1, 'of', len(origslots), 'gaps', len(missing))
