"""Fit the Cyrillic of the matching URW++ style into Platinum, Boron or Cerium.

The TeX Gyre bases descend from the same URW++ designs, so the donor letters need no change of scale or weight, only
the advances of the original font. Kerned pairs keep the gap that the donor gives them, and a pair whose letters would
stand closer in their new cells than in the donor gets kerning that opens it. Works on the respaced font."""
import io
from itertools import product
import math
import unicodedata

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildValue
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
import numpy as np
import uharfbuzz as hb

UPPER = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
LETTERS = UPPER + UPPER.lower()
APOSTROPHE = 0x2BC
# For a family whose original has no И with grave, as Bookman Old Style and Century Schoolbook.
PLAIN = {"Ѝ": "И", "ѝ": "и"}
PUNCT = ".,:;!?)]}»«\"'-\u2013\u2014’”“‘"
PAGES = {2: "cp1251", 49: "cp866", 57: "cp855"}  # OS/2 bit of each Cyrillic code page.
EDGE = 0.012  # Least side bearing, as a part of the em, when a letter must be narrowed.
GROWTH = 1.15  # Most that a letter grows toward an advance that is wider than its own.


def page_text(page):
    """Every printing character of a code page."""
    return [c for c in bytes(range(32, 256)).decode(page, "ignore") if c.isprintable()]


