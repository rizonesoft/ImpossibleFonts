"""doc_images.py OUTDIR INCONSOLATA_VF NICKEL_TTF_DIR -- the before/after, styles and zero pictures for docs/."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, base, nd = sys.argv[1], sys.argv[2], sys.argv[3]
LAY = ImageFont.Layout.RAQM
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
W_ = 34
def row(t): return "│ " + t + " " * (W_ - 4 - len(t)) + " │"
SAMPLE = ["╭─ top " + "─" * (W_ - 8) + "╮",
          row("cpu ▁▂▃▅▆▇█▇▅▃▂▁   42%"),
          row("net ⣀⣠⣤⣴⣶⣾⣿⣷⣦⣄⣀   1.2M"),
          "├─────────┬──────────┬" + "─" * (W_ - 23) + "┤",
          "│ 4021    │ node     │ " + "▓▓▒▒░ 31%".ljust(W_ - 25) + " │",
          "╰─────────┴──────────┴" + "─" * (W_ - 23) + "╯",
          "\ue0a0 main \ue0b0 ❯ git push  0O 1lI {}"]
def pane(fp, title, var=None, size=26):
    f = ImageFont.truetype(fp, size, layout_engine=LAY)
    if var: f.set_variation_by_axes(var)
    lh = int(size * 2398 / 2048)
    img = Image.new("RGB", (int(size * 0.55 * 34) + 40, lh * len(SAMPLE) + 60), (13, 16, 23)); d = ImageDraw.Draw(img)
    d.text((16, 10), title, font=lab, fill=(170, 179, 197))
    for i, l in enumerate(SAMPLE):
        d.text((16, 40 + i * lh), l, font=f, fill=(233, 237, 245))
    return img
a = pane(base, "Inconsolata 3.001 (base)", [400, 100]); b = pane(f"{nd}/NickelMono-Regular.ttf", "Nickel Mono 1.000")
im = Image.new("RGB", (a.width + b.width + 12, max(a.height, b.height)), "white"); im.paste(a, (0, 0)); im.paste(b, (a.width + 12, 0))
im.save(f"{out}/nickel-before-after.png")
W = ["ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"]
im = Image.new("RGB", (1400, 60 * len(W) + 20), "white"); d = ImageDraw.Draw(im)
for i, w in enumerate(W):
    for j, it in enumerate(("", "Italic")):
        name = (w if w != "Regular" else "") + it or "Regular"
        if w == "Regular" and it: name = "Italic"
        f = ImageFont.truetype(f"{nd}/NickelMono-{name}.ttf", 30, layout_engine=LAY)
        d.text((10 + j * 700, 10 + i * 60), f"{w}{' Italic' if it else ''}: Hamburg 0O1lI", font=f, fill=0)
im.save(f"{out}/nickel-styles.png")
im = Image.new("RGB", (1000, 230), "white"); d = ImageDraw.Draw(im)
f = ImageFont.truetype(f"{nd}/NickelMono-Regular.ttf", 64, layout_engine=LAY)
d.text((10, 10), "0O 2001 *~^ 'x'", font=f, fill=0); d.text((640, 40), "default", font=lab, fill=(120, 120, 120))
d.text((10, 120), "0O 2001 *~^ 'x'", font=f, fill=0, features=["ss01", "ss02", "ss03"]); d.text((640, 150), "ss01 ss02 ss03", font=lab, fill=(120, 120, 120))
im.save(f"{out}/nickel-features.png")
