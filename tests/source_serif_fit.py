"""How the letters of Source Serif 4 must stand in Calcium and Germanium."""
from functools import lru_cache
from itertools import pairwise
from pathlib import Path
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
import numpy as np
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
# The letters of Gelasio that Germanium has from the donor since 1.106. Its other Greek capitals stay.
REDRAWN = "Δπμ"
KEPT = "ΑΒΕΖΗΙΚΜΝΟΡΣΤΥΧΩ"
sys.path.insert(0, str(ROOT / "families/platinum/source"))
from cyrillic_urw import reach  # noqa: E402  a second reading of the ink, apart from the one in the recipe


@lru_cache
def donor(italic, bold):
    """The advance and the ink of every donor letter in a language, at the text size."""
    path = ROOT / "families/silicon/source/base" / f"SourceSerif4{'-Italic' if italic else ''}[opsz,wght].ttf"
    location = {"opsz": 12, "wght": 700 if bold else 400}
    font, shaper = TTFont(path), hb.Font(hb.Face(path.read_bytes()))
    shaper.set_variations(location)
    glyphs = font.getGlyphSet(location=location)

    @lru_cache(None)
    def letter(c, language):
        buffer = hb.Buffer()
        buffer.add_str(c)
        buffer.guess_segment_properties()
        buffer.language = language
        hb.shape(shaper, buffer)
        name = font.getGlyphName(buffer.glyph_infos[0].codepoint)
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        return glyphs[name].width, *pen.bounds

    return letter


def unlike(font, chars, italic, bold):
    """The letters whose outline is not the donor's, made as high as the family and set in the middle of its advance."""
    path = ROOT / "families/silicon/source/base" / f"SourceSerif4{'-Italic' if italic else ''}[opsz,wght].ttf"
    source = TTFont(path)
    glyphs, ours = source.getGlyphSet(location={"opsz": 12, "wght": 700 if bold else 400}), font.getGlyphSet()
    letter, wrong = donor(italic, bold), []
    for c in chars:
        lines = []
        for face, cmap in ((glyphs, source.getBestCmap()), (ours, font.getBestCmap())):
            pen = DecomposingRecordingPen(face)
            face[cmap[ord(c)]].draw(pen)
            lines.append([(op, args) for op, args in pen.value if op != "closePath"])
        sample = "x" if c.islower() else "H"
        natural = font["glyf"][font.getBestCmap()[ord(sample)]].yMax / letter(sample, "en")[4]
        advance, width = font["hmtx"][font.getBestCmap()[ord(c)]][0], letter(c, "el")[0]
        scale = min(natural, advance / width)
        theirs, mine = ([point for _, args in line for point in args] for line in lines)
        if ([op for op, _ in lines[0]] != [op for op, _ in lines[1]] or len(theirs) != len(mine)
                or any(abs(x * scale + (advance - width * scale) / 2 - a) > 2 or abs(y * natural - b) > 2
                       for (x, y), (a, b) in zip(theirs, mine))):
            wrong.append(c)
    return wrong


def donated(font, italic, bold):
    """The donor's kerning of two Greek letters of Germanium, in the size that they have in FONT."""
    path = ROOT / "families/silicon/source/base" / f"SourceSerif4{'-Italic' if italic else ''}[opsz,wght].ttf"
    shaper, letter, cmap = hb.Font(hb.Face(path.read_bytes())), donor(italic, bold), font.getBestCmap()
    shaper.set_variations({"opsz": 12, "wght": 700 if bold else 400})

    def first(text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        buffer.language = "el"
        hb.shape(shaper, buffer, {"liga": False})
        return buffer.glyph_positions[0].x_advance

    def size(c):
        sample = "x" if c.islower() else "H"
        natural = font["glyf"][cmap[ord(sample)]].yMax / letter(sample, "en")[4]
        return natural if c in KEPT else min(natural, font["hmtx"][cmap[ord(c)]][0] / letter(c, "el")[0])

    return lambda a, b: (first(a + b) - first(a)) * min(size(a), size(b))


def loose(faces, chars, pairs, italic, least=58):
    """The pairs of PAIRS that the kerning moves further apart than the donor does, or than LEAST units of room ask.

    FACES are the Regular and the Bold of a slope, which share their kerning. PAIRS gives the kerning of two characters.
    Room counts slantwise too, up to 64 rows above and below. Two units allow for rounding."""
    rows, limits = np.arange(-600, 2200) + 0.5, {}
    for bold, font in enumerate(faces):
        glyphs, cmap, inks, natural = font.getGlyphSet(), font.getBestCmap(), {}, donated(font, italic, bool(bold))
        for c in chars:
            pen = DecomposingRecordingPen(glyphs)
            glyphs[cmap[ord(c)]].draw(pen)
            left, right = reach(pen.value, 1, rows)
            near = np.lib.stride_tricks.sliding_window_view(np.pad(left, 64, constant_values=np.inf), 129).min(axis=1)
            inks[c] = near, right
        for a, b in pairs:
            gap = font["hmtx"][cmap[ord(a)]][0] + float((inks[b][0] - inks[a][1]).min())
            limits[a, b] = max(limits.get((a, b), -np.inf), least - gap, natural(a, b))
    return sorted(pair for pair, value in pairs.items() if value > limits[pair] + 2)


def misplaced(font, drawn, chars, language, italic, bold):
    """The letters that do not keep the donor's bearings, or that are narrower than three quarters of their nature.

    DRAWN gives the glyph name of a character. A letter is as high as those of the family, never wider than its height
    asks, and stands in its advance as it stands in the donor's. Four units allow for rounded points and for control
    points that lie outside the ink."""
    letter, glyf, wrong = donor(italic, bold), font["glyf"], []
    height = {sample: glyf[font.getBestCmap()[ord(sample)]].yMax / letter(sample, "en")[4] for sample in "Hx"}
    for c in chars:
        name = drawn(c)
        advance, (width, left, _, right, _) = font["hmtx"][name][0], letter(c, language)
        natural = height["x" if c.islower() else "H"]
        scale = min(natural, advance / width)
        start = (advance - width * scale) / 2
        if (abs(glyf[name].xMin - start - left * scale) > 4 or abs(glyf[name].xMax - start - right * scale) > 4
                or scale < 0.75 * natural):
            wrong.append(c)
    return wrong


def crowded(font, shape, groups, least=56):
    """The pairs whose ink comes closer than LEAST on a row where both have some. SHAPE is the shaper of the caller."""
    glyphs, rows = font.getGlyphSet(), np.arange(-600, 2200) + 0.5
    names = font.getGlyphOrder()
    seen, close = {}, []

    def ink(gid):
        if gid not in seen:
            pen = DecomposingRecordingPen(glyphs)
            glyphs[names[gid]].draw(pen)
            seen[gid] = reach(pen.value, 1, rows)
        return seen[gid]

    for language, chars in groups:
        for number, first in enumerate(chars):
            # One line has the letter before and after each other one, so two letters are read from it both ways.
            text = "".join(first + other for other in chars[number:]) + first
            line = shape(text, language)
            if len(line) != len(text):
                raise ValueError(f"{language}: letters of {first} merge")
            inks = [ink(glyph[0]) for glyph in line]
            left, right = np.array([one[1] for one in inks[:-1]]), np.array([one[0] for one in inks[1:]])
            room = [a[1] + b[2] - a[2] for a, b in pairwise(line)]
            gaps = room + (right - left).min(axis=1)
            close += [(language, text[at:at + 2]) for at in np.flatnonzero(gaps < least)]
    return sorted(set(close))
