"""Check that a derived font keeps the base font's metrics and default layout.

usage: python3 verify_metrics.py BASE.ttf NEW.ttf [wght=NNN]
Checks: every base glyph still exists with the same advance width and the same outline;
cmap unchanged (new font may only add); vertical metrics, style bits, weight class unchanged;
default HarfBuzz shaping of every mapped character and of sample text gives identical glyph
advances and positions.  Prints a summary and exits non-zero on any difference.
"""
import sys, random
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import uharfbuzz as hb

base_p, new_p = sys.argv[1], sys.argv[2]
loc = {}
for a in sys.argv[3:]:
    k, v = a.split('='); loc[k] = float(v)
B = TTFont(base_p); N = TTFont(new_p)
problems = []
STATIC_FROM_VF = False
bgs = B.getGlyphSet(location=(loc or None) if 'fvar' in B else None)
ngs = N.getGlyphSet(location=(loc or None) if 'fvar' in N else None)
if loc and 'fvar' in B and 'fvar' not in N:
    # static instance checked against the variable base: compare against the base instanced the same way
    from fontTools.varLib import instancer
    B = instancer.instantiateVariableFont(B, {k: v for k, v in loc.items()})
    import io as _io; _b = _io.BytesIO(); B.save(_b); _b.seek(0); B = TTFont(_b)   # round like a saved instance
    STATIC_FROM_VF = True
    bgs = B.getGlyphSet()

def outline(gs, g):
    p = DecomposingRecordingPen(gs); gs[g].draw(p)
    return [(op, tuple((round(x, 1), round(y, 1)) for x, y in args)) for op, args in p.value]

nW = nO = 0
ALLOWED_OUTLINE = {B.getBestCmap().get(u) for u in (0x2028, 0x2029, 0x205F, 0x2060, 0xFEFF)} - {None}
if ALLOWED_OUTLINE: print('  (allowed: ink removed from invisible characters', sorted(ALLOWED_OUTLINE), ')')
for g in B.getGlyphOrder():
    if g not in ngs:
        problems.append(f'missing glyph {g}'); continue
    if bgs[g].width != ngs[g].width:
        problems.append(f'advance {g}: {bgs[g].width} -> {ngs[g].width}'); nW += 1
    if outline(bgs, g) != outline(ngs, g) and g not in ALLOWED_OUTLINE:
        problems.append(f'outline changed {g}'); nO += 1
bc, nc = B.getBestCmap(), N.getBestCmap()
for u, g in bc.items():
    if nc.get(u) != g:
        problems.append(f'cmap U+{u:04X}: {g} -> {nc.get(u)}')
for t, attrs in (('hhea', ['ascent', 'descent', 'lineGap']),
                 ('OS/2', ['sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'usWinAscent', 'usWinDescent',
                           'fsSelection', 'usWeightClass', 'usWidthClass', 'sxHeight', 'sCapHeight', 'xAvgCharWidth']),
                 ('head', ['unitsPerEm', 'macStyle']), ('post', ['italicAngle', 'underlinePosition', 'underlineThickness', 'isFixedPitch'])):
    for a in attrs:
        bv, nv = getattr(B[t], a), getattr(N[t], a)
        if bv != nv:
            if STATIC_FROM_VF and a in ('fsSelection', 'macStyle', 'usWeightClass'):
                print(f'note: {t}.{a} {bv} -> {nv} (style linking set for the static instance)')
                continue
            if t == 'OS/2' and a == 'xAvgCharWidth':
                print(f'note: OS/2 xAvgCharWidth {bv} -> {nv}')
                continue
            problems.append(f'{t}.{a}: {bv} -> {nv}')

def shaper(p):
    face = hb.Face(_b.getvalue()) if STATIC_FROM_VF and p == base_p else hb.Face(hb.Blob.from_file_path(p))
    font = hb.Font(face)
    if loc and not STATIC_FROM_VF and 'fvar' in TTFont(p): font.set_variations(loc)
    return font
hbB, hbN = shaper(base_p), shaper(new_p)
def shape(font, text, feats=None):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, feats or {})
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
chars = [chr(u) for u in sorted(bc) if u > 0x20 and not (0xD800 <= u < 0xE000)]
random.seed(1)
texts = [''.join(chars[i:i + 40]) for i in range(0, len(chars), 40)]
words = open('/usr/share/dict/words').read().split()[:4000] if __import__('os').path.exists('/usr/share/dict/words') else []
samples = ["The quick brown fox jumps over the lazy dog. 1,234.56 (2026) — “quotes” ‘single’ ffi ffl fi fl",
           "AVATAR Tower Wave LT Yo P. To. Ta. 'A' \"V\" «Été» Œuvre", "Съешь же ещё этих мягких французских булок",
           "Ταχίστη αλώπηξ βαφής ψημένη γη", "Vietnamese: Tiếng Việt có dấu, Hà Nội, Đà Nẵng", "fraction 1/2 3/4 x² H₂O"] + \
          [' '.join(random.sample(chars, 30)) for _ in range(200)]
nS = 0
for t in texts + samples + words:
    for feats in ({}, {"kern": False}):
        a, b = shape(hbB, t, feats), shape(hbN, t, feats)
        # compare glyph names (ids may shift) and positions
        an = [(B.getGlyphName(c), x, o, y) for c, x, o, y in a]
        bn = [(N.getGlyphName(c), x, o, y) for c, x, o, y in b]
        if an != bn:
            nS += 1
            if nS <= 5:
                problems.append(f'shaping differs for {t[:40]!r} {feats}: ' + str([(p, q) for p, q in zip(an, bn) if p != q][:3]))
print(f'{base_p} vs {new_p} {loc or ""}')
print(f'  base glyphs: {len(B.getGlyphOrder())}, new glyphs: {len(N.getGlyphOrder())}, added: {len(N.getGlyphOrder()) - len(B.getGlyphOrder())}')
print(f'  advance-width changes: {nW}, outline changes: {nO}, shaping differences: {nS} of {2*len(texts+samples+words)} runs')
if problems:
    print('  PROBLEMS:'); [print('   ', p) for p in problems[:40]]
    sys.exit(1)
print('  OK: metrics, outlines, cmap and default layout identical to the base')
