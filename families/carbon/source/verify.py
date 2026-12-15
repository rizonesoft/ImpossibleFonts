"""Metric-compatibility check: base font vs new font.
usage: python3 -I verify.py BASE.ttf NEW.ttf [REPORT.txt]
Checks that every base glyph keeps its advance width and outline/hinting bytes, that
vertical metrics and cmap mappings are unchanged, and compares harfbuzz layout on a corpus."""
import sys, itertools, unicodedata
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

base_p, new_p = sys.argv[1], sys.argv[2]
rep = open(sys.argv[3], "w") if len(sys.argv) > 3 else sys.stdout
def P(*a): print(*a, file=rep)
B, N = TTFont(base_p), TTFont(new_p)
ok = True
P(f"base {Path(base_p).name}\nnew  {Path(new_p).name}")
# 1. glyphs
bo = B.getGlyphOrder(); no = N.getGlyphOrder()
same_order = no[:len(bo)] == bo
P("glyph order: base glyphs keep their ids:", same_order, f"({len(bo)} base, {len(no) - len(bo)} added)")
ok &= same_order
wd = [g for g in bo if B["hmtx"][g] != N["hmtx"][g]]
P("advance widths/lsb changed:", len(wd), wd[:10]); ok &= not wd
bg, ng = B["glyf"], N["glyf"]
od = [g for g in bo if bg[g].compile(bg) != ng[g].compile(ng)]
P("outlines/hinting bytes changed:", len(od), od[:10]); ok &= not od
# 2. metrics
for tag, attrs in [("hhea", ["ascent", "descent", "lineGap"]), ("OS/2", ["sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent", "usWinDescent", "sxHeight", "sCapHeight", "fsSelection", "usWeightClass", "usWidthClass"]), ("head", ["unitsPerEm", "macStyle"]), ("post", ["italicAngle", "underlinePosition", "underlineThickness", "isFixedPitch"])]:
    diffs = [(a, getattr(B[tag], a), getattr(N[tag], a)) for a in attrs if getattr(B[tag], a) != getattr(N[tag], a)]
    P(f"{tag} metrics changed:", diffs); ok &= not diffs
for tbl in ("fpgm", "prep", "cvt ", "gasp"):
    if tbl in B:
        same = B[tbl].compile(B) == N[tbl].compile(N); P(f"{tbl} unchanged:", same); ok &= same
# 3. cmap
bc, nc = B.getBestCmap(), N.getBestCmap()
cd = [hex(c) for c, g in bc.items() if nc.get(c) != g]
P("base cmap entries changed:", len(cd), cd[:10]); ok &= not cd
newcps = sorted(set(nc) - set(bc))
P("new code points:", len(newcps), " ".join(f"U+{c:04X}" for c in newcps))
# 4. layout corpus
def mk(p):
    face = hb.Face(hb.Blob.from_file_path(p)); f = hb.Font(face); f.scale = (face.upem, face.upem); return f
hb_b, hb_n = mk(base_p), mk(new_p)
def run(f, t):
    buf = hb.Buffer(); buf.add_str(t); buf.guess_segment_properties(); hb.shape(f, buf, {})
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
chars = [chr(c) for c in bc if unicodedata.category(chr(c))[0] in "LNPS" and c < 0x2000]
corpus = ["The quick brown fox jumps over the lazy dog. 0123456789 (fi fl ffi ffl) “Quotes” — dash – en.",
          "AVATAR Wave To Ty Yo LT P. F. V. W. 1/2 3/4 1st 2nd", "Tiếng Việt có dấu: Ở đây những người ấy.",
          "Ελληνικά: Γεια σου κόσμε, Τάκης, Υπουργός.", "Русский текст: Привет, мир. Српски: бгдпт.", "Iñtërnâtiônàlizætiøn ĞğŞşİı Łódź Ćwiczę"]
pairs = [a + b for a in chars for b in chars] if len(chars) < 700 else None
tested = 0; diff_l = []
def cmp(t):
    global tested
    tested += 1
    if run(hb_b, t) != run(hb_n, t): diff_l.append(t)
for t in corpus: cmp(t)
src = chars if pairs is None else None
if pairs is not None:
    for t in pairs: cmp(t)
else:
    for a in chars:
        for b in chars: cmp(a + b)
P(f"layout: {tested} strings shaped with default features; {len(diff_l)} differ")
def script_of(t):
    return {unicodedata.name(c, "?").split()[0] for c in t}
groups = {}
for t in diff_l:
    k = "+".join(sorted(script_of(t))); groups.setdefault(k, []).append(t)
for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    P(f"   {k}: {len(v)}  e.g. {' '.join(v[:12])}")
P("RESULT:", "PASS (base glyphs, widths, metrics and cmap identical)" if ok else "FAIL")
