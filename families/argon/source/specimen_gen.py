import json, sys, html
from fontTools.ttLib import TTFont

def ranges(cps):
    cps = sorted(c for c in cps if c > 0x20 and not (0xFE00 <= c <= 0xFE0F) and not (0xE000 <= c <= 0xF8FF))
    out, s, p = [], None, None
    for c in cps:
        if s is None: s = p = c
        elif c == p + 1: p = c
        else: out.append((s, p)); s = p = c
    if s is not None: out.append((s, p))
    return ",".join(f"{a:x}" if a == b else f"{a:x}-{b:x}" for a, b in out)

def cm(p): return set(TTFont(p).getBestCmap())

D = '/root/dl/dejavu/x/dejavu-fonts-ttf-2.37/ttf/'
V = '/root/out/vanadium/fonts/ttf/'
A = '/root/out/argon/fonts/'

ARGON = dict(
  slug='argon', name='Argon', version='1.100', base='Arimo', replaces='Arial', num='18', sym='Ar', mass='39.948',
  title='Argon type specimen',
  search='A type specimen for Argon, the Impossible OS stand-in for Arial built on Arimo. Compare Arimo and Argon side by side, switch on the new OpenType features, try the weight axis, see a size waterfall and browse every character with the new ones marked. Looks like a periodic-table tile on a foundry specimen sheet.',
  pal=dict(bg='light-dark(#ffffff,#110c1a)', ink='light-dark(#15111c,#efeaf7)', soft='light-dark(#f2eefa,#1c1529)', acc='light-dark(#6a2fd6,#b89bff)', tile='#1a0f2e', glow='#d6c4ff', glow2='#8f63ff'),
  faces=[('Argon','f/Argon-VF.woff2','400 700','normal'),('Argon','f/Argon-Italic-VF.woff2','400 700','italic'),
         ('Arimo','f/Arimo-VF.woff2','400 700','normal'),('Arimo','f/Arimo-Italic-VF.woff2','400 700','italic')],
  lede='The Impossible OS stand-in for Arial. Every character it shares with Arial has Arial’s width, and lines are spaced like Arial’s, so a document set in Arial lays out the same. It adds 160 characters and nine OpenType features Arimo never had.',
  figs=[('3,170','characters, 160 more than Arimo'),('2,571','characters with Arial’s exact width, in each style'),('400–700','weights, plus a variable font')],
  sameh='Lines break in the same places as Arial',
  samep='Arimo was drawn to Arial’s widths, and for everyday Latin text it already had them. Below, Arimo is drawn in colour and Argon on top of it in ink: in this text they agree, so you see one line. Version 1.100 gives about 270 more characters per style Arial’s exact width where Arimo differed, mostly Hebrew and rare Latin, Greek and Cyrillic letters. A script checked every shared character in all four Arial styles.',
  note='',
  rows=[
   ('Fractions','Type 1/2 and get ½. Only figures next to a slash change, so dates and times nearby stay as they are.','<span class=f-frac>1/2 cup, 3/4 tsp, 11/16 in</span>','frac',None),
   ('Superscript','Real superior figures in place of shrunk ones.','area m<span class=f-sups>2</span>, x<span class=f-sups>2</span> + y<span class=f-sups>2</span>, 10<span class=f-sups>−3</span>','sups',None),
   ('Subscript','Chemistry and maths indices.','H<span class=f-subs>2</span>O, CO<span class=f-subs>2</span>, x<span class=f-subs>1</span> … x<span class=f-subs>n</span>','subs',None),
   ('Ordinals','Spanish and Portuguese ordinal letters.','1<span class=f-ordn>a</span> 2<span class=f-ordn>o</span> 3<span class=f-ordn>a</span> edição','ordn',None),
   ('Slashed zero','Tell 0 from O in codes and serial numbers.','<span class=f-zero>Code 0O0-B800-OO10</span>','zero',None),
   ('Clear I and l','Stylistic set 1 gives capital I serifs and l a tail. Off by default.','<span class=f-ss01>Illinois · Il1 · ILL-ADVISED</span>','ss01',None),
   ('Capital punctuation','Brackets, dashes and signs move up to sit with capitals.','<span class=f-case>(HELLO) [ON-AIR] ¿QUÉ? «OK» @ADMIN</span>','case',None),
   ('Box drawing','The whole U+2500 block, so tree and table output stays in one font.','┏━━┳━━┓ ╭──╮ ┃▁▂▃▅▇█┃ ▖▗▘▙▚','',None),
   ('Keyboard keys','Shortcut symbols for menus and docs.','⌘ ⌥ ⇧ ⌫ ⏎ ↵ ⇥ ⇤ ⎋','',None),
   ('Arrows and marks','Diagonal and double arrows, checks, stars and triangles.','↖ ↗ ⇐ ⇒ ⇔ ⇕ ✓ ✔ ✗ ★ ☆ ▶ ◆ ⋯ ⌀','',None),
   ('More fractions and ₿','Ninths, sevenths, fifths and sixths, and the Bitcoin sign.','⅐ ⅑ ⅕ ⅖ ⅗ ⅘ ⅙ ⅚ ↉ ₿ 0.0021','',None),
   ('Case partners','Capitals for three lowercase letters Arimo already had.','Ꞔꞔ Ᶎᶎ Ↄↄ','',None),
   ('Italic too','Every addition is in the italic as well.','<span class=f-frac>3/8</span> x<span class=f-sups>2</span> ⌘⇧ ✓ ★ ┏━┓','','italic'),
  ],
  cmaps={'roman': (cm('/root/dl/arimo/Arimo[wght].ttf'), cm(A+'variable/Argon[wght].ttf')),
         'italic': (cm('/root/dl/arimo/Arimo-Italic[wght].ttf'), cm(A+'variable/Argon-Italic[wght].ttf'))},
  gridstyles=[('roman','Roman','normal',400),('italic','Italic','italic',400)],
  styles='vf',
  rough=['New symbols (arrows, checks, stars, keys, box drawing) are the same in every weight and stay upright in italic, as Arimo’s own symbols do, so ★ next to bold text looks lighter.',
         'Line spacing is Arial’s. Box-drawing characters and a few tall accented letters reach past Arial’s Windows line limits, so older Windows (GDI) apps may trim their tips.',
         'Hebrew takes Arial’s narrower widths, so Arimo’s Hebrew letters sit closer together, most of all in bold, and some rare letters overlap their neighbours slightly.',
         'Hinting is automatic (ttfautohint). It is crisper than Arimo, which ships unhinted, but it is not hand-tuned like Arial’s.',
         'With fractions turned on, a date like 2025/12/15 becomes a fraction. Leave the feature off for dates.',
         'Checker findings that remain are inherited and kept on purpose (1-1 kerning, which Arial has too, and a zero-width tone letter, U+A717), or come from using Arial’s own line-spacing values.'],
  lic='SIL Open Font License 1.1, from Arimo (Copyright 2020 The Arimo Project Authors), with no Reserved Font Name. Free to use, bundle and change; not to be sold on its own.',
  sample='Sphinx of black quartz, judge my vow. The quick brown fox jumps over the lazy dog at 09:41 on 15 December 2026, and the invoice for R1 234,56 is due on the 31st. Impossible OS ships with fonts that keep your documents looking the way they were made.',
)

