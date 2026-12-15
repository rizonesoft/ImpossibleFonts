#!/usr/bin/env python3
"""Generate specimen pages for Selenium UI and Indium. Usage: gen.py"""
import json, unicodedata, html
from fontTools.ttLib import TTFont

BLOCKS = [(0x20,0x7F,'Basic Latin'),(0xA0,0xFF,'Latin-1'),(0x100,0x17F,'Latin Extended-A'),
 (0x180,0x24F,'Latin Extended-B'),(0x250,0x2AF,'IPA'),(0x2B0,0x2FF,'Modifier letters'),
 (0x300,0x36F,'Combining marks'),(0x370,0x3FF,'Greek'),(0x400,0x52F,'Cyrillic'),
 (0x1D00,0x1DFF,'Phonetic extensions'),(0x1E00,0x1EFF,'Latin Extended Additional'),(0x1F00,0x1FFF,'Greek Extended'),
 (0x2000,0x206F,'Punctuation'),(0x2070,0x209F,'Superscripts and subscripts'),(0x20A0,0x20CF,'Currency'),
 (0x2100,0x218F,'Letterlike and number forms'),(0x2190,0x21FF,'Arrows'),(0x2200,0x22FF,'Maths'),
 (0x2300,0x23FF,'Technical'),(0x2460,0x24FF,'Enclosed'),(0x2500,0x25FF,'Box drawing and shapes'),
 (0x2600,0x27BF,'Symbols and dingbats'),(0x27C0,0x2BFF,'More arrows and symbols')]

def chars(path):
    cm = TTFont(path).getBestCmap()
    groups = {}
    for u in sorted(cm):
        if 0xE000 <= u <= 0xF8FF or u > 0xFFFF and u < 0x1F000: continue
        cat = unicodedata.category(chr(u))
        if cat in ('Cc','Cf','Zs','Zl','Zp','Co','Cn'): continue
        name = next((b[2] for b in BLOCKS if b[0] <= u <= b[1]), 'Other')
        nm = unicodedata.name(chr(u), 'U+%04X' % u).lower()
        groups.setdefault(name, []).append([u, nm, cat.startswith('M')])
    order = [b[2] for b in BLOCKS] + ['Other']
    return [[g, groups[g]] for g in order if g in groups], sum(len(v) for v in groups.values())

