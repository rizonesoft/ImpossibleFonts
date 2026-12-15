"""1.100: read Segoe UI's advance widths (cmap -> hmtx only) from the user's own copies of the ten static
Segoe UI fonts, one JSON per style, for prep.py --targets. Nothing else is read, and nothing from these
files is copied into Selenium UI. Never put the Segoe UI files or the JSON into a release.

usage: python3 measure_targets.py SEGOE_UI_FONT_DIR OUT_DIR
Expects Windows' file names: segoeui, segoeuii, segoeuil, seguili, segoeuisl, seguisli, seguisb, seguisbi,
segoeuib, segoeuiz (.ttf, any case).
"""
import sys, os, json
from fontTools.ttLib import TTFont
FILES = {"Regular": "segoeui", "Italic": "segoeuii", "Light": "segoeuil", "LightItalic": "seguili",
         "Semilight": "segoeuisl", "SemilightItalic": "seguisli", "Semibold": "seguisb",
         "SemiboldItalic": "seguisbi", "Bold": "segoeuib", "BoldItalic": "segoeuiz"}
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
names = {n.lower(): n for n in os.listdir(src)}
for style, base in FILES.items():
    fn = names.get(base + ".ttf")
    if not fn: sys.exit(f"missing {base}.ttf")
    f = TTFont(os.path.join(src, fn), lazy=True)
    hm = f["hmtx"].metrics
    widths = {str(cp): hm[g][0] for cp, g in f.getBestCmap().items()}
    json.dump({"style": style, "upm": f["head"].unitsPerEm, "widths": widths}, open(os.path.join(out, f"segoe_{style}.json"), "w"))
    print(style, len(widths), "characters")
