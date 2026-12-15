"""compare.py SPEC.json -- before/after pictures for docs and specimens.
Each block: a label, then text laid out on a terminal grid (cell = advance x line height),
optionally with faint cell lines, so it is easy to see what fits the cell."""
import sys, json
from PIL import Image, ImageDraw, ImageFont

spec = json.load(open(sys.argv[1]))
size = spec.get("size", 28)
scale = spec.get("scale", 1)
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(14 * scale))
fg, bg, gridc, labc = spec.get("fg", 20), spec.get("bg", 255), spec.get("gridc", 228), spec.get("labc", 90)
blocks = []
for b in spec["blocks"]:
    f = ImageFont.truetype(b["font"], int(size * scale), layout_engine=ImageFont.Layout.RAQM)
    if b.get("wght"): f.set_variation_by_axes([b["wght"]])
    a, d = f.getmetrics()
    cw = f.getlength("0")
    cols = max(len(l) for l in b["text"])
    blocks.append((b, f, a + d, cw, cols))
pad = int(16 * scale)
W = int(max(cw * cols for _, _, _, cw, cols in blocks)) + 2 * pad
H = sum(int(22 * scale) + lh * len(b["text"]) + pad for b, _, lh, _, _ in blocks) + pad
img = Image.new("L", (W, H), bg); dr = ImageDraw.Draw(img)
y = pad
for b, f, lh, cw, cols in blocks:
    dr.text((pad, y), b["label"], font=lab, fill=labc); y += int(22 * scale)
    if b.get("grid", spec.get("grid", False)):
        for r in range(len(b["text"]) + 1):
            dr.line([(pad, y + r * lh), (pad + cols * cw, y + r * lh)], fill=gridc)
        for c in range(cols + 1):
            dr.line([(pad + c * cw, y), (pad + c * cw, y + len(b["text"]) * lh)], fill=gridc)
    for i, line in enumerate(b["text"]):
        feats = b.get("features")
        if b.get("percell"):
            for j, ch in enumerate(line):
                dr.text((pad + j * cw, y + i * lh), ch, font=f, fill=fg, features=feats)
        else:
            dr.text((pad, y + i * lh), line, font=f, fill=fg, features=feats)
    y += lh * len(b["text"]) + pad
img.save(spec["out"]); print(spec["out"], img.size)
