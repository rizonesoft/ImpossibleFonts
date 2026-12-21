import json, sys, unicodedata, html
fam = sys.argv[1]
cps = json.load(open(f'spec/{fam}/cps.json'))
lower = [c for c in cps if unicodedata.category(chr(c)) == 'Ll']
if fam == 'ge':
    lower = [c for c in lower if not (0x370 <= c < 0x400) and c not in (0xb5, 0x138, 0x149, 0x1f0)]

C = {
 'ti': dict(name='Titanium', base='Tinos', repl='Times New Roman', title='Titanium type specimen',
   bg='#ffffff', bgd='#121417', ink='#111315', inkd='#eef0f2', soft='#e9ecef', softd='#1f2328', acc='#1d4ed8', accd='#7aa2ff',
   faces=[('Regular',400,'normal'),('Italic',400,'italic'),('Bold',700,'normal'),('BoldItalic',700,'italic')],
   vf=False,
   lede='A serif for documents, books and reports. Between 2,360 and 2,366 of 2,788 shared advances match Times New Roman per style. Check pagination in long documents. Built on Tinos, with small caps, old-style and tabular figures, fractions and superiors added.',
   facts=[('0','advance widths changed, of 3,285 glyphs per style'),('0','shaping differences in 564 test lines'),('740','new small caps per style'),('3,011','characters: Latin, Greek, Cyrillic, Hebrew')],
   improvements=[
     ('Small caps for Latin, Greek and Cyrillic','smcp,c2sc','The Report of the UNESCO Board, 1984. Ελληνικά, Кириллица, Straße','Scaled from the capitals, then thickened so stems match the lowercase. ß becomes SS. Own kerning and accent positions. Tinos had none.'),
     ('Old-style figures','onum','In 1984 we counted 3,570 people; by 2026, 12,689.','Tinos listed the feature but it did nothing useful.'),
     ('Tabular figures that really line up','tnum','1111.11\n2026.48\n9870.05','Tinos kerns 1 against 1, so 1111 was narrower than 2222 even with tabular figures on. Titanium uses separate unkerned figures.'),
     ('Fractions','frac','Add 3/4 cup of flour and 15/16 inch of tape.','Type 3/4, get a proper fraction. Works with tabular and old-style figures too.'),
     ('Superiors and ordinals','sups','E = mc2 and x2 + y2','Plus inferiors (subs, sinf) and ordinals (ordn) for 1ª and 2º.'),
     ('Slashed zero','zero','Serial 0O0-1010-OO0','For codes where 0 and O must differ.'),
   ],
   rough=['Small caps and old-style figures are derived from the existing capitals and figures, not drawn by hand. Even at text sizes; at poster sizes a type designer would see slightly heavy serifs on small caps.',
          'In Bold, fraction numerators and denominators are a little light, because they come from Tinos\'s own light superior figures.',
          'Hinting was regenerated with ttfautohint. Comparable to Tinos at 9 to 16 px on Windows, not identical.',
          'Greek and Cyrillic small caps have not been reviewed by a native reader.'],
   sample='Hamburgefonstiv — The quick brown fox jumps over the lazy dog. 0123456789',
 ),
 'ge': dict(name='Germanium', base='Gelasio', repl='Georgia', title='Germanium type specimen',
   bg='#fbfcfd', bgd='#1c1e21', ink='#1d2527', inkd='#efece6', soft='#e3efec', softd='#2a2d31', acc='#00695d', accd='#6fd3c4',
   faces=[], vf=True,
   lede='A serif for reading on screen: articles, web pages and e-books. Four static styles match 445 of 453 shared advances with Georgia. Built on Gelasio, with real small caps and the characters Gelasio lacked.',
   facts=[('0','advance widths changed, at 400, 500, 600 and 700'),('0','shaping differences in 458 test lines'),('312','new small caps per style, varying with weight'),('927','characters: Latin and Vietnamese')],
   improvements=[
     ('Small caps that follow the weight','smcp,c2sc','The Report of the UNESCO Board, Ærø and Đà Nẵng. Straße','Built from the capitals at both ends of the weight range, so they get heavier smoothly from 400 to 700. Italic small caps are slanted to match. Gelasio had none.'),
     ('Small caps beat ligatures','smcp','office, fifty, affluent, the first floor','With small caps on, fi and ffi become small cap letters instead of lowercase ligatures.'),
     ('Nine characters Gelasio lacked','','ŉ  ‖  ‗  ‾  ≡  ₨  ‧  and the soft hyphen in co­oper­ation','Georgia has these. Before, they fell back to another font. The soft hyphen lets web pages hyphenate.'),
     ('Figures and fractions, kept','onum,frac','In 1984, 3/4 of 3,570 people agreed.','Gelasio already had old-style, tabular and proportional figures, fractions and ordinals. They are kept as they were.'),
   ],
   rough=['Small caps are derived from the capitals by scaling and weight matching, not drawn by hand. Even at reading sizes; at poster sizes a type designer would likely refine a few.',
          'In the variable font, small cap kerning and accent positions are the Regular values at every weight. The difference is a few units.',
          'The nine added characters were built from Gelasio\'s own parts. Their widths could not be compared with Georgia\'s. ≡ is slightly small.',
          'No Greek or Cyrillic, as in Gelasio. Use Titanium as the fallback for those.'],
   sample='Hamburgefonstiv — The quick brown fox jumps over the lazy dog. 0123456789',
 ),
}[fam]
N, B = C['name'], C['base']
esc = html.escape

