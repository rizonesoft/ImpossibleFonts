"""Write a self-hosted specimen page for a family folder: specimen/index.html + specimen/f/*.woff2.

usage: make_specimen.py FAMILY_DIR family.json

Uses fonts/ttf/*.ttf (and fonts/variable/*.ttf if present) of the family, plus the base fonts listed
in family.json "base.files" (paths relative to FAMILY_DIR) for a side-by-side comparison. Every font
is served from specimen/f/; the page's own text uses the system UI font stack, so it loads nothing
from other hosts (check it with check_site.py). Sections: intro, improvements, every style with
editable sample text, sizes 9-64 px, base vs new, glyph set, substitution rules, licence.
"""
import sys, os, glob, html, json, shutil
from fontTools.ttLib import TTFont

CSS = """
:root{--fg:#1b1b1f;--mut:#6b6b75;--bd:#e3e3e8;--bg:#fff;--card:#f7f7f9}
@media (prefers-color-scheme:dark){:root{--fg:#ececf1;--mut:#a0a0aa;--bd:#33333a;--bg:#151518;--card:#1d1d21}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
main{max-width:1100px;margin:0 auto;padding:32px 20px 80px}h1{font-size:40px;margin:0 0 4px}
h2{font-size:18px;margin:40px 0 12px;border-bottom:1px solid var(--bd);padding-bottom:6px}
.mut{color:var(--mut)}.row{display:grid;grid-template-columns:220px 1fr;gap:16px;padding:10px 0;border-bottom:1px solid var(--bd);align-items:baseline}
.lab{color:var(--mut);font-size:12px}.s{font-size:34px;outline:none;overflow-wrap:anywhere}
.sz{display:grid;grid-template-columns:60px 1fr;gap:12px;padding:2px 0;white-space:nowrap;overflow:hidden}
.grid{display:flex;flex-wrap:wrap;gap:2px}.grid span{width:46px;height:52px;display:flex;align-items:center;justify-content:center;
font-size:28px;background:var(--card);border-radius:4px}
code{font-size:13px}ul{padding-left:20px}
"""


def woff2(src, dst):
    f = TTFont(src); f.flavor = 'woff2'; f.save(dst)


