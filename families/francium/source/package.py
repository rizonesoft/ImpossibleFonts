"""Lay out a finished family folder: fonts, checks, images, samples, specimen, substitution files, licences.
usage: package.py SLUG BUILD_DIR SOURCE_LIB_DIR OUT_ROOT
(docs/README.md, CHANGES and the zip are written separately.)"""
import sys, os, shutil, glob, html, datetime
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

UI = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FAM = {
 'iridium': dict(name='Iridium', replaces=['Impact'], base='Anton 2.116', base_files=['source/anton/Anton-Regular.ttf'],
     subs=[('Impact', 'Iridium')], build='build_iridium.py', inputs='anton/ and argon/Argon-Bold.ttf',
     sample='HEADLINE NEWS · Breaking: Quick brown fox jumps the lazy dog',
     cmp_text=['ANTON 2.116 / IRIDIUM 1.000', 'Hamburgefonstiv 0123456789', 'Breaking news: ‼ ‛ ‗ ⁿ ℅ ﬀ ﬃ ♠ ♥ ← →']),
 'francium': dict(name='Francium', replaces=['Franklin Gothic Medium', 'Franklin Gothic Demi', 'Franklin Gothic Heavy',
     'Franklin Gothic Medium Cond', 'Franklin Gothic Demi Cond'], base='Libre Franklin 3.000',
     base_files=['source/librefranklin/LibreFranklin[wght].ttf', 'source/librefranklin/LibreFranklin-Italic[wght].ttf'],
     subs=[('Franklin Gothic Medium', 'Francium Medium'), ('Franklin Gothic Demi', 'Francium Demi'),
           ('Franklin Gothic Heavy', 'Francium Heavy'), ('Franklin Gothic Medium Cond', 'Francium Medium Cond'),
           ('Franklin Gothic Demi Cond', 'Francium Demi Cond')],
     build='build_francium.py', inputs='librefranklin/ and argon/',
     sample='Annual Report 2026 · Quick brown fox jumps over the lazy dog',
     cmp_text=['LIBRE FRANKLIN 3.000 / FRANCIUM 1.000', 'Hamburgefonstiv 0123456789', 'Annual report: ſ ‼ ⁿ ℅ ﬀ ﬃ ← → ♠ ┌─┐']),
 'barium': dict(name='Barium', replaces=['Bahnschrift'], base='Barlow 1.408 (Barlow, Barlow Semi Condensed, Barlow Condensed)',
     base_files=['source/barlow/Barlow-Medium.ttf', 'source/barlowcondensed/BarlowCondensed-SemiBold.ttf'],
     subs=[('Bahnschrift', 'Barium'), ('Bahnschrift Light', 'Barium Light'), ('Bahnschrift SemiLight', 'Barium SemiLight'),
           ('Bahnschrift SemiBold', 'Barium SemiBold'), ('Bahnschrift SemiCondensed', 'Barium SemiCondensed'),
           ('Bahnschrift Light SemiCondensed', 'Barium Light SemiCondensed'),
           ('Bahnschrift SemiLight SemiCondensed', 'Barium SemiLight SemiCondensed'),
           ('Bahnschrift SemiBold SemiCondensed', 'Barium SemiBold SemiCondensed'),
           ('Bahnschrift Condensed', 'Barium Condensed'), ('Bahnschrift Light Condensed', 'Barium Light Condensed'),
           ('Bahnschrift SemiLight Condensed', 'Barium SemiLight Condensed'),
           ('Bahnschrift SemiBold Condensed', 'Barium SemiBold Condensed')],
     build='build_barium.py', inputs='barlow/, barlowsemicondensed/, barlowcondensed/ and argon/',
     sample='Platform 9 · Departure 14:35 · Quick brown fox jumps over the lazy dog',
     cmp_text=['BARLOW 1.408 / BARIUM 1.000', 'Hamburgefonstiv 0123456789', 'Platform 9: № 5 · ₹ ₦ ₵ ₿ · Ɔ ɔ Ǝ ǝ Ṣ ṣ ⁰']),
 'argon-rounded': dict(name='Argon Rounded', replaces=['Arial Rounded MT Bold'], base='Argon 1.100 (from Arimo)',
     base_files=['source/argon/Argon-Bold.ttf', 'source/argon/Argon-Regular.ttf'],
     subs=[('Arial Rounded MT Bold', 'Argon Rounded Bold')],
     build='build_argon_rounded.py', inputs='argon/',
     sample='Friendly signs · Quick brown fox jumps over the lazy dog',
     cmp_text=['ARGON 1.100 / ARGON ROUNDED 1.000', 'Hamburgefonstiv 0123456789', 'Kitchen, Bus Stop, AVENUE 42 · Wave!']),
}

