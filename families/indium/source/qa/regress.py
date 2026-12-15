"""Shape the same strings in Inter (with cv05,cv08,ss01 on) and in Indium (defaults), with many
feature sets, and report every difference. usage: regress.py INTER.ttf INDIUM.ttf"""
import sys, unicodedata, uharfbuzz as hb
from fontTools.ttLib import TTFont
a, b = sys.argv[1:3]
def mk(p):
    fo = hb.Font(hb.Face(hb.Blob.from_file_path(p))); return fo, TTFont(p).getGlyphOrder()
A, B = mk(a), mk(b)
cm = TTFont(a).getBestCmap()
chars = "".join(chr(u) for u in sorted(cm) if unicodedata.category(chr(u))[0] in "LNPS" and u < 0xE000)
samples = [chars[i:i+40] for i in range(0, len(chars), 40)] + [
  "Illegal 1Il| 0O 3469 İı ½ x² Ìíĩ", "3/4 1/2 6/9 2024-12-15 10:45 x³", "IIII ll ІЇ Ill1", "Iı İi fi fl ffi",
  "A1 B3 C4 D6 E9", "#3 №4 (69) [34]", "->  <= >= :: != ===", "e.g. Mr. 1st 2nd 3rd 4th"]
BASE = {"cv05": True, "cv08": True, "ss01": True}
featsets = [{}, {"tnum": True}, {"frac": True}, {"sups": True}, {"subs": True}, {"sinf": True}, {"numr": True},
  {"dnom": True}, {"case": True}, {"ordn": True}, {"zero": True}, {"ss02": True}, {"ss03": True}, {"ss04": True},
  {"ss05": True}, {"ss06": True}, {"ss07": True}, {"ss08": True}, {"cv01": True}, {"cv02": True}, {"cv03": True},
  {"cv04": True}, {"cv06": True}, {"cv07": True}, {"cv09": True}, {"cv10": True}, {"cv11": True}, {"cv12": True},
  {"cv13": True}, {"pnum": True}, {"salt": True}, {"dlig": True}, {"calt": False}, {"kern": False}, {"cpsp": True},
  {"tnum": True, "frac": True}, {"case": True, "tnum": True}]
langs = [None, "tr", "ca", "nl", "ro"]
diffs = 0; shown = 0
def shape(F, t, feats, lang):
    fo, names = F; buf = hb.Buffer(); buf.add_str(t); buf.guess_segment_properties()
    if lang: buf.language = lang
    hb.shape(fo, buf, feats)
    return [(names[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
for fs in featsets:
    for lang in langs:
        if lang and fs: continue
        for t in samples:
            ra = shape(A, t, {**BASE, **fs}, lang); rb = shape(B, t, fs, lang)
            if ra != rb:
                diffs += 1
                if shown < 40:
                    shown += 1
                    d = [(x, y) for x, y in zip(ra, rb) if x != y][:4]
                    print(fs, lang, repr(t[:20]), d if len(ra) == len(rb) else ("len", len(ra), len(rb)))
print("differences:", diffs)
