"""Write the Manganese Math specimen page.
usage: python3 -I gen_specimen.py MANGANESE.ttf OUT/index.html
The page loads f/ManganeseMath-Regular.woff2, f/STIXTwoMath-Regular.woff2 and f/ui-fonts.css (Inter, Outfit)."""
import sys, json, html
from fontTools.ttLib import TTFont

font = TTFont(sys.argv[1])
cmap = font.getBestCmap()
NEW = set(range(0x2090, 0x209D)) | {0x27CA, 0x27CE, 0x27CF}
BLOCKS = [
    ("Superscripts and subscripts", 0x2070, 0x209F),
    ("Letterlike symbols", 0x2100, 0x214F),
    ("Arrows", 0x2190, 0x21FF),
    ("Mathematical operators", 0x2200, 0x22FF),
    ("Miscellaneous technical", 0x2300, 0x23FF),
    ("Miscellaneous mathematical symbols A", 0x27C0, 0x27EF),
    ("Supplemental arrows A", 0x27F0, 0x27FF),
    ("Miscellaneous mathematical symbols B", 0x2980, 0x29FF),
    ("Supplemental mathematical operators", 0x2A00, 0x2AFF),
    ("Greek", 0x0370, 0x03FF),
]
groups = []
for title, a, b in BLOCKS:
    cs = [[u, 1 if u in NEW else 0] for u in range(a, b + 1) if u in cmap]
    if cs:
        groups.append([title, cs])
D = {"groups": groups}

# MathML snippets: (title, mathml, display)
def m(x, block=False):
    return '<math%s>%s</math>' % (' display="block"' if block else '', x)

FORMULAS = [
    ("Quadratic formula", m('<mi>x</mi><mo>=</mo><mfrac><mrow><mo>&#x2212;</mo><mi>b</mi><mo>&#xB1;</mo><msqrt><msup><mi>b</mi><mn>2</mn></msup><mo>&#x2212;</mo><mn>4</mn><mi>a</mi><mi>c</mi></msqrt></mrow><mrow><mn>2</mn><mi>a</mi></mrow></mfrac>', True)),
    ("Gaussian integral", m('<msubsup><mo>&#x222B;</mo><mrow><mo>&#x2212;</mo><mi>&#x221E;</mi></mrow><mi>&#x221E;</mi></msubsup><msup><mi>e</mi><mrow><mo>&#x2212;</mo><msup><mi>x</mi><mn>2</mn></msup></mrow></msup><mspace width="0.17em"/><mi>d</mi><mi>x</mi><mo>=</mo><msqrt><mi>&#x3C0;</mi></msqrt>', True)),
    ("Sum with limits", m('<munderover><mo>&#x2211;</mo><mrow><mi>k</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msup><mi>k</mi><mn>2</mn></msup><mo>=</mo><mfrac><mrow><mi>n</mi><mo>(</mo><mi>n</mi><mo>+</mo><mn>1</mn><mo>)</mo><mo>(</mo><mn>2</mn><mi>n</mi><mo>+</mo><mn>1</mn><mo>)</mo></mrow><mn>6</mn></mfrac>', True)),
    ("Matrix", m('<mi>A</mi><mo>=</mo><mrow><mo>[</mo><mtable><mtr><mtd><msub><mi>a</mi><mn>11</mn></msub></mtd><mtd><msub><mi>a</mi><mn>12</mn></msub></mtd></mtr><mtr><mtd><msub><mi>a</mi><mn>21</mn></msub></mtd><mtd><msub><mi>a</mi><mn>22</mn></msub></mtd></mtr></mtable><mo>]</mo></mrow>', True)),
    ("Continued fraction", m('<mi>&#x3C6;</mi><mo>=</mo><mn>1</mn><mo>+</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><mo>&#x22EF;</mo></mrow></mfrac></mrow></mfrac></mrow></mfrac>', True)),
    ("Gauss's law", m('<mo>&#x222E;</mo><mi mathvariant="bold">E</mi><mo>&#x22C5;</mo><mi>d</mi><mi mathvariant="bold">A</mi><mo>=</mo><mfrac><msub><mi>Q</mi><mtext>enc</mtext></msub><msub><mi>&#x3B5;</mi><mn>0</mn></msub></mfrac>', True)),
]
BETTER = [
    ("Script sizes like Cambria Math", "Superscripts and subscripts are a little larger: 73% and 60% of the text size, as in Cambria Math, up from 70% and 55%, so exponents stay readable on screen.",
     m('<msup><mi>e</mi><msup><mi>x</mi><msup><mi>y</mi><mi>z</mi></msup></msup></msup><mo>+</mo><msubsup><mi>x</mi><mi>i</mi><mn>2</mn></msubsup>')),
    ("Limits and fractions placed as in Word", "The gaps and shifts for limits, fractions and stacks use Cambria Math's values, so equations typed in Word keep the same height and spacing.",
     m('<munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><mfrac><mrow><mi>a</mi><mo>+</mo><mi>b</mi></mrow><mrow><mi>c</mi><mo>&#x2212;</mo><mi>d</mi></mrow></mfrac>', True)),
    ("Root degree raised", "The 3 in a cube root sits higher and closer to the root sign, at 65% of the root's height, as in Cambria Math.",
     m('<mroot><mrow><mi>x</mi><mo>+</mo><mn>1</mn></mrow><mn>3</mn></mroot>')),
    ("Stacked arrows that stretch", "Reaction arrows such as ⇌ and ⇄ now stretch under text like → does. STIX Two Math kept them at one size.",
     m('<mi>A</mi><mover><mo stretchy="true">&#x21CC;</mo><mtext>catalyst</mtext></mover><mi>B</mi>')),
    ("Subscript letters", "Thirteen subscript letters (ₐ ₑ ₒ ₓ ₔ ₕ ₖ ₗ ₘ ₙ ₚ ₛ ₜ) are new, so Hₐ no longer falls back to another font.",
     '<span class="mf">Hₐ Eₑ Oₒ Xₓ əₔ hₕ kₖ lₗ mₘ nₙ pₚ sₛ tₜ</span>'),
    ("Three new symbols", "⟊ (vertical bar with a crossbar), ⟎ and ⟏ (squared logical and, or) are drawn to match the rest of the font.",
     '<span class="mf">p ⟎ q ⟏ r ⟊ s</span>'),
]
CONSTS = open(sys.argv[3]).read() if len(sys.argv) > 3 else ''

e = html.escape
better_html = ''.join(
    '<article><h3>%s</h3><p>%s</p><div class="ba"><div><small>STIX Two Math</small><div class="s b">%s</div></div><div><small>Manganese Math</small><div class="s n">%s</div></div></div></article>'
    % (e(t), e(p), x, x) for t, p, x in BETTER)
form_opts = ''.join('<option value="%d">%s</option>' % (i, e(t)) for i, (t, _) in enumerate(FORMULAS))
gallery = ''.join('<div class="row"><small>%s</small><div class="out n">%s</div></div>' % (e(t), x) for t, x in FORMULAS)

page = open(sys.argv[0].replace('gen_specimen.py', 'specimen_template.html')).read()
page = (page.replace('{{BETTER}}', better_html).replace('{{FORMOPTS}}', form_opts)
        .replace('{{GALLERY}}', gallery).replace('{{FORMULAS}}', json.dumps([x for _, x in FORMULAS]))
        .replace('{{DATA}}', json.dumps(D, separators=(',', ':'))))
open(sys.argv[2], 'w').write(page)
print('wrote', sys.argv[2], len(page), 'bytes;', sum(len(g[1]) for g in groups), 'characters in the grid')