VAN = dict(
  slug='vanadium', name='Vanadium', base='DejaVu Sans', replaces='Verdana', num='23', sym='V', mass='50.942',
  title='Vanadium type specimen',
  search='A type specimen for Vanadium, the Impossible OS look-alike for Verdana built on DejaVu Sans. Compare DejaVu Sans and Vanadium side by side, switch on the new OpenType features, see all nine styles, a size waterfall and every character with the new ones marked. Looks like a periodic-table tile on a foundry specimen sheet.',
  pal=dict(bg='light-dark(#ffffff,#0a1424)', ink='light-dark(#0f1726,#eaf1fb)', soft='light-dark(#eef3fb,#122039)', acc='light-dark(#1a5bc4,#7fb2ff)', tile='#0d2b5c', glow='#f5c842', glow2='#3f86ff'),
  faces=[('Vanadium','f/Vanadium-Regular.woff2','400','normal'),('Vanadium','f/Vanadium-Bold.woff2','700','normal'),
         ('Vanadium','f/Vanadium-Oblique.woff2','400','italic'),('Vanadium','f/Vanadium-BoldOblique.woff2','700','italic'),
         ('Vanadium','f/Vanadium-ExtraLight.woff2','200','normal'),
         ('Vanadium Condensed','f/VanadiumCondensed-Regular.woff2','400','normal'),('Vanadium Condensed','f/VanadiumCondensed-Bold.woff2','700','normal'),
         ('Vanadium Condensed','f/VanadiumCondensed-Oblique.woff2','400','italic'),('Vanadium Condensed','f/VanadiumCondensed-BoldOblique.woff2','700','italic'),
         ('DejaVu Sans','f/DejaVuSans-Regular.woff2','400','normal'),('DejaVu Sans','f/DejaVuSans-Bold.woff2','700','normal'),
         ('DejaVu Sans','f/DejaVuSans-Oblique.woff2','400','italic'),('DejaVu Sans','f/DejaVuSans-BoldOblique.woff2','700','italic'),
         ('DejaVu Sans','f/DejaVuSans-ExtraLight.woff2','200','normal')],
  lede='The Impossible OS look-alike for Verdana: wide, open and made for screens. Every glyph and every bit of DejaVu’s hand hinting is untouched; Vanadium adds features and fills the gaps in DejaVu’s oblique and ExtraLight styles.',
  figs=[('+553','characters in ExtraLight'),('+149 / +207','in Oblique and Bold Oblique'),('9','new OpenType features')],
  sameh='Nothing DejaVu drew has moved',
  samep='DejaVu Sans is drawn in colour and Vanadium on top of it in ink: they agree to the pixel. A script confirmed that every existing glyph, width and hinting instruction is byte-for-byte the same in all nine styles.',
  note='Vanadium is not metric-compatible with Verdana. DejaVu Sans was never drawn to Verdana’s widths, so text that asked for Verdana will look similar but break lines in different places.',
  rows=[
   ('Fractions','Type 1/2 and get ½. Only figures next to a slash change.','<span class=f-frac>1/2 cup, 3/4 tsp, 11/16 in</span>','frac',None),
   ('Superscript','Real superior figures in place of shrunk ones.','area m<span class=f-sups>2</span>, x<span class=f-sups>2</span> + y<span class=f-sups>2</span>, 10<span class=f-sups>−3</span>','sups',None),
   ('Subscript','Chemistry and maths indices.','H<span class=f-subs>2</span>O, CO<span class=f-subs>2</span>, x<span class=f-subs>1</span> … x<span class=f-subs>n</span>','subs',None),
   ('Ordinals','Spanish and Portuguese ordinal letters.','1<span class=f-ordn>a</span> 2<span class=f-ordn>o</span> 3<span class=f-ordn>a</span> edição','ordn',None),
   ('Slashed zero','Tell 0 from O in codes and serial numbers.','<span class=f-zero>Code 0O0-B800-OO10</span>','zero',None),
   ('Clear I and l','Stylistic set 1 gives capital I serifs and l a tail. Off by default.','<span class=f-ss01>Illinois · Il1 · ILL-ADVISED</span>','ss01',None),
   ('New signs','Bitcoin, Azerbaijani manat and the Escape key, in all nine styles.','₿ 0.0021 · ₼ 25 · ⎋ Esc','',None),
   ('Oblique fill-ins','Tifinagh and Ogham slanted from the upright, and the maths sans letters the oblique lacked.','ⴰⴱⴳⴷⴻⴼ ᚁᚂᚃᚄᚅ 𝖠𝖡𝖢𝖽𝖾 𝟣𝟤𝟥','','italic'),
   ('ExtraLight fill-ins','778 glyphs that look the same at any weight: box drawing, shapes, suits, keys and more.','┌─┬─┐ ▲■◆ ♠♥♦♣ ⌘⌥⇧⌫↵ ₿','','extralight'),
  ],
  cmaps={'regular': (cm(D+'DejaVuSans.ttf'), cm(V+'Vanadium-Regular.ttf')),
         'italic': (cm(D+'DejaVuSans-Oblique.ttf'), cm(V+'Vanadium-Oblique.ttf')),
         'extralight': (cm(D+'DejaVuSans-ExtraLight.ttf'), cm(V+'Vanadium-ExtraLight.ttf'))},
  gridstyles=[('regular','Regular','normal',400),('italic','Oblique','italic',400),('extralight','ExtraLight','normal',200)],
  styles=[('Vanadium',400,'normal','Regular'),('Vanadium',700,'normal','Bold'),('Vanadium',400,'italic','Oblique'),('Vanadium',700,'italic','Bold Oblique'),('Vanadium',200,'normal','ExtraLight'),
          ('Vanadium Condensed',400,'normal','Condensed'),('Vanadium Condensed',700,'normal','Condensed Bold'),('Vanadium Condensed',400,'italic','Condensed Oblique'),('Vanadium Condensed',700,'italic','Condensed Bold Oblique')],
  rough=['Not metric-compatible with Verdana: lines and pages will break differently.',
         'The ExtraLight fill-ins are copied from Book, so they look heavier than the thin text around them. Some symbols (● ⇒ ⚀) and all Arabic are still missing there, and ExtraLight has no fraction or superscript features.',
         'The obliques still lack Arabic and N’Ko; slanting a right-to-left script is not good practice.',
         'The few new glyphs are not hinted; DejaVu’s hand hinting covers everything else.',
         'Fontbakery findings that remain all come from DejaVu Sans itself (component structure, line-spacing values, prep table); fixing them would change DejaVu’s glyphs.'],
  lic='Bitstream Vera and Arev licences, from DejaVu Sans 2.37. The names Bitstream, Vera, Arev and Tavmjong Bah stay out of the font names, the notice stays with the fonts, and they can’t be sold on their own.',
  sample='Sphinx of black quartz, judge my vow. The quick brown fox jumps over the lazy dog at 09:41 on 15 December 2026, and the invoice for R1 234,56 is due on the 31st. Impossible OS ships with fonts that keep your documents looking the way they were made.',
)

