"""Specimen page settings for Boron, Cerium and Silicon, read by make_specimen.py:
python3 make_specimen.py boron|cerium|silicon FONT_TTF OUT_DIR specimen_config.py"""

TG_FACES = [('Regular', 400, 'normal'), ('Italic', 400, 'italic'), ('Bold', 700, 'normal'), ('BoldItalic', 700, 'italic')]


def tg_files(stem):
    return {s: f'{stem}-{s.lower()}.otf' for s, w, st in TG_FACES}


def tg_improvements(base, donor, repl, widths_sample, widths_note):
    return [
        (f'{repl}’s widths', '', widths_sample, widths_note, ''),
        ('Modern Greek with accents', '', 'Καλημέρα, Άγιος Όρος — άέήίόύώ ϊϋΐΰ ΎΏ',
         f'{base} had the Greek letters but no accented ones, so these fell back to another font. The accents are its own, placed by rule.', ''),
        ('Cyrillic for six languages', '', 'Съешь же ещё этих мягких булок. Щастям б’єш жук їх глицю. Љубазни фењерџија',
         f'{base} has no Cyrillic. These 96 letters come from {donor}, the later URW++ release of the same design, at {repl}’s widths. No native reader has reviewed the Cyrillic letters.', ''),
        ('Superscripts, subscripts and fractions', '', 'H₂O and CO₂, x⁴ + y⁵ = zⁿ, ⅓ cup, ⅝ inch, ℅ the office',
         f'Built from {base}’s own figures, so they match its weight and style.', ''),
        ('Box drawing and DOS-era symbols', '', '┌─┬─┐ ╔═╦═╗ ░▒▓█ ▲►▼◄ ♠♣♥♦ ☺☻☼ ♀♂ ♫ ⌂',
         f'{repl} has the Windows WGL4 set of box lines, blocks and symbols; {base} had none. They are drawn new as simple shapes, with box lines running to the line limits so they join from line to line.', ''),
        ('Small caps and figures, kept', 'smcp,onum', 'The Report of the UNESCO Board, 1984: 3,570 people',
         f'{base}’s small caps, old-style and tabular figures, fractions and slashed zero keep working.', ''),
    ]


TG_FEATS = ['smcp', 'c2sc', 'onum', 'lnum', 'pnum', 'tnum', 'frac', 'zero', 'liga', 'dlig', 'salt']

