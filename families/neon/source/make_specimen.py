"""Write specimen/index.html for Neon.
usage: python3 make_specimen.py <Neon-Regular.ttf> <specimen dir>
The web fonts in <specimen dir>/f are made separately (see README, Rebuilding)."""
import sys, json, emoji, uharfbuzz as hb
from fontTools.ttLib import TTFont

font_p, out = sys.argv[1], sys.argv[2]
f = TTFont(font_p)
blob = hb.Blob.from_file_path(font_p); hfont = hb.Font(hb.Face(blob))
def single(s):
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hfont, b, {})
    return len(b.glyph_infos) == 1
seqs = sorted({k for k, v in emoji.EMOJI_DATA.items() if v['status'] == emoji.STATUS['fully_qualified']},
              key=lambda s: [ord(c) for c in s])
seqs = [s for s in seqs if single(s)]
vs = sorted({cp for t in f['cmap'].tables if t.format == 14 for cp, g in t.uvsDict.get(0xFE0E, [])})
groups = [
    ('Faces and people', lambda s: 0x1F600 <= ord(s[0]) <= 0x1F64F or 0x1F440 <= ord(s[0]) <= 0x1F487 or 0x1F3C3 <= ord(s[0]) <= 0x1F3CC or 0x1F6B4 <= ord(s[0]) <= 0x1F6B6 or 0x1F574 <= ord(s[0]) <= 0x1F596 or 0x1F9D1 <= ord(s[0]) <= 0x1F9DF or 0x1F90C <= ord(s[0]) <= 0x1F93F or 0x1FAE0 <= ord(s[0]) <= 0x1FAFF),
    ('Nature and food', lambda s: 0x1F300 <= ord(s[0]) <= 0x1F37F or 0x1F400 <= ord(s[0]) <= 0x1F43F or 0x1F950 <= ord(s[0]) <= 0x1F9AF or 0x1FAB0 <= ord(s[0]) <= 0x1FADF),
    ('Flags', lambda s: 0x1F1E6 <= ord(s[0]) <= 0x1F1FF or s[0] == '\U0001F3F4' or s[0] == '\U0001F3F3'),
    ('Symbols and keycaps', lambda s: ord(s[0]) < 0x2FFF or s[0] in '#*0123456789'),
]
def group_of(s):
    for n, t in groups:
        if t(s): return n
    return 'Objects and travel'
grid = {}
for s in seqs: grid.setdefault(group_of(s), []).append(s)
order = ['Faces and people', 'Nature and food', 'Objects and travel', 'Symbols and keycaps', 'Flags']
data = {n: ''.join(s + '\n' for s in grid.get(n, [])).rstrip('\n') for n in order}
vstext = ' '.join(chr(c) + '︎' for c in vs)
vsemoji = ' '.join(chr(c) + '️' for c in vs)

html = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Neon type specimen</title>
<meta name="claude:search" content="A type specimen for Neon, the Impossible OS colour emoji font and Segoe UI Emoji stand-in built on Noto Color Emoji. Compare the base and Neon side by side in colour and without colour, switch between emoji and text presentation, see a size waterfall and every emoji sequence. Looks like a foundry specimen sheet.">
<link rel="stylesheet" href="f/ui-fonts.css">
<style>
@font-face{font-family:"Neon";src:url(f/Neon-Regular.woff2) format("woff2")}
@font-face{font-family:"Neon Outline";src:url(f/Neon-Outline.woff2) format("woff2")}
@font-face{font-family:"Base Emoji";src:url(f/Base-COLRv1.woff2) format("woff2")}
@font-face{font-family:"Base No Colour";src:url(f/Base-NoColour.woff2) format("woff2")}
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#121417);--ink:light-dark(#111315,#eef0f2);--soft:light-dark(#e9ecef,#1f2328);--acc:light-dark(#c2185b,#ff7ab0);--mute:color-mix(in srgb,var(--ink) 74%,var(--bg))}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Hanken Grotesk",system-ui,sans-serif}
.band{padding-block:clamp(28px,4vw,64px);padding-inline:max(5vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
h1,h2,h3{font-family:"Hanken Grotesk",sans-serif;font-weight:600;line-height:1.05;margin:0 0 .4em}
h1{font-size:clamp(40px,6vw,52px)} h2{font-size:clamp(28px,4vw,40px)} h3{font-size:24px}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:32px;align-items:center;min-height:60vh}
.lede{font-size:17px;max-width:60ch}
.big{font-family:"Neon";font-size:clamp(90px,14vw,190px);line-height:1.05;margin:0}
.big small{display:block;font-family:"Neon Outline";font-size:.42em;color:var(--acc)}
nav.scroll{display:flex;gap:20px;padding:12px max(5vw,16px);border-block:1px solid var(--soft);white-space:nowrap}
nav a{color:var(--ink);text-decoration:none;font-weight:600;flex:none} nav a:hover{color:var(--acc)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin-top:28px}
.fact b{display:block;font-size:44px;font-weight:600;color:var(--acc);line-height:1}
.fact span{font-size:14px;color:var(--mute)}
.alt{background:var(--soft)}
.ctls{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin-bottom:16px}
.ctl{display:inline-flex;align-items:center;gap:8px;min-height:44px;font-size:15px}
textarea,input[type=range]{font:inherit;font-size:16px;accent-color:var(--acc)}
textarea{width:100%;min-height:72px;background:var(--bg);color:var(--ink);border:1px solid var(--mute);border-radius:6px;padding:8px;font-family:"Hanken Grotesk","Neon",sans-serif}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.cmp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.panel{background:var(--bg);border-radius:8px;padding:16px}
.panel p{margin:8px 0 0;overflow-wrap:anywhere;line-height:1.3}
.lab{display:block;font:600 13px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute)}
.acc .lab{color:var(--acc)}
.imp{padding-block:22px;border-top:1px solid var(--soft)}
.alt .imp{border-color:color-mix(in srgb,var(--ink) 15%,transparent)}
.note{max-width:68ch;margin:0 0 12px;color:var(--mute)}
.pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}
.smp{font-size:40px;line-height:1.3;margin:4px 0 0;overflow-wrap:anywhere}
.size{margin:0;padding:10px 0;border-top:1px solid var(--soft);line-height:1.25;overflow-wrap:anywhere;font-family:"Neon"}
.size span{font:13px "Hanken Grotesk",sans-serif;color:var(--mute);display:inline-block;width:4.5em}
.tabs{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}
.tabs button{font:600 15px "Hanken Grotesk",sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--mute);background:transparent;color:var(--ink);cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--acc);border-color:var(--acc);color:var(--bg)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:2px}
.grid button{font:inherit;color:inherit;border:0;padding:0;display:flex;align-items:center;justify-content:center;min-height:56px;font-size:32px;background:var(--bg);border-radius:4px;cursor:pointer}
.grid button:hover{background:var(--acc)}
#zoom{font-size:120px;line-height:1.1;min-height:140px;display:flex;flex-wrap:wrap;overflow-wrap:anywhere;align-items:center;gap:12px}
#zoom span{font:14px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute)}
ul.rough li{margin-bottom:8px;max-width:72ch}
code{overflow-wrap:anywhere}
pre,.scroll{overflow-x:auto}
footer{font-size:14px;color:var(--mute)}
@media(max-width:700px){.hero,.cmp,.pair{grid-template-columns:minmax(0,1fr)}.hero{min-height:0}}
:focus-visible{outline:3px solid currentColor;outline-offset:2px}html{scroll-padding-block:6rem 1rem}
</style></head><body>
<header class="band"><div class="wrap hero">
<div><h1>Neon</h1><p class="lede">The Impossible OS colour emoji font. Google's emoji artwork in COLRv1 vector colour, with a black-and-white outline inside every emoji that has one, so apps that can't draw colour still show a picture instead of a blank.</p>
<p class="lede" style="color:var(--mute);font-size:15px">Stand-in for Segoe UI Emoji · base Noto Color Emoji 2.057 and Noto Emoji · SIL Open Font License 1.1 · version 1.000</p>
<div class="facts"><div class="fact"><b>3,963</b><span>emoji sequences, up to Emoji 18</span></div><div class="fact"><b>3,747</b><span>colour glyphs with an outline fallback</span></div><div class="fact"><b>371</b><span>symbols with a text style (U+FE0E)</span></div></div></div>
<p class="big" aria-label="Neon sample">😀🌍🎉<small>☺︎ ❤︎ ✈︎ ☎︎</small></p>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#compare">Compare</a><a href="#improved">What improved</a><a href="#styles">Presentation</a><a href="#sizes">Sizes</a><a href="#glyphs">Characters</a><a href="#notes">Compatibility and rough edges</a></nav>
<main>
<section class="band alt" id="compare"><div class="wrap">
<h2>The base and Neon, side by side</h2>
<p class="note">Type or paste any emoji. The top pair is what a browser with colour support draws: the same artwork. The bottom pair is what an app without COLRv1 support gets: nothing from the base, outlines from Neon.</p>
<div class="ctls"><label class="ctl">Size <input type="range" id="sz" min="16" max="96" value="44"><output id="szv">44</output></label></div>
<textarea id="txt" aria-label="Sample text">😀 😂 🥹 👍🏽 👩🏾‍💻 🧑‍🍳 🐱 🦊 🌍 🍕 ☕ 🚗 ✈️ 🎉 ⚽ ❤️ 🔥 ✅ #️⃣ 🇿🇦 🏴󠁧󠁢󠁳󠁣󠁴󠁿</textarea>
<div class="cmp" style="margin-top:16px">
<div class="panel"><span class="lab">Noto Color Emoji (base), colour</span><p class="t" style="font-family:'Base Emoji'"></p></div>
<div class="panel acc"><span class="lab">Neon, colour</span><p class="t" style="font-family:'Neon'"></p></div>
<div class="panel"><span class="lab">Base, app without colour support</span><p class="t" style="font-family:'Base No Colour'"></p></div>
<div class="panel acc"><span class="lab">Neon, app without colour support</span><p class="t" style="font-family:'Neon Outline'"></p></div>
</div></div></section>
<section class="band" id="improved"><div class="wrap">
<h2>What improved</h2>
<div class="imp"><h3>An outline inside every emoji that has one</h3><p class="note">In the base COLRv1 font the ordinary glyphs are empty, so printers, PDF exporters, older Windows apps and some terminals draw blanks. Neon fills them with the matching Noto Emoji black-and-white design, scaled and centred. 3,747 of 4,012 colour glyphs now have one.</p>
<div class="pair"><div><span class="lab">Base without colour</span><p class="smp" style="font-family:'Base No Colour'">☺ ❤ ☀ ✈ ☎ 🙂 🐱 🍕 🚗 ⚽ 🇿🇦</p></div><div class="acc"><span class="lab">Neon without colour</span><p class="smp" style="font-family:'Neon Outline'">☺ ❤ ☀ ✈ ☎ 🙂 🐱 🍕 🚗 ⚽ 🇿🇦</p></div></div></div>
<div class="imp"><h3>Text style that actually works</h3><p class="note">Adding U+FE0E after a symbol asks for the plain text version. The base draws colour either way; Neon draws a text-style outline for all 371 symbols that take it, as Segoe UI Emoji does.</p>
<div class="pair"><div><span class="lab">Base, symbol + U+FE0E</span><p class="smp" style="font-family:'Base Emoji'">☺︎ ❤︎ ☀︎ ✈︎ ☎︎ ✂︎ ✉︎ ⚠︎ ♻︎</p></div><div class="acc"><span class="lab">Neon, symbol + U+FE0E</span><p class="smp" style="font-family:'Neon'">☺︎ ❤︎ ☀︎ ✈︎ ☎︎ ✂︎ ✉︎ ⚠︎ ♻︎</p></div></div></div>
<div class="imp"><h3>No clipping on Windows</h3><p class="note">The Windows clipping box now covers every outline and colour clip box (ascent 1024 and descent 416, up from 950 and 250), so tall flags and figures aren't cut off in GDI and DirectWrite apps. Line spacing is unchanged.</p></div>
<div class="imp"><h3>Smaller fixes</h3><p class="note">No-break space maps to the space glyph, so a space between two emoji doesn't jump to another font. Smart dropout control and a gasp table keep thin outline strokes at small sizes. The bitmap build gains a format 4 cmap for older Windows code. Clean names, vendor RZNT.</p></div>
</div></section>
<section class="band alt" id="styles"><div class="wrap">
<h2>Presentation</h2>
<p class="note">Emoji fonts have one style. What changes is presentation: colour emoji (U+FE0F) or text style (U+FE0E). These are all 371 symbols that take both.</p>
<div class="tabs" role="group" aria-label="Presentation"><button id="p-e" aria-pressed="true">Emoji style</button><button id="p-t" aria-pressed="false">Text style</button></div>
<p class="smp" id="pres" style="font-family:'Neon';font-size:34px;line-height:1.5">__VSEMOJI__</p>
</div></section>
<section class="band" id="sizes"><div class="wrap">
<h2>Sizes</h2>
<div id="wf"></div>
</div></section>
<section class="band alt" id="glyphs"><div class="wrap">
<h2>Every emoji</h2>
<p class="note">All 3,963 fully-qualified sequences, drawn by your browser in Neon. Hover, tap or use the arrow keys to inspect a character. Switch to "Outline" to see the fallback a non-colour app gets; blanks are emoji too new to have an outline design.</p>
<div class="tabs" role="group" aria-label="Group" id="gt"></div>
<div class="tabs" role="group" aria-label="Rendering"><button id="r-c" aria-pressed="true">Colour</button><button id="r-o" aria-pressed="false">Outline</button></div>
<div id="zoom" aria-live="polite"><b id="zg" style="font-family:'Neon';font-weight:400">😀</b><span id="zi"></span></div>
<div class="grid" id="grid" role="group" aria-label="Inspect characters with the arrow keys"></div>
</div></section>
<section class="band" id="notes"><div class="wrap">
<h2>Compatibility and rough edges</h2>
<ul class="rough">
<li><b>Install one file, not both.</b> Neon-Regular.ttf (COLRv1, the default) and Neon-Bitmap.ttf (CBDT, for older Linux desktops) share the family name Neon.</li>
<li>Code points and sequences match Noto Color Emoji 2.057; Segoe UI Emoji's own extras (Ninja Cat, private-use glyphs) aren't included. Every emoji is 1.245 em wide, so a line full of emoji may be a little longer or shorter than on Windows.</li>
<li>265 colour glyphs have no outline fallback: the newest emoji (such as the harp, lighthouse and orca, and their skin-tone and ZWJ forms) have no black-and-white design yet.</li>
<li>The outline designs differ from the colour art in places: skin tones share one shape, the red heart is striped, and a few rare flags fall back to a neighbour.</li>
<li>The bitmap build has no text style; ☺︎ stays in colour there.</li>
<li>Safari doesn't draw COLRv1 yet, so on Apple devices pages using this web font show the outline fallback.</li>
<li>Other fonts named Neon exist: a display typeface by Superfried, GitHub's Monaspace Neon and Google's Tilt Neon.</li>
</ul>
</div></section>
</main>
<footer class="band"><div class="wrap">Neon 1.000 · Impossible OS fonts · folder <code>neon/</code>, download <code>Neon-1.000.zip</code> · artwork © 2013 Google LLC, modifications © 2026 Rizonetech / Impossible OS · SIL Open Font License 1.1 · UI type Hanken Grotesk (OFL).</div></footer>
<script>
{
const DATA=__DATA__;
const txt=document.getElementById('txt'),sz=document.getElementById('sz'),szv=document.getElementById('szv');
const upd=()=>{for(const p of document.querySelectorAll('#compare .t')){p.textContent=txt.value;p.style.fontSize=sz.value+'px'}szv.textContent=sz.value};
txt.addEventListener('input',upd);sz.addEventListener('input',upd);upd();
const pres=document.getElementById('pres'),pe=document.getElementById('p-e'),pt=document.getElementById('p-t');
const E=pres.textContent,T=E.replace(/️/g,'︎');
const setp=t=>{pres.textContent=t?T:E;pe.setAttribute('aria-pressed',!t);pt.setAttribute('aria-pressed',t)};
pe.addEventListener('click',()=>setp(false));pt.addEventListener('click',()=>setp(true));
document.getElementById('wf').innerHTML=[12,16,20,24,32,48,72,96].map(s=>`<p class="size" style="font-size:${s}px"><span>${s} px</span>😀 👍🏽 🐱 🍕 ✈️ 🎉 ❤️ 🇿🇦</p>`).join('');
const gt=document.getElementById('gt'),grid=document.getElementById('grid'),zg=document.getElementById('zg'),zi=document.getElementById('zi');
let cur=Object.keys(DATA)[0],fam='Neon';
gt.innerHTML=Object.keys(DATA).map(k=>`<button data-k="${k}" aria-pressed="${k===cur}">${k} (${DATA[k].split('\n').length})</button>`).join('');
const cp=s=>[...s].map(c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' ');
const draw=()=>{grid.style.fontFamily=`'${fam}'`;zg.style.fontFamily=`'${fam}'`;grid.innerHTML=DATA[cur].split('\n').map((s,i)=>`<button type="button" tabindex="${i?-1:0}">${s}</button>`).join('');for(const b of gt.children)b.setAttribute('aria-pressed',b.dataset.k===cur)};
gt.addEventListener('click',e=>{const b=e.target.closest('button');if(b){cur=b.dataset.k;draw()}});
const rc=document.getElementById('r-c'),ro=document.getElementById('r-o');
rc.addEventListener('click',()=>{fam='Neon';rc.setAttribute('aria-pressed',true);ro.setAttribute('aria-pressed',false);draw()});
ro.addEventListener('click',()=>{fam='Neon Outline';ro.setAttribute('aria-pressed',true);rc.setAttribute('aria-pressed',false);draw()});
const show=e=>{const s=e.target.closest('#grid button');if(s){zg.textContent=s.textContent;zi.textContent=cp(s.textContent)}};
const glyphs=document.getElementById('grid');
glyphs.addEventListener('keydown',e=>{
  const columns=getComputedStyle(glyphs).gridTemplateColumns.split(' ').length;
  const step={ArrowLeft:-1,ArrowRight:1,ArrowUp:-columns,ArrowDown:columns}[e.key];
  if(!step)return;
  e.preventDefault();
  const buttons=glyphs.children, index=Array.prototype.indexOf.call(buttons,e.target);
  buttons[index+step]?.focus();
});
glyphs.addEventListener('focusin',e=>{
  const previous=glyphs.querySelector('[tabindex="0"]');
  if(previous)previous.tabIndex=-1;
  e.target.tabIndex=0;
});
grid.addEventListener('focusin',show);grid.addEventListener('mouseover',show);grid.addEventListener('click',show);
draw();zi.textContent=cp('😀');
}
</script>
</body></html>'''
html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__VSEMOJI__', vsemoji)
open(out + '/index.html', 'w').write(html)
print('sequences', len(seqs), {k: len(v.split('\n')) for k, v in data.items()}, 'vs', len(vs))
