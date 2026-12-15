"""Generate the Carbon and Calcium specimen pages.
usage: python3 -I gen.py [OUT_DIR] [carbon|calcium ...]  (OUT_DIR/<family>/index.html; edit the font paths below)"""
import json, unicodedata as ud
from fontTools.ttLib import TTFont

FAM = {
 "carbon": dict(
  name="Carbon", base="Carlito", replaces="Calibri", kind="sans serif",
  ttf="/mnt/project-files/impossible-fonts/carbon/fonts/ttf/Carbon-Regular.ttf",
  basettf="/home/user/dl/carlito/Carlito-Regular.ttf",
  hero="Ταύτα ☑ ₿",
  sample="Ταύτα Τύπος · ☑ Approved · e‑mail · 6′ 2″ · ₿ 0.25",
  lede="Carbon is the Impossible OS document sans serif. It stands in for Calibri: every letter keeps Calibri's width, so Word, Excel and PowerPoint files keep their line and page breaks. It is Carlito with its Greek kerned properly and the symbols, hyphens and currency signs that Calibri documents use filled in.",
  facts=[("4","styles with Bold and Italic linking"),("2,143","characters, 26 more than Carlito"),("0","width changes against Carlito"),("Latin, Greek, Cyrillic","scripts")],
  pangram="Sphinx of black quartz, judge my vow. 0123456789",
  metric="The quarterly report is attached. Revenue rose 12% on the prior year, driven by new contracts in the Western Cape and Gauteng, while costs held steady at R4.2 million.",
  improvements=[
   ("Greek is kerned like Latin", "Carlito leaves a gap after Τ, Γ and accented capitals when a lowercase letter follows. Carbon copies the spacing of the Latin look-alike pairs, so Greek headings sit as tight as English ones. 716 to 800 new pairs per style.", "Ταύτα Τύπος Ύδρα Άγιος Γάτα", ""),
   ("Checklists and status symbols", "Calibri templates use these for checklists and status columns. Carlito has none of them, so they came from another font at another size. Carbon draws them to match its own box and bullet.", "☐ Draft  ☑ Approved  ☒ Rejected  ✓ ✗  ▲ 12%  ▼ 3%  ★★★☆☆  ‣ Item", ""),
   ("Hyphens, primes, leaders and currency", "The non-breaking hyphen, the prime for feet and minutes, leader dots, and the ruble, lira and bitcoin signs.", "e‑mail  6′ 2″  1 ‥ 12  ₽ 450  ₺ 90  ₿ 0.25", ""),
  ]),
 "calcium": dict(
  name="Calcium", base="Caladea", replaces="Cambria", kind="serif",
  ttf="/mnt/project-files/impossible-fonts/calcium/fonts/ttf/Calcium-Regular.ttf",
  basettf="/home/user/dl/caladea/Caladea-Regular.ttf",
  hero="Việt H₂O ☑",
  sample="Tiếng Việt có dấu · H₂O · x⁵ · ☑ Approved · ₫ 50 000",
  lede="Calcium is the Impossible OS document serif. It stands in for Cambria: all four styles have Cambria's exact letter widths and line spacing, so Word, Excel and PowerPoint files keep their line and page breaks. It is Caladea, respaced to Cambria, with Vietnamese, real superscripts, subscripts and fractions, capital-height punctuation and the symbols documents use.",
  facts=[("4","styles with Bold and Italic linking"),("624","characters, 189 to 194 more than Caladea"),("All","shared characters at Cambria's width, in every style"),("Latin","Western, Central and Eastern European, Vietnamese, Pinyin")],
  pangram="Sphinx of black quartz, judge my vow. 0123456789",
  metric="The quarterly report is attached. Revenue rose 12% on the prior year, driven by new contracts in the Western Cape and Gauteng, while costs held steady at R4.2 million.",
  wtitle="Cambria's widths, not Caladea's",
  wtext="Caladea in orange with Calcium printed on top. Caladea was sold as matching Cambria, but measured against Cambria 6.99 it differs in 296 of the 434 characters they share, so Calcium was respaced: every character Calcium shares with Cambria now has Cambria's exact width (611 in Regular, 601 in each of Bold, Italic and Bold Italic), and lines are spaced like Cambria's. The letter shapes are Caladea's; only the space around them moved, apart from a few symbols narrowed to fit.",
  charsnote="The rest are Caladea's letters, respaced to Cambria's widths in all four styles.",
  zip="Calcium-1.100.zip",
  improvements=[
   ("Cambria's widths and line spacing", "Text runs the same length as Cambria in every style, and lines are spaced the same, so a page of Cambria holds the same number of lines.", "The quarterly report is attached. Revenue rose 12%.", ""),
   ("Figures line up by default", "Like Cambria, the normal figures are all one width, so columns of numbers line up without any setting. The proportional figures are still there with the pnum feature.", "1 191.90<br>4 999.99<br>2 184.15<br>9 919.09", ""),
   ("Vietnamese", "Caladea had 58 of the 146 letters Vietnamese needs. Calcium adds the other 88, with the horn, dot below, hook above and stacked tone marks, and handles accents typed separately.", "Tiếng Việt có dấu: Ở đây những người ấy đã học. ỨNG DỤNG", ""),
   ("More European and Pinyin letters", "Pinyin tones on ǎ ǐ ǒ ǔ ǖ, T with cedilla, schwa, and Romanian ș ț and Latvian ļ in the italics.", "nǚ lǜ ǎ ǐ ǒ ǔ  Ţ ţ  Ə ə  <i>ș ț Ș ļ</i>", ""),
   ("Superscripts, subscripts and fractions", "Caladea stopped at ⁴. Calcium has the full sets, and the fraction feature works for any fraction you type.", "x² + y⁵ = z⁹  H₂O  CO₂  27/32  3/16", "frac"),
   ("Tabular nine", "With tabular figures on, Caladea's 9 kept its normal width, so columns of numbers with 9s didn't line up. Here is a column with tabular figures on.", "1 191.90<br>4 999.99<br>2 184.15<br>9 919.09", "tnum"),
   ("Punctuation for capitals", "With the case feature on, dashes, brackets, guillemets and ¡ ¿ @ sit on the capitals instead of the lowercase.", "(SALE – 50%) [NEW] «PARIS» ¿QUÉ? ¡HOLA! @ROME", "case"),
   ("Symbols and currency", "Checklist boxes, ticks, shapes and stars at one size and weight, and the ruble, peso, naira, won, tenge, bitcoin, lira and dong signs.", "☐ ☑ ☒ ✓ ✗ ▲ ▼ ► ★ ☆ ● ○ ■ □  ₽ ₱ ₦ ₩ ₸ ₿ ₺ ₫", ""),
  ]),
}

