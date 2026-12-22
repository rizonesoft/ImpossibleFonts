"""Build specimen/index.html for Cesium. usage: python3 specimen_cesium.py <cesium-folder>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from specimen_lib import build, cm
R = sys.argv[1]
B = R + '/source/base/'; T = R + '/fonts/ttf/'
DL = "<span style=\"font-feature-settings:'dlig'\">"
BASE = 'TeX Gyre Adventor'
CES = dict(
  slug='cesium', name='Cesium', base=BASE, replaces='Century Gothic', num='55', sym='Cs', mass='132.91', version='2.002',
  title='Cesium type specimen',
  search='A type specimen for Cesium 2.002, the Impossible OS stand-in for Century Gothic built on TeX Gyre Adventor. Compare TeX Gyre Adventor and Cesium side by side, see the new Cyrillic and OpenType features, the four styles, a size waterfall and every character with the new ones marked. Looks like a periodic-table tile on a foundry specimen sheet.',
  pal=dict(bg='light-dark(#fffdf6,#141005)', ink='light-dark(#1b1608,#f6f0de)', soft='light-dark(#f7f0dc,#221b0b)', acc='light-dark(#8a5a00,#f2c14e)', tile='#241a05', glow='#f2c14e', glow2='#c97a12'),
  faces=[('Cesium','f/Cesium-Regular.woff2','400','normal'),('Cesium','f/Cesium-Italic.woff2','400','italic'),
         ('Cesium','f/Cesium-Bold.woff2','700','normal'),('Cesium','f/Cesium-BoldItalic.woff2','700','italic'),
         (BASE,'f/texgyreadventor-regular.otf','400','normal'),(BASE,'f/texgyreadventor-italic.otf','400','italic'),
         (BASE,'f/texgyreadventor-bold.otf','700','normal'),(BASE,'f/texgyreadventor-bolditalic.otf','700','italic')],
  lede='The Impossible OS stand-in for Century Gothic: round, geometric and wide open. Same letters as TeX Gyre Adventor, with 644 to 650 of 652 shared advances matching Century Gothic per style, with a new Cyrillic alphabet drawn in its style, modern Greek accents, Venda letters, box drawing, and fraction and figure features Adventor never had.',
  figs=[('98.8 to 99.7 %','of the characters it shares with Century Gothic at the same width'),('+240','characters in every style, 94 of them Cyrillic'),('6','new OpenType features; ligatures made optional')],
  sameh='Same letters, Century Gothic’s spacing',
  samep='TeX Gyre Adventor is drawn in colour and Cesium on top of it in ink. The outlines are the same; only the space around them changed, and lines sit much further apart, as Century Gothic’s do. Adventor’s default ligatures are optional in Cesium, as Century Gothic has none.',
  note='Two to eight characters per style keep Adventor’s width because Century Gothic’s would make them collide: ſ, ℓ and a few Greek letters (Ξ Σ α χ ΐ ϊ). Century Gothic has no kerning; Cesium keeps Adventor’s, so kerned text is a touch tighter.',
  rows=[
   ('Fractions','Type 1/2 and get ½. Only figures next to a slash change, so it can be on for a whole paragraph.','<span class=f-frac>1/2 cup, 3/4 tsp, 15/16 in</span>','frac',None),
   ('Superscript','Superior figures for units and powers.','area m<span class=f-sups>2</span>, x<span class=f-sups>2</span> + y<span class=f-sups>3</span>','sups',None),
   ('Subscript','Real subscript figures, and ₀–₉ as characters.','H<span class=f-subs>2</span>O, CO₂, x₁ … x₉','subs',None),
   ('Ordinals and numero','Spanish and Portuguese ordinals, and No. becomes №.','1<span class=f-ordn>a</span> 2<span class=f-ordn>o</span> · <span class=f-ordn>No.</span> 42','ordn',None),
   ('Ligatures only when asked','Adventor joins fi and fl by default; Cesium keeps them in discretionary ligatures, so line lengths match Century Gothic.','office, fluffy, affirm, waffle','dlig',None),
   ('Venda','Circumflex below for Tshivenḓa, an official South African language.','Tshivenḓa: Ṱhohoyanḓou, ṋama, ḽa','',None),
   ('Cyrillic','94 new letters for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian, drawn from Adventor’s own shapes at Century Gothic’s widths.','Съешь же ещё этих мягких булок. Ґанок, їжак, Ђорђе, љубав','',None),
   ('Modern Greek','Accented Greek letters with tonos and dialytika.','Καλημέρα, πώς είσαι; Ελληνικά','',None),
   ('Box drawing and DOS symbols','The double-line box set, half blocks and ☺ ♫ from the Windows character set.','╔═══╗ ║ ▀▄ ║ ╚═══╝ ☺ ♫ ► ⌂','',None),
   ('Any accent on any letter','Combining accents with anchors, and dotless i and j under them.','x̂ ŝ ǹ ḿ ȷ̂ ǰ ŗ ṃ q̃','mark',None),
  ],
  cmaps={'regular': (cm(B+'texgyreadventor-regular.otf'), cm(T+'Cesium-Regular.ttf')),
         'italic': (cm(B+'texgyreadventor-italic.otf'), cm(T+'Cesium-Italic.ttf'))},
  gridstyles=[('regular','Regular','normal',400),('italic','Italic','italic',400)],
  styles=[('Cesium',400,'normal','Regular'),('Cesium',400,'italic','Italic'),('Cesium',700,'normal','Bold'),('Cesium',700,'italic','Bold Italic')],
  rough=['The Cyrillic is new and not yet reviewed by a native reader: no Bulgarian or Serbian local forms, no Cyrillic small caps, and the italic is an oblique like Adventor’s.',
         'A few characters per style keep Adventor’s width (ſ, ℓ and some Greek); the rest of the 652 it shares with Century Gothic match exactly.',
         'Kerned text (browsers, LibreOffice) is a touch tighter than Century Gothic, which has no kerning; apps that don’t kern match its line lengths exactly.',
         'In older Windows (GDI) apps, Century Gothic’s line values can clip Å, Ǻ, Ů and stacked Vietnamese capitals, and in Bold the bottom of brackets.',
         'Box drawing and symbols stay upright in the italics.',
         'Bold is URW’s Demi weight, a little lighter than Century Gothic Bold.',
         'The name Cesium is also used by a commercial display face from Hoefler&Co.'],
  lic='GUST Font License (the LaTeX Project Public License 1.3c), from TeX Gyre Adventor by the GUST e-foundry. Free to use, embed in documents and web pages, change and pass on; a changed version must carry a new name and say what changed, which Cesium does. The unmodified Adventor files are included.',
  sample='Sphinx of black quartz, judge my vow. The quick brown fox jumps over the lazy dog at 09:41 on 15 December 2026, and the invoice for R1 234,56 is due on the 31st. Impossible OS ships with fonts that keep your documents looking the way they were made.',
)
build(CES, R + '/specimen/index.html')