def bounds(glyphs, name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds


def contours(glyphs, name):
    """The drawing of a donor letter, one recording for each contour."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    result = []
    for step in pen.value:
        if step[0] == "moveTo":
            result.append([])
        result[-1].append(step)
    return result


def span(steps):
    pen = BoundsPen(None)
    for name, points in steps:
        getattr(pen, name)(*points)
    return pen.bounds


def drawing(glyphs, letters, c):
    """The steps and advance of a letter.

    P052 Roman and Bold draw U+045D without the lower left serif of their own U+0438. The letter is therefore the
    donor's U+0438 under the donor's grave, which keeps its place over the middle of the letter."""
    parts = contours(glyphs, letters[ord(c)])
    if c != "ѝ":
        return [step for part in parts for step in part], glyphs[letters[ord(c)]].width
    base = contours(glyphs, letters[ord("и")])
    top = max(span(part)[3] for part in base)
    [grave] = [part for part in parts if span(part)[1] > top]
    whole = span([s for part in parts if part is not grave for s in part])
    plain = span([s for part in base for s in part])
    shift = (plain[0] + plain[2] - whole[0] - whole[2]) / 2
    moved = DecomposingRecordingPen(None)
    pen = TransformPen(moved, (1, 0, 0, 1, shift, 0))
    for name, points in grave:
        getattr(pen, name)(*points)
    return [s for part in base for s in part] + moved.value, glyphs[letters[ord("и")]].width


def thicken(glyph, amount):
    """Move every edge that is not horizontal outward by half of AMOUNT, or inward when it is negative.

    The points at the top and bottom of a curve stay, so the letter keeps its height and its number of points."""
    points, start = glyph.coordinates, 0
    moves = []
    for end in glyph.endPtsOfContours:
        ring = [points[i] for i in range(start, end + 1)]
        for i, (x, y) in enumerate(ring):
            # Outer contours run clockwise, so an edge that rises has the outside on its left.
            # A nearly flat edge, such as the foot of a serif, is no side: its ends move with the edges that rise.
            (px, py), (nx, ny) = ring[i - 1], ring[(i + 1) % len(ring)]
            edges = (x - px, y - py), (nx - x, ny - y)
            rises = {1 if dy > 0 else -1 for dx, dy in edges if abs(dy) > abs(dx) / 10}
            if len(rises) == 1:
                moves.append(-amount / 2 * rises.pop())
                continue
            # Both edges leave a corner up or both leave it down. Where they also leave it to one side, it is the tip of
            # a serif, which moves outward with its stroke, or a notch, which closes. The top of a curve stays.
            sides = {(b > x) - (b < x) for b in (px, nx)} - {0}
            tip = 1 if edges[0][0] * edges[1][1] < edges[0][1] * edges[1][0] else -1
            moves.append(-amount / 2 * sides.pop() * tip if len(sides) == 1 and rises else 0)
        start = end + 1
    for i, move in enumerate(moves):
        points[i] = points[i][0] + move, points[i][1]


def settle(points, marks, top, bottom, slope=0):
    """Bring a letter into the line box. MARKS are the points of its accents.

    What lies below the baseline shortens. An accent moves down, by three quarters of its distance from the letter at
    most, and then flattens."""
    low = min(y for _, y in points)
    if low < bottom:
        for i, (x, y) in enumerate(points):
            if y < 0:
                points[i] = x + (y * bottom / low - y) * slope, y * bottom / low
    high = max(y for _, y in points)
    if high <= top or not marks:
        return
    foot = min(points[i][1] for i in marks)
    gap = foot - max(points[i][1] for i in range(len(points)) if i not in marks)
    drop = min(high - top, max(gap, 0) * 0.75)
    flat = min(1, (top - foot + drop) / (high - foot))
    for i in marks:
        x, y = points[i]
        new = foot - drop + (y - foot) * flat
        points[i] = x + (new - y) * slope, new


def kern(font, text):
    """How much kerning changes the first advance."""
    result = []
    for on in (True, False):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, {"kern": on, "liga": False})
        result.append(sum(p.x_advance for p in buf.glyph_positions))
    return result[0] - result[1]


def reach(steps, scale, rows):
    """The first and last ink of a drawing on each row, or infinities where a row is empty."""
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    here = first = None
    for op, args in steps:
        if op == "moveTo":
            here = first = args[0]
            continue
        segments = decomposeQuadraticSegment(args) if op == "qCurveTo" else [args or (first,)]
        for points in segments:
            corners = np.array((here, *points), dtype=float) * scale
            degree = len(corners) - 1
            t = np.linspace(0, 1, 2 if degree == 1 else 17)[:, None]
            line = sum(math.comb(degree, i) * (1 - t) ** (degree - i) * t**i * p for i, p in enumerate(corners))
            for (x0, y0), (x1, y1) in zip(line, line[1:]):
                i, j = np.searchsorted(rows, sorted((y0, y1)))
                if i < j:
                    x = x0 + (rows[i:j] - y0) * (x1 - x0) / (y1 - y0)
                    left[i:j], right[i:j] = np.minimum(left[i:j], x), np.maximum(right[i:j], x)
            here = points[-1]
    return left, right


def script_record(table, tag):
    """Give a script the features of the default script, one record for each feature tag.

    TeX Gyre Pagella has a Cyrillic script that lists the size feature alone, which hides kerning from its letters.
    A tag must not stand twice in a script, because a shaper takes only one of the two."""
    found = {r.ScriptTag: r.Script for r in table.ScriptList.ScriptRecord}
    source = (found.get("DFLT") or found["latn"]).DefaultLangSys
    if tag not in found:
        record = ot.ScriptRecord()
        record.ScriptTag, record.Script = tag, ot.Script()
        record.Script.LangSysRecord, record.Script.LangSysCount = [], 0
        record.Script.DefaultLangSys = lang = ot.LangSys()
        lang.LookupOrder, lang.ReqFeatureIndex, lang.FeatureIndex = None, 0xFFFF, []
        table.ScriptList.ScriptRecord.append(record)
        table.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
        table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)
        found[tag] = record.Script
    script, features = found[tag], table.FeatureList.FeatureRecord
    shared = {features[i].FeatureTag for i in source.FeatureIndex}
    for lang in (script.DefaultLangSys, *(r.LangSys for r in script.LangSysRecord)):
        own = [i for i in lang.FeatureIndex if features[i].FeatureTag not in shared]
        lang.FeatureIndex = sorted([*own, *source.FeatureIndex])
        lang.FeatureCount = len(lang.FeatureIndex)


def extend(font, widths, path, plain=()):
    """Add the letters, their mapping, kerning, classes and coverage bits.

    PLAIN names the letters that the original lacks, each with the letter whose advance it takes."""
    with open(path, "rb") as stream:
        data = stream.read()
    donor = TTFont(io.BytesIO(data))
    shaper = hb.Font(hb.Face(data))
    source, letters = donor.getGlyphSet(), donor.getBestCmap()
    scale = font["head"].unitsPerEm / donor["head"].unitsPerEm
    edge = round(EDGE * font["head"].unitsPerEm)
    stem = donor["CFF "].cff.topDictIndex[0].Private.StdVW * scale
    glyf, metrics, cmap = font["glyf"], font["hmtx"].metrics, font.getBestCmap()
    slope = math.tan(math.radians(-font["post"].italicAngle))
    bearings, names = {}, {}
    for c in LETTERS:
        cp, name = ord(c), f"uni{ord(c):04X}"
        if cp in cmap or name in metrics:
            raise ValueError(f"already drawn {name}")
        steps, natural = drawing(source, letters, c)
        advance = widths.get(ord(dict(plain).get(c, c)))
        if advance is None:
            raise ValueError(f"no measured width for {name}")
        left, _, right, _ = (v * scale for v in span(steps))
        before, after = left, natural * scale - right
        ink, room = right - left, advance - (right - left)
        # The least bearings. An italic letter that leans out of its cell keeps its own overhang.
        least = min(before, edge), min(after, edge)
        spare = room - sum(least)
        if spare < 0:
            # Narrow the letter only when its ink does not fit with them.
            width, start = advance - sum(least), least[0]
        elif advance < natural * scale:
            # The ink fits. Take what is missing from the side that has more.
            width, start = ink, least[0] + (before - least[0]) * spare / (before + after - sum(least))
        else:
            # Let the letter and its bearings grow into a wider advance. Share what is left over between both sides.
            grown = min(max(advance / (natural * scale), 1), GROWTH)
            width, start = ink * grown, before * grown + (advance - natural * scale * grown) / 2
        # Scale across, then give the upright strokes their own weight back.
        sx = (width - stem) / (ink - stem)
        thicker = stem * (1 - sx)
        shift = start + thicker / 2 - left * sx
        pen = TTGlyphPen(None)
        curves = Cu2QuPen(pen, 1, reverse_direction=True)
        fitted = TransformPen(curves, (scale * sx, 0, 0, scale, shift, 0))
        for step, points in steps:
            getattr(fitted, step)(*points)
        glyph = pen.glyph()
        thicken(glyph, thicker)
        marks, first, body = set(), 0, unicodedata.normalize("NFD", c)[0]
        if body != c:
            above = span(drawing(source, letters, body)[0])[3] * scale - 2
            for end in glyph.endPtsOfContours:
                part = range(first, end + 1)
                if min(glyph.coordinates[i][1] for i in part) > above:
                    marks.update(part)
                first = end + 1
        settle(glyph.coordinates, marks, font["OS/2"].usWinAscent, -font["OS/2"].usWinDescent, slope)
        glyph.coordinates.toInt(round=otRound)
        glyf[name] = glyph
        glyph.recalcBounds(glyf)
        metrics[name] = advance, glyph.xMin
        bearings[c] = (glyph.xMin - before, advance - glyph.xMax - after)
        names[c] = name
    add = {ord(c): n for c, n in names.items()}
    if APOSTROPHE not in cmap:
        add[APOSTROPHE] = cmap[0x2019]
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.update(add)
    font.setGlyphOrder(glyf.glyphOrder)
    font["post"].extraNames = []
    if "GDEF" in font and font["GDEF"].table.GlyphClassDef:
        font["GDEF"].table.GlyphClassDef.classDefs.update({n: 1 for n in names.values()})
    glyphs = font.getGlyphSet()
    for c in PUNCT:
        a, b = bounds(source, letters[ord(c)]), bounds(glyphs, cmap[ord(c)])
        names[c] = cmap[ord(c)]
        bearings[c] = (b[0] - a[0] * scale,
                       metrics[names[c]][0] - b[2] - (source[letters[ord(c)]].width - a[2]) * scale)
    # The room between the inks of two letters, on rows that are two units apart.
    rows = np.arange(-1200, 2600, 2) + 0.5
    inks = {}
    for c in LETTERS:
        pen = DecomposingRecordingPen(glyphs)
        glyphs[names[c]].draw(pen)
        steps, natural = drawing(source, letters, c)
        inks[c] = (*reach(pen.value, 1, rows), metrics[names[c]][0]), (*reach(steps, scale, rows), natural * scale)

    def room(a, b, which):
        (_, end, advance), (start, _, _) = inks[a][which], inks[b][which]
        return (advance - end + start).min()

    pairs = {}
    for a, b in product(LETTERS + PUNCT, repeat=2):
        if a in PUNCT and b in PUNCT:
            continue
        given = kern(shaper, a + b) * scale
        value = otRound(given - bearings[a][1] - bearings[b][0]) if given else 0
        if abs(value) < 8:
            value = 0
        if a in LETTERS and b in LETTERS:
            # The letters may stand as close as the donor's do, and no closer unless they keep the least bearing.
            value += max(0, math.ceil(min(room(a, b, 1) + given, edge) - room(a, b, 0) - value))
        if value:
            pairs[names[a], names[b]] = buildValue({"XAdvance": value}), None
    if not pairs:
        raise ValueError("donor without Cyrillic kerning")
    table = font["GPOS"].table
    for layout in (font["GSUB"].table, table):
        script_record(layout, "cyrl")
    table.LookupList.Lookup.append(buildLookup(buildPairPosGlyphs(pairs, font.getReverseGlyphMap())))
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag == "kern":
            record.Feature.LookupListIndex.append(table.LookupList.LookupCount - 1)
            record.Feature.LookupCount += 1
    font["OS/2"].setUnicodeRanges(font["OS/2"].getUnicodeRanges() | {9})
    mapped = font.getBestCmap().keys()
    pages = {bit for bit, page in PAGES.items() if {ord(c) for c in page_text(page)} <= mapped}
    font["OS/2"].setCodePageRanges(font["OS/2"].getCodePageRanges() | pages)
    return pairs