FAM = {
 'selenium': dict(
  title='Selenium UI specimen', name='Selenium UI', version='1.000',
  search='Type specimen for Selenium UI, the Impossible OS system interface font, built from Selawik as a Segoe UI stand-in. Shows a sample dialog, a type tester, the fixes in this release next to the earlier build, weights, sizes, features and the full character set.',
  role='The system font for Impossible OS menus, title bars, buttons and dialogs. It stands in for Segoe UI.',
  base='Selawik', basenote='Selawik by Microsoft (Aaron Bell), SIL Open Font License 1.1. Selawik is a Reserved Font Name, so the name is not used.',
  faces=[('New','fonts/SeleniumUI-Variable.woff2','300 700','normal'),('New','fonts/SeleniumUI-VariableItalic.woff2','300 700','italic'),
         ('Old','fonts/old-0100.woff2','300 700','normal'),('Old','fonts/old-0100-Italic.woff2','300 700','italic'),
         ('Base','fonts/base-400.woff2','400','normal'),('Base','fonts/base-700.woff2','700','normal')],
  wmin=300, wmax=700,
  weights=[(300,'Light'),(350,'Semilight'),(400,'Regular'),(600,'Semibold'),(700,'Bold')],
  tester='Settings  ·  Wi‑Fi and Bluetooth  ·  Save changes?  Ąžuolas, Łódź, Ţară',
  beforeLabel='0.100',
  fixes=[
   dict(t='Ą ą Ų ų no longer swallow the next letter', d='Selawik marked these four as combining marks, so they got no width and the next letter printed on top.', txt='Ąžuolas  ąžuolas  Ųgi  ųžė', b='Old', size=56),
   dict(t='Quotes stay apart in Semilight and every in-between weight', d='Light drew the two marks of “ and ” in the opposite order, so blended weights slid them together.', txt='“Restart now?”', b='Old', size=64, w=350),
   dict(t='Kerning can no longer make letters touch', d='Every kerned pair keeps a minimum gap in every weight. 0.100 had Qj, [j and f\\ colliding.', txt='Qj [j] {j} f\\ TT', b='Old', size=64),
   dict(t='Italics have a single-storey a', d='The slanted styles now use a cursive a and æ. Icons such as arrows and check marks stay upright.', txt='Save as… data æ → ✓', b='Old', size=56, it=True),
   dict(t='12 more characters, including the non-breaking hyphen', d='“Wi‑Fi” used to show an empty box. Also № ◦ ✔ ✘, figure dash and others.', txt='Wi‑Fi  № 5  ◦ ✔ ✘  ‒ ―', b='Old', size=56),
   dict(t='ª and º keep a gap above their line in Bold', d='In 0.100 Bold the letter touched its underline.', txt='1ª 2º Nº', b='Old', size=72, w=700),
  ],
  textfixes=['Windows no longer clips the bottom of Ģ Ķ Ļ Ņ Ŗ Ș Ț J Ŋ: the font now uses one set of vertical metrics for every system (line height 1.32 em, close to Segoe UI).',
             'The missing-character box is drawn, so a character the font lacks is visible instead of blank.',
             'Font tables cleaned up: style grouping (STAT), italic flags and names in the variable fonts, old Mac names dropped.'],
  feats=[('tnum','Tabular figures (on by default)','1111 / 8888 / 2026',True),('pnum','Proportional figures','1111 / 8888 / 2026',False),
         ('sups','Superscripts','x2 m3 10th',False),('subs','Subscripts','H2O CO2',False),('frac','Fractions','1/2 3/4 7/16',False),
         ('ordn','Ordinals','1a 2o No',False),('zero','Slashed zero','0 O 100',False),('case','Case punctuation','(HELLO) [A-B] @HOME',False)],
  rough=['The italics are slanted uprights apart from a and æ.','Kerning is generated and collision-checked, not tuned pair by pair.',
         'Latin only, and no capital ẞ. Use Indium for Greek, Cyrillic and Vietnamese.','Not metric-compatible with Segoe UI: text reflows slightly.'],
  files='10 static fonts (Light, Semilight, Regular, Semibold, Bold, each with italic), 2 variable fonts (weight 300 to 700), 12 web fonts.',
  hero='dialog', chars='/mnt/project-files/impossible-fonts/selenium-ui/fonts/ttf/SeleniumUI-Regular.ttf'),
 'indium': dict(
  title='Indium specimen', name='Indium', version='1.000',
  search='Type specimen for Indium, the Impossible OS content font built from Inter 4.1 with clearer I, l and digits by default. Compares Inter and Indium side by side, with a type tester, the improvements, weights from Thin to Black, sizes, OpenType features and the full character set.',
  role='The content font for Impossible OS: forms, tables, data, file names and text in Latin, Greek and Cyrillic.',
  base='Inter', basenote='Inter 4.1 by Rasmus Andersson and the Inter Project Authors, SIL Open Font License 1.1. The Inter trademark name is not used in Indium’s names.',
  faces=[('New','fonts/IndiumVariable.woff2','100 900','normal'),('New','fonts/IndiumVariable-Italic.woff2','100 900','italic'),
         ('Base','fonts/InterVariable.woff2','100 900','normal'),('Base','fonts/InterVariable-Italic.woff2','100 900','italic')],
  wmin=100, wmax=900,
  weights=[(100,'Thin'),(200,'ExtraLight'),(300,'Light'),(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold'),(800,'ExtraBold'),(900,'Black')],
  tester='Illegal file: ill1Il.cfg  ·  IP 10.36.149.81  ·  Ölçü 3,69 kg  ·  Ψυχή  ·  Привіт',
  beforeLabel='Inter',
  fixes=[
   dict(t='Capital I, lower-case l and 1 look different by default', d='Inter has these shapes as options few apps turn on. Indium makes them what you get when you type.', txt='Illegal  l1I|  Ill', b='Base', size=72),
   dict(t='Open 3, 4, 6 and 9 by default', d='Flat-top 3 and open 4, 6 and 9 stay apart at small sizes, in superscripts, subscripts and circled numbers too.', txt='3469  8.36 kg  ³⁶ ③④⑥⑨', b='Base', size=56),
   dict(t='Ready-made fractions match the digits', d='With Inter’s open-digits option on, ¾ and ⅜ still kept the old 3 and 4. In Indium they match.', txt='3 4  ¾ ⅜ ⅔ ⅘', b='Base', bf="'ss01'", size=64),
   dict(t='Kerning for the serifed capital I', d='Several accented serifed Is had no kerning in Inter, so marks could touch. Here Inter has the same I turned on.', txt='ĩĪ ÏD ȈT Ḯo', b='Base', bf="'cv08'", size=72),
   dict(t='Small text stays readable', d='At 12 to 14 px the clearer shapes matter most: paths, addresses and codes.', txt='C:\\Il1\\all_files\\l0g1n.cfg  192.168.1.11  ID I1l-0O9', b='Base', size=14),
  ],
  textfixes=['Windows no longer clips tall or deep characters such as Ấ Ẫ Ǘ Å and the circled numbers: the clipping box now covers every glyph, and line spacing is unchanged.',
             'Features that used to turn the new shapes on now give Inter’s originals back (cv05, cv08, ss01, cv02 to cv04, cv09), with honest names.',
             'Static fonts gained a style table (STAT) for grouping; the variable fonts keep thin lines from dropping out at small sizes.'],
  feats=[('cv08','Plain capital I (original)','Ill Island',False),('cv05','Plain lower-case l (original)','all ill',False),
         ('ss01','Closed digits (original)','3469',False),('cv01','Alternate one','1 11 2026',False),('cv11','Single-storey a','data',False),
         ('ss02','Disambiguation','Il1 0O',False),('zero','Slashed zero','0 O 100',False),('tnum','Tabular figures','1111 / 8888',False),
         ('frac','Fractions','1/2 3/4 7/16',False),('sups','Superscripts','x2 m3',False),('case','Case punctuation','(HELLO) [A-B] @HOME',False),
         ('ss03','Round quotes and commas','“Hi,” she said.',False),('ss05','Circled','1 2 3 a b',False),('cv10','G with spur','Gag',False),
         ('cv12','Compact f','off fix',False),('cv13','Compact t','tilt',False)],
  rough=['Typed I is wider than Inter’s (it has serifs), so text set in Inter reflows slightly.','Greek capital Iota stays plain, as Inter draws it; Roman numerals and Ĳ keep the plain I.',
         'No outline was redrawn: these are Inter’s own shapes, chosen and fixed up.','Inherited from Inter: a few validator notes on underline thickness and rare case pairs.'],
  files='18 Indium and 18 Indium Display static fonts (Thin to Black, each with italic), 2 variable fonts (weight 100 to 900, optical size 14 to 32), 38 web fonts.',
  hero='compare', chars='/mnt/project-files/impossible-fonts/indium/fonts/ttf/Indium-Regular.ttf'),
}

TPL = open('/home/user/spec/template.html').read()
for key, c in FAM.items():
    groups, n = chars(c['chars'])
    c['glyphs'] = groups; c['nchars'] = n
    faces = '\n'.join("@font-face{font-family:%s;src:url(%s) format('woff2');font-weight:%s;font-style:%s;font-display:swap}" % (f'"{a}"', b, w, s) for a, b, w, s in c['faces'])
    data = {k: v for k, v in c.items() if k not in ('faces', 'chars', 'search', 'title')}
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    out = (TPL.replace('%%TITLE%%', html.escape(c['title'])).replace('%%SEARCH%%', html.escape(c['search']))
              .replace('%%FACES%%', faces).replace('%%DATA%%', js))
    open(f'/home/user/spec/{key}/index.html', 'w').write(out)
    print(key, n, 'chars', len(out), 'bytes')