def main(d, cfgp):
    c = json.load(open(cfgp)); fam = c['family']
    sp = os.path.join(d, 'specimen'); fd = os.path.join(sp, 'f'); os.makedirs(fd, exist_ok=True)
    faces, styles = [], []
    ttfs = sorted(glob.glob(os.path.join(d, 'fonts', 'ttf', '*.ttf')) + glob.glob(os.path.join(d, 'fonts', 'otf', '*.otf')))
    if not ttfs:
        sys.exit('no fonts in fonts/ttf or fonts/otf')
    for p in ttfs:
        w = os.path.splitext(os.path.basename(p))[0] + '.woff2'
        pre = os.path.join(d, 'fonts', 'woff2', w)
        shutil.copy(pre, os.path.join(fd, w)) if os.path.exists(pre) else woff2(p, os.path.join(fd, w))
        t = TTFont(p, lazy=True); key = f'S{len(styles)}'
        faces.append(f"@font-face{{font-family:'{key}';src:url('f/{html.escape(w)}') format('woff2')}}")
        styles.append((key, t['name'].getDebugName(4), t['OS/2'].usWidthClass, bool(t['OS/2'].fsSelection & 1), t['OS/2'].usWeightClass, p))
    styles.sort(key=lambda s: (-s[2], s[3], s[4]))
    main_style = next((s for s in styles if s[1] in (fam, f'{fam} Regular')), styles[0])
    base_keys = []
    for i, b in enumerate(c.get('base', {}).get('files', [])):
        bp = os.path.join(d, b)
        if not os.path.exists(bp):
            print('base font missing, comparison skipped:', b); continue
        w = 'base-' + os.path.splitext(os.path.basename(bp))[0].replace('[', '').replace(']', '') + '.woff2'
        woff2(bp, os.path.join(fd, w))
        it = 'italic' if 'Italic' in bp else 'normal'
        faces.append(f"@font-face{{font-family:'B{i}';src:url('f/{html.escape(w)}') format('woff2');font-weight:1 1000;font-style:{it}}}")
        base_keys.append((f'B{i}', os.path.basename(bp)))
    lic = c.get('base', {}).get('licence_file')
    if lic and os.path.exists(os.path.join(d, lic)):
        shutil.copy(os.path.join(d, lic), os.path.join(fd, 'LICENSE-fonts.txt'))
    cm = TTFont(main_style[5]).getBestCmap()
    sample = c.get('sample', 'The quick brown fox jumps over the lazy dog 0123456789')
    chars = ''.join(f'<span>{html.escape(chr(u))}</span>' for u in sorted(cm)
                    if u > 0x20 and not 0x7F <= u < 0xA0 and u != 0xAD and not 0x300 <= u < 0x370 and not 0xD800 <= u < 0xE000)
    E = html.escape
    rows = '\n'.join(f'<div class=row><span class=lab>{E(n)}</span><span class=s style="font-family:\'{k}\'" contenteditable spellcheck=false>{E(sample)}</span></div>'
                     for k, n, *_ in styles)
    sizes = '\n'.join(f'<div class=sz><span class=lab>{px}px</span><span style="font-family:\'{main_style[0]}\';font-size:{px}px">{E(sample)}</span></div>'
                      for px in (9, 10, 11, 12, 13, 14, 16, 20, 28, 40, 64))
    cmp_text = c.get('compare_text', sample)
    cmp = ''
    if base_keys:
        cmp = '<h2>Base and new, side by side</h2>' + ''.join(
            f'<div class=row><span class=lab>{E(c["base"]["name"])} ({E(n)})</span><span class=s style="font-family:\'{k}\'">{E(cmp_text)}</span></div>'
            for k, n in base_keys[:1]) + \
            f'<div class=row><span class=lab>{E(fam)} {E(c["version"])}</span><span class=s style="font-family:\'{main_style[0]}\'">{E(cmp_text)}</span></div>'
    imp = ''.join(f'<li>{E(x)}</li>' for x in c.get('improvements', []))
    subs = '<br>'.join(f'{E(a)} &rarr; {E(b)}' for a, b in c.get('substitutions', []))
    b = c.get('base', {})
    page = f"""<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{E(fam)} {E(c['version'])} specimen</title><style>{''.join(faces)}{CSS}</style></head><body><main>
<p class=mut>{E(c.get('collection', ''))}</p>
<h1 style="font-family:'{main_style[0]}'">{E(fam)}</h1>
<p>{E(c.get('intro', ''))}</p>
<p class=mut>Version {E(c['version'])} &middot; based on {E(b.get('name', ''))} {E(b.get('version', ''))} ({E(b.get('licence', ''))}) &middot; stands in for {E(', '.join(c.get('replaces', [])) or 'nothing (new family)')}</p>
{('<h2>What improved</h2><ul>' + imp + '</ul>') if imp else ''}
<h2>Styles</h2><p class=mut>Click a line to type your own text.</p>
{rows}
<h2>Sizes</h2>
{sizes}
{cmp}
<h2>Character set ({len(cm)} code points)</h2>
<div class=grid style="font-family:'{main_style[0]}'">{chars}</div>
{('<h2>Substitution</h2><p>' + subs + '</p>') if subs else ''}
<h2>Licence</h2><p>{E(c.get('licence_note', 'The fonts are under the licence in the family folder; the base font keeps its copyright notice.'))}</p>
</main></body></html>
"""
    open(os.path.join(sp, 'index.html'), 'w').write(page)
    print('wrote', os.path.join(sp, 'index.html'), f'({len(styles)} styles, {len(base_keys)} base fonts, {len(cm)} characters)')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:3])
