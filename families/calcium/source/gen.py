"""Build the Calcium specimen with its local release and open comparison fonts."""
from pathlib import Path
import sys
import json, unicodedata as ud
from fontTools.ttLib import TTFont

from io import BytesIO

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import calcium
import molybdenum as transaction

OUT = Path("families/calcium/specimen")
FAM = {
 "calcium": dict(
  name="Calcium", base="Caladea", replaces="Cambria", kind="serif",
  ttf=OUT / "f/Calcium-Regular.woff2",
  basettf=OUT / "f/Caladea-Regular.woff2",
  hero="Việt H₂O ☑",
  sample="Tiếng Việt có dấu · H₂O · x⁵ · ☑ Approved · ₫ 50 000",
  lede="Calcium is the Impossible OS document serif. All four styles match Cambria’s advances for shared characters and the measured line metrics. Kerning can still change breaks. It is Caladea, respaced to Cambria, with monotonic Greek, Cyrillic, Vietnamese, real superscripts, subscripts and fractions, capital-height punctuation and the symbols documents use.",
  facts=[("4","styles with Bold and Italic linking"),("794","characters in each style"),("All","shared characters at Cambria's width, in every style"),("Latin","Western, Central and Eastern European, Vietnamese, Pinyin")],
  pangram="Sphinx of black quartz, judge my vow. 0123456789",
  metric="The quarterly report is attached. Revenue rose 12% on the prior year, driven by new contracts in the Western Cape and Gauteng, while costs held steady at R4.2 million.",
  wtitle="Cambria's widths, not Caladea's",
  wtext="Caladea in orange with Calcium printed on top. Caladea was sold as matching Cambria, but measured against Cambria 6.99 it differs in 296 of the 434 characters they share, so Calcium was respaced: every character Calcium shares with Cambria now has Cambria's exact width (781 in Regular, 771 in each of Bold, Italic and Bold Italic), and lines are spaced like Cambria's. Caladea supplies Latin and Source Serif 4 supplies Greek and Cyrillic.",
  charsnote="The rest are Caladea's letters, respaced to Cambria's widths in all four styles.",
  improvements=[
   ("Cambria's widths and line spacing", "All four styles match the shared advances and line fields. Layout can still depend on shaping.", "The quarterly report is attached. Revenue rose 12%.", ""),
   ("Figures line up by default", "Like Cambria, the normal figures are all one width, so columns of numbers line up without any setting. The proportional figures are still there with the pnum feature.", "1 191.90<br>4 999.99<br>2 184.15<br>9 919.09", ""),
   ("Vietnamese", "Caladea had 58 of the 146 letters Vietnamese needs. Calcium adds the other 88, with the horn, dot below, hook above and stacked tone marks, and handles accents typed separately.", "Tiếng Việt có dấu: Ở đây những người ấy đã học. ỨNG DỤNG", ""),
   ("More European and Pinyin letters", "Pinyin tones on ǎ ǐ ǒ ǔ ǖ, T with cedilla, schwa, and Romanian ș ț and Latvian ļ in the italics.", "nǚ lǜ ǎ ǐ ǒ ǔ  Ţ ţ  Ə ə  <i>ș ț Ș ļ</i>", ""),
   ("Superscripts, subscripts and fractions", "Caladea stopped at ⁴. Calcium has the full sets, and the fraction feature works for any fraction you type.", "x² + y⁵ = z⁹  H₂O  CO₂  27/32  3/16", "frac"),
   ("Tabular nine", "With tabular figures on, Caladea's 9 kept its normal width, so columns of numbers with 9s didn't line up. Here is a column with tabular figures on.", "1 191.90<br>4 999.99<br>2 184.15<br>9 919.09", "tnum"),
   ("Punctuation for capitals", "With the case feature on, dashes, brackets, guillemets and ¡ ¿ @ sit on the capitals instead of the lowercase.", "(SALE - 50%) [NEW] «PARIS» ¿QUÉ? ¡HOLA! @ROME", "case"),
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

def charset(data):
    with TTFont(BytesIO(data)) as font:
        return set(font.getBestCmap())

def groups(new, base):
    out = []
    for title, ranges in GROUPS:
        cs = sorted(c for c in new if any(a <= c <= b for a, b in ranges) and ud.category(chr(c)) not in SKIP)
        if cs:
            out.append([title, [[c, int(c not in base)] for c in cs]])
    return out

DEF = dict(wtitle="%NAME% and %BASE%", wtext="%BASE% in orange with %NAME% printed on top. You see a single line of text because every existing letter has the same width, outline and spacing, so the base letters align in this sample. Calibri documents can reflow. A script checked all four styles: 0 width changes.", charsnote="The rest come from %BASE% unchanged.", zip="%NAME%-1.000.zip")


def generate(root):
    with calcium.locked(root):
        inputs = {}

        def load(path):
            data = calcium.read(root, str(path))
            inputs[str(path)] = data
            return data

        def verify():
            for path, original in inputs.items():
                if calcium.read(root, path) != original:
                    raise ValueError(f"changed specimen input {path}")

        target = str(OUT / "index.html")
        old = transaction.optional(root, target)
        TPL = load("families/calcium/source/template.html").decode()
        for key, d in FAM.items():
            d = {**DEF, **d}
            new, base = charset(load(d["ttf"])), charset(load(d["basettf"]))
            data = dict(name=d["name"], base=d["base"], groups=groups(new, base))
            facts = "".join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in d["facts"])
            imps = "".join(
                f'<article><h3>{t}</h3><p>{p}</p><div class="ba"><div><small>{d["base"]}</small><div class="s b" style="font-feature-settings:{"&quot;"+f+"&quot;" if f else "normal"}">{s}</div></div>'
                f'<div><small>{d["name"]}</small><div class="s n" style="font-feature-settings:{"&quot;"+f+"&quot;" if f else "normal"}">{s}</div></div></div></article>'
                for t, p, s, f in d["improvements"])
            html = (TPL.replace("%WTITLE%", d["wtitle"]).replace("%WTEXT%", d["wtext"]).replace("%CHARSNOTE%", d["charsnote"]).replace("%NAME%", d["name"]).replace("%BASE%", d["base"]).replace("%REPL%", d["replaces"])
                    .replace("%KIND%", d["kind"]).replace("%HERO%", d["hero"]).replace("%LEDE%", d["lede"])
                    .replace("%FACTS%", facts).replace("%IMPS%", imps).replace("%PANGRAM%", d["pangram"])
                    .replace("%METRIC%", d["metric"]).replace("%TRY%", d["sample"]).replace("%DATA%", json.dumps(data, ensure_ascii=False)))
            verify()
            transaction.publish(root, {target: old}, {target: html.encode()},
                                calcium.JOURNAL, calcium.OUTPUTS, verify)
            print(key, len(new), len(new - base), len(html))


if __name__ == "__main__":
    if sys.argv[1:] != ["specimen"]:
        sys.exit("usage: python -I source/gen.py specimen")
    generate(ROOT)