GROUPS = [
 ("Basic Latin and Latin-1", [(0x20, 0xFF)]),
 ("Latin Extended and Vietnamese", [(0x100, 0x24F), (0x1E00, 0x1EFF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF)]),
 ("IPA and spacing marks", [(0x250, 0x2FF)]),
 ("Greek", [(0x370, 0x3FF), (0x1F00, 0x1FFF)]),
 ("Cyrillic", [(0x400, 0x52F)]),
 ("Punctuation, figures and currency", [(0x2000, 0x20CF)]),
 ("Symbols and other", [(0x20D0, 0xFFFF)]),
]
SKIP = {"Cc", "Cf", "Zs", "Zl", "Zp", "Mn", "Me", "Co", "Cn"}

def charset(path):
    return {c for c in TTFont(path).getBestCmap() if c > 0x1F}

def groups(new, base):
    out = []
    for title, ranges in GROUPS:
        cs = sorted(c for c in new if any(a <= c <= b for a, b in ranges) and ud.category(chr(c)) not in SKIP)
        if cs:
            out.append([title, [[c, int(c not in base)] for c in cs]])
    return out

import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = open(os.path.join(HERE, "template.html")).read()
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/work/spec"
ONLY = sys.argv[2:]
DEF = dict(wtitle="Same widths as %REPL%", wtext="%BASE% in orange with %NAME% printed on top. You see a single line of text because every existing letter has the same width, outline and spacing, so documents break lines and pages exactly as before. A script checked all four styles: 0 width changes.", charsnote="The rest come from %BASE% unchanged.", zip="%NAME%-1.000.zip")
for key, d in FAM.items():
    if ONLY and key not in ONLY: continue
    d = {**DEF, **d}
    new, base = charset(d["ttf"]), charset(d["basettf"])
    data = dict(name=d["name"], base=d["base"], groups=groups(new, base))
    facts = "".join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in d["facts"])
    imps = "".join(
        f'<article><h3>{t}</h3><p>{p}</p><div class="ba"><div><small>{d["base"]}</small><div class="s b" style="font-feature-settings:{chr(34)+f+chr(34) if f else "normal"}">{s}</div></div>'
        f'<div><small>{d["name"]}</small><div class="s n" style="font-feature-settings:{chr(34)+f+chr(34) if f else "normal"}">{s}</div></div></div></article>'
        for t, p, s, f in d["improvements"])
    html = (TPL.replace("%WTITLE%", d["wtitle"]).replace("%WTEXT%", d["wtext"]).replace("%CHARSNOTE%", d["charsnote"]).replace("%ZIP%", d["zip"]).replace("%NAME%", d["name"]).replace("%BASE%", d["base"]).replace("%REPL%", d["replaces"])
            .replace("%KIND%", d["kind"]).replace("%HERO%", d["hero"]).replace("%LEDE%", d["lede"])
            .replace("%FACTS%", facts).replace("%IMPS%", imps).replace("%PANGRAM%", d["pangram"])
            .replace("%METRIC%", d["metric"]).replace("%TRY%", d["sample"]).replace("%DATA%", json.dumps(data, ensure_ascii=False)))
    open(f"{OUT}/{key}/index.html", "w").write(html)
    print(key, len(new), sum(1 for c in new if c not in base), len(html))
