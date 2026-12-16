"""Write specimen/index.html for Tungsten Dings (three families) or Rhodium Web.
Usage: python3 -I gen_specimen.py BUILD_DIR OUT_ROOT FAMILY"""
import sys, os, json, unicodedata, html
build, root, family = sys.argv[1:]
rep = json.load(open(os.path.join(build, 'build-report.json')))
def nm(u):
    if u is None: return 'four-pane window (new drawing)'
    try: return unicodedata.name(chr(u)).lower()
    except ValueError: return ''
def data(key):
    return [[int(r['slot'], 16), r['unicode'] or 0, nm(r['unicode'])] for r in rep[key]]

PAGES = {
 'tungsten-dings': dict(title='Tungsten Dings specimen', fams=[
    ('Tungsten Dings', 'TungstenDings-Regular', 'Wingdings', 'wingdings'),
    ('Tungsten Dings 2', 'TungstenDings2-Regular', 'Wingdings 2', 'wingdings2'),
    ('Tungsten Dings 3', 'TungstenDings3-Regular', 'Wingdings 3', 'wingdings3')],
    search='A specimen for Tungsten Dings, Tungsten Dings 2 and Tungsten Dings 3, the Impossible OS symbol fonts that stand in for Wingdings, Wingdings 2 and Wingdings 3. Type into a box to see your keys turn into symbols, and search every slot by name, key or Unicode character. A blue font-foundry style page with big symbol grids.',
    hero='&#xF03A;&#xF041;&#xF04A;&#xF0FC;&#xF029;&#xF052;',
    lede='Three symbol fonts built from Noto Sans Symbols 2 and its Noto companions, with every symbol at the same keyboard slot as Wingdings, Wingdings 2 and Wingdings 3. Old documents that ask for those fonts show the right pictures again.'),
 'rhodium-web': dict(title='Rhodium Web specimen', fams=[
    ('Rhodium Web', 'RhodiumWeb-Regular', 'Webdings', 'webdings')],
    search='A specimen for Rhodium Web, the Impossible OS symbol font that stands in for Webdings. Type into a box to see your keys turn into pictures, and search every slot by name, key or Unicode character. A blue font-foundry style page with a large picture grid.',
    hero='&#xF0FC;&#xF0EB;&#xF054;&#xF06E;&#xF059;&#xF0A4;',
    lede='A picture font built from Noto Sans Symbols 2 and its Noto companions, with every picture at the same keyboard slot as Webdings, so pages and documents that ask for Webdings show the right symbols again.'),
}
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from publication import publication

