"""Build the type specimen page for Platinum (pl) or Gold (gd).
Usage: python3 make_specimen.py pl|gd FONT_TTF OUT_DIR
FONT_TTF is the family's Regular (pl) or upright variable font (gd); it gives the character list.
Writes OUT_DIR/index.html. Run tools/site.py build to publish the specimen with its web fonts."""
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

C = {
 'pl': dict(name='Platinum', base='TeX Gyre Pagella', repl='Palatino Linotype', title='Platinum type specimen',
   folder='platinum', lic='GUST Font License (LPPL 1.3c)',
   bg='#eef0f1', bgd='#14171a', ink='#16181b', inkd='#eceeef', soft='#dfe3e6', softd='#20252a', acc='#2f5f86', accd='#8fbbe0',
   scheme='light dark', vf=False, wmin=400, wmax=700,
   faces=[('Regular',400,'normal'),('Italic',400,'italic'),('Bold',700,'normal'),('BoldItalic',700,'italic')],
   basefiles={'Regular':'texgyrepagella-regular.otf','Italic':'texgyrepagella-italic.otf','Bold':'texgyrepagella-bold.otf','BoldItalic':'texgyrepagella-bolditalic.otf'},
   lede='A calligraphic book serif for documents, reports and letters. All four styles match Palatino Linotype on the shared advances and measured line fields. Built on TeX Gyre Pagella, with modern Greek accents, superscripts, subscripts and fractions added, and Cyrillic from P052.',
   facts=[('759','characters with Palatino Linotype’s exact width, in all 4 styles'),('0','mark placement differences after respacing'),('184','new glyphs per style'),('1,388','characters: Latin, Vietnamese, modern Greek, Cyrillic, math')],
   improvements=[
     ('Palatino Linotype’s widths','', '“Quoted,” (bracketed) and [boxed]: 2 + 2 = 4, 7 × 8 ≠ 54; § 3.1 — page 12/45', 'Letters and figures were already close. Punctuation, brackets, math signs, Greek and the Vietnamese horn letters were not, so lines with quotes or numbers ran to a different length. The math signs were scaled down to fit Palatino Linotype’s half-em widths.', ''),
     ('Modern Greek with accents','', 'Καλημέρα, Άγιος Όρος — άέήίόύώ ϊϋΐΰ ΎΏ', 'Pagella had the Greek letters but no accented ones, so these fell back to another font. The accents are Pagella’s own, placed by rule.', ''),
     ('Cyrillic for six languages','', 'Съешь же ещё этих мягких булок. Щастям б’єш жук їх глицю. Љубазни фењерџија', 'Pagella has no Cyrillic. These 96 letters come from P052, the later URW++ release of the same design, at Palatino Linotype’s widths. No native reader has reviewed the Cyrillic letters.', ''),
     ('Superscripts, subscripts and fractions','', 'H₂O and CO₂, x⁴ + y⁵ = zⁿ, ⅓ cup, ⅝ inch, c℅ the office', 'Built from Pagella’s figures and superior figures. They are about 8% lighter than Pagella’s own ¹ ² ³.', ''),
     ('Other characters Palatino Linotype has','', '‼ ‥ ‾ ‛Tis ₨ ₣ ĸ ŉ Ŧ ŧ', 'Each built from Pagella’s own parts.', ''),
     ('Small caps and figures, kept','smcp,onum', 'The Report of the UNESCO Board, 1984: 3,570 people', 'Pagella’s small caps, old-style and tabular figures, fractions and slashed zero keep working.', ''),
   ],
   rough=['The math operators were scaled down to fit narrower spaces.',
          'The fraction slash, integral and radical keep Pagella’s size and overhang their neighbours, as they do in Palatino Linotype.',
          'The Greek accents were placed by rule and have not been reviewed by a native reader. Bulgarian, Serbian and Macedonian show the Russian shapes. No polytonic Greek: use Gold or Titanium as the fallback.',
          'A few tall stacked capitals (Ẩ Ể Ổ Ǻ) rise above Palatino Linotype’s win limit and can be clipped in older Windows apps, as in Palatino Linotype.',
          'Hinting is ttfautohint’s, not hand-tuned.'],
   cmpnote='Type anything and switch features on. The widths underneath differ on purpose: Platinum takes Palatino Linotype’s widths, Pagella keeps its own.',
   compat='The four styles match the advance widths and line spacing of Palatino Linotype for shared text.',
   featlist=['smcp','c2sc','onum','lnum','pnum','tnum','frac','zero','liga','dlig','salt'],
   sample='Hamburgefonstiv — “The quick brown fox” (1984) jumps over the lazy dog. 0123456789',
   big='Aa', bigsc='Rr', bigsmall='Small capitals 1984',
 ),
 'gd': dict(name='Gold', base='EB Garamond', repl='Garamond', title='Gold type specimen',
   folder='gold', lic='SIL Open Font License 1.1',
   bg='#fffaf1', bgd='#17140f', ink='#261d0e', inkd='#f2ebdc', soft='#f6ecd9', softd='#272117', acc='#805600', accd='#d8ad45',
   scheme='light dark', vf=True, wmin=400, wmax=800, faces=[], basefiles={},
   lede='A Renaissance old-style serif for books, invitations, certificates and formal documents. Gold has its own line metrics and adds a true Bold Italic. Built on EB Garamond, with every outline and width kept, and the characters its italic lacked added.',
   facts=[('0','outlines or widths changed, at all 5 weights'),('Adjusted','line spacing'),('34','characters added to the italic'),('10','static styles plus 2 variable fonts')],
   improvements=[
     ('Gold’s line spacing','', 'EB Garamond spaces lines more widely than Garamond. Gold uses tighter spacing than EB Garamond. Different letter widths can still change where lines break.', 'Both paragraphs use the font’s own line spacing. Gold’s is tighter, as in Garamond. Widths are EB Garamond’s, not Garamond’s: matching those would have spoiled the design, so text set in Garamond rewraps.', 'line-height:normal;font-size:20px'),
     ('A true Bold Italic','', 'Garamond has no Bold Italic, so Windows slants the Bold. Here it is real: <i>affluent</i>, <i>&amp;</i>, 1984', 'Gold’s Bold Italic is EB Garamond’s italic at weight 700, with proper style linking so the B and I buttons give it.', 'font-weight:700;font-style:italic'),
     ('Italic superscripts and small capital letters','', 'x² + y³ = z⁴ · ᴀʙᴄᴅᴇ ɢʜɪᴊᴋʟᴍɴᴏᴘʀᴛᴜᴠᴡʏᴢ · hy‧phen', 'EB Garamond’s italic lacked these 33 characters, so they fell back to the upright. They now map to the italic’s own superiors and small caps.', 'font-style:italic'),
     ('Reversed quote and double low line','', '‛Tis the season ‗‗‗ <i>‛Tis the season</i>', 'U+201B is drawn as its own outline, slanted in the italic and following the weight. U+2017 is Garamond’s double low line.', ''),
     ('Small caps, swashes and ligatures, kept','smcp,onum,swsh,dlig', 'The Quest of Quentin, 1984 — Act the first', 'Everything EB Garamond had is kept unchanged: small and petite caps, figures, fractions, swashes, historical ligatures and seven stylistic sets.', ''),
   ],
   rough=['Gold retains EB Garamond’s widths, so text set in Garamond can rewrap.',
          'Older Windows apps use more space between lines to fit the deeper descenders in EB Garamond. A few stacked capitals above 890 units can be clipped there.',
          'Garamond’s 76 DOS-era symbols (box drawing, shades, card suits, smileys) are not included and fall back to another font.',
          'The italic still lacks some IPA and archaic Greek characters that EB Garamond never drew in italic.',
          'Static fonts are hinted with ttfautohint, not by hand. The variable fonts are unhinted, as EB Garamond ships them.'],
   cmpnote='Type anything and switch features on. Both lines use the same settings; the widths underneath show that Gold keeps EB Garamond’s widths exactly.',
   compat='Gold keeps EB Garamond’s advances across its weight range. The normalized line metrics differ from Garamond. Older Windows applications use extra room for descenders.',
   featlist=['smcp','c2sc','pcap','onum','lnum','pnum','tnum','frac','sups','subs','ordn','swsh','dlig','hlig','liga'],
   sample='Hamburgefonstiv — The quick brown fox jumps over the lazy dog. 0123456789',
   big='Aa', bigsc='Qq', bigsmall='Small capitals 1984',
 ),
}[fam]
N, B = C['name'], C['base']
esc = html.escape

