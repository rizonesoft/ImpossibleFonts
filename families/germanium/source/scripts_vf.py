"""Fit the additional alphabets at both ends of Gelasio's weight axis."""

from copy import deepcopy

from alphabets import extend
from build_germanium import set_var

# Gelasio drew these three as signs of mathematics and of measure: a pi of another weight, a mu with a dropped tail and
# a Delta whose tip stands above the capitals. Its other Greek letters fit and stay.
REDRAWN = "Δπμ"


def targets(font, ref):
    """Georgia lacks Cyrillic I with grave and modifier letter apostrophe."""
    widths = ref["widths"].copy()
    for accented, base in zip("Ѝѝ", "Ии"):
        widths.setdefault(str(ord(accented)), widths[str(ord(base))])
    cp = 0x02BC
    widths.setdefault(str(cp), font["hmtx"][font.getBestCmap()[cp]][0])
    return dict(ref, widths=widths)


def detach(font, letters):
    """Give each sign that is made of one of LETTERS an outline of its own, so that it keeps its drawing."""
    glyf, signs = font["glyf"], []
    for name in font.getGlyphOrder():
        if glyf[name].isComposite() and letters & {part.glyphName for part in glyf[name].components}:
            outline = deepcopy(glyf[glyf[name].components[0].glyphName])
            outline.coordinates, outline.endPtsOfContours, outline.flags = glyf[name].getCoordinates(glyf)
            outline.recalcBounds(glyf)
            glyf[name] = outline
            signs.append(name)
    return signs


def add_scripts(vf, light, heavy, ref0, ref1, italic):
    # Keep the existing variable layout tables. Append script lookups in
    # the same glyph order as the masters, with shared horizontal kerning.
    slope = "Italic" if italic else ""
    vf.ensureDecompiled()
    original = len(vf.getGlyphOrder())
    redrawn = [vf.getBestCmap()[ord(c)] for c in REDRAWN]
    signs = detach(light, set(redrawn))
    if signs != detach(heavy, set(redrawn)):
        raise ValueError("incompatible signs")
    bold_pairs = extend(heavy, targets(heavy, ref1), "Bold" + slope, defer=True, redraw=REDRAWN)
    extend(light, targets(light, ref0), slope, layout=vf, partner=bold_pairs, redraw=REDRAWN)
    order = light.getGlyphOrder()
    if order != heavy.getGlyphOrder() or order[:original] != vf.getGlyphOrder():
        raise ValueError("incompatible alphabet masters")
    for name in [*signs, *redrawn, *order[original:]]:
        a, b = light["glyf"][name], heavy["glyf"][name]
        if a.endPtsOfContours != b.endPtsOfContours or a.flags != b.flags:
            raise ValueError("incompatible contours for " + name)
        vf["glyf"][name] = a
        vf["hmtx"][name] = light["hmtx"][name]
        width_delta = heavy["hmtx"][name][0] - light["hmtx"][name][0]
        set_var(vf, name, b.coordinates - a.coordinates, width_delta)
    vf.setGlyphOrder(order)
    for target, source in zip(vf["cmap"].tables, light["cmap"].tables, strict=True):
        if target.isUnicode():
            target.cmap.update(source.cmap)
    vf["OS/2"].recalcUnicodeRanges(vf)
    vf["OS/2"].ulCodePageRange1 |= 12