for folder, p in PAGES.items():
    if family != folder:
        continue
    fams = p['fams']
    faces = ''.join(f'@font-face{{font-family:"{f}";src:url(f/{ps}.woff2) format("woff2");font-display:block}}\n' for f, ps, o, k in fams)
    first = fams[0][0]
    example = nm(next(row["unicode"] for row in rep[fams[0][3]] if row["slot"] == "4A")).lower()
    sources = "Noto Sans Symbols 2, Noto Sans Symbols, Noto Sans Math, "
    if family == "tungsten-dings":
        sources += "Noto Sans "
    sources += "and Noto Emoji (monochrome)"
    D = {k: data(k) for f, ps, o, k in fams}
    famjs = json.dumps([[f, o, k] for f, ps, o, k in fams])
    counts = ''.join(f'<div><b>{len(D[k])+1} of {len(D[k])+1}</b><span>{html.escape(o)} slots filled by {html.escape(f)}</span></div>' for f, ps, o, k in fams)
    tabs = ''.join(f'<option value="{i}">{html.escape(f)} (for {html.escape(o)})</option>' for i, (f, ps, o, k) in enumerate(fams))
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{p['title']}</title>
<meta name="claude:search" content="{html.escape(p['search'])}">
<link rel="stylesheet" href="f/ui-fonts.css">
<style>
{faces}:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0b1726);--ink:light-dark(#10223a,#e8f1fa);--sky:light-dark(#4fb3e8,#16466b);--on:light-dark(#10223a,#ffffff);--acc:#ff7a1a;--soft:light-dark(#eef5fb,#13243a);--line:light-dark(#d5e3ef,#24384f);--mute:color-mix(in srgb,var(--ink) 65%,var(--bg))}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
.band{{padding:clamp(28px,4vw,60px) max(4vw,16px)}}.wrap{{max-width:1240px;margin:0 auto}}
h1,h2{{font-family:Outfit,Inter,sans-serif;font-weight:700;line-height:1.05;margin:0 0 .35em}}
h1{{font-size:clamp(40px,7vw,52px)}}h2{{font-size:clamp(28px,4vw,40px)}}
.hero{{background:var(--sky);color:var(--on)}}
.hero .wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:32px;align-items:center}}
.tag{{font:600 15px Outfit,Inter,sans-serif;margin:0 0 10px}}.lede{{font-size:17px;max-width:60ch;margin:0 0 22px}}
.big{{font-family:"{first}";font-size:clamp(56px,9vw,120px);line-height:1.15;text-align:center;overflow-wrap:anywhere}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}}
.facts b{{display:block;font:600 26px/1.1 Outfit,Inter,sans-serif}}.facts span{{font-size:14px}}
nav{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line)}}
nav .scroll{{display:flex;gap:20px;max-width:1240px;margin:0 auto;padding:12px max(4vw,16px)}}
nav a{{color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;white-space:nowrap;padding:8px 0}}
nav a:hover,nav a:focus-visible{{color:var(--acc)}}.scroll{{overflow-x:auto}}
@media(max-width:900px){{.hero .wrap{{grid-template-columns:minmax(0,1fr)}}nav{{position:static}}}}
.ctl{{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin-bottom:18px}}
.ctl label{{display:flex;flex-direction:column;font-size:14px;gap:4px}}
input,select,textarea{{font:16px Inter,sans-serif;color:var(--ink);background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:44px}}
textarea{{width:100%;resize:vertical}}input[type=range]{{padding:0;accent-color:var(--acc)}}
:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.out{{font-size:var(--sz,56px);line-height:1.3;overflow-wrap:anywhere;padding:18px;background:var(--soft);border-radius:12px;margin-top:12px;min-height:1.6em}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:10px}}
.cell{{background:var(--soft);border-radius:10px;padding:10px 8px 8px;text-align:center;border:1px solid transparent;cursor:pointer;font:inherit;color:inherit}}
.cell:hover,.cell:focus-visible{{border-color:var(--acc)}}
.cell .g{{display:block;font-size:46px;line-height:1.25}}
.cell .k{{display:block;font:600 13px Outfit,Inter,sans-serif}}.cell .n{{display:block;font-size:12px;color:var(--mute);line-height:1.3;min-height:2.6em;overflow-wrap:anywhere}}
.pick{{display:grid;grid-template-columns:auto minmax(0,1fr);gap:20px;align-items:center;background:var(--soft);border-radius:12px;padding:18px;margin-bottom:18px}}
.pick .g{{font-size:110px;line-height:1}}.pick dl{{display:grid;grid-template-columns:9em minmax(0,1fr);gap:4px 12px;margin:0}}.pick dt{{color:var(--mute)}}.pick dd{{margin:0;overflow-wrap:anywhere}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:18px}}
article{{background:var(--soft);border-radius:12px;padding:20px}}article h3{{font:600 19px/1.3 Outfit,Inter,sans-serif;margin:0 0 .4em}}
pre{{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto;font-size:13px}}
.note{{color:var(--mute);font-size:14px}}
footer{{border-top:1px solid var(--line)}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
:focus-visible{{outline:3px solid currentColor;outline-offset:2px}}html{{scroll-padding-block:6rem 1rem}}
</style></head><body>
<header class="band hero"><div class="wrap"><div>
<p class="tag">Impossible OS fonts</p>
<h1>{html.escape(' · '.join(f for f, *_ in fams))}</h1>
<p class="lede">{p['lede']}</p>
<div class="facts">{counts}</div>
</div><div class="big" aria-hidden="true">{p['hero']}</div></div></header>
<nav><div class="scroll"><a href="#type">Type</a><a href="#slots">Every slot</a><a href="#use">Use it</a><a href="#about">About</a></div></nav>
<main>
<section class="band" id="type"><div class="wrap">
<h2>Type and watch the keys turn into symbols</h2>
<div class="ctl"><label>Font<select id="fam">{tabs}</select></label>
<label>Size <input id="sz" type="range" min="24" max="140" value="56"></label></div>
<textarea id="txt" rows="2" aria-label="Text to show">J K L ! " # $ % &amp; ( ) 0 1 2 3 4 5 6</textarea>
<div class="out" id="out"></div>
<p class="note">Each key you type is shown through the font's symbol code point (a key's character code plus F000), which is what Windows does for symbol fonts.</p>
</div></section>
<section class="band" id="slots" style="padding-top:0"><div class="wrap">
<h2>Every slot</h2>
<div class="ctl"><label>Search by name, key or code<input id="q" type="search" placeholder="arrow, hand, J, 0x4A, U+263A"></label></div>
<div class="pick" id="pick" aria-live="polite"></div>
<div class="grid" id="grid"></div>
</div></section>
<section class="band" id="use" style="background:var(--soft)"><div class="wrap">
<h2>Use it</h2>
<div class="cols">
<article><h3>In documents</h3><p>Pick the font and type, just as with the original: in {html.escape(fams[0][2])}, J shows {example}. On Impossible OS the substitution rule makes documents that ask for the original use this font automatically.</p></article>
<article><h3>On the web</h3><p>Load the WOFF2 and write each symbol by its code point, which works in every browser:</p>
<pre tabindex="0">@font-face{{font-family:"{first}";
  src:url({fams[0][1]}.woff2) format("woff2")}}