C = {
 'boron': dict(name='Boron', base='TeX Gyre Bonum', repl='Bookman Old Style', title='Boron type specimen',
   folder='boron', lic='GUST Font License (LPPL 1.3c)',
   bg='#f4efe6', bgd='#1b1712', ink='#201a13', inkd='#f1e9dc', soft='#e7dfd0', softd='#2a231b', acc='#8a4b1c', accd='#e3a26a',
   scheme='light dark', vf=False, wmin=400, wmax=700, faces=TG_FACES, basefiles=tg_files('texgyrebonum'),
   lede='A sturdy, wide old-style serif with a large x-height, for headings, notices, posters, school documents and friendly letters. Across four styles, 646 to 649 of 652 shared advances match Bookman Old Style per style. Built on TeX Gyre Bonum, with modern Greek accents, superscripts, fractions, Cyrillic and the Windows box drawing set added.',
   facts=[('649', 'of 652 shared characters with Bookman Old Style’s width in Regular (646 to 649 per style)'),
          ('0', 'mark placement differences after respacing'),
          ('281', 'new glyphs per style: 204 characters and 77 box drawing and symbols'),
          ('1,332', 'characters: Latin, Vietnamese, modern Greek, Cyrillic, box drawing')],
   improvements=tg_improvements('TeX Gyre Bonum', 'URW Bookman', 'Bookman Old Style', '№ 5, ↑ ↓, ≈ ∞, ± ÷ ≠ ≤ ≥, Π, ħ, a · b ◦ c',
     'Letters and figures already had Bookman Old Style’s widths. Arrows, math signs, Greek, № and a few rare letters did not, so lines with them ran to a different length. Wide symbols were scaled down to fit.'),
   rough=['A few Greek and rare letters keep Bonum’s own width, because Bookman Old Style’s would make them run into their neighbours: Γ γ µ in Regular, and up to six letters in the other styles.',
          'Some tall stacked capitals (Ǻ, Ẩ Ể Ổ) and comma-below letters reach past Bookman Old Style’s line limits and can be clipped in older Windows apps. Browsers, macOS and Linux do not clip.',
          'Bulgarian, Serbian and Macedonian show the Russian shapes. The Greek accents were placed by rule and have not been reviewed by a native reader.',
          'The box drawing and symbol glyphs are plain geometric shapes, not drawn in Bonum’s own hand.',
          'Hinting is ttfautohint’s, not hand-tuned.'],
   cmpnote='Type anything and switch features on. The widths underneath differ on purpose: Boron takes Bookman Old Style’s widths, Bonum keeps its own.',
   compat='The hhea and typographic fields agree with Bookman Old Style. Windows limits differ in two styles.',
   featlist=TG_FEATS,
   sample='Hamburgefonstiv — “Notice to parents” (1984) about the school fete. 0123456789',
   big='Aa', bigsc='Rr', bigsmall='Small capitals 1984'),
 'cerium': dict(name='Cerium', base='TeX Gyre Schola', repl='Century Schoolbook', title='Cerium type specimen',
   folder='cerium', lic='GUST Font License (LPPL 1.3c)',
   bg='#eef2ee', bgd='#121815', ink='#151b17', inkd='#e6eee8', soft='#dde5de', softd='#1d2620', acc='#2c6a4a', accd='#8fd0ad',
   scheme='light dark', vf=False, wmin=400, wmax=700, faces=TG_FACES, basefiles=tg_files('texgyreschola'),
   lede='A clear, sturdy text serif with generous proportions, made for easy reading: schoolbooks, children’s books, forms and signs. Across four styles, 636 to 648 of 652 shared advances match Century Schoolbook per style. Built on TeX Gyre Schola, with modern Greek accents, superscripts, fractions, Cyrillic and the Windows box drawing set added.',
   facts=[('648', 'of 652 shared characters with Century Schoolbook’s width in Regular (636 to 648 per style)'),
          ('0', 'mark placement differences after respacing'),
          ('281', 'new glyphs per style: 204 characters and 77 box drawing and symbols'),
          ('1,332', 'characters: Latin, Vietnamese, modern Greek, Cyrillic, box drawing')],
   improvements=tg_improvements('TeX Gyre Schola', 'C059', 'Century Schoolbook', '№ 5, ↑ ↓, ± ÷ ≠ ≤ ≥ ≈, ω π λ ρ φ ε, ħ ♪',
     'Letters and figures already had Century Schoolbook’s widths. Arrows, math signs, many Greek letters and № did not, so lines with them ran to a different length. Wide symbols were scaled down to fit.'),
   rough=['Some Greek letters keep Schola’s own width, because Century Schoolbook’s would make them run into their neighbours: α ά ξ τ in Regular, and more in the italics (up to 16 in Bold Italic).',
          '¡ ¿, comma-below and cedilla letters, ą ę and some tall stacked capitals reach past Century Schoolbook’s line limits and can be clipped in older Windows apps. Browsers, macOS and Linux do not clip.',
          'Bulgarian, Serbian and Macedonian show the Russian shapes. The Greek accents were placed by rule and have not been reviewed by a native reader.',
          'The box drawing and symbol glyphs are plain geometric shapes, not drawn in Schola’s own hand.',
          'Hinting is ttfautohint’s, not hand-tuned.'],
   cmpnote='Type anything and switch features on. The widths underneath differ on purpose: Cerium takes Century Schoolbook’s widths, Schola keeps its own.',
   compat='Cerium follows Century Schoolbook’s line spacing and keeps the original kerning gaps.',
   featlist=TG_FEATS,
   sample='Hamburgefonstiv — “A Book of Sums” (1984) for the third grade. 0123456789',
   big='Aa', bigsc='Gg', bigsmall='Small capitals 1984'),
}

