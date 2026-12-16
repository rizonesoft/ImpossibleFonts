"""Build the type specimen page for one family.
Usage: python3 make_specimen.py KEY FONT_TTF OUT_DIR CONFIG.py
CONFIG.py holds a dict C of page texts keyed by KEY. FONT_TTF is the Regular or upright variable font; it gives the character list.
Writes OUT_DIR/index.html. The web fonts go in OUT_DIR/f/ (copied separately)."""
import json, sys, html
from fontTools.ttLib import TTFont

fam, font_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
f = TTFont(font_path)
version = f["name"].getDebugName(5).removeprefix("Version ")
cmap = f.getBestCmap()
cps = sorted(c for c in cmap if c > 0x20 and not (0x7f <= c < 0xa0) and c not in (0xad,))
smcp_glyphs = set()
for fr in f['GSUB'].table.FeatureList.FeatureRecord:
    if fr.FeatureTag == 'smcp':
        for li in fr.Feature.LookupListIndex:
            lk = f['GSUB'].table.LookupList.Lookup[li]
            for st in lk.SubTable:
                if lk.LookupType == 7: st = st.ExtSubTable
                if hasattr(st, 'mapping'): smcp_glyphs |= set(st.mapping)
import unicodedata
lower = [c for c in cps if cmap[c] in smcp_glyphs and unicodedata.category(chr(c)) == 'Ll']

import importlib.util
_spec = importlib.util.spec_from_file_location('spec_cfg', sys.argv[4])
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
C = _m.C[fam]
N, B = C['name'], C['base']
esc = html.escape

faces_css = ''
fmt = lambda fn: 'woff2' if fn.endswith('.woff2') else 'truetype'
if C['vf']:
    for who, up, it in C['vffiles']:
        faces_css += f'@font-face{{font-family:"{who}";src:url(f/{up}) format("{fmt(up)}");font-weight:{C["wmin"]} {C["wmax"]};font-style:normal}}\n'
        faces_css += f'@font-face{{font-family:"{who}";src:url(f/{it}) format("{fmt(it)}");font-weight:{C["wmin"]} {C["wmax"]};font-style:italic}}\n'
else:
    for s, w, st in C['faces']:
        faces_css += f'@font-face{{font-family:"{N}";src:url(f/{N}-{s}.woff2) format("woff2");font-weight:{w};font-style:{st}}}\n'
        faces_css += f'@font-face{{font-family:"{B}";src:url(f/{C["basefiles"][s]}) format("opentype");font-weight:{w};font-style:{st}}}\n'

def feat(x):
    return ','.join(f'"{t}"' for t in x.split(',') if t) or 'normal'

imp_html = ''
for t, ft, s, note, sty in C['improvements']:
    s_html = s if '<i>' in s else esc(s)
    imp_html += f'''<article class="imp"><h3>{esc(t)}</h3><p class="note">{esc(note)}</p>
<div class="pair"><div><span class="lab">{B}</span><p class="smp" style="font-family:'{B}';font-feature-settings:{feat(ft)};{sty}">{s_html}</p></div>
<div><span class="lab">{N}</span><p class="smp" style="font-family:'{N}';font-feature-settings:{feat(ft)};{sty}">{s_html}</p></div></div></article>\n'''

facts_html = ''.join(f'<div class="fact"><b>{a}</b><span>{esc(b)}</span></div>' for a, b in C['facts'])
rough_html = ''.join(f'<li>{esc(r)}</li>' for r in C['rough'])
featlist = C['featlist']
featnames = dict(smcp='Small caps',c2sc='Caps to small caps',pcap='Petite caps',onum='Old-style figures',lnum='Lining figures',pnum='Proportional figures',tnum='Tabular figures',frac='Fractions',sups='Superiors',subs='Inferiors',ordn='Ordinals',zero='Slashed zero',swsh='Swashes',dlig='Rare ligatures',hlig='Historical ligatures',liga='Ligatures',salt='Alternates')
checks = ''.join(f'<label class="chk"><input type="checkbox" id="f-{x}" value="{x}"{" checked" if x=="liga" else ""}><span>{featnames[x]}</span></label>' for x in featlist)

