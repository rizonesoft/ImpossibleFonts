"""Family-wide finishing for Indium, run after freeze.py on every file.
usage: finish.py OUT_DIR   (works on OUT_DIR/ttf/*.ttf and OUT_DIR/variable/*.ttf in place)
1. Windows clipping box (usWinAscent/usWinDescent) raised to the tallest and deepest glyph in the
   family. Inter leaves it at its line height, so stacked accents (Vietnamese Ẫ, Ǘ) and deep
   descenders get cut off in older Windows text. Line spacing does not change: the fonts set
   USE_TYPO_METRICS, so apps space lines by the typo values, which stay as Inter has them.
2. Hinted statics get head flag bit 3 (integer ppem), as their hinting expects.
3. Statics get a STAT table (weight + italic), so apps that group styles by STAT see one family.
4. Variable fonts get a prep program that turns on smart dropout control, so thin strokes don't
   vanish at small sizes when the system rasteriser renders them unhinted.
"""
import sys, glob
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.otlLib.builder import buildStatTable
out = sys.argv[1]
statics = sorted(glob.glob(f"{out}/ttf/*.ttf")); vfs = sorted(glob.glob(f"{out}/variable/*.ttf"))
fonts = {p: TTFont(p) for p in statics + vfs}
ymax = max(f["head"].yMax for f in fonts.values()); ymin = min(f["head"].yMin for f in fonts.values())
WEIGHTS = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
           600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
for p, f in fonts.items():
    o = f["OS/2"]
    assert o.fsSelection & 128, "USE_TYPO_METRICS expected"
    o.usWinAscent, o.usWinDescent = ymax, -ymin
    if p in statics:
        if "fpgm" in f or "prep" in f: f["head"].flags |= 1 << 3
        wv = o.usWeightClass; it = bool(f["head"].macStyle & 2)
        axes = [dict(tag="wght", name="Weight", values=[dict(value=wv, name=WEIGHTS[wv], flags=0x2 if wv == 400 else 0,
                                                           **({"linkedValue": 700} if wv == 400 else {}))]),
                dict(tag="ital", name="Italic", values=[dict(value=1 if it else 0, name="Italic" if it else "Roman",
                                                            flags=0 if it else 0x2, **({} if it else {"linkedValue": 1}))])]
        buildStatTable(f, axes, elidedFallbackName=2)
    else:
        if "prep" not in f:
            prep = newTable("prep"); prep.program = ttProgram.Program()
            prep.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"])
            f["prep"] = prep
    f["name"].names = [r for r in f["name"].names if r.platformID != 1]   # buildStatTable adds Mac names
    f.save(p)
print(f"win metrics {ymax}/{-ymin} on {len(fonts)} fonts")
