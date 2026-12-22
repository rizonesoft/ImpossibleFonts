"""Build specimen/index.html for Copper. usage: python3 specimen_copper.py <copper-folder>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from specimen_lib import build, cm
R = sys.argv[1]
B = R + '/source/base/'; T = R + '/fonts/ttf/'
TN = "<span style=\"font-feature-settings:'tnum'\">"
faces = []
for fam, pre in (('Copper', 'Copper'), ('Comic Neue', 'ComicNeue')):
    for st, w, s in (('Light', '300', 'normal'), ('LightItalic', '300', 'italic'), ('Regular', '400', 'normal'),
                     ('Italic', '400', 'italic'), ('Bold', '700', 'normal'), ('BoldItalic', '700', 'italic')):
        faces.append((fam, f'f/{pre}-{st}.woff2', w, s))
CU = dict(
  slug='copper', name='Copper', base='Comic Neue', replaces='Comic Sans MS', num='29', sym='Cu', mass='63.546',
  title='Copper type specimen',
  search='A type specimen for Copper, the Impossible OS stand-in for Comic Sans MS built on Comic Neue. Compare Comic Neue and Copper side by side, see the new fractions, tabular figures and symbols, the six styles, a size waterfall and every character with the new ones marked. Looks like a periodic-table tile on a foundry specimen sheet.',
  pal=dict(bg='light-dark(#fff8f3,#150c08)', ink='light-dark(#24130b,#f8e9df)', soft='light-dark(#f8e6da,#24140c)', acc='light-dark(#a2491b,#f09a62)', tile='#2a140a', glow='#f09a62', glow2='#b8562a'),
  faces=faces,
  lede='The Impossible OS stand-in for Comic Sans MS: friendly, hand-lettered and easy to read. Comic Neue’s letters, with 586 to 592 of 598 shared advances matching Comic Sans MS in four direct styles, with complete Latin, Venda, real fractions, tabular figures and 57 new symbols drawn in the same pen.',
  figs=[('98.3 %','of shared characters match in Regular'),('+326','characters in every upright style'),('6','styles, from Light to Bold Italic')],
  sameh='Same letters, Comic Sans MS’s spacing',
  samep='Comic Neue is drawn in colour and Copper on top of it in ink. Copper scales Comic Neue up by 12 % and adjusts the spacing. The four directly compared styles match Comic Sans MS on all measured line fields.',
  note='G and a few other letters (ß ÿ ł ţ, and C and P in two italics) keep Comic Neue’s width, because Comic Sans MS’s would make them collide. Greek and Cyrillic come from Playpen Sans. No native reader has reviewed the Greek and Cyrillic letters.',
  rows=[
   ('Fractions','Type 1/2 and get ½, with a tight slash and even figures. Only figures next to a slash change.','<span class=f-frac>1/2 cup, 3/4 tsp, 15/16 in, 2026</span>','frac',None),
   ('Tabular figures','Comic Neue had them but nothing could switch them on.',TN+'1 111,11<br>4 704,08</span>','tnum',None),
   ('Superscript','Superior figures for units and powers.','area m<span class=f-sups>2</span>, x<span class=f-sups>2</span> + y<span class=f-sups>3</span>','sups',None),
   ('Subscript','Real subscript figures, and ₀–₉ as characters.','H<span class=f-subs>2</span>O, CO₂, x₁ … x₉','subs',None),
   ('Venda','Circumflex below for Tshivenḓa, an official South African language.','Tshivenḓa: Ṱhohoyanḓou, ṋama, ḽa','',None),
   ('Complete Latin Extended-A','Every letter of the block, so Maltese, Latvian, Lithuanian, Sámi and Welsh work.','Ħamrun · Ķegums · Įvadas · Ŋ ŋ ĸ Ŧ ŧ · Ŵ ŵ Ŷ ŷ','',None),
   ('Greek and Cyrillic','Fitted from Playpen Sans to Copper’s pen and Comic Sans MS’s advances.','Καλημέρα κόσμε · Съешь ещё булок · Привіт','',None),
   ('New symbols','Drawn with Comic Neue’s own stroke and round ends.','† ‡ ‰ № ℅ ℠ ∞ √ ∑ ≈ ≠ ≤ ≥ ● ♪','',None),
   ('Italic fixed','Comic Neue’s italic ¾ showed a 1 instead of a 3.','¾ · ⅜ ⅝ ⅞','','italic'),
  ],
  cmaps={'regular': (cm(B+'ComicNeue-Regular.ttf'), cm(T+'Copper-Regular.ttf')),
         'italic': (cm(B+'ComicNeue-Italic.ttf'), cm(T+'Copper-Italic.ttf'))},
  gridstyles=[('regular','Regular','normal',400),('italic','Italic','italic',400)],
  styles=[('Copper',300,'normal','Light'),('Copper',300,'italic','Light Italic'),('Copper',400,'normal','Regular'),
          ('Copper',400,'italic','Italic'),('Copper',700,'normal','Bold'),('Copper',700,'italic','Bold Italic')],
  rough=['G (and Ĝ Ğ Ġ Ģ) keeps Comic Neue’s width in every style, and a few letters such as ß ÿ ł ţ in some; 6 to 12 of the 598 shared advances differ per directly compared style.',
         'No native reader has reviewed the Greek and Cyrillic letters.',
         'Kerned text can differ by a few units from Comic Sans MS, whose kerning is its own.',
         'In older Windows (GDI) apps, Comic Sans MS’s line values clip the very top of Ǻ Ǽ Ǿ and the lowest descenders.',
         'Light and Light Italic have no Comic Sans MS counterpart. Switching to Light can change line breaks.',
         'The name Copper is also used by a copperplate script from the Classic Font Company and a personal-use free font.'],
  lic='SIL Open Font License 1.1, from Comic Neue by Craig Rozynski and Playpen Sans by TypeTogether (no Reserved Font Names). Free to bundle, embed in documents and serve on the web.',
  sample='Sphinx of black quartz, judge my vow. The quick brown fox jumps over the lazy dog at 09:41 on 15 December 2026, and the invoice for R1 234,56 is due on the 31st. Impossible OS ships with fonts that keep your documents looking the way they were made.',
)
build(CU, R + '/specimen/index.html')
