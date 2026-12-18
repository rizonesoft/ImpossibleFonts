#!/usr/bin/env python3
"""Write specimen/index.html (and copy its fonts into specimen/f) for Sulfur Symbol or Molybdenum.
Usage: python3 -I gen_specimen.py sulfur|molybdenum FAMILY_DIR UI_FONTS_DIR
UI_FONTS_DIR holds Inter-VF.woff2, Outfit-VF.woff2, their OFL files and ui-fonts.css (the collection's page fonts)."""
import sys, csv, json, shutil, os, html
which, out, ui = sys.argv[1:4]
f = f'{out}/specimen/f'; os.makedirs(f, exist_ok=True)
for n in ('Inter-VF.woff2', 'Outfit-VF.woff2', 'OFL-Inter.txt', 'OFL-Outfit.txt', 'ui-fonts.css'):
    shutil.copy(f'{ui}/{n}', f'{f}/{n}')
CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1320);--ink:light-dark(#151a26,#eef1f7);--band:light-dark(%(band)s);--on:light-dark(#151a26,#ffffff);--acc:%(acc)s;--soft:light-dark(#f2f4f8,#182033);--line:light-dark(#d9dee8,#2a344a);--mute:color-mix(in srgb,var(--ink) 65%%,var(--bg))}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}
.band{padding:clamp(28px,4vw,60px) max(4vw,16px)}.wrap{max-width:1240px;margin:0 auto}
.s{font-family:"%(fam)s";font-style:normal}
h1,h2{font-family:Outfit,Inter,sans-serif;font-weight:700;line-height:1.05;margin:0 0 .35em}
h1{font-size:clamp(44px,7vw,52px)}h2{font-size:clamp(30px,4vw,40px)}
h3{font:600 19px/1.3 Outfit,Inter,sans-serif;margin:0 0 .3em}
.hero{background:var(--band);color:var(--on)}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:32px;align-items:center}
.tag{font:600 15px Outfit,Inter,sans-serif;margin:0 0 10px}.lede{font-size:17px;max-width:60ch;margin:0 0 22px}
.big{font-size:clamp(56px,9vw,120px);line-height:1.15;text-align:center;overflow-wrap:anywhere}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:14px}
.facts b{display:block;font:600 26px/1.1 Outfit,Inter,sans-serif}.facts span{font-size:14px}
nav{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line)}
nav .scroll{display:flex;gap:20px;max-width:1240px;margin:0 auto;padding:12px max(4vw,16px)}
nav a{flex:none;color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;white-space:nowrap;padding:8px 0}
nav a:hover,nav a:focus-visible{color:var(--acc)}.scroll{overflow-x:auto}
@media(max-width:900px){.hero .wrap{grid-template-columns:minmax(0,1fr)}nav{position:static}}
.ctl{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin-bottom:18px}
.ctl label{display:flex;flex-direction:column;font-size:14px;gap:4px}
input,select,textarea,button{font:16px Inter,sans-serif;color:var(--ink);background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:44px}
button{cursor:pointer;font-weight:600}
input[type=range]{padding:0;accent-color:var(--acc)}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.out{font-size:var(--osz,40px);line-height:1.35;overflow-wrap:anywhere;background:var(--soft);border-radius:12px;padding:18px;min-height:2em}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:6px;margin:12px 0}
.tile{background:var(--soft);border-radius:8px;padding:12px 6px 8px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:4px}
.tile .s{font-size:var(--isz,36px);line-height:1.2}
.tile b{font:500 12px/1.25 Inter,sans-serif;overflow-wrap:anywhere}.tile code{font-size:12px;color:var(--mute)}
.note{font-size:14px;color:var(--mute)}
pre{background:var(--soft);border-radius:8px;padding:14px;overflow-x:auto;font-size:14px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,420px),1fr));gap:28px}
footer{background:var(--band);color:var(--on)}footer p{max-width:70ch;margin:0 0 10px}footer a{color:inherit}
"""
def page(title, search, fam, woff, band, acc, body, script):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{html.escape(search)}">
<link rel="stylesheet" href="f/ui-fonts.css">
<style>
@font-face{{font-family:"{fam}";src:url(f/{woff}) format("woff2");font-display:block}}
{CSS % dict(band=band, acc=acc, fam=fam)}
:focus-visible{{outline:3px solid currentColor;outline-offset:2px}}html{{scroll-padding-block:6rem 1rem}}
</style></head><body>
{body}
<script>{{
{script}
}}</script>
</body></html>
"""
PUA = lambda s: ''.join(chr(0xF000 + ord(c)) if 0x20 <= ord(c) <= 0xFF else c for c in s)
COPY = """const pua=s=>[...s].map(c=>{const k=c.codePointAt(0);return k>=32&&k<=255?String.fromCodePoint(0xF000+k):c}).join('');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
for(const button of document.querySelectorAll('[data-copy]')){
  const id=button.dataset.copy, status=document.getElementById(id+'-feedback');
  let timer;
  button.addEventListener('click',async()=>{
    if(button.getAttribute('aria-disabled')==='true')return;
    clearTimeout(timer);
    button.setAttribute('aria-disabled','true');
    status.textContent='';
    try{
      await navigator.clipboard.writeText(document.getElementById(id).textContent);
      button.textContent='Copied';
      status.textContent='Copied to clipboard.';
    }catch{
      button.textContent='Retry';
      status.textContent='Copy failed. Try again or select the text below and copy it manually.';
    }finally{
      button.removeAttribute('aria-disabled');
      timer=setTimeout(()=>button.textContent='Copy',1600);
    }
  });
}"""
if which == 'sulfur':
    fam, woff = 'Sulfur Symbol', 'SulfurSymbol-Regular.woff2'
    shutil.copy(f'{out}/fonts/woff2/{woff}', f'{f}/{woff}'); shutil.copy(f'{out}/OFL.txt', f'{f}/OFL-SulfurSymbol.txt')
    rows = list(csv.DictReader(open(f'{out}/docs/sulfur-symbol-mapping.csv', encoding='utf-8')))
    data = [[r['slot'], r['type'], r['unicode'], r['character'], r['adobe_glyph_name']] for r in rows if r['slot'] != '0x20']
    conf = open(f'{out}/substitution/46-impossible-os-sulfur-symbol.conf').read()
    reg = open(f'{out}/substitution/sulfur-symbol-substitutes.reg').read().replace('\r', '')
    hero = PUA('abgDpS') + '<br>' + PUA('å ò Ö ¥ ± ¹')
    pieces = ''.join(f'<span class="s stack">{"<br>".join(PUA(c) for c in col)}</span>' for col in ('æçççè', 'éêêêë', 'ìïíïî', 'óôôôõ', 'ö÷÷÷ø', 'ùúúúû', 'üïýïþ'))
    body = f"""<header class="band hero"><div class="wrap">
<div><p class="tag">Impossible OS symbol font · stands in for Symbol</p>
<h1>Sulfur Symbol</h1><p class="lede">Documents written with the Symbol font type plain letters and let the font draw Greek letters and math signs in their place: a becomes α, p becomes π, ³ becomes ≥. Sulfur Symbol puts the same symbol in every one of those slots, at the same width and line height, so old formulas and reports read correctly. Its drawings come from the open STIX Two Math font.</p>
<div class="facts"><div><b>189</b><span>Symbol slots, all filled</span></div><div><b>Same</b><span>widths and line height as Symbol</span></div><div><b>OFL</b><span>free to use and embed</span></div></div></div>
<div class="big s" aria-label="Sample symbols">{hero}</div>
</div></header>
<nav><div class="scroll"><a href="#try">Type in it</a><a href="#slots">Every slot</a><a href="#pieces">Tall brackets</a><a href="#use">How to use it</a></div></nav>
<main>
<section class="band" id="try"><div class="wrap">
<h2>Type the way a Symbol document does</h2>
<p>Type ordinary keys below. The line under the box shows them as Sulfur Symbol draws them, the way they appear in a document set in Symbol.</p>
<div class="ctl"><label style="flex:1 1 320px">Keys<input id="q" value="a + b = g,  p r^2,  S x &#163; &#165;" autocomplete="off" spellcheck="false"></label>
<label>Size <span id="szv">40 px</span><input id="sz" type="range" min="12" max="96" value="40"></label></div>
<div class="out s" id="o" aria-live="polite"></div>
<p class="note">Try: <button type="button" data-k="a b g d e z h q i k l m n x o p r s t u f c y w">Greek</button> <button type="button" data-k="&quot; $ ' &#163; &#179; &#185; &#186; &#187; &#192; &#200; &#204; &#206; &#206; &#217; &#229; &#242;">Math signs</button> <button type="button" data-k="&#171; &#172; &#173; &#174; &#175; &#219; &#220; &#221; &#222; &#223;">Arrows</button></p>
</div></section>
<section class="band" id="slots" style="background:var(--soft)"><div class="wrap">
<h2>Every slot</h2>
<div class="ctl"><label style="flex:1 1 300px">Search by key, name or Unicode<input id="f" placeholder="pi, 0x70, U+2211, sum"></label>
<label>Size <span id="isv">36 px</span><input id="is" type="range" min="16" max="72" value="36"></label></div>
<p class="note" id="cnt"></p><div class="tiles" id="t"></div>
</div></section>
<section class="band" id="pieces"><div class="wrap">
<h2>Tall brackets join up</h2>
<p>Symbol builds tall parentheses, brackets, braces and integrals from pieces set one per line. Sulfur Symbol's pieces sit at Symbol's line height, so they join.</p>
<div class="pieces">{pieces}</div>
</div></section>
<section class="band" id="use" style="background:var(--soft)"><div class="wrap cols">
<div><h3>Install</h3><p><b>Impossible OS and Linux:</b> copy SulfurSymbol-Regular.ttf to ~/.local/share/fonts and run fc-cache -f.<br><b>Windows:</b> right-click the TTF and choose Install for all users.<br><b>Web:</b> load the WOFF2 with @font-face and set text in "Sulfur Symbol".</p>
<h3>Fontconfig rule</h3><p>Answers for "Symbol" only where Symbol isn't installed. <button type="button" data-copy="c1">Copy</button></p><div role="status" id="c1-feedback"></div><pre id="c1" tabindex="0">{html.escape(conf)}</pre></div>
<div><h3>Windows substitute</h3><p>Windows applies a substitute even when Symbol is installed, so add this only where it isn't. <button type="button" data-copy="c2">Copy</button></p><div role="status" id="c2-feedback"></div><pre id="c2" tabindex="0">{html.escape(reg)}</pre>
<h3>What's in it</h3><p>Drawings from STIX Two Math 2.12 (SIL Open Font License 1.1). Slots and widths from Adobe's published Symbol font metrics. No outlines from Symbol. Version 1.001, Rizonetech / Impossible OS.</p></div>
</div></section>
</main>
<footer class="band"><div class="wrap"><p>Sulfur Symbol 1.000 is part of the Impossible OS font collection by Rizonetech. Licence: SIL Open Font License 1.1; the page text uses Inter and Outfit, also OFL. Everything on this page loads from the page itself.</p></div></footer>"""
    css_extra = '<style>.pieces{display:flex;flex-wrap:wrap;gap:28px;font-size:56px;line-height:1}.stack{display:inline-block;line-height:1.225}</style>'
    body = body.replace('<nav>', css_extra + '<nav>', 1)
    script = COPY + f"""
const D={json.dumps(data, ensure_ascii=False)};
const q=document.getElementById('q'),o=document.getElementById('o'),sz=document.getElementById('sz');
const show=()=>{{o.textContent=pua(q.value);o.style.setProperty('--osz',sz.value+'px');document.getElementById('szv').textContent=sz.value+' px'}};
q.addEventListener('input',show);sz.addEventListener('input',show);
document.querySelectorAll('[data-k]').forEach(b=>b.addEventListener('click',()=>{{q.value=b.dataset.k;show()}}));show();
const t=document.getElementById('t'),fi=document.getElementById('f'),is=document.getElementById('is');
const draw=()=>{{const w=fi.value.trim().toLowerCase();const L=D.filter(r=>!w||r.some(x=>String(x).toLowerCase().includes(w)));
t.innerHTML=L.map(r=>`<div class="tile"><span class="s" aria-label="${{esc(r[3])}}">${{esc(pua(r[1]))}}</span><b>${{esc(r[4])}}</b><code>key ${{esc(r[1])}} · ${{esc(r[0])}}</code><code>${{esc(r[2])}}</code></div>`).join('');
document.getElementById('cnt').textContent=L.length+' of '+D.length+' symbols';t.style.setProperty('--isz',is.value+'px');document.getElementById('isv').textContent=is.value+' px'}};
fi.addEventListener('input',draw);is.addEventListener('input',draw);draw();"""
    doc = page('Sulfur Symbol specimen', 'A specimen for Sulfur Symbol, the Impossible OS stand-in for the Symbol font. Type ordinary keys and see the Greek letters and math signs a Symbol document shows, browse and search all 189 slots, see tall brackets built from pieces, and copy the install and substitution rules.', fam, woff, '#ffd84d,#5a4a00', '#c2410c', body, script)
