"""Write specimen/index.html for a family folder (web fonts in specimen/f/).
usage: make_specimen.py SLUG FAMILY_DIR"""
import sys, os, glob, html, json
from fontTools.ttLib import TTFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FAM = {
 'iridium': dict(name='Iridium', replaces=['Impact'], base='Anton 2.116', base_files=['source/anton/Anton-Regular.ttf'],
     subs=[('Impact', 'Iridium')], build='build_iridium.py', inputs='anton/, sofiasans/ and argon/Argon-Bold.ttf',
     sample='HEADLINE NEWS · Breaking: Quick brown fox jumps the lazy dog',
     cmp_text=['ANTON 2.116 / IRIDIUM 1.002', 'Hamburgefonstiv 0123456789', 'Breaking news: ‼ ‛ ‗ ⁿ ℅ ﬀ ﬃ ♠ ♥ ← →', 'ΝΕΑ Αθήνα · НОВОСТИ Київ']),
 'francium': dict(name='Francium', replaces=['Franklin Gothic Book', 'Franklin Gothic Medium', 'Franklin Gothic Demi', 'Franklin Gothic Heavy',
     'Franklin Gothic Medium Cond', 'Franklin Gothic Demi Cond'], base='Libre Franklin 3.000',
     base_files=['source/librefranklin/LibreFranklin[wght].ttf', 'source/librefranklin/LibreFranklin-Italic[wght].ttf'],
     subs=[('Franklin Gothic Book', 'Francium Book'), ('Franklin Gothic Medium', 'Francium Medium'), ('Franklin Gothic Demi', 'Francium Demi'),
           ('Franklin Gothic Heavy', 'Francium Heavy'), ('Franklin Gothic Medium Cond', 'Francium Medium Cond'),
           ('Franklin Gothic Demi Cond', 'Francium Demi Cond')],
     build='build_francium.py', inputs='librefranklin/, commissioner/ and argon/',
     sample='Annual Report 2026 · Quick brown fox jumps over the lazy dog',
     cmp_text=['LIBRE FRANKLIN 3.000 / FRANCIUM 1.003', 'Hamburgefonstiv 0123456789', 'Annual report: ſ ‼ ⁿ ℅ ﬀ ﬃ ← → ♠ ┌─┐', 'Ετήσια έκθεση']),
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
     build='build_barium.py', inputs='barlow/, barlowsemicondensed/, barlowcondensed/, sofiasans/ and argon/',
     sample='Platform 9 · Departure 14:35 · Quick brown fox jumps over the lazy dog',
     cmp_text=['BARLOW 1.408 / BARIUM 1.002', 'Hamburgefonstiv 0123456789', 'Platform 9: № 5 · ₹ ₦ ₵ ₿ · Ɔ ɔ Ǝ ǝ Ṣ ṣ ⁰', 'Αναχώρηση · Отправление · Відправлення']),
 'argon-rounded': dict(name='Argon Rounded', replaces=['Arial Rounded MT Bold'], base='Argon 1.101 (from Arimo)',
     base_files=['source/argon/Argon-Bold.ttf', 'source/argon/Argon-Regular.ttf'],
     subs=[('Arial Rounded MT Bold', 'Argon Rounded Bold')],
     build='build_argon_rounded.py', inputs='argon/',
     sample='Friendly signs · Quick brown fox jumps over the lazy dog',
     cmp_text=['ARGON 1.101 / ARGON ROUNDED 1.001', 'Hamburgefonstiv 0123456789', 'Kitchen, Bus Stop, AVENUE 42 · Wave!']),
}

