"""Before/after pictures for the Boron, Cerium and Silicon docs.
usage: docimages_bc.py boron|cerium BASE_OTF_DIR FAMILY_OUT_DIR IMAGE_DIR
       docimages_bc.py silicon SOURCE_SERIF_DIR FAMILY_OUT_DIR IMAGE_DIR
No Microsoft font is drawn or read here, and no number from one is written: the width picture shows the
line in the base font and in the new font, whose widths are the Microsoft font's by construction."""
import sys
from PIL import Image, ImageDraw, ImageFont
fam, B, P, OUT = sys.argv[1:5]
INK, MUTE, ACC, BG = (20, 20, 22), (120, 120, 125), (29, 78, 216), (255, 255, 255)


def ui(sz):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', sz)


def plain_width(font, text):
    return font.getlength(text, features=['-kern', '-liga'])


def width_picture(text, rows, ref_name, name, out):
    sz = 48
    img = Image.new('RGB', (1500, 330), BG); d = ImageDraw.Draw(img)
    x0, y = 40, 20
    ws = []
    for label, path in rows:
        f = ImageFont.truetype(path, sz)
        w = plain_width(f, text); ws.append(w)
        d.text((x0, y), label, font=ui(18), fill=MUTE)
        d.text((x0, y + 26), text, font=f, fill=INK, features=['-kern', '-liga'])
        d.rectangle((x0, y + 100, x0 + w, y + 104), fill=MUTE if label.endswith('(before)') else ACC)
        d.text((x0 + w + 10, y + 90), f'{w:.0f} px', font=ui(16), fill=MUTE)
        y += 140
    d.text((x0, 296), f'The blue bar is {ref_name}’s width for this line: {name} now takes its width for every character in it.',
           font=ui(16), fill=ACC)
    img.save(out)


def chars_picture(rows, text, out, size=52):
    img = Image.new('RGB', (1500, 40 + 135 * len(rows)), BG); d = ImageDraw.Draw(img)
    y = 20
    for label, path in rows:
        d.text((40, y), label, font=ui(18), fill=MUTE)
        d.text((40, y + 26), text, font=ImageFont.truetype(path, size), fill=INK)
        y += 135
    img.save(out)


if fam in ('boron', 'cerium'):
    cfg = {'boron': ('texgyrebonum', 'TeX Gyre Bonum 2.004', 'Bookman Old Style', 'Boron',
                     '№ 5, ↑ ↓, ≈ ∞, ± ÷ ≠ ≤ ≥, Π, ħ, a · b ◦ c'),
           'cerium': ('texgyreschola', 'TeX Gyre Schola 2.005', 'Century Schoolbook', 'Cerium',
                      '№ 5, ↑ ↓, ± ÷ ≠ ≤ ≥ ≈, ω π λ ρ φ ε, ħ ♪')}[fam]
    base, bname, ref, N, text = cfg
    width_picture(text, [(f'{bname} (before)', f'{B}/{base}-regular.otf'), (f'{N} 1.000 (after)', f'{P}/ttf/{N}-Regular.ttf')],
                  ref, N, f'{OUT}/{fam}-1-widths.png')
    chars_picture([(f'{bname} (before: characters it lacks are left out)', f'{B}/{base}-regular.otf'), (f'{N} 1.000 (after)', f'{P}/ttf/{N}-Regular.ttf')],
                  'x⁴ y⁶ H₂O CO₂  ⅓ ⅔ ⅝ ⅞  ℅ ‼ ‛Tis ₨ ₣ Ŧ ŧ ĸ ŉ',
                  f'{OUT}/{fam}-2-added-characters.png')
    chars_picture([(f'{bname} (before: it has none of these characters, so nothing is drawn)', f'{B}/{base}-regular.otf'), (f'{N} 1.000 (after)', f'{P}/ttf/{N}-Regular.ttf')],
                  '┌─┬─┐ ├─┼─┤ ╔═╦═╗ ░▒▓█ ▲►▼◄ ♠♣♥♦ ☺☻☼ ♀♂ ♫ ⌂',
                  f'{OUT}/{fam}-3-box-drawing-and-symbols.png')
else:
    def ss_text(f):  # Source Serif 4 at weight 400, optical size 11 (axis order read from the font)
        f.set_variation_by_axes([400 if a['name'] in (b'Weight', 'Weight') else 11 for a in f.get_variation_axes()])
    ssr, ssi = f'{B}/SourceSerif4[opsz,wght].ttf', f'{B}/SourceSerif4-Italic[opsz,wght].ttf'
    sir = f'{P}/ttf/SiliconText-Regular.ttf'
    # 1. line spacing: the same paragraph with each font's own default line spacing (hhea = typo)
    para = ['Sitka sets its lines 1.25 em apart. Source', 'Serif 4 sets them further apart, so a page', 'laid out in Sitka would run long. Silicon',
            'uses Sitka’s spacing: the page keeps its lines.']
    from fontTools.ttLib import TTFont
    img = Image.new('RGB', (1500, 260), BG); d = ImageDraw.Draw(img)
    sz = 30
    for col, (label, path) in enumerate([('Source Serif 4 (before)', ssr), ('Silicon Text 1.000 (after)', sir)]):
        t = TTFont(path); h = t['hhea']; upm = t['head'].unitsPerEm
        lh = (h.ascent - h.descent + h.lineGap) / upm * sz
        x = 40 + col * 740
        d.text((x, 20), f'{label}: lines {lh / sz:.3f} em apart', font=ui(18), fill=MUTE)
        f = ImageFont.truetype(path, sz)
        if path == ssr:
            ss_text(f)
        y = 60
        for line in para:
            d.text((x, y), line, font=f, fill=INK); y += lh
        d.rectangle((x - 14, 60, x - 10, 60 + lh * 4), fill=ACC if col else MUTE)
    img.save(f'{OUT}/silicon-1-line-spacing.png')
    # 2. added characters
    rows = [('Source Serif 4 (before: boxes are missing characters)', ssr), ('Silicon Text 1.000 (after)', sir)]
    img = Image.new('RGB', (1500, 310), BG); d = ImageDraw.Draw(img)
    y = 20
    # only characters with no decomposition: the renderer would build Ǻ, Ĭ and the like from parts in the 'before' row
    text2 = 'Ĳ ĳ Ŧ ŧ ‽  x⁺ x⁻ x⁼  y₊ y₋ y₌'
    for label, path in rows:
        f = ImageFont.truetype(path, 56)
        if path == ssr:
            ss_text(f)
        d.text((40, y), label, font=ui(18), fill=MUTE)
        d.text((40, y + 26), text2, font=f, fill=INK)
        y += 140
    img.save(f'{OUT}/silicon-2-added-characters.png')
    # 3. optical sizes
    img = Image.new('RGB', (1500, 640), BG); d = ImageDraw.Draw(img)
    y = 16
    for size in ['Small', 'Text', 'Subheading', 'Heading', 'Display', 'Banner']:
        f = ImageFont.truetype(f'{P}/ttf/Silicon{size}-Regular.ttf', 44)
        d.text((40, y), f'Silicon {size}, shown at the same size', font=ui(14), fill=MUTE)
        d.text((40, y + 18), 'Quietly flowing rivers, 1984 — Hamburgefonstiv', font=f, fill=INK)
        y += 102
    img.save(f'{OUT}/silicon-3-optical-sizes.png')