if C['vf']:
    style_ctl = f'<label class="ctl">Weight <input type="range" id="wt" min="{C["wmin"]}" max="{C["wmax"]}" value="400" step="1"><output id="wtv">400</output></label><label class="chk"><input type="checkbox" id="it"><span>Italic</span></label>'
    if C.get('opsz'):
        lo, hi, dv = C['opsz']
        style_ctl += f'<label class="ctl">Optical size <input type="range" id="op" min="{lo}" max="{hi}" value="{dv}" step="0.5"><output id="opv">{dv}</output></label>'
    weights = ''.join(f'<p class="wrow" style="font-weight:{w}"><span class="lab">{w} {n}</span>Quietly flowing rivers, 1984 · <span style="font-style:italic">the Second Volume</span> <span style="font-feature-settings:\'smcp\'">Act the First</span></p>' for w, n in C['weights'])
    if C.get('opsz_rows'):
        weights += ''.join(f'<p class="wrow" style="font-variation-settings:\'opsz\' {o};font-size:{px}px"><span class="lab">{n} (optical size {o})</span>Quietly flowing rivers, 1984</p>' for n, o, px in C['opsz_rows'])
else:
    style_ctl = '<label class="ctl">Style <select id="st"><option value="400,normal">Regular</option><option value="400,italic">Italic</option><option value="700,normal">Bold</option><option value="700,italic">Bold Italic</option></select></label>'
    weights = ''.join(f'<p class="wrow" style="font-weight:{w};font-style:{st}"><span class="lab">{n}</span>Quietly flowing rivers, 1984 · <span style="font-feature-settings:\'smcp\'">Volume the Second</span></p>' for n, w, st in [('Regular',400,'normal'),('Italic',400,'italic'),('Bold',700,'normal'),('Bold Italic',700,'italic')])