faces_css = ''
if C['vf']:
    for who, fn in ((N, 'Gold'), (B, 'EBGaramond')):
        faces_css += f'@font-face{{font-family:"{who}";src:url(f/{fn}-VF.woff2) format("woff2");font-weight:{C["wmin"]} {C["wmax"]};font-style:normal}}\n'
        faces_css += f'@font-face{{font-family:"{who}";src:url(f/{fn}-Italic-VF.woff2) format("woff2");font-weight:{C["wmin"]} {C["wmax"]};font-style:italic}}\n'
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
    weights = ''.join(f'<p class="wrow" style="font-weight:{w}"><span class="lab">{w} {n}</span>Quietly flowing rivers, 1984 · <span style="font-style:italic">the Second Volume</span> <span style="font-feature-settings:\'smcp\'">Act the First</span></p>' for w, n in [(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold'),(800,'ExtraBold')])
else:
    style_ctl = '<label class="ctl">Style <select id="st"><option value="400,normal">Regular</option><option value="400,italic">Italic</option><option value="700,normal">Bold</option><option value="700,italic">Bold Italic</option></select></label>'
    weights = ''.join(f'<p class="wrow" style="font-weight:{w};font-style:{st}"><span class="lab">{n}</span>Quietly flowing rivers, 1984 · <span style="font-feature-settings:\'smcp\'">Volume the Second</span></p>' for n, w, st in [('Regular',400,'normal'),('Italic',400,'italic'),('Bold',700,'normal'),('Bold Italic',700,'italic')])

sizes = ''.join(f'<p class="size" style="font-size:{s}px"><span class="lab">{s} px</span>The quick brown fox jumps over the lazy dog, 1234567890</p>' for s in [9,10,11,12,13,14,16,20,28,40])
light = 'light' if C['scheme'] != 'dark' else 'dark'

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{C['title']}</title>
<meta name="claude:search" content="A type specimen for the {N} serif font, a stand-in for {C['repl']} built on {B}. Compare {B} and {N} side by side with OpenType features switched on, see what improved, the styles, a size waterfall and the full character set. Looks like a foundry specimen sheet.">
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
import os
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w').write(page)
print(fam, len(page), len(cps), 'chars', len(lower), 'smallcaps')
