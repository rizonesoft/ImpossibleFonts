"""doc_images.py OUTDIR BASE_TTF_DIR ARGON_NARROW_TTF_DIR -- before/after, styles and features pictures for docs/.
The base pane is the unmodified upstream font (named only in the docs' provenance note)."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, bd, nd = sys.argv[1], sys.argv[2], sys.argv[3]
LAY = ImageFont.Layout.RAQM
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
S, B = "sups", "subs"
ROWS = [[("1/2 cup, 3/4 tsp, 15/16 in", "frac")],
        [("area m", None), ("2", S), (",  x", None), ("2", S), (" + y", None), ("2", S), (",  10", None), ("−3", S)],
        [("H", None), ("2", B), ("O,  CO", None), ("2", B), (",  x", None), ("1", B), (" … x", None), ("n", B)],
        [("1a 2o", "ordn"), ("  Code ", None), ("0O0-B800", "zero")],
        [("Illinois Il1 ILL", "ss01")],
        [("Şcoala Ţară (Romanian)", "ro")],
        [("⁰ ⁶ ⁹ ⁺ ⁻ ₀ ₁ ₂", None)]]
def pane(fp, title, size=34):
    f = ImageFont.truetype(fp, size, layout_engine=LAY)
    lh = int(size * 1.35)
    img = Image.new("RGB", (620, lh * len(ROWS) + 56), "white"); d = ImageDraw.Draw(img)
    d.text((16, 10), title, font=lab, fill=(110, 110, 120))
    for i, segs in enumerate(ROWS):
        x = 16
        for t, ft in segs:
            kw = {}
            if ft == "ro": kw = {"language": "ro"}
            elif ft: kw = {"features": [ft]}
            d.text((x, 42 + i * lh), t, font=f, fill=(20, 20, 28), **kw)
            x += d.textlength(t, font=f, **kw)
    return img
a = pane(f"{bd}/LiberationSansNarrow-Regular.ttf", "Original base font, unmodified (features turned on)")
b = pane(f"{nd}/ArgonNarrow-Regular.ttf", "Argon Narrow 1.000 (same text, same features)")
im = Image.new("RGB", (a.width + b.width + 12, max(a.height, b.height)), (225, 225, 230)); im.paste(a, (0, 0)); im.paste(b, (a.width + 12, 0))
im.save(f"{out}/argon-narrow-before-after.png")
S = [("Regular", "Regular"), ("Italic", "Italic"), ("Bold", "Bold"), ("BoldItalic", "Bold Italic")]
im = Image.new("RGB", (1300, 70 * len(S) + 20), "white"); d = ImageDraw.Draw(im)
for i, (fn, nm) in enumerate(S):
    f = ImageFont.truetype(f"{nd}/ArgonNarrow-{fn}.ttf", 40, layout_engine=LAY)
    d.text((10, 14 + i * 70), f"{nm}: Hamburgefonstiv 0123 ½ x² H₂O", font=f, fill=0)
im.save(f"{out}/argon-narrow-styles.png")
im = Image.new("RGB", (1100, 250), "white"); d = ImageDraw.Draw(im)
f = ImageFont.truetype(f"{nd}/ArgonNarrow-Regular.ttf", 64, layout_engine=LAY)
d.text((10, 10), "0O Il1 3/4 2nd", font=f, fill=0); d.text((720, 40), "default", font=lab, fill=(120, 120, 120))
d.text((10, 130), "0O Il1 3/4 2nd", font=f, fill=0, features=["zero", "ss01", "frac"]); d.text((720, 160), "zero ss01 frac", font=lab, fill=(120, 120, 120))
im.save(f"{out}/argon-narrow-features.png")