def ff(fn, base=False):
    return B if base else N

faces_css = ''
if C['vf']:
    for who in (N, B):
        faces_css += f'@font-face{{font-family:"{who}";src:url(f/{who}-VF.woff2) format("woff2");font-weight:400 700;font-style:normal}}\n'
        faces_css += f'@font-face{{font-family:"{who}";src:url(f/{who}-Italic-VF.woff2) format("woff2");font-weight:400 700;font-style:italic}}\n'
else:
    for who in (N, B):
        for s, w, st in C['faces']:
            faces_css += f'@font-face{{font-family:"{who}";src:url(f/{who}-{s}.woff2) format("woff2");font-weight:{w};font-style:{st}}}\n'

def feat(f):
    return ','.join(f'"{x}"' for x in f.split(',') if x) or 'normal'

imp_html = ''
for t, f, s, note in C['improvements']:
    s_html = esc(s).replace('\n', '<br>')
    imp_html += f'''<article class="imp"><h3>{esc(t)}</h3><p class="note">{esc(note)}</p>
<div class="pair"><div><span class="lab">{B}, same feature on</span><p class="smp" style="font-family:'{B}';font-feature-settings:{feat(f)}">{s_html}</p></div>
<div><span class="lab">{N}</span><p class="smp" style="font-family:'{N}';font-feature-settings:{feat(f)}">{s_html}</p></div></div></article>\n'''

facts_html = ''.join(f'<div class="fact"><b>{a}</b><span>{esc(b)}</span></div>' for a, b in C['facts'])
rough_html = ''.join(f'<li>{esc(r)}</li>' for r in C['rough'])
featlist = ['smcp','c2sc','onum','pnum','tnum','frac','sups','subs','ordn','zero','case'] + (['liga'] if fam=='ge' else [])
featnames = dict(smcp='Small caps',c2sc='Caps to small caps',onum='Old-style figures',pnum='Proportional figures',tnum='Tabular figures',frac='Fractions',sups='Superiors',subs='Inferiors',ordn='Ordinals',zero='Slashed zero',case='Case forms',liga='Ligatures')
checks = ''.join(f'<label class="chk"><input type="checkbox" id="f-{x}" value="{x}"{" checked" if x=="liga" else ""}><span>{featnames[x]}</span></label>' for x in featlist)