def build(F, out):
    e = html.escape
    pal = F['pal']; fam = F['name']; base = F['base']
    faces = "\n".join(f'@font-face{{font-family:"{n}";src:url({u}) format("woff2");font-weight:{w};font-style:{s};font-display:swap}}' for n,u,w,s in F['faces'])
    data = {k: {'b': ranges(b), 'n': ranges(n), 'new': ranges(n - b)} for k,(b,n) in F['cmaps'].items()}
    gs = [dict(k=k,l=l,s=s,w=w) for k,l,s,w in F['gridstyles']]
    def rowstyle(st):
        if st == 'italic': return 'font-style:italic'
        if st == 'extralight': return 'font-weight:200'
        return ''
    def rowkey(st):
        if st in (None,''): return gs[0]['k']
        return 'italic' if st=='italic' else st
    rows = "".join(f'''<div class=feat><div class=fl><h3>{e(t)}</h3><p>{e(d)}</p>{f'<code>{tag}</code>' if tag else ''}</div>
<div class=cmp><span class=who>{e(base)}</span><div class="smp base" data-k="{rowkey(st)}" style="font-family:'{base}';{rowstyle(st)}">{h}</div>
<span class=who>{fam}</span><div class="smp new" style="font-family:'{fam}';{rowstyle(st)}">{h}</div></div></div>''' for t,d,h,tag,st in F['rows'])
    figs = "".join(f'<div class=fig><b>{e(a)}</b><span>{e(b)}</span></div>' for a,b in F['figs'])
    if F['styles'] == 'vf':
        stylesec = f'''<div class=vf><div class=ctl><label for=wt>Weight <output id=wo>400</output></label><input id=wt type=range min=400 max=700 step=1 value=400>
<button id=it class=tg aria-pressed=false>Italic</button></div>
<p id=vs class=vsample>Impossible OS keeps your documents in shape</p></div>
<div class=stl>''' + "".join(f'<div class=st><span class=sn>{n}</span><span class=ss style="font-family:Argon;font-weight:{w};font-style:{s}">Hamburgefonstiv 0123</span></div>' for w,s,n in [(400,'normal','Regular'),(400,'italic','Italic'),(500,'normal','Medium'),(500,'italic','Medium Italic'),(600,'normal','SemiBold'),(600,'italic','SemiBold Italic'),(700,'normal','Bold'),(700,'italic','Bold Italic')]) + '</div>'
    else:
        stylesec = '<div class=stl>' + "".join(f'<div class=st><span class=sn>{n}</span><span class=ss style="font-family:\'{f}\';font-weight:{w};font-style:{s}">Hamburgefonstiv 0123</span></div>' for f,w,s,n in F['styles']) + '</div>'
    rough = "".join(f'<li>{e(r)}</li>' for r in F['rough'])
    note = f'<p class=warn>{e(F["note"])}</p>' if F['note'] else ''
    chips = "".join(f'<button class=tg data-g="{g["k"]}" aria-pressed="{"true" if i==0 else "false"}">{e(g["l"])}</button>' for i,g in enumerate(gs))
    sizes = [9,10,11,12,13,14,16,18,24,32,48,72]
    wf = "".join(f'<div class=wr><span class=wz>{s}px</span><span class=wt style="font-size:{s}px">{e(F["sample"])}</span></div>' for s in sizes)
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{F['title']}</title>
<meta name="claude:search" content="{e(F['search'])}">
<style>
{faces}
:root{{color-scheme:light dark;--bg:{pal['bg']};--ink:{pal['ink']};--soft:{pal['soft']};--acc:{pal['acc']};--mute:color-mix(in srgb,var(--ink) 62%,var(--bg));--line:color-mix(in srgb,var(--ink) 14%,var(--bg))}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "{fam}",system-ui,sans-serif;overflow-x:clip}}
pre,.scroll{{overflow-x:auto}}
.band{{padding:clamp(28px,5vw,72px) max(5vw,16px)}}
.wrap{{max-width:1240px;margin:0 auto}}
h1,h2,h3{{line-height:1.05;margin:0 0 .4em;font-weight:700}}
h1{{font-size:clamp(40px,7vw,52px)}}h2{{font-size:clamp(26px,4vw,36px)}}h3{{font-size:18px;margin:0 0 .3em}}
p{{max-width:68ch}}
.hero{{background:{pal['tile']};color:#fff}}
.hgrid{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:clamp(24px,5vw,64px);align-items:center}}
@media(max-width:760px){{.hgrid{{grid-template-columns:minmax(0,1fr)}}}}
.tile{{aspect-ratio:1;max-width:460px;width:100%;border:3px solid {pal['glow']};border-radius:18px;padding:6%;display:grid;grid-template-rows:auto 1fr auto auto;background:radial-gradient(circle at 50% 48%,color-mix(in srgb,{pal['glow2']} 55%,transparent),transparent 62%),{pal['tile']};box-shadow:0 0 60px color-mix(in srgb,{pal['glow2']} 45%,transparent)}}
.tile .n{{font-size:clamp(22px,4vw,34px);color:{pal['glow']}}}
.tile .s{{font-size:clamp(120px,22vw,220px);font-weight:700;line-height:1;align-self:center;justify-self:center;color:{pal['glow']};text-shadow:0 0 28px {pal['glow2']}}}
.tile .nm{{font-size:clamp(22px,4vw,34px);text-align:center}}
.tile .m{{text-align:center;opacity:.75}}
.hero h1{{color:#fff}}.hero p{{color:#e7e3f0;font-size:18px}}
.figs{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:28px}}
@media(max-width:520px){{.figs{{grid-template-columns:minmax(0,1fr)}}}}
.fig b{{display:block;font-size:clamp(26px,4vw,36px);color:{pal['glow']};line-height:1.1}}.fig span{{font-size:14px;color:#d8d3e4}}
nav.scroll{{display:flex;gap:6px;padding:10px max(5vw,16px);border-bottom:1px solid var(--line);white-space:nowrap;background:var(--bg)}}
@media(min-width:900px){{nav.scroll{{position:sticky;top:0;z-index:5}}}}
nav a{{flex:none;color:var(--ink);text-decoration:none;padding:10px 14px;border-radius:999px;font-size:15px}}nav a:hover,nav a:focus-visible{{background:var(--soft)}}
.alt{{background:var(--soft)}}
.lede2{{color:var(--mute)}}
.two{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:20px}}
@media(max-width:760px){{.two{{grid-template-columns:minmax(0,1fr)}}}}
.para{{font-size:17px;line-height:1.5;padding:18px;border:1px solid var(--line);border-radius:12px;background:var(--bg)}}
.para .who,.who{{display:block;font-size:13px;color:var(--mute);margin-bottom:6px}}
.ov{{position:relative;margin-top:20px;padding:18px;border:1px solid var(--line);border-radius:12px;background:var(--bg);font-size:17px;line-height:1.5}}
.ov .l{{grid-area:1/1}}.ovg{{display:grid}}.ov .a{{color:var(--acc)}}.ov .b{{color:var(--ink);opacity:.55}}
.warn{{border-left:4px solid var(--acc);padding:10px 14px;background:var(--bg);margin-top:20px}}
.feat{{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr);gap:24px;padding:22px 0;border-top:1px solid var(--line)}}
@media(max-width:760px){{.feat{{grid-template-columns:minmax(0,1fr);gap:8px}}}}
.fl p{{margin:0;color:var(--mute);font-size:15px}}.fl code{{display:inline-block;margin-top:6px;font-size:13px;padding:2px 8px;border-radius:6px;background:var(--soft)}}
.smp{{font-size:clamp(22px,3.4vw,30px);line-height:1.3;margin-bottom:10px;overflow-wrap:anywhere}}
.base{{color:var(--mute)}}.new{{color:var(--ink)}}
.miss{{display:inline-block;width:.62em;height:.8em;border:1.5px dashed var(--acc);border-radius:3px;vertical-align:-.05em;margin:0 .04em;opacity:.8}}
.new .f-frac{{font-feature-settings:"frac"}}.new .f-sups{{font-feature-settings:"sups"}}.new .f-subs{{font-feature-settings:"subs"}}.new .f-ordn{{font-feature-settings:"ordn"}}.new .f-zero{{font-feature-settings:"zero"}}.new .f-ss01{{font-feature-settings:"ss01"}}.new .f-case{{font-feature-settings:"case"}}
.base .f-frac{{font-feature-settings:"frac"}}.base .f-sups{{font-feature-settings:"sups"}}.base .f-subs{{font-feature-settings:"subs"}}.base .f-ordn{{font-feature-settings:"ordn"}}.base .f-zero{{font-feature-settings:"zero"}}.base .f-ss01{{font-feature-settings:"ss01"}}.base .f-case{{font-feature-settings:"case"}}
.vf .ctl{{display:flex;flex-wrap:wrap;gap:16px;align-items:center}}
input[type=range]{{width:min(420px,100%);height:44px;accent-color:var(--acc)}}
.tg{{min-height:44px;padding:0 18px;border-radius:999px;border:1.5px solid var(--acc);background:transparent;color:var(--ink);font:inherit;font-size:15px;cursor:pointer}}
.tg[aria-pressed=true]{{background:var(--acc);color:var(--bg)}}
button:focus-visible,input:focus-visible,a:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.vsample{{font-family:"{fam}";font-size:clamp(34px,7vw,72px);line-height:1.1;margin:18px 0 24px;max-width:none}}
.stl{{display:grid;gap:0}}.st{{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr);gap:16px;align-items:baseline;padding:12px 0;border-top:1px solid var(--line)}}
@media(max-width:600px){{.st{{grid-template-columns:minmax(0,1fr);gap:2px}}}}
.sn{{font-size:14px;color:var(--mute)}}.ss{{font-size:clamp(24px,4vw,34px)}}
.wr{{display:grid;grid-template-columns:3.5em minmax(0,1fr);gap:12px;align-items:baseline;padding:8px 0;border-top:1px solid var(--line)}}
.wz{{font-size:13px;color:var(--mute)}}.wt{{white-space:nowrap;overflow:hidden;text-overflow:clip;line-height:1.25}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}}
.det{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) minmax(0,1.2fr);gap:16px;align-items:center;padding:16px;border:1px solid var(--line);border-radius:12px;background:var(--bg);margin:12px 0}}
@media(max-width:600px){{.det{{grid-template-columns:repeat(2,minmax(0,1fr))}}.det .info{{grid-column:1/-1}}}}
.dg{{text-align:center}}.dg .g{{font-size:96px;line-height:1.2;height:1.2em;display:block}}.dg .who{{margin:0}}
.dg .none{{font-size:15px;color:var(--mute);height:115px;display:flex;align-items:center;justify-content:center}}
.info b{{font-size:22px}}.info p{{margin:.3em 0 0;color:var(--mute);font-size:15px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:4px}}
.grid button{{height:56px;font-size:26px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);cursor:pointer;padding:0;font-family:"{fam}"}}
.grid button.nw{{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 12%,var(--bg))}}
.cnt{{color:var(--mute);font-size:14px}}
.more{{margin-top:14px}}
ul.r li{{margin:.4em 0;max-width:72ch}}
.foot{{background:{pal['tile']};color:#e7e3f0}}.foot a{{color:{pal['glow']}}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style></head><body>
<header class="band hero"><div class="wrap hgrid">
<div class=tile aria-hidden=true><span class=n>{F['num']}</span><span class=s>{F['sym']}</span><span class=nm>{fam}</span><span class=m>{F['mass']}</span></div>
<div><h1>{fam}</h1><p>{e(F['lede'])}</p><p style="font-size:15px;opacity:.8">Replaces {F['replaces']} · built on {base} · version {F.get('version','1.000')}</p><div class=figs>{figs}</div></div>
</div></header>
<nav class=scroll aria-label=Sections><a href="#same">Side by side</a><a href="#new">What’s new</a><a href="#styles">Styles</a><a href="#sizes">Sizes</a><a href="#chars">Characters</a><a href="#notes">Rough edges and licence</a></nav>
<section id=same class="band alt"><div class=wrap>
<h2>{e(F['sameh'])}</h2><p class=lede2>{e(F['samep'])}</p>
<div class=two><div class=para style="font-family:'{base}'"><span class=who>{base}</span>{e(F['sample'])}</div><div class=para style="font-family:'{fam}'"><span class=who>{fam}</span>{e(F['sample'])}</div></div>
<div class=ov><span class=who>Overlay: {base} in colour, {fam} in ink</span><div class=ovg><div class="l a" style="font-family:'{base}'">{e(F['sample'])}</div><div class="l b" style="font-family:'{fam}'">{e(F['sample'])}</div></div></div>
{note}
</div></section>
<section id=new class=band><div class=wrap>
<h2>What’s new in {fam}</h2><p class=lede2>Each pair sets the same text with the same features turned on. A dashed box marks a character {base} doesn’t have.</p>
{rows}
</div></section>
<section id=styles class="band alt"><div class=wrap><h2>Styles</h2>{stylesec}</div></section>
<section id=sizes class=band><div class=wrap><h2>Sizes</h2><p class=lede2>Screen text from 9 px up, as your browser draws it.</p>{wf}</div></section>
<section id=chars class="band alt"><div class=wrap>
<h2>Every character</h2><p class=lede2>Pick a character to see it in both fonts. Highlighted ones are new in {fam}.</p>
<div class=chips role=group aria-label=Style>{chips}</div>
<div class=chips role=group aria-label=Filter><button class=tg data-f=new aria-pressed=true>New only</button><button class=tg data-f=all aria-pressed=false>All characters</button></div>
<div class=det aria-live=polite><div class=dg><span class=who>{base}</span><span id=gb class=g></span></div><div class=dg><span class=who>{fam}</span><span id=gn class=g></span></div><div class=info><b id=cp></b><p id=ci></p></div></div>
<p id=cnt class=cnt></p><div id=grid class=grid></div><button id=more class="tg more" hidden>Show more</button>
</div></section>
<section id=notes class=band><div class=wrap>
<h2>Rough edges</h2><ul class=r>{rough}</ul>
<h2 style="margin-top:1.2em">Licence</h2><p>{e(F['lic'])}</p>
<p class=lede2>The fonts, docs and build scripts are in the Impossible OS fonts folder under {F['slug']}/, with a zip of the whole family.</p>
</div></section>
<footer class="band foot"><div class=wrap>{fam} {F.get('version','1.000')} · Impossible OS · Modifications © 2026 Rizonetech</div></footer>
<script>
{{
const D={json.dumps(data)}, G={json.dumps(gs)}, FAM={json.dumps(fam)}, BASE={json.dumps(base)};
const parse=s=>{{const o=[];if(!s)return o;for(const p of s.split(',')){{const [a,b]=p.split('-').map(x=>parseInt(x,16));for(let c=a;c<=(b??a);c++)o.push(c)}}return o}};
const S={{}};for(const k in D)S[k]={{b:new Set(parse(D[k].b)),n:parse(D[k].n),nw:new Set(parse(D[k].new))}};
const esc=c=>c.replace(/[&<>"']/g,m=>'&#'+m.charCodeAt(0)+';');
for(const el of document.querySelectorAll('.smp.base')){{const set=S[el.dataset.k].b;const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);const ns=[];while(w.nextNode())ns.push(w.currentNode);
 for(const t of ns){{const cs=[...t.data];if(cs.every(c=>c.trim()===''||set.has(c.codePointAt(0))||c.codePointAt(0)<128))continue;const sp=document.createElement('span');sp.innerHTML=cs.map(c=>{{const p=c.codePointAt(0);return (p<128||c.trim()===''||set.has(p))?esc(c):'<span class=miss title="Not in '+BASE+'"></span>'}}).join('');t.replaceWith(sp)}}}}
const wt=document.getElementById('wt');
if(wt){{const vs=document.getElementById('vs'),wo=document.getElementById('wo'),it=document.getElementById('it');
 const up=()=>{{vs.style.fontVariationSettings='"wght" '+wt.value;vs.style.fontWeight=wt.value;wo.textContent=wt.value}};wt.addEventListener('input',up);up();
 it.addEventListener('click',()=>{{const on=it.getAttribute('aria-pressed')!=='true';it.setAttribute('aria-pressed',on);vs.style.fontStyle=on?'italic':'normal'}})}}
let g=G[0],f='new',shown=0;const grid=document.getElementById('grid'),more=document.getElementById('more'),cnt=document.getElementById('cnt');
const gb=document.getElementById('gb'),gn=document.getElementById('gn'),cp=document.getElementById('cp'),ci=document.getElementById('ci');
const list=()=>f==='new'?S[g.k].n.filter(c=>S[g.k].nw.has(c)):S[g.k].n;
const sty=el=>{{el.style.fontStyle=g.s;el.style.fontWeight=g.w}};
function pick(c){{const s=String.fromCodePoint(c),has=S[g.k].b.has(c);
 gn.textContent=s;sty(gn);gn.style.fontFamily="'"+FAM+"'";
 if(has){{gb.className='g';gb.textContent=s;gb.style.fontFamily="'"+BASE+"'";sty(gb)}}else{{gb.className='none';gb.textContent='Not in '+BASE}}
 cp.textContent='U+'+c.toString(16).toUpperCase().padStart(4,'0');ci.textContent=has?'In both fonts, unchanged':'New in '+FAM}}
function render(reset){{const L=list();if(reset){{grid.innerHTML='';shown=0}}const next=L.slice(shown,shown+600);
 grid.insertAdjacentHTML('beforeend',next.map(c=>'<button data-c="'+c+'" class="'+(S[g.k].nw.has(c)?'nw':'')+'" style="font-style:'+g.s+';font-weight:'+g.w+'" aria-label="U+'+c.toString(16).toUpperCase()+'">'+esc(String.fromCodePoint(c))+'</button>').join(''));
 shown+=next.length;more.hidden=shown>=L.length;cnt.textContent=L.length.toLocaleString()+' characters'+(f==='new'?' new in '+FAM+' ('+g.l+')':' in '+FAM+' '+g.l)+(shown<L.length?', showing '+shown.toLocaleString():'');
 if(reset&&L.length)pick(L[0])}}
grid.addEventListener('click',ev=>{{const b=ev.target.closest('button');if(b)pick(+b.dataset.c)}});
more.addEventListener('click',()=>render(false));
for(const b of document.querySelectorAll('[data-g]'))b.addEventListener('click',()=>{{document.querySelectorAll('[data-g]').forEach(x=>x.setAttribute('aria-pressed',x===b));g=G.find(x=>x.k===b.dataset.g);render(true)}});
for(const b of document.querySelectorAll('[data-f]'))b.addEventListener('click',()=>{{document.querySelectorAll('[data-f]').forEach(x=>x.setAttribute('aria-pressed',x===b));f=b.dataset.f;render(true)}});
render(true);
}}
</script></body></html>'''
    open(out,'w').write(doc)
    print(out, len(doc), {k:len(v[1]-v[0]) for k,v in F['cmaps'].items()})

build(ARGON, '/root/work/spec/argon/index.html')
build(VAN, '/root/work/spec/vanadium/index.html')