def ui(sz): return ImageFont.truetype(UI, sz)

def compare_image(base, new, texts, out, labels):
    W = 1400; rows = []
    for t in texts[1:]:
        for p, lab in zip((base, new), labels):
            rows.append((p, lab, t))
    H = 90 + len(rows) * 96
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    d.text((24, 18), texts[0], font=ui(18), fill=(90, 90, 95))
    y = 60
    for p, lab, t in rows:
        d.text((24, y + 28), lab, font=ui(14), fill=(120, 120, 125))
        d.text((220, y), t, font=ImageFont.truetype(p, 58), fill=(20, 20, 22))
        y += 96
    im.save(out)

def sample_image(fonts, text, out):
    W = 1600; H = 70 + 76 * len(fonts)
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im); y = 24
    for p in fonts:
        n = TTFont(p)['name'].getDebugName(4)
        d.text((24, y + 20), n, font=ui(13), fill=(120, 120, 125))
        d.text((330, y), text, font=ImageFont.truetype(p, 48), fill=(20, 20, 22)); y += 76
    im.save(out)

def conf(cfg, out):
    lines = ['<?xml version="1.0"?>', '<!DOCTYPE fontconfig SYSTEM "fonts.dtd">',
             f'<!-- Impossible OS: use {cfg["name"]} for documents that ask for {", ".join(cfg["replaces"])}.',
             f'     The real fonts are still used where they are installed, because <accept> adds {cfg["name"]} after them. -->',
             '<fontconfig>']
    for a, b in cfg['subs']:
        lines += ['  <alias binding="same">', f'    <family>{html.escape(a)}</family>',
                  f'    <accept><family>{html.escape(b)}</family></accept>', '  </alias>']
    lines.append('</fontconfig>')
    open(out, 'w').write('\n'.join(lines) + '\n')

def reg(cfg, out):
    lines = ['Windows Registry Editor Version 5.00', '',
             f'; {cfg["name"]} 1.000: FontSubstitutes entries (15 December 2026).',
             '; Windows applies a substitute even when the original is installed, so import this only',
             f'; where {", ".join(cfg["replaces"][:-1]) + " and " + cfg["replaces"][-1] + " are" if len(cfg["replaces"]) > 1 else cfg["replaces"][0] + " is"} NOT installed (such as Impossible OS). Install {cfg["name"]} first.', '',
             r'[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]']
    lines += [f'"{a}"="{b}"' for a, b in cfg['subs']]
    open(out, 'w', newline='\r\n').write('\n'.join(lines) + '\n')