sizes = ''.join(f'<p class="size" style="font-size:{s}px"><span class="lab">{s} px</span>The quick brown fox jumps over the lazy dog, 1234567890</p>' for s in [9,10,11,12,13,14,16,20,28,40])
light = 'light' if C['scheme'] != 'dark' else 'dark'

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{C['title']}</title>
<meta name="claude:search" content="A type specimen for the {N} {C.get('kind', 'serif')} font, a stand-in for {C['repl']} built on {B}. Compare {B} and {N} side by side with OpenType features switched on, see what improved, the styles, a size waterfall and the full character set. Looks like a foundry specimen sheet.">
<link rel="stylesheet" href="f/ui-fonts.css">
<style>
{faces_css}
:root{{color-scheme:{C['scheme']};--bg:light-dark({C['bg']},{C['bgd']});--ink:light-dark({C['ink']},{C['inkd']});--soft:light-dark({C['soft']},{C['softd']});--acc:light-dark({C['acc']},{C['accd']});--mute:color-mix(in srgb,var(--ink) 74%,var(--bg))}}
:root[data-theme=light]{{color-scheme:{light}}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Hanken Grotesk",system-ui,sans-serif}}
.band{{padding-block:clamp(28px,4vw,64px);padding-inline:max(5vw,16px)}}
.wrap{{max-width:1240px;margin:0 auto}}
h1,h2,h3{{font-family:"{N}",serif;font-weight:400;line-height:1.05;margin:0 0 .4em}}
h1{{font-size:clamp(40px,6vw,52px)}} h2{{font-size:clamp(28px,4vw,40px)}} h3{{font-size:24px}}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:32px;align-items:center;min-height:60vh}}
.lede{{font-size:17px;max-width:60ch}}
.big{{font-family:"{N}",serif;font-size:clamp(120px,20vw,260px);line-height:.95;margin:0;color:var(--ink)}}
.big .sc{{font-feature-settings:"smcp";color:var(--acc)}}
.big i{{font-style:italic;color:var(--acc)}}
.big small{{display:block;font-size:.28em;font-feature-settings:"smcp","onum";color:var(--mute)}}
nav.scroll{{display:flex;gap:20px;padding:12px max(5vw,16px);border-block:1px solid var(--soft);white-space:nowrap}}
nav a{{flex:none;color:var(--ink);text-decoration:none;font-weight:600}} nav a:hover{{color:var(--acc)}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin-top:28px}}
.fact b{{display:block;font-family:"{N}",serif;font-size:44px;font-weight:400;color:var(--acc);line-height:1}}
.fact span{{font-size:14px;color:var(--mute)}}
.alt{{background:var(--soft)}}
.ctls{{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin-bottom:16px}}
.chk,.ctl{{display:inline-flex;align-items:center;gap:8px;min-height:44px;font-size:15px;cursor:pointer}}
.chk input{{width:20px;height:20px;accent-color:var(--acc)}}
select,textarea,input[type=range]{{font:inherit;font-size:16px;accent-color:var(--acc)}}
select,textarea{{background:var(--bg);color:var(--ink);border:1px solid var(--mute);border-radius:6px;padding:8px}}
textarea{{width:100%;min-height:72px;font-family:"{N}",serif}}
:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.cmp{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}}
.panel{{background:var(--bg);border-radius:8px;padding:16px}}
.panel p{{margin:8px 0 0;overflow-wrap:anywhere;line-height:1.35}}
.lab{{display:block;font:600 13px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute);font-style:normal}}
.wid{{font-size:14px;color:var(--mute);margin-top:6px}}
.wid b{{color:var(--acc)}}
.imp{{padding-block:22px;border-top:1px solid var(--soft)}}
.note{{max-width:68ch;margin:0 0 12px;color:var(--mute)}}
.pair{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}}
.smp{{font-size:26px;line-height:1.3;margin:4px 0 0;overflow-wrap:anywhere}}
.pair>div:last-child .lab{{color:var(--acc)}}
.wrow,.size{{font-family:"{N}",serif;margin:0;padding:10px 0;border-top:1px solid color-mix(in srgb,var(--ink) 15%,transparent);font-size:28px;line-height:1.25;overflow-wrap:anywhere}}
.size{{overflow-wrap:anywhere}}
.tabs{{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}}
.tabs button{{font:600 15px "Hanken Grotesk",sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--mute);background:transparent;color:var(--ink);cursor:pointer}}
.tabs button[aria-pressed=true]{{background:var(--acc);border-color:var(--acc);color:var(--bg)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:2px;font-family:"{N}",serif}}
.grid button{{font:inherit;color:inherit;border:0;padding:0;display:flex;align-items:center;justify-content:center;min-height:56px;font-size:28px;background:var(--bg);border-radius:4px;cursor:pointer}}
.grid button:hover{{background:var(--acc);color:var(--bg)}}
#zoom{{font-family:"{N}",serif;font-size:120px;line-height:1.1;min-height:140px;display:flex;flex-wrap:wrap;overflow-wrap:anywhere;align-items:center;gap:12px}}
#zoom span{{font:14px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute)}}
ul.rough li{{margin-bottom:8px;max-width:72ch}}
pre,.scroll{{overflow-x:auto}}
footer{{font-size:14px;color:var(--mute)}}
@media(max-width:700px){{.hero,.cmp,.pair{{grid-template-columns:minmax(0,1fr)}}.hero{{min-height:0}}}}
:focus-visible{{outline:3px solid currentColor;outline-offset:2px}}html{{scroll-padding-block:6rem 1rem}}
</style></head><body>
<header class="band"><div class="wrap hero">
<div><h1>{N}</h1><p class="lede">{esc(C['lede'])}</p>
<p class="lede" style="color:var(--mute);font-size:15px">Stand-in for {C['repl']} · base {B} · {C['lic']} · version {version}</p></div>
<p class="big" aria-label="{N} sample">{C['big']}<span class="sc">{C['bigsc']}</span><small>{C['bigsmall']}</small></p>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#compare">Compare</a><a href="#improved">What improved</a><a href="#styles">Styles</a><a href="#sizes">Sizes</a><a href="#glyphs">Characters</a><a href="#notes">Compatibility and rough edges</a></nav>
<main>
<section class="band alt" id="compare"><div class="wrap">
<h2>{B} and {N}, side by side</h2>
<p class="note">{esc(C['cmpnote'])}</p>
<div class="ctls">{style_ctl}<label class="ctl">Size <input type="range" id="sz" min="12" max="72" value="32"><output id="szv">32</output></label></div>
<div class="ctls">{checks}</div>
<textarea id="txt" aria-label="Sample text">{esc(C['sample'])}</textarea>
<div class="cmp" style="margin-top:16px">
<div class="panel"><span class="lab">{B}</span><p id="pb" style="font-family:'{B}'"></p><div class="wid">Plain width: <b id="wb"></b></div></div>
<div class="panel"><span class="lab" style="color:var(--acc)">{N}</span><p id="pn" style="font-family:'{N}'"></p><div class="wid">Plain width: <b id="wn"></b></div></div>
</div></div></section>
<section class="band" id="improved"><div class="wrap"><h2>What improved</h2>
<div class="facts">{facts_html}</div>
{imp_html}</div></section>
<section class="band alt" id="styles"><div class="wrap"><h2>Styles</h2>{weights}</div></section>
<section class="band" id="sizes"><div class="wrap"><h2>Sizes</h2>{sizes}</div></section>
<section class="band alt" id="glyphs"><div class="wrap"><h2>Characters</h2>
<div class="tabs"><button id="t-all" aria-pressed="true">All {len(cps):,} characters</button><button id="t-sc" aria-pressed="false">{len(lower):,} small caps</button></div>
<div id="zoom" aria-live="polite">A<span>Focus a character and use the arrow keys to enlarge another.</span></div>
<div class="grid" id="grid" role="group" aria-label="Inspect characters with the arrow keys"></div></div></section>
<section class="band" id="notes"><div class="wrap"><h2>Compatibility and rough edges</h2>
<p class="note" style="color:var(--ink)">{esc(C['compat'])}</p>
<h3>Rough edges</h3><ul class="rough">{rough_html}</ul>
<footer><p>Fonts, docs and build scripts are in the families/{C['folder']} folder. {N} is based on {B}, licensed under the {C['lic']}. Modifications © 2026 Rizonetech / Impossible OS. The {B} fonts on this page are the unmodified originals, for comparison.</p></footer>
</div></section>
</main>
<script>
{{
const CPS={json.dumps(cps)}, LOW={json.dumps(lower)}, VF={'true' if C['vf'] else 'false'}, FL={json.dumps(featlist)};
const $=id=>document.getElementById(id);
const feats=[...document.querySelectorAll('.chk input[value]')];
function render(){{
  const t=$('txt').value, sz=$('sz').value; $('szv').textContent=sz;
  const on=feats.filter(x=>x.checked).map(x=>x.value);
  const fs=['kern'].concat(FL).map(f=>'"'+f+'" '+(on.includes(f)||f==='kern'?1:0)).join(',');
  let w=400,st='normal';
  let fv='normal';
  if(VF){{w=$('wt').value;$('wtv').textContent=w;st=$('it').checked?'italic':'normal';}} else {{[w,st]=$('st').value.split(',');}}
  if($('op')){{fv='"opsz" '+$('op').value;$('opv').textContent=$('op').value;}}
  for(const [p,m] of [['pb','wb'],['pn','wn']]){{
    const el=$(p); el.textContent=t; Object.assign(el.style,{{fontSize:sz+'px',fontWeight:w,fontStyle:st,fontFeatureSettings:fs,fontVariationSettings:fv,whiteSpace:'pre-wrap'}});
    const s=document.createElement('span'); s.textContent=t; Object.assign(s.style,{{font:getComputedStyle(el).font,position:'absolute',visibility:'hidden',whiteSpace:'pre',fontFeatureSettings:'normal'}});
    document.body.appendChild(s); $(m).textContent=s.getBoundingClientRect().width.toFixed(1)+' px'; s.remove();
  }}
}}
for(const id of ['txt','sz','st','wt','it','op']) if($(id)) $(id).addEventListener('input',render);
feats.forEach(x=>x.addEventListener('change',render));
document.fonts.ready.then(render); render();
function grid(sc){{
  const list=sc?LOW:CPS;
  $('grid').innerHTML=list.map((c,i)=>'<button type="button" aria-label="U+'+c.toString(16).toUpperCase().padStart(4,'0')+'" tabindex="'+(i?-1:0)+'" data-c="'+c+'"'+(sc?' style="font-feature-settings:\\'smcp\\'"':'')+'>&#'+c+';</button>').join('');
  $('t-all').setAttribute('aria-pressed',!sc); $('t-sc').setAttribute('aria-pressed',sc);
  $('grid').dataset.sc=sc?1:0;
}}
$('t-all').addEventListener('click',()=>grid(false)); $('t-sc').addEventListener('click',()=>grid(true));
const glyphs=document.getElementById('grid');
glyphs.addEventListener('keydown',e=>{{
  const columns=getComputedStyle(glyphs).gridTemplateColumns.split(' ').length;
  const step={{ArrowLeft:-1,ArrowRight:1,ArrowUp:-columns,ArrowDown:columns}}[e.key];
  if(!step)return;
  e.preventDefault();
  const buttons=glyphs.children, index=Array.prototype.indexOf.call(buttons,e.target);
  buttons[index+step]?.focus();
}});
glyphs.addEventListener('focusin',e=>{{
  const previous=glyphs.querySelector('[tabindex="0"]');
  if(previous)previous.tabIndex=-1;
  e.target.tabIndex=0;
}});
const preview=e=>{{
  const c=e.target.dataset&&e.target.dataset.c; if(!c) return;
  const ch=String.fromCodePoint(+c), z=$('zoom');
  z.innerHTML=''; const g=document.createElement('b'); g.style.fontWeight='400'; g.textContent=ch;
  if($('grid').dataset.sc==='1') g.style.fontFeatureSettings='"smcp"';
  const i=document.createElement('span'); i.textContent='U+'+(+c).toString(16).toUpperCase().padStart(4,'0');
  z.append(g,i);
}};
glyphs.addEventListener('focusin',preview);
glyphs.addEventListener('click',preview);
glyphs.addEventListener('pointerover',preview);
grid(false);
}}
</script></body></html>'''
import os
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w').write(page)
print(fam, len(page), len(cps), 'chars', len(lower), 'smallcaps')