.sym{{font-family:"{first}"}}

&lt;span class="sym" aria-hidden="true"&gt;&amp;#xF04A;&lt;/span&gt;</pre></article>
<article><h3>For accessibility</h3><p>A symbol font's text is still letters underneath, so a screen reader says "J" where {example} appears. Add a text label, or use the Unicode character from the slot list with an ordinary symbol font.</p></article>
</div></div></section>
</main>
<footer class="band" id="about"><div class="wrap">
<h2>About</h2>
<p>Version 1.001. Drawings from {sources}, all under the SIL Open Font License 1.1, placed and sized for each slot by Rizonetech / Impossible OS. No Microsoft outlines are used. The slot list comes from Unicode's published Wingdings and Webdings mappings.</p>
<p class="note">Licence: SIL Open Font License 1.1. Vendor RZNT.</p>
</div></footer>
<script>
{{
const FAMS={famjs};
const DATA={json.dumps(D, separators=(',',':'))};
const hex=(n,w)=>n.toString(16).toUpperCase().padStart(w,'0');
const keyOf=s=>s===0x20?'space':s<0x7F?String.fromCharCode(s):'Alt+0'+s;
const esc=t=>String(t).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
const fam=document.getElementById('fam'),txt=document.getElementById('txt'),out=document.getElementById('out'),sz=document.getElementById('sz'),q=document.getElementById('q'),grid=document.getElementById('grid'),pick=document.getElementById('pick');
let cur=0;
function face(){{return '"'+FAMS[cur][0]+'"'}}
function render(){{
  out.style.fontFamily=face();out.style.setProperty('--sz',sz.value+'px');
  out.textContent=[...txt.value].map(c=>{{const n=c.codePointAt(0);return n>=0x21&&n<=0xFF?String.fromCharCode(0xF000+n):c}}).join('');
}}
function show(r){{
  for(const b of grid.querySelectorAll('[data-s]'))b.setAttribute('aria-pressed',Number(b.dataset.s)===r[0]);
  pick.innerHTML='<div class="g" style="font-family:'+face()+'">'+String.fromCharCode(0xF000+r[0])+'</div><dl><dt>Slot</dt><dd>0x'+hex(r[0],2)+' (key '+esc(keyOf(r[0]))+')</dd><dt>Symbol code point</dt><dd>U+F0'+hex(r[0],2)+'</dd><dt>Unicode</dt><dd>'+(r[1]?'U+'+hex(r[1],4)+' '+esc(r[2]):esc(r[2]))+'</dd><dt>Original</dt><dd>'+esc(FAMS[cur][1])+'</dd></dl>';
}}
function list(){{
  const t=q.value.trim().toLowerCase(),rows=DATA[FAMS[cur][2]];
  const m=rows.filter(r=>!t||r[2].includes(t)||('0x'+hex(r[0],2)).toLowerCase()===t||('u+'+hex(r[1],4)).toLowerCase()===t||(t.length===1&&String.fromCharCode(r[0]).toLowerCase()===t)||keyOf(r[0]).toLowerCase()===t);
  grid.innerHTML=m.map(r=>'<button class="cell" data-s="'+r[0]+'"><span class="g" style="font-family:'+face()+'" aria-hidden="true">'+String.fromCharCode(0xF000+r[0])+'</span><span class="k">'+esc(keyOf(r[0]))+' · 0x'+hex(r[0],2)+'</span><span class="n">'+esc(r[2])+'</span></button>').join('')||'<p>No slot matches.</p>';
  if(m.length)show(m[0]);else pick.replaceChildren();
}}
grid.addEventListener('click',e=>{{const b=e.target.closest('.cell');if(b)show(DATA[FAMS[cur][2]].find(r=>r[0]==b.dataset.s))}});
fam.addEventListener('change',()=>{{cur=+fam.value;render();list()}});
txt.addEventListener('input',render);sz.addEventListener('input',render);q.addEventListener('input',list);
render();list();
}}
</script>
</body></html>'''
    with publication(root) as output:
        d = output / folder / "specimen"
        d.mkdir(parents=True)
        (d / "index.html").write_text(page, encoding="utf-8")
    print(folder, len(page))
