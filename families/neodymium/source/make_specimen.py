"""Write specimen/index.html for Neodymium, with subset web fonts in specimen/f.
usage: python3 make_specimen.py <dir with Neodymium-VF.ttc> <dir with the base variable collection Sans_Variable_OTC_NotoSansCJK-VF.otf.ttc> <specimen dir>
Fonts are subset to the characters the page uses, so text typed into the comparison box that isn't on
the page falls back to the system font."""
import sys, os, json, subprocess, html as H
from fontTools.ttLib import TTCollection

nd, base, out = sys.argv[1:4]
fdir = os.path.join(out, 'f'); os.makedirs(fdir, exist_ok=True)
R = ['SC', 'TC', 'HK', 'JP', 'KR']
LANG = {'SC': 'zh-Hans', 'TC': 'zh-Hant-TW', 'HK': 'zh-Hant-HK', 'JP': 'ja', 'KR': 'ko'}
SAMPLE = {
 'SC': '设置 › 显示 › 缩放与布局\n更改文本、应用等项目的大小\n显示分辨率 1920 × 1080（推荐）\n夜间模式将在日落时自动开启。',
 'TC': '設定 › 顯示 › 縮放與版面配置\n變更文字、應用程式等項目的大小\n顯示器解析度 1920 × 1080（建議）\n夜間模式將在日落時自動開啟。',
 'HK': '設定 › 顯示 › 縮放及版面配置\n佢哋喺度食緊嘢，我哋遲啲先傾。\n顯示器解像度 1920 × 1080（建議）\n夜間模式會喺日落時自動開啟。',
 'JP': '設定 › ディスプレイ › 拡大縮小とレイアウト\nテキスト、アプリ、その他の項目のサイズを変更する\nディスプレイの解像度 1920 × 1080（推奨）\n夜間モードは日没時に自動でオンになります。',
 'KR': '설정 › 디스플레이 › 배율 및 레이아웃\n텍스트, 앱 및 기타 항목의 크기 변경\n디스플레이 해상도 1920 × 1080 (권장)\n야간 모드는 일몰 시 자동으로 켜집니다.',
}
MENU = {'SC': ['文件', '编辑', '视图', '插入', '格式', '工具', '窗口', '帮助'],
        'TC': ['檔案', '編輯', '檢視', '插入', '格式', '工具', '視窗', '說明'],
        'HK': ['檔案', '編輯', '檢視', '插入', '格式', '工具', '視窗', '說明'],
        'JP': ['ファイル', '編集', '表示', '挿入', '書式', 'ツール', 'ウィンドウ', 'ヘルプ'],
        'KR': ['파일', '편집', '보기', '삽입', '서식', '도구', '창', '도움말']}
FORMS = '直骨角写遍次今令关门化誤起冷糸説'
kana = ''.join(chr(c) for c in range(0x3041, 0x3097)) + ''.join(chr(c) for c in range(0x30A1, 0x30FB))
hangul = ''.join(chr(c) for c in range(0xAC00, 0xD7A4, 27))
hanzi = ''.join(chr(c) for c in range(0x4E00, 0x9FA6, 37))
punct = ''.join(chr(c) for c in range(0x3001, 0x3020)) + ''.join(chr(c) for c in range(0xFF01, 0xFF5F))
latin = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÑÒÓÔÕÖØÙÚÛÜàáâãäåæçèéêëìíîïñòóôõöøùúûüÿĀāĂăĐđŨũƠơƯưẠạẢảẤấẦầẨẩẪẫẬậẮắẰằẲẳẴẵẶặ'
CHARS = {'Kana': kana, 'Hangul (every 27th)': hangul, 'Ideographs (every 37th)': hanzi, 'Punctuation and fullwidth': punct, 'Latin and Vietnamese': latin}

def esc(s): return H.escape(s)
samples = ''.join(f'<div class="imp"><h3>{r}</h3><div class="pair"><div><span class="lab">Neodymium {r}, line 1.448 em</span><p class="para" lang="{LANG[r]}" style="font-family:\'Neodymium {r}\'">{esc(SAMPLE[r]).replace(chr(10), "<br>")}</p></div><div class="acc"><span class="lab">Neodymium UI {r}, line 1.32 em</span><p class="para" lang="{LANG[r]}" style="font-family:\'Neodymium UI {r}\'">{esc(SAMPLE[r]).replace(chr(10), "<br>")}</p></div></div></div>' for r in R)
forms = ''.join(f'<div class="frow"><span class="lab">{r}</span><span lang="{LANG[r]}" style="font-family:\'Neodymium {r}\'">{FORMS}</span></div>' for r in R)

page = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Neodymium type specimen</title>
<meta name="claude:search" content="A type specimen for Neodymium, the Impossible OS sans for Chinese, Japanese and Korean, built on Noto Sans CJK. Compare the base and Neodymium side by side, see the tighter UI line spacing, the five regional forms, a weight and size waterfall and sample characters. Looks like a foundry specimen sheet.">
<link rel="stylesheet" href="f/ui-fonts.css">
<style>
__FACES__
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#121417);--ink:light-dark(#111315,#eef0f2);--soft:light-dark(#e9ecef,#1f2328);--acc:light-dark(#b4261a,#ff8a7a);--mute:color-mix(in srgb,var(--ink) 74%,var(--bg))}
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
.big{font-family:"Neodymium JP";font-weight:700;font-size:clamp(110px,18vw,240px);line-height:1;margin:0}
.big small{display:block;font-family:"Neodymium KR";font-weight:300;font-size:.3em;color:var(--acc);margin-top:.2em}
nav.scroll{display:flex;gap:20px;padding:12px max(5vw,16px);border-block:1px solid var(--soft);white-space:nowrap}
nav a{color:var(--ink);text-decoration:none;font-weight:600;flex:none} nav a:hover{color:var(--acc)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-top:28px}
.fact b{display:block;font-size:44px;font-weight:600;color:var(--acc);line-height:1}
.fact span{font-size:14px;color:var(--mute)}
.alt{background:var(--soft)}
.ctls{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin-bottom:16px}
.ctl{display:inline-flex;align-items:center;gap:8px;min-height:44px;font-size:15px}
select,textarea,input[type=range]{font:inherit;font-size:16px;accent-color:var(--acc)}
select,textarea{background:var(--bg);color:var(--ink);border:1px solid var(--mute);border-radius:6px;padding:8px}
textarea{width:100%;min-height:96px}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.cmp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.panel{background:var(--bg);border-radius:8px;padding:16px}
.panel p{margin:8px 0 0;overflow-wrap:anywhere;white-space:pre-wrap}
.lab{display:block;font:600 13px/1.4 "Hanken Grotesk",sans-serif;color:var(--mute)}
.acc .lab{color:var(--acc)}
.imp{padding-block:22px;border-top:1px solid var(--soft)}
.alt .imp{border-color:color-mix(in srgb,var(--ink) 15%,transparent)}
.note{max-width:68ch;margin:0 0 12px;color:var(--mute)}
.pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}
.para{font-size:20px;margin:6px 0 0;background:repeating-linear-gradient(var(--soft) 0 1px,transparent 1px 100%);background-size:100% 1lh}
.alt .para{background-image:repeating-linear-gradient(color-mix(in srgb,var(--ink) 15%,transparent) 0 1px,transparent 1px 100%)}
.menu{display:grid;gap:0;max-width:260px;border:1px solid var(--mute);border-radius:6px;padding:4px 0;font-size:15px;background:var(--bg)}
.menu span{padding:0 14px}
.frow{display:flex;align-items:baseline;gap:16px;border-top:1px solid var(--soft);padding:6px 0}
.frow .lab{width:3em;flex:none}.frow span:last-child{font-size:clamp(26px,4vw,40px);letter-spacing:.05em;overflow-wrap:anywhere}
.wrow,.size{margin:0;padding:10px 0;border-top:1px solid var(--soft);line-height:1.3;overflow-wrap:anywhere}
.wrow span,.size span{font:13px "Hanken Grotesk",sans-serif;color:var(--mute);display:inline-block;width:6.5em}
.tabs{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}
.tabs button{font:600 15px "Hanken Grotesk",sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--mute);background:transparent;color:var(--ink);cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--acc);border-color:var(--acc);color:var(--bg)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:2px}
.grid button{font:inherit;color:inherit;border:0;padding:0;display:flex;align-items:center;justify-content:center;min-height:56px;font-size:28px;background:var(--bg);border-radius:4px;cursor:pointer}
.grid button:hover{background:var(--acc);color:var(--bg)}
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
<div><h1>Neodymium</h1><p class="lede">The Impossible OS sans for Chinese, Japanese and Korean. Adobe and Google's Pan-CJK design with all five regional forms, renamed for Impossible OS, plus new UI faces with tighter line spacing for menus, lists and dialogs.</p>
<p class="lede" style="color:var(--mute);font-size:15px">Stand-in for Microsoft YaHei, JhengHei, Meiryo, Yu Gothic and Malgun Gothic · base Noto Sans CJK 2.004 · SIL Open Font License 1.1 · version 1.000</p>
<div class="facts"><div class="fact"><b>44,810</b><span>code points per face</span></div><div class="fact"><b>5</b><span>regions: SC, TC, HK, JP, KR</span></div><div class="fact"><b>1.32 em</b><span>line in the new UI faces, down from 1.448</span></div></div></div>
<p class="big" lang="ja" aria-label="Neodymium sample">永あ<small>한글 字体 Aa</small></p>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#compare">Compare</a><a href="#improved">What improved</a><a href="#styles">Styles</a><a href="#sizes">Sizes</a><a href="#glyphs">Characters</a><a href="#notes">Compatibility and rough edges</a></nav>
<main>
<section class="band alt" id="compare"><div class="wrap">
<h2>The base and Neodymium, side by side</h2>
<p class="note">Pick a region and weight. The outlines are the same as the base; what changes is the name and, in the UI faces, the line spacing. Characters that aren't used elsewhere on this page aren't in the page's fonts and show in your system font.</p>
<div class="ctls"><label class="ctl">Region <select id="rg">__ROPTS__</select></label><label class="ctl">Face <select id="fc"><option value="">Neodymium</option><option value="UI ">Neodymium UI</option></select></label><label class="ctl">Weight <input type="range" id="wt" min="100" max="900" step="100" value="400"><output id="wtv">400</output></label><label class="ctl">Size <input type="range" id="sz" min="12" max="48" value="22"><output id="szv">22</output></label></div>
<textarea id="txt" aria-label="Sample text"></textarea>
<div class="cmp" style="margin-top:16px">
<div class="panel"><span class="lab" id="lb">Noto Sans CJK SC (base)</span><p id="pb"></p></div>
<div class="panel acc"><span class="lab" id="ln">Neodymium SC</span><p id="pn"></p></div>
</div></div></section>
<section class="band" id="improved"><div class="wrap">
<h2>What improved</h2>
<div class="imp"><h3>UI faces with a tighter line</h3><p class="note">The base's 1.448 em line suits documents but makes menus and lists look loose. Each region now has a "Neodymium UI" face with ascent 1050 and descent 270 (1.32 em), measured to clear every ideograph, kana, hangul and Latin letter. The Windows clipping box is unchanged, so nothing is ever cut off. The lines behind the text mark each line's height.</p>
<div class="pair"><div><span class="lab">Neodymium SC menu</span><div class="menu" style="font-family:'Neodymium SC'">__MENUSC__</div></div><div class="acc"><span class="lab">Neodymium UI SC menu</span><div class="menu" style="font-family:'Neodymium UI SC'">__MENUSC__</div></div></div></div>
__SAMPLES__
<div class="imp"><h3>Names that say what they are</h3><p class="note">One family per region (Neodymium SC, TC, HK, JP, KR, plus Mono and UI), localised Chinese names renamed too, Light faces grouped with their region, and the outline table's own names changed to match for PDF tools. Collections share one copy of the outlines, so the 5 UI faces added only about 8 KB to each file.</p></div>
</div></section>
<section class="band alt" id="styles"><div class="wrap">
<h2>Styles</h2>
<p class="note">Static collections hold Light, Regular and Bold; the variable collection holds every weight from 100 to 900. Mono faces come in Regular and Bold.</p>
<div id="wts"></div>
<h3 style="margin-top:28px">Regional forms</h3>
<p class="note">The same code points, written the way each region writes them.</p>
__FORMS__
</div></section>
<section class="band" id="sizes"><div class="wrap">
<h2>Sizes</h2>
<div id="wf"></div>
</div></section>
<section class="band alt" id="glyphs"><div class="wrap">
<h2>Characters</h2>
<p class="note">A sample from each block, in the region you pick. Hover, tap or use the arrow keys to inspect a character.</p>
<div class="tabs" role="group" aria-label="Block" id="gt"></div>
<div class="tabs" role="group" aria-label="Region" id="gr"></div>
<div id="zoom" aria-live="polite"><b id="zg" style="font-weight:400">永</b><span id="zi"></span></div>
<div class="grid" id="grid" role="group" aria-label="Inspect characters with the arrow keys"></div>
</div></section>
<section class="band" id="notes"><div class="wrap">
<h2>Compatibility and rough edges</h2>
<ul class="rough">
<li>Not metric-compatible with the Windows fonts it replaces. Ideographs, kana and hangul are 1 em wide in all of them, so CJK text keeps its width; Latin letters and line spacing differ.</li>
<li>The UI faces' tighter line shows in browsers, DirectWrite and FreeType. GDI apps keep the 1.448 em line, because the Windows clipping box is left as it was.</li>
<li>Latin coverage is thin, as in the base: 30 of 128 Latin Extended-A letters and no accented Greek, so Polish, Czech, Turkish or Greek falls back to Selenium UI or Indium. Vietnamese is complete.</li>
<li>All faces in a collection share one outline table, so its internal name is NeodymiumJP for every face, as in the base (fontbakery flags this on the base too). Giving each face its own would add about 16 MB per face.</li>
<li>No Mono faces in Light or in the variable collection; the base has none.</li>
<li>About 58 MB for the three static collections; install only Regular and Bold if space matters.</li>
</ul>
</div></section>
</main>
<footer class="band"><div class="wrap">Neodymium 1.000 · Impossible OS fonts · folder <code>neodymium/</code>, download <code>Neodymium-1.000.zip</code> · © 2014-2021 Adobe, modifications © 2026 Rizonetech / Impossible OS · SIL Open Font License 1.1 · web fonts on this page are subsets · UI type Hanken Grotesk (OFL).</div></footer>
<script>
{
const R=__R__,LANG=__LANG__,SAMPLE=__SAMPLE__,CH=__CH__,BASE={SC:'Noto Sans CJK SC',TC:'Noto Sans CJK TC',HK:'Noto Sans CJK HK',JP:'Noto Sans CJK JP',KR:'Noto Sans CJK KR'};
const $=id=>document.getElementById(id);
const rg=$('rg'),fc=$('fc'),wt=$('wt'),sz=$('sz'),txt=$('txt'),pb=$('pb'),pn=$('pn');
let last=null;
const upd=()=>{const r=rg.value;if(last!==r){if(!last||txt.value===SAMPLE[last])txt.value=SAMPLE[r];last=r}
for(const [p,fam] of [[pb,'Base '+r],[pn,'Neodymium '+fc.value+r]]){p.textContent=txt.value;p.lang=LANG[r];p.style.fontFamily=`'${fam}'`;p.style.fontWeight=wt.value;p.style.fontSize=sz.value+'px'}
$('lb').textContent=BASE[r]+' (base)';$('ln').textContent='Neodymium '+fc.value+r;$('wtv').textContent=wt.value;$('szv').textContent=sz.value};
for(const e of [rg,fc,wt,sz,txt])e.addEventListener('input',upd);upd();
const W={100:'Thin',300:'Light',350:'DemiLight',400:'Regular',500:'Medium',700:'Bold',900:'Black'};
$('wts').innerHTML=Object.entries(W).map(([w,n])=>`<p class="wrow" lang="zh-Hans" style="font-family:'Neodymium SC';font-weight:${w};font-size:32px"><span>${n} ${w}</span>永和九年 字体 Neodymium</p>`).join('');
$('wf').innerHTML=[10,12,14,16,20,28,40,64].map(s=>`<p class="size" lang="ja" style="font-family:'Neodymium UI JP';font-size:${s}px"><span>${s} px</span>ファイル 編集 表示 · 永和九年 · Settings</p>`).join('');
const gt=$('gt'),gr=$('gr'),grid=$('grid'),zg=$('zg'),zi=$('zi');let cb=Object.keys(CH)[0],cr='SC';
gt.innerHTML=Object.keys(CH).map(k=>`<button data-k="${k}">${k}</button>`).join('');
gr.innerHTML=R.map(r=>`<button data-r="${r}">${r}</button>`).join('');
const draw=()=>{const f=`'Neodymium ${cr}'`;grid.style.fontFamily=f;zg.style.fontFamily=f;grid.lang=LANG[cr];zg.lang=LANG[cr];grid.innerHTML=[...CH[cb]].map((c,i)=>`<button type="button" tabindex="${i?-1:0}">${c}</button>`).join('');
for(const b of gt.children)b.setAttribute('aria-pressed',b.dataset.k===cb);for(const b of gr.children)b.setAttribute('aria-pressed',b.dataset.r===cr)};
gt.addEventListener('click',e=>{const b=e.target.closest('button');if(b){cb=b.dataset.k;draw()}});
gr.addEventListener('click',e=>{const b=e.target.closest('button');if(b){cr=b.dataset.r;draw()}});
const show=e=>{const s=e.target.closest('#grid button');if(s){zg.textContent=s.textContent;zi.textContent='U+'+s.textContent.codePointAt(0).toString(16).toUpperCase()}};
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
grid.addEventListener('focusin',show);grid.addEventListener('mouseover',show);grid.addEventListener('click',show);draw();zi.textContent='U+6C38';
}
</script>
</body></html>'''

ropts = ''.join(f'<option value="{r}">{r}</option>' for r in R)
menu = ''.join(f'<span>{m}</span>' for m in MENU['SC'])
page = (page.replace('__ROPTS__', ropts).replace('__MENUSC__', menu).replace('__SAMPLES__', samples)
        .replace('__FORMS__', forms).replace('__R__', json.dumps(R)).replace('__LANG__', json.dumps(LANG))
        .replace('__SAMPLE__', json.dumps(SAMPLE, ensure_ascii=False)).replace('__CH__', json.dumps(CHARS, ensure_ascii=False)))

# ---- subset fonts to every character the page uses
text = set(page) | set('永和九年字体한글あAa')
text = ''.join(sorted(c for c in text if ord(c) >= 0x20))
tf = os.path.join(fdir, '_chars.txt'); open(tf, 'w').write(text)
faces = []
def sub(src, dst, num=None):
    cmd = ['pyftsubset', src, f'--text-file={tf}', "--layout-features=*", '--flavor=woff2',
           f'--output-file={os.path.join(fdir, dst)}', '--name-IDs=*', '--notdef-outline']
    if num is not None: cmd.append(f'--font-number={num}')
    subprocess.run(cmd, check=True)
vf = TTCollection(os.path.join(nd, 'Neodymium-VF.ttc'), lazy=True).fonts
names = [f['name'].getDebugName(1) for f in vf]
bvf_p = os.path.join(base, 'Sans_Variable_OTC_NotoSansCJK-VF.otf.ttc')
bnames = [f['name'].getDebugName(1) for f in TTCollection(bvf_p, lazy=True).fonts]
for r in R:
    sub(os.path.join(nd, 'Neodymium-VF.ttc'), f'Neodymium{r}.woff2', names.index(f'Neodymium {r}'))
    sub(os.path.join(nd, 'Neodymium-VF.ttc'), f'NeodymiumUI{r}.woff2', names.index(f'Neodymium UI {r}'))
    sub(bvf_p, f'Base{r}.woff2', bnames.index(f'Noto Sans CJK {r}'))
    faces += [f'@font-face{{font-family:"Neodymium {r}";src:url(f/Neodymium{r}.woff2) format("woff2");font-weight:100 900}}',
              f'@font-face{{font-family:"Neodymium UI {r}";src:url(f/NeodymiumUI{r}.woff2) format("woff2");font-weight:100 900}}',
              f'@font-face{{font-family:"Base {r}";src:url(f/Base{r}.woff2) format("woff2");font-weight:100 900}}']
os.remove(tf)
open(os.path.join(out, 'index.html'), 'w').write(page.replace('__FACES__', '\n'.join(faces)))
print('chars', len(text))