def main(slug, build, lib, root):
    cfg = FAM[slug]; out = os.path.join(root, slug); nm = cfg['name'].replace(' ', '')
    for sub in ('fonts/ttf', 'fonts/woff2', 'docs/checks', 'docs/images', 'samples', 'specimen/f', 'substitution'):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    B = os.path.join(build, slug)
    for p in glob.glob(f'{B}/ttf/*.ttf'): shutil.copy(p, f'{out}/fonts/ttf/')
    for p in glob.glob(f'{B}/woff2/*.woff2'): shutil.copy(p, f'{out}/fonts/woff2/')
    if os.path.isdir(f'{B}/variable'):
        os.makedirs(f'{out}/fonts/variable', exist_ok=True)
        for p in glob.glob(f'{B}/variable/*'): shutil.copy(p, f'{out}/fonts/variable/')
    for p in ['build-log.txt', 'metric-check-1.000.txt', 'fontbakery.txt', 'fontbakery-variable.txt']:
        if os.path.exists(f'{B}/{p}'):
            t = open(f'{B}/{p}').read().replace(build + '/', '').replace('/home/user/work/', '')
            open(f'{out}/docs/checks/{p.replace("build-log", "build-log-1.000")}', 'w').write(t)
    for p in glob.glob(f'{B}/checks/*.png'): shutil.copy(p, f'{out}/docs/checks/')
    # source scripts
    for p in ['common.py', 'geom.py', 'wgl4.py', 'additions.py', 'rounding.py', 'respace.py', 'msmetrics.py',
              'check_metrics.py', 'run_checks.sh', 'sheet.py', 'waterfall.py', 'package.py', cfg['build']]:
        if os.path.exists(f'{lib}/{p}'): shutil.copy(f'{lib}/{p}', f'{out}/source/')
    for p in ['verify_respace.py']:
        q = f'{out}/source/{p}'
        if os.path.exists(q): os.remove(q)
    shutil.rmtree(f'{out}/source/__pycache__', ignore_errors=True)
    ttfs = sorted(glob.glob(f'{out}/fonts/ttf/*.ttf'))
    main_ttf = [p for p in ttfs if p.endswith(('-Regular.ttf', '-Bold.ttf' if slug == 'argon-rounded' else '-Medium.ttf'))]
    main_ttf = main_ttf[0] if slug != 'argon-rounded' else f'{out}/fonts/ttf/ArgonRounded-Bold.ttf'
    if slug == 'francium': main_ttf = f'{out}/fonts/ttf/Francium-Medium.ttf'
    base0 = os.path.join(out, cfg['base_files'][0])
    if slug == 'francium':
        from fontTools.varLib.instancer import instantiateVariableFont
        bf = TTFont(base0); instantiateVariableFont(bf, {'wght': 560}).save('/tmp/lf560.ttf'); base0 = '/tmp/lf560.ttf'
    compare_image(base0, main_ttf, cfg['cmp_text'], f'{out}/docs/images/{slug}-1-base-and-new.png',
                  (cfg['base'].split(' (')[0], cfg['name'] + ' 1.000'))
    sample_image(ttfs, cfg['sample'], f'{out}/samples/{nm}-styles.png')
    open(f'{out}/samples/sample-text.txt', 'w').write(
        f"{cfg['name']} 1.000 sample text\n\nThe quick brown fox jumps over the lazy dog. 0123456789\n"
        "Sphinx of black quartz, judge my vow. Pack my box with five dozen liquor jugs.\n"
        "Zwölf Boxkämpfer jagen Viktor quer über den großen Sylter Deich.\n"
        "Voix ambiguë d'un cœur qui, au zéphyr, préfère les jattes de kiwis.\n"
        "Pchnąć w tę łódź jeża lub ośm skrzyń fig. Příliš žluťoučký kůň úpěl ďábelské ódy.\n"
        "Tiếng Việt: Đà Nẵng, Hà Nội, Hồ Chí Minh.\n"
        "Figures: 1,234.56 · 7/8 · ½ ¼ ¾ · € £ ¥ ₹ ₦ $ ¢ · © ® ™ · ‘single’ “double” «guillemets» – — …\n")
    # specimen web fonts
    for p in glob.glob(f'{out}/fonts/woff2/*.woff2'): shutil.copy(p, f'{out}/specimen/f/')
    from fontTools.ttLib import TTFont as T
    for bp in cfg['base_files']:
        f = T(os.path.join(out, bp)); f.flavor = 'woff2'
        f.save(f'{out}/specimen/f/base-' + os.path.basename(bp).replace('[wght]', '-VF').replace('.ttf', '.woff2'))
    shutil.copy(os.path.join(out, os.path.dirname(cfg['base_files'][0]), 'OFL.txt'), f'{out}/specimen/f/OFL-base.txt')
    shutil.copy(f'{out}/OFL.txt', f'{out}/specimen/f/OFL.txt') if os.path.exists(f'{out}/OFL.txt') else None
    conf(cfg, f'{out}/substitution/46-impossible-os-{slug}.conf')
    reg(cfg, f'{out}/substitution/{slug}-font-substitutes.reg')
    print('packaged', out)

if __name__ == '__main__':
    main(*sys.argv[1:5])