else:
    fam, woff = 'Molybdenum', 'Molybdenum-Regular.woff2'
    shutil.copy(f'{out}/fonts/woff2/{woff}', f'{f}/{woff}'); shutil.copy(f'{out}/OFL.txt', f'{f}/OFL-Molybdenum.txt')
    rows = list(csv.DictReader(open(f'{out}/docs/molybdenum-mapping.csv', encoding='utf-8')))
    data = [[r['code'], r['character'], r['what_it_is'], r['unicode_look_alike']] for r in rows]
    conf = open(f'{out}/substitution/46-impossible-os-molybdenum.conf').read()
    reg = open(f'{out}/substitution/molybdenum-substitutes.reg').read().replace('\r', '')
    def L(ch, cls=''): return f'<i class="s ly {cls}">{PUA(ch)}</i>'
    def checkbox(on): return f'<span class="ctrlx cb" role="checkbox" aria-checked="{str(on).lower()}" tabindex="0">' + L('g','face') + L('e','sh') + L('f','hi') + L('c','dk') + L('d','lt') + (L('b','mk') if on else '') + '</span>'
    def radio(on): return f'<span class="ctrlx rb" role="radio" aria-checked="{str(on).lower()}" tabindex="0">' + L('n','face') + L('j','sh') + L('k','hi') + L('l','dk') + L('m','lt') + (L('i','mk') if on else '') + '</span>'
    def btn(ch, label): return f'<span class="cap" title="{label}" aria-label="{label}">{L(ch)}</span>'
    window = f"""<div class="win" id="win"><div class="title"><span>Molybdenum</span><span class="caps">{btn('0','Minimise')}{btn('1','Maximise')}{btn('r','Close')}</span></div>
<div class="body"><p><label class="opt">{checkbox(True)} Show the toolbar</label></p><p><label class="opt">{checkbox(False)} Start minimised</label></p>
<p><label class="opt">{radio(True)} Small icons</label> <label class="opt">{radio(False)} Large icons</label></p>
<p class="menu"><span><i class="s">{PUA('a')}</i> Word wrap</span><span>Recent files <i class="s">{PUA('8')}</i></span></p><span class="grip">{L('o','hi2')}{L('p','sh2')}</span></div></div>"""
    body = f"""<header class="band hero"><div class="wrap">
<div><p class="tag">Impossible OS interface font · stands in for Marlett</p>
<h1>Molybdenum</h1><p class="lede">Windows programs draw window buttons, scroll arrows, menu check marks, classic check boxes and radio buttons with a tiny font called Marlett, asking for each picture by a letter. Molybdenum answers with the same pictures in the same slots, all drawn new, so those programs keep their buttons where Marlett is missing.</p>
<div class="facts"><div><b>36</b><span>interface symbols</span></div><div><b>1 em</b><span>square, fills its button</span></div><div><b>OFL</b><span>free to use and embed</span></div></div></div>
<div>{window}</div>
</div></header>
<nav><div class="scroll"><a href="#layers">Controls from layers</a><a href="#slots">Every slot</a><a href="#use">How to use it</a></div></nav>
<main>
<section class="band" id="layers"><div class="wrap">
<h2>Controls built from layers</h2>
<p>The window above is made only of Molybdenum glyphs painted on top of each other in different colours, the way classic Windows draws a check box (outer frame, inner frame, face, check) and a radio button (ring halves, face, dot). Click the check boxes and radio buttons to try them, or change the size.</p>
<div class="ctl"><label>Size <span id="szv">16 px</span><input id="sz" type="range" min="11" max="64" value="16"></label></div>
<div class="layerdemo">{''.join(f'<figure><span class="ctrlx big2">{L(c, k)}</span><figcaption>key {c}</figcaption></figure>' for c, k in (('g','face'),('e','sh'),('f','hi'),('c','dk'),('d','lt'),('b','mk')))}<figure><span class="ctrlx big2">{L('g','face')}{L('e','sh')}{L('f','hi')}{L('c','dk')}{L('d','lt')}{L('b','mk')}</span><figcaption>all six</figcaption></figure></div>
</div></section>
<section class="band" id="slots" style="background:var(--soft)"><div class="wrap">
<h2>Every slot</h2>
<div class="ctl"><label style="flex:1 1 300px">Search by key or name<input id="f" placeholder="close, r, radio"></label>
<label>Size <span id="isv">36 px</span><input id="is" type="range" min="11" max="72" value="36"></label></div>
<p class="note" id="cnt"></p><div class="tiles" id="t"></div>
<p class="note">At 13 and 16 px, Windows GDI placed the edges of all 36 drawings within one pixel of Marlett. W is a plain window, where Marlett has the old Windows logo.</p>
</div></section>
<section class="band" id="use"><div class="wrap cols">
<div><h3>Install</h3><p><b>Impossible OS and Linux:</b> copy Molybdenum-Regular.ttf to ~/.local/share/fonts and run fc-cache -f.<br><b>Web:</b> load the WOFF2 with @font-face and type the key letters in an element set in "Molybdenum".</p>
<h3>Fontconfig rule</h3><p>Answers for "Marlett" only where Marlett isn't installed. <button type="button" data-copy="c1">Copy</button></p><div role="status" id="c1-feedback"></div><pre id="c1" tabindex="0">{html.escape(conf)}</pre></div>
<div><h3>Windows substitute</h3><p>Windows draws its own window frames with Marlett, so never add this where Marlett is installed. <button type="button" data-copy="c2">Copy</button></p><div role="status" id="c2-feedback"></div><pre id="c2" tabindex="0">{html.escape(reg)}</pre>
<h3>What's in it</h3><p>36 new drawings by Rizonetech / Impossible OS, version 1.001, under the SIL Open Font License 1.1.</p></div>
</div></section>
</main>
<footer class="band"><div class="wrap"><p>Molybdenum 1.001 is part of the Impossible OS font collection by Rizonetech. Licence: SIL Open Font License 1.1; the page text uses Inter and Outfit, also OFL. Everything on this page loads from the page itself.</p></div></footer>"""
    css_extra = """<style>
.ctrlx{position:relative;flex:none;display:inline-block;width:1em;height:1em;font-size:var(--c,16px);vertical-align:-.15em;cursor:pointer}
.ly{position:absolute;left:0;bottom:0;line-height:1;font-style:normal}
.face{color:#ffffff}.sh{color:#808080}.hi{color:#ffffff}.dk{color:#404040}.lt{color:#d4d0c8}.mk{color:#000000}.hi2{color:#ffffff}.sh2{color:#808080}
.win{background:#d4d0c8;color:#000;border:2px outset #f0f0f0;width:100%;max-width:420px;margin:0 auto;font:clamp(14px,var(--c,16px),18px)/1.4 Inter,sans-serif}
.title{display:flex;flex-wrap:wrap;gap:4px;justify-content:space-between;align-items:center;background:#0a246a;color:#fff;padding:3px 4px 3px 8px;font-weight:600}
.caps{display:flex;gap:2px}.cap{display:inline-grid;place-items:center;width:calc(var(--c,16px)*1.15);height:var(--c,16px);background:#d4d0c8;border:1px outset #fff;font-size:var(--c,16px)}
.cap .ly{position:static}.cap .s{color:#000;line-height:1}
.body{position:relative;padding:12px 14px max(22px,var(--c,16px))}.body p{margin:0 0 10px}.opt{display:inline-flex;align-items:center;gap:8px;margin-right:16px;cursor:pointer}
.menu{display:flex;flex-direction:column;gap:4px;background:#fff;border:1px solid #808080;padding:6px 8px;max-width:220px}.menu span{display:flex;align-items:center;justify-content:space-between;gap:10px}.menu .s{line-height:1;font-size:var(--c,16px)}
.grip{position:absolute;right:2px;bottom:2px;width:var(--c,16px);height:var(--c,16px);font-size:var(--c,16px)}
.layerdemo{display:flex;flex-wrap:wrap;gap:20px;align-items:end}.layerdemo figure{margin:0;text-align:center}.layerdemo .big2{--c:64px;background:#d4d0c8;outline:8px solid #d4d0c8}
.layerdemo figcaption{font-size:13px;color:var(--mute);margin-top:12px}
</style>"""
    body = body.replace('<nav>', css_extra + '<nav>', 1)
    script = COPY + f"""
const D={json.dumps(data, ensure_ascii=False)};
const sz=document.getElementById('sz'),win=document.getElementById('win');
const sz2=()=>{{win.style.setProperty('--c',sz.value+'px');document.getElementById('szv').textContent=sz.value+' px'}};sz.addEventListener('input',sz2);sz2();
const toggle=el=>{{const rb=el.classList.contains('rb');if(rb){{el.closest('p').querySelectorAll('.rb').forEach(r=>{{r.setAttribute('aria-checked','false');r.querySelector('.mk')?.remove()}})}}
const on=rb?true:el.getAttribute('aria-checked')!=='true';el.setAttribute('aria-checked',String(on));const m=el.querySelector('.mk');
if(on&&!m){{const i=document.createElement('i');i.className='s ly mk';i.textContent=pua(rb?'i':'b');el.appendChild(i)}}if(!on&&m)m.remove()}};
document.querySelectorAll('.opt').forEach(l=>l.addEventListener('click',e=>{{e.preventDefault();toggle(l.querySelector('.ctrlx'))}}));
document.querySelectorAll('.opt .ctrlx').forEach(c=>c.addEventListener('keydown',e=>{{if(e.key===' '||e.key==='Enter'){{e.preventDefault();toggle(c)}}}}));
const t=document.getElementById('t'),fi=document.getElementById('f'),is=document.getElementById('is');
const draw=()=>{{const w=fi.value.trim().toLowerCase();const L=D.filter(r=>!w||r.some(x=>String(x).toLowerCase().includes(w)));
t.innerHTML=L.map(r=>`<div class="tile"><span class="s">${{esc(pua(r[1]))}}</span><b>${{esc(r[2])}}</b><code>key ${{esc(r[1])}} · ${{esc(r[0])}}</code></div>`).join('');
document.getElementById('cnt').textContent=L.length+' of '+D.length+' symbols';t.style.setProperty('--isz',is.value+'px');document.getElementById('isv').textContent=is.value+' px'}};
fi.addEventListener('input',draw);is.addEventListener('input',draw);draw();"""
    doc = page('Molybdenum specimen', 'A specimen for Molybdenum, the Impossible OS stand-in for the Marlett interface font. A small classic-style window built only from Molybdenum glyphs shows working check boxes, radio buttons, title-bar buttons and a size grip; browse every slot by key and copy the install and substitution rules.', fam, woff, '#9fd4c4,#163f37', '#b45309', body, script)
open(f'{out}/specimen/index.html', 'w', encoding='utf-8').write(doc); print('wrote', f'{out}/specimen/index.html', len(doc))