C['silicon'] = dict(name='Silicon', base='Source Serif 4', repl='Sitka', title='Silicon type specimen', kind='serif',
   folder='silicon', lic='SIL Open Font License 1.1',
   bg='#f3f4f8', bgd='#111521', ink='#141826', inkd='#e7e9f2', soft='#e2e5ef', softd='#1c2132', acc='#3b4fc4', accd='#9fb0ff',
   scheme='light dark', vf=True, wmin=200, wmax=900, faces=[], basefiles={},
   vffiles=[('Silicon', 'Silicon-VF.woff2', 'Silicon-Italic-VF.woff2'),
            ('Source Serif 4', 'SourceSerif4-Roman-Variable.ttf', 'SourceSerif4-Italic-Variable.ttf')],
   weights=[(200, 'ExtraLight'), (300, 'Light'), (400, 'Regular'), (500, 'Medium'), (600, 'Semibold'), (700, 'Bold'), (800, 'ExtraBold'), (900, 'Black')],
   opsz=(8, 60, 11),
   opsz_rows=[('Silicon Small', 8, 16), ('Silicon Text', 11, 20), ('Silicon Subheading', 16.739, 26), ('Silicon Heading', 21.043, 32),
              ('Silicon Display', 24.63, 38), ('Silicon Banner', 27.5, 44)],
   lede='A sturdy, open reading serif for e-books, long documents, reports and screen reading. Each of Sitka’s six optical sizes has a corresponding Silicon family. The line metrics and advances differ. Built on Source Serif 4, with its outlines, widths and kerning kept.',
   facts=[('6', 'optical sizes from Small to Banner'),
          ('6', 'optical size families, Small to Banner, in 6 styles each'),
          ('19', 'characters Sitka has that Source Serif 4 lacked'),
          ('937', 'characters: Latin, Vietnamese, Cyrillic, modern Greek')],
   improvements=[
     ('Silicon’s line spacing', '', 'Read these lines side by side. The line height changes how many lines fit on a page. The original letter widths still determine where the words wrap.',
      'Both paragraphs use the font’s own line spacing. Widths stay Source Serif 4’s, not Sitka’s: matching those would have spoiled the spacing, so text set in Sitka rewraps.', 'line-height:normal;font-size:20px'),
     ('Characters Sitka has', '', 'Ĳ ĳ Ŧ ŧ ‽ · Ǻ ǻ Ǽ ǽ Ǿ ǿ Ĭ ĭ · x⁺ x⁻ x⁼ · y₊ y₋ y₌',
      'Built from Source Serif 4’s own parts in the variable fonts, so they follow the weight and optical size. Some browsers build Ǻ or Ĭ from a letter and an accent when the font lacks it; Windows apps often do not.', ''),
     ('Sitka’s optical sizes', '', 'Small print stays open and sturdy; headings get finer detail and tighter spacing.',
      'Set the optical size slider above, or see the six static families in the Styles section. Browsers pick the optical size from the font size by themselves.', 'font-size:22px'),
     ('Small caps and figures, kept', 'smcp,onum', 'The Report of the UNESCO Board, 1984: 3,570 people',
      'Everything Source Serif 4 had is kept: small caps, old-style, lining and tabular figures, fractions, superiors, inferiors and ordinals.', ''),
   ],
   rough=['Widths are Source Serif 4’s, not Sitka’s. In plain prose Silicon runs about 1 to 3% shorter than Sitka Small, 2 to 4% longer than Sitka Text and up to 15% longer than Sitka Banner, so text set in Sitka rewraps.',
          'Silicon Small is drawn for 8 pt, Source Serif 4’s smallest optical size; Sitka Small is drawn for 6 pt.',
          'The circled and dingbat numbers Sitka has (① to ⑳, ⓫ to ⓴, ❶ to ❿) are not included and fall back to another font.',
          'The new superscript and subscript signs are scaled from the full-size signs and are a little lighter than the superior figures.',
          'The static fonts are hinted with ttfautohint, not by hand. The variable fonts are unhinted, as Source Serif 4 ships them.'],
   cmpnote='Type anything, move the sliders and switch features on. Both lines use the same settings; the widths underneath show that Silicon keeps Source Serif 4’s widths exactly.',
   compat='Silicon adapts its line spacing for all six sizes and keeps the advances of Source Serif 4. Documents can rewrap.',
   featlist=['smcp', 'c2sc', 'onum', 'lnum', 'pnum', 'tnum', 'frac', 'sups', 'subs', 'ordn', 'zero', 'liga'],
   sample='Hamburgefonstiv — “Reading on screen” (1984) and the long evening after. 0123456789',
   big='Aa', bigsc='Rr', bigsmall='Small capitals 1984')
