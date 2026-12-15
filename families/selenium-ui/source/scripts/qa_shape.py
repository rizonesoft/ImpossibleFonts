"""Shape every encoded character alone with HarfBuzz; report non-mark glyphs that end up with zero or
unexpected advance, and glyphs whose GDEF class contradicts Unicode. usage: qa_shape.py FONT..."""
import sys, unicodedata
import uharfbuzz as hb
from fontTools.ttLib import TTFont
ZW = {0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00AD, 0x034F, 0x2061, 0x2062, 0x2063, 0x2064}
for p in sys.argv[1:]:
    f = TTFont(p); cm = f.getBestCmap(); hm = f["hmtx"]
    fo = hb.Font(hb.Face(hb.Blob.from_file_path(p)))
    gd = f["GDEF"].table.GlyphClassDef.classDefs if "GDEF" in f and f["GDEF"].table.GlyphClassDef else {}
    bad = []
    for cp, g in cm.items():
        cat = unicodedata.category(chr(cp))
        if cat in ("Mn", "Me", "Cf") or cp in ZW: continue
        if gd.get(g) == 3: bad.append(("GDEF mark", hex(cp), g)); continue
        b = hb.Buffer(); b.add_str(chr(cp)); b.guess_segment_properties(); hb.shape(fo, b, {})
        if b.glyph_positions[0].x_advance == 0 and hm[g][0] != 0: bad.append(("zero advance", hex(cp), g))
        if hm[g][0] == 0 and cat not in ("Zs",): bad.append(("zero hmtx", hex(cp), g))
    print(p.split("/")[-1], "OK" if not bad else bad[:30])