INFO = {
 'iridium': dict(intro='A heavy, tightly spaced condensed display sans for headlines and posters. It stands in for Impact: every character the two share has Impact\'s width, and lines are spaced like Impact\'s.',
   improve=['Impact\'s advance widths for all 676 characters the two fonts share, and Impact\'s line spacing, with kerning specific to Iridium.',
            'Capitals and lower case set to Impact\'s proportions: Anton\'s outlines were made shorter (capitals 1619 units, from 1760) with horizontal strokes thickened to keep the weight.',
            'Greek and Cyrillic fitted from Sofia Sans Extra Condensed, with Bulgarian forms. No native reader has reviewed the Greek and Cyrillic letters.',
            '88 new characters: the box drawing and block elements DOS and terminal text use, arrows, card suits, smileys and other WGL4 symbols, and ‼ ‛ ‗ ‾ ⁿ ℅ ﬀ ﬃ ﬄ.',
            'Hinted for Windows, vendor ID RZNT, embedding allowed.']),
 'francium': dict(intro='A workhorse American gothic for headings, reports and signs. It stands in for the Franklin Gothic styles that come with Office: each style has the matching Franklin Gothic style\'s widths and line spacing.',
   improve=['Ten static styles cover Book, Medium, Demi, Heavy, their italics, Medium Cond and Demi Cond, each with that style\'s advance widths and Franklin Gothic\'s line spacing.',
            '652 to 657 shared characters in each style have exactly the advance width of the original.',
            'Condensed styles made from Libre Franklin by narrowing with the stems kept at weight, so they read as true condensed cuts rather than squeezed text.',
            'Greek fitted from Commissioner. No native reader has reviewed the Greek letters.',
            'New characters in every style: ſ, ‼ ‛ ‗ ‾ ⁿ ℅, ﬀ ﬃ ﬄ, a soft hyphen, 39 arrows and WGL4 symbols, and the box drawing and block elements.',
            'A variable font pair (Francium Variable, wght 100-900) for the web and design apps.']),
 'barium': dict(intro='A DIN-style sans for interfaces, signs and tables. It stands in for Bahnschrift: each of the fifteen styles has the widths of the Bahnschrift style of the same name, but the useTypoMetrics flag differs.',
   improve=['Fifteen styles in three widths (normal, SemiCondensed, Condensed) and five weights, named like Bahnschrift\'s, each with that style\'s advance widths.',
            'All 647 characters that Barium shares with Bahnschrift have the same advance width in each of the fifteen styles.',
            'Stroke weights tuned from the nearest Barlow weight so each style matches the colour of the Bahnschrift style it replaces.',
            'Greek and Cyrillic fitted from Sofia Sans, with Bulgarian forms. No native reader has reviewed the Greek and Cyrillic letters.',
            '38 new characters: 28 currency signs (₹ ₦ ₵ ₿ and more), №, ⁰, ―, ∶, Ṣ ṣ, Ɔ ɔ Ǝ ǝ.',
            'Hinted for Windows, vendor ID RZNT, embedding allowed.']),
 'argon-rounded': dict(intro='A friendly rounded sans for signs, labels and children\'s material. Its Bold stands in for Arial Rounded MT Bold, matching 240 of 241 shared advances. Regular, Medium and SemiBold have no direct comparison.',
   improve=['Every corner of Argon rounded off: outer corners get a radius of half the stem, inner corners a small one, so the letters keep Argon\'s shapes and spacing.',
            'Argon Rounded Bold has Arial Rounded MT Bold\'s advance widths for 240 of 241 shared characters (π differs) and its line spacing.',
            'Four weights instead of one, and Argon\'s full character set: Latin, Greek, Cyrillic, WGL4 symbols and box drawing, about 3,170 characters.',
            'Hinted for Windows, vendor ID RZNT, embedding allowed.']),
}

