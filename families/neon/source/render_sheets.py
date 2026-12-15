"""Render every emoji sequence of a Neon build to contact sheets: colour (top) and monochrome outline (bottom) per cell.
Usage: python3 -I render_sheets.py <Neon-Regular.ttf> <outdir> [per_sheet]"""
import sys, struct, emoji, skia, uharfbuzz as hb
from fontTools.ttLib import TTFont
path, out = sys.argv[1], sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 400
f = TTFont(path); nocolor = out + '/_nocolor.ttf'
del f['COLR']; del f['CPAL']; f.save(nocolor)
tf_c = skia.Typeface.MakeFromFile(path); tf_m = skia.Typeface.MakeFromFile(nocolor)
blob = hb.Blob.from_file_path(path); hfont = hb.Font(hb.Face(blob))
def gid(s):
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hfont, b, {})
    g = [i.codepoint for i in b.glyph_infos]; return g[0] if len(g) == 1 else None
seqs = sorted({k for k, v in emoji.EMOJI_DATA.items() if v['status'] == emoji.STATUS['fully_qualified']},
              key=lambda s: [ord(c) for c in s])
rows = []; missing = []
for s in seqs:
    g = gid(s)
    (rows if g else missing).append((s, g))
cols, cell, sz = 25, 56, 40
for n in range(0, len(rows), per):
    chunk = rows[n:n+per]; r = (len(chunk) + cols - 1) // cols
    surf = skia.Surface(cols * cell, r * cell * 2); cv = surf.getCanvas(); cv.clear(skia.ColorWHITE)
    fc, fm = skia.Font(tf_c, sz), skia.Font(tf_m, sz); p = skia.Paint(Color=skia.ColorBLACK)
    grid = skia.Paint(Color=0xFFDDDDDD)
    for i, (s, g) in enumerate(chunk):
        x, y = (i % cols) * cell, (i // cols) * cell * 2
        cv.drawRect(skia.Rect(x, y, x + cell, y + 2 * cell), skia.Paint(Color=0xFFEEEEEE, Style=skia.Paint.kStroke_Style))
        tb = lambda font: skia.TextBlob.MakeFromText(struct.pack('<H', g), font, skia.TextEncoding.kGlyphID)
        cv.drawTextBlob(tb(fc), x + 6, y + 44, p); cv.drawTextBlob(tb(fm), x + 6, y + cell + 44, p)
    surf.makeImageSnapshot().save(f'{out}/sheet-{n//per+1:02d}.png')
print('sequences', len(seqs), 'rendered', len(rows), 'not in font', len(missing))
print('missing sample', ' '.join(s for s, _ in missing[:40]))
import os; os.remove(nocolor)