if C['vf']:
    style_ctl = '<label class="ctl">Weight <input type="range" id="wt" min="400" max="700" value="400" step="1"><output id="wtv">400</output></label><label class="chk"><input type="checkbox" id="it"><span>Italic</span></label>'
    weights = ''.join(f'<p class="wrow" style="font-weight:{w}"><span class="lab">{w} {n}</span>{esc("Quietly flowing rivers, Ærø, 1984 · ")}<span style="font-style:italic">Italic small caps</span> <span style="font-feature-settings:\'smcp\';font-style:italic">Volume the Second</span></p>' for w, n in [(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold')])
else:
    style_ctl = '<label class="ctl">Style <select id="st"><option value="400,normal">Regular</option><option value="400,italic">Italic</option><option value="700,normal">Bold</option><option value="700,italic">Bold Italic</option></select></label>'
    weights = ''.join(f'<p class="wrow" style="font-weight:{w};font-style:{st}"><span class="lab">{n}</span>Quietly flowing rivers, 1984 · <span style="font-feature-settings:\'smcp\'">Volume the Second</span></p>' for n, w, st in [('Regular',400,'normal'),('Italic',400,'italic'),('Bold',700,'normal'),('Bold Italic',700,'italic')])

sizes = ''.join(f'<p class="size" style="font-size:{s}px"><span class="lab">{s} px</span>The quick brown fox jumps over the lazy dog, 1234567890</p>' for s in [9,10,11,12,13,14,16,20,28,40])

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{C['title']}</title>
<meta name="claude:search" content="A type specimen for the {N} serif font, a substitute for {C['repl']} built on {B}. Compare {B} and {N} side by side with OpenType features switched on, see the styles, a size waterfall and the full character set. Looks like a foundry specimen sheet.">
<link rel="stylesheet" href="f/ui-fonts.css">
<style>
{faces_css}
:root{{color-scheme:{'dark' if fam=='ge' else 'light dark'};--bg:light-dark({C['bg']},{C['bgd']});--ink:light-dark({C['ink']},{C['inkd']});--soft:light-dark({C['soft']},{C['softd']});--acc:light-dark({C['acc']},{C['accd']});--mute:color-mix(in srgb,var(--ink) 74%,var(--bg))}}
:root[data-theme=light]{{color-scheme:{'dark' if fam=='ge' else 'light'}}}:root[data-theme=dark]{{color-scheme:dark}}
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
.alt .panel{{background:var(--bg)}}
.panel p{{margin:8px 0 0;overflow-wrap:anywhere;line-height:1.35}}
.lab{{display:block;font:600 13px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute)}}
.wid{{font-size:14px;color:var(--mute);margin-top:6px}}
.wid b{{color:var(--acc)}}
.imp{{padding-block:22px;border-top:1px solid var(--soft)}}
.alt .imp{{border-color:color-mix(in srgb,var(--ink) 15%,transparent)}}
.note{{max-width:68ch;margin:0 0 12px;color:var(--mute)}}
.pair{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}}
.smp{{font-size:26px;line-height:1.3;margin:4px 0 0;overflow-wrap:anywhere}}
.pair>div:last-child .lab{{color:var(--acc)}}
.wrow,.size{{font-family:"{N}",serif;margin:0;padding:10px 0;border-top:1px solid var(--soft);font-size:28px;line-height:1.25;overflow-wrap:anywhere}}
.size{{overflow-wrap:anywhere}}
.tabs{{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}}
.tabs button{{font:600 15px "Hanken Grotesk",sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--mute);background:transparent;color:var(--ink);cursor:pointer}}
.tabs button[aria-pressed=true]{{background:var(--acc);border-color:var(--acc);color:var(--bg)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:2px;font-family:"{N}",serif}}
.grid button{{font:inherit;color:inherit;border:0;padding:0;display:flex;align-items:center;justify-content:center;min-height:56px;font-size:28px;background:var(--soft);border-radius:4px;cursor:pointer}}
.grid button:hover{{background:var(--acc);color:var(--bg)}}
#zoom{{font-family:"{N}",serif;font-size:120px;line-height:1.1;min-height:140px;display:flex;flex-wrap:wrap;overflow-wrap:anywhere;align-items:center;gap:12px}}
#zoom span{{font:14px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute)}}
ul.rough li{{margin-bottom:8px;max-width:72ch}}
code{{overflow-wrap:anywhere}}
pre,.scroll{{overflow-x:auto}}
footer{{font-size:14px;color:var(--mute)}}
@media(max-width:700px){{.hero,.cmp,.pair{{grid-template-columns:minmax(0,1fr)}}.hero{{min-height:0}}}}
:focus-visible{{outline:3px solid currentColor;outline-offset:2px}}html{{scroll-padding-block:6rem 1rem}}
</style></head><body>
<header class="band"><div class="wrap hero">
<div><h1>{N}</h1><p class="lede">{esc(C['lede'])}</p>
<p class="lede" style="color:var(--mute);font-size:15px">Stand-in for {C['repl']} · base {B} · SIL Open Font License 1.1 · version {'1.002' if fam == 'ti' else '1.000'}</p></div>
<p class="big" aria-label="{N} sample">Aa<span class="sc">Rr</span><small>Small capitals 1984</small></p>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#compare">Compare</a><a href="#improved">What improved</a><a href="#styles">Styles</a><a href="#sizes">Sizes</a><a href="#glyphs">Characters</a><a href="#notes">Compatibility and rough edges</a></nav>
<main>
<section class="band alt" id="compare"><div class="wrap">
<h2>{B} and {N}, side by side</h2>
<p class="note">Type anything and switch features on. Both lines use the same settings; the widths underneath show that plain text stays the same length.</p>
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
<p class="note" style="color:var(--ink)">Widths were checked by script for every glyph and style against {B}; the numbers above are the results. These results describe the comparison with {B}.</p>
<h3>Rough edges</h3><ul class="rough">{rough_html}</ul>
<footer><p>Fonts, docs and build scripts are in the impossible-fonts/{'titanium' if fam=='ti' else 'germanium'} folder. {N} is based on {B}, licensed under the SIL Open Font License 1.1. Modifications © 2026 Rizonetech / Impossible OS.</p></footer>
</div></section>
</main>
<script>
{{
const CPS={json.dumps(cps)}, LOW={json.dumps(lower)}, VF={'true' if C['vf'] else 'false'};
const $=id=>document.getElementById(id);
const feats=[...document.querySelectorAll('.chk input[value]')];
function render(){{
  const t=$('txt').value, sz=$('sz').value; $('szv').textContent=sz;
  const on=feats.filter(x=>x.checked).map(x=>x.value);
  const fs=['liga','kern'].concat({json.dumps(featlist)}).map(f=>'"'+f+'" '+(on.includes(f)||(f==='kern')||(f==='liga'&&!feats.some(x=>x.value==='liga'))?1:0)).join(',');
  let w=400,st='normal';
  if(VF){{w=$('wt').value;$('wtv').textContent=w;st=$('it').checked?'italic':'normal';}} else {{[w,st]=$('st').value.split(',');}}
  for(const [p,m] of [['pb','wb'],['pn','wn']]){{
    const el=$(p); el.textContent=t; Object.assign(el.style,{{fontSize:sz+'px',fontWeight:w,fontStyle:st,fontFeatureSettings:fs,whiteSpace:'pre-wrap'}});
    const s=document.createElement('span'); s.textContent=t; Object.assign(s.style,{{font:getComputedStyle(el).font,position:'absolute',visibility:'hidden',whiteSpace:'pre',fontFeatureSettings:'normal'}});
    document.body.appendChild(s); $(m).textContent=s.getBoundingClientRect().width.toFixed(1)+' px'; s.remove();
  }}
}}
for(const id of ['txt','sz','st','wt','it']) if($(id)) $(id).addEventListener('input',render);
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
open(f'spec/{fam}/index.html', 'w').write(page)
print(fam, len(page))