def main(slug, d):
    cfg = FAM[slug]; info = INFO[slug]; fam = cfg['name']
    woffs = sorted(os.path.basename(p) for p in glob.glob(f'{d}/specimen/f/*.woff2'))
    faces, styles = [], []
    for w in woffs:
        if w.startswith('base-'):
            order = [os.path.basename(b).replace('[wght]', '-VF').replace('.ttf', '.woff2') for b in cfg['base_files']]
            nm = 'Base' + str(order.index(w[5:]))
            faces.append(f"@font-face{{font-family:'{nm}';src:url('f/{w}') format('woff2');font-weight:100 900;font-style:{'italic' if 'Italic' in w else 'normal'}}}")
            continue
        if '[' in w:
            continue
        ttf = f"{d}/fonts/ttf/{w.replace('.woff2', '.ttf')}"
        t = TTFont(ttf); n = t['name']; full = n.getDebugName(4)
        key = 'S' + str(len(styles))
        faces.append(f"@font-face{{font-family:'{key}';src:url('f/{w}') format('woff2')}}")
        styles.append((key, full, t['OS/2'].usWeightClass, t['OS/2'].usWidthClass, bool(t['OS/2'].fsSelection & 1)))
    styles.sort(key=lambda s: (-s[3], s[4], s[2]))
    version = {'francium': '1.003', 'argon-rounded': '1.001'}.get(slug, '1.002')
    main_key = [s for s in styles if s[1] in (f'{fam} Book', f'{fam}', f'{fam} Regular', 'Argon Rounded Bold', 'Iridium Regular')]
    main_key = (main_key or styles)[0][0]
    t = TTFont(f"{d}/fonts/ttf/{woffs[-1].replace('.woff2', '.ttf')}") if False else None
    cm = TTFont(glob.glob(f'{d}/fonts/ttf/*.ttf')[0]).getBestCmap()
    chars = ''.join((html.escape(chr(c)) if c != 0xFFFD else "&#xFFFD;") for c in sorted(cm) if c > 0x20 and not 0x7f <= c < 0xa0 and c != 0xad
                    and not 0x300 <= c < 0x370)
    rows = '\n'.join(f"<div class=row><span class=lab>{html.escape(n)}</span><span class=s style=\"font-family:'{k}'\" role=textbox aria-label=\"Edit {html.escape(n)} sample\" contenteditable>{html.escape(cfg['sample'])}</span></div>" for k, n, *_ in styles)
    sizes = '\n'.join(f"<div class=sz><span class=lab>{px}px</span><span style=\"font-family:'{main_key}';font-size:{px}px\">The quick brown fox jumps over the lazy dog 0123456789</span></div>" for px in (9, 10, 11, 12, 13, 14, 16, 20, 28, 40, 64))
    imp = '\n'.join(f'<li>{html.escape(x)}</li>' for x in info['improve'])
    basecmp = ''.join(f"<div class=row><span class=lab>{lab}</span><span class=s style=\"font-family:'{k}';{'font-weight:400' if (slug == 'francium' and k == 'Base0') else ''}\">{html.escape(cfg['cmp_text'][1])}<br>{'<br>'.join(html.escape(x) for x in cfg['cmp_text'][2:])}</span></div>"
                      for k, lab in (('Base0', html.escape(cfg['base'].split(' (')[0])), (main_key, html.escape(fam + ' ' + version))))
    subs = '<br>'.join(f'{html.escape(a)} → {html.escape(b)}' for a, b in cfg['subs'])
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(fam)} {version} specimen</title>
<meta name="claude:search" content="Type specimen for {html.escape(fam)} {version}, an open-source font in the Impossible OS collection that stands in for {html.escape(', '.join(cfg['replaces']))}. Shows every style with editable sample text, the base font side by side, sizes from 9 to 64 px and the full character set. A font specimen sheet or type sampler.">
<style>
{chr(10).join(faces)}
:root{{color-scheme:light dark;--ink:light-dark(#18181b,#ececef);--mute:light-dark(#5f5f67,#a1a1aa);--line:light-dark(#e4e4e7,#33333a);--bg:light-dark(#fff,#141416)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:32px 20px 80px}}
h1{{font-family:'{main_key}';font-size:72px;line-height:1.05;margin:0 0 8px;font-weight:normal}}
h2{{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--mute);margin:48px 0 12px;border-top:1px solid var(--line);padding-top:16px}}
.lead{{font-size:17px;max-width:760px}} .meta{{color:var(--mute)}}
.row{{display:flex;gap:16px;align-items:baseline;padding:10px 0;border-bottom:1px solid var(--line)}}
.lab{{flex:0 0 220px;color:var(--mute);font-size:13px}} .s{{font-size:34px;line-height:1.2;overflow-wrap:anywhere}}
.sz{{display:flex;gap:16px;align-items:baseline;padding:4px 0;overflow-wrap:anywhere}} .sz .lab{{flex:0 0 60px}}
.glyphs{{font-family:'{main_key}';font-size:30px;line-height:1.5;word-break:break-all;letter-spacing:.12em}}
li{{margin:6px 0}} code{{font-size:13px}}
@media (max-width:640px){{.row{{flex-direction:column;gap:2px}} .lab{{flex:none}} h1{{font-size:48px}}}}
:focus-visible{{outline:3px solid currentColor;outline-offset:2px}}html{{scroll-padding-block:6rem 1rem}}
</style></head><body><main>
<h1>{html.escape(fam)}</h1>
<p class=lead>{html.escape(info['intro'])}</p>
<p class=meta>Version {version} · Impossible OS · Based on {html.escape(cfg['base'])} · SIL Open Font License 1.1 · Stands in for {html.escape(', '.join(cfg['replaces']))}</p>
<h2>Styles (click a line to type your own text)</h2>
{rows}
<h2>Base and {html.escape(fam)} side by side</h2>
{basecmp}
<h2>What was improved</h2>
<ul>{imp}</ul>
<h2>Sizes</h2>
{sizes}
<h2>Character set</h2>
<div class=glyphs>{chars}</div>
<h2>Substitution</h2>
<p>{subs}</p>
<p class=meta>Fontconfig and Windows FontSubstitutes files are in the family's <code>substitution/</code> folder. Fonts served from <code>f/</code>; their licences are in <code>f/OFL.txt</code> and <code>f/OFL-base.txt</code>.</p>
</main></body></html>
"""
    open(f'{d}/specimen/index.html', 'w').write(page)
    print(slug, len(page), 'bytes', len(styles), 'styles')

if __name__ == '__main__':
    main(*sys.argv[1:3])
