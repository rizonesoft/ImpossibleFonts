"""Fit the Greek and Cyrillic of a variable donor into one style of Barium, Copper, Iridium or Francium.

The capitals and the small letters are scaled apart, each to our own height and letter width, and the donor's weight
axis is set so that the scaled stem equals ours. The advances are those of the original font. Works on the respaced
font before hinting. The build stages this file for Copper, Iridium and Francium too."""
import copy
import io
from itertools import product
import math
import unicodedata

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildSingleSubstSubtable, buildValue
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.builder import buildVarData
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
import pathops
import uharfbuzz as hb

UPPER = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
CYRILLIC = UPPER + UPPER.lower()
GREEK = ("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"
         "\u0384\u0385")
SAME = {0x37E: 0x3B, 0x387: 0xB7}  # The Greek question mark and the raised dot are the Latin glyphs.
APOSTROPHE = {0x2BC: 0x2019}
PUNCT = ".,:;!?)]}»«\"'-\u2013\u2014’”“‘\u02bc"
QUOTES = "\"'’”“‘\u02bc"
PLAIN = {"Ѝ": "И", "ѝ": "и"}
SINGLE = "т"  # Its Bulgarian and Serbian form has three stems, which close up in the cell of the standard letter.
PAGES = {2: "cp1251", 3: "cp1253", 48: "cp869", 49: "cp866", 57: "cp855", 60: "cp737"}  # OS/2 bit of each page.
LANGUAGES = {"BGR ": "bg", "MKD ": "mk", "SRB ": "sr"}
EDGE = 0.02  # Least side bearing, as a part of the em, when a letter must be narrowed.
TAIL = 0.04  # Depth below the baseline, as a part of the em, from which a letter has a descender.
NEAR = 0.02  # Height, as a part of the em, within which a quote and a letter count as neighbours.
LEAST = 8  # Smallest kerning that is kept, in units.
SINGLE_STEM = 2  # A letter narrower than this many strokes has one upright stroke.
KNOT = 200  # Largest area of a knot, in square units.
GROWTH = 1.15  # Most that a letter grows toward an advance that is wider than its own.


def page_text(page):
    """Every printing character of a code page."""
    return [c for c in bytes(range(32, 256)).decode(page, "ignore") if c.isprintable()]


def path_of(glyphs, name, matrix=(1, 0, 0, 1, 0, 0)):
    """The outline of a glyph without overlaps."""
    path = pathops.Path()
    glyphs[name].draw(TransformPen(path.getPen(glyphSet=glyphs), matrix))
    path.simplify(fix_winding=True, keep_starting_points=False)
    return path


def bounds(glyphs, name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds


def contours_of(steps):
    contours = []
    for step in steps:
        if step[0] == "moveTo":
            contours.append(RecordingPen())
        contours[-1].value.append(step)
    return contours


def reach(steps, rows, across=1, up=1):
    """The first and last ink of a drawing on each row, or infinities where a row is empty."""
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    here = first = None
    for op, args in steps:
        if op == "moveTo":
            here = first = args[0]
            continue
        segments = decomposeQuadraticSegment(args) if op == "qCurveTo" else [args or (first,)]
        for points in segments:
            corners = np.array((here, *points), dtype=float) * (across, up)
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


def spread(room, around):
    """The least room on each row and on the rows AROUND it."""
    if not around:
        return room
    if around >= len(room):
        return np.full(len(room), room.min())
    return sliding_window_view(np.pad(room, around, constant_values=np.inf), 2 * around + 1).min(axis=1)


def aside(glyph, accents, rows):
    """The room between a letter and an accent on its left, or infinity where they share no row."""
    pen = RecordingPen()
    glyph.draw(pen, None)
    parts = [[], []]
    for i, contour in enumerate(contours_of(pen.value)):
        parts[i in accents] += contour.value
    room = reach(parts[0], rows)[0] - reach(parts[1], rows)[1]
    return room[np.isfinite(room)].min(initial=np.inf)


def outline_boxes(glyph):
    """The box of each contour of a TrueType glyph."""
    pen = RecordingPen()
    glyph.draw(pen, None)
    for contour in contours_of(pen.value):
        box = BoundsPen(None)
        contour.replay(box)
        yield box.bounds


def accents_of(glyphs, name, base):
    """The boxes of the contours that a letter has and its base letter, wherever it stands, has not."""
    shapes = []
    for one in (base, name):
        pen = DecomposingRecordingPen(glyphs)
        glyphs[one].draw(pen)
        shapes.append([])
        for contour in contours_of(pen.value):
            box = BoundsPen(None)
            contour.replay(box)
            x, y = box.bounds[:2]
            shape = [(op, [p and (round(p[0] - x), round(p[1] - y)) for p in points]) for op, points in contour.value]
            shapes[-1].append((shape, box.bounds))
    plain = [shape for shape, _ in shapes[0]]
    return [box for shape, box in shapes[1] if shape not in plain]


def stem(glyphs, name, slant=0):
    """The width of the leftmost stroke of a letter with a straight left stem."""
    path = path_of(glyphs, name, (1, 0, -math.tan(slant), 1, 0, 0))
    left, low, right, high = path.bounds
    y = low + (high - low) * 0.3
    cut = pathops.Path()
    pen = cut.getPen()
    pen.moveTo((left - 9, y))
    for point in ((right + 9, y), (right + 9, y + 2), (left - 9, y + 2)):
        pen.lineTo(point)
    pen.closePath()
    parts = pathops.op(path, cut, pathops.PathOp.INTERSECTION)
    first = min(parts.contours, key=lambda c: c.bounds[0])
    return first.bounds[2] - first.bounds[0]


def size(glyphs, name, slant=0):
    left, _, right, high = path_of(glyphs, name, (1, 0, -math.tan(slant), 1, 0, 0)).bounds
    return right - left, high


class Fit:
    """The donor's weight and scales that turn one of its letters into ours in stem, width and height."""

    def __init__(self, font, donor, letter, slant, location):
        ours, name = font.getGlyphSet(location=location), font.getBestCmap()[ord(letter)]
        theirs = donor.getBestCmap()[ord(letter)]
        width, height = size(ours, name, slant)
        self.stem = stem(ours, name, slant)
        axis = next(a for a in donor["fvar"].axes if a.axisTag == "wght")
        low, high = axis.minValue, axis.maxValue
        for _ in range(18):
            self.weight = (low + high) / 2
            self.glyphs = donor.getGlyphSet(location={"wght": self.weight})
            wide, tall = size(self.glyphs, theirs)
            self.sx, self.sy = width / wide, height / tall
            # Less than our stem only where the donor's axis ends too early.
            self.stroke = stem(self.glyphs, theirs) * self.sx
            if self.stroke < self.stem:
                low = self.weight
            else:
                high = self.weight


def cleaned(glyph):
    """The same glyph without the knots that a closing notch leaves."""
    path, pen = pathops.Path(), TTGlyphPen(None)
    glyph.draw(path.getPen(glyphSet=None), None)
    path.simplify(fix_winding=True, keep_starting_points=False)
    for contour in path.contours:
        if abs(contour.area) > KNOT:
            contour.draw(Cu2QuPen(pen, 1, reverse_direction=True))
    glyph = pen.glyph()
    glyph.coordinates.toInt(round=otRound)
    return glyph


def thicken(glyph, amount, still=()):
    """Move every edge that is not horizontal outward by half of AMOUNT, or inward when it is negative.

    The points at the top and bottom of a curve stay, so the letter keeps its height and its number of points. So do
    the points in STILL."""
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
        if i not in still:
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
    gap = foot - max((points[i][1] for i in range(len(points)) if i not in marks), default=-math.inf)
    drop = min(high - top, max(gap, 0) * 0.75)
    flat = min(1, (top - foot + drop) / (high - foot))
    for i in marks:
        x, y = points[i]
        new = foot - drop + (y - foot) * flat
        points[i] = x + (new - y) * slope, new


def regional(donor):
    """The donor's glyphs for each language system of its Cyrillic, as {language: {default glyph: other glyph}}."""
    table, result = donor["GSUB"].table, {}
    for script in table.ScriptList.ScriptRecord:
        if script.ScriptTag != "cyrl":
            continue
        for record in script.Script.LangSysRecord:
            for index in record.LangSys.FeatureIndex:
                found = table.FeatureList.FeatureRecord[index]
                if found.FeatureTag != "locl":
                    continue
                for i in found.Feature.LookupListIndex:
                    for sub in table.LookupList.Lookup[i].SubTable:
                        mapping = getattr(getattr(sub, "ExtSubTable", sub), "mapping", {})
                        result.setdefault(record.LangSysTag, {}).update(mapping)
    return result


def shaped(font, text, on, language):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = language
    hb.shape(font, buf, {"kern": on, "liga": False, "calt": False})
    return sum(p.x_advance for p in buf.glyph_positions)


def script_record(table, tag):
    """Give a script the features of the default script, one record for each feature tag."""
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
        # A tag must not stand twice in a script, because a shaper takes only one of the two.
        own = [i for i in lang.FeatureIndex if features[i].FeatureTag not in shared]
        lang.FeatureIndex = sorted([*own, *source.FeatureIndex])
        lang.FeatureCount = len(lang.FeatureIndex)
    return script


def walk(node):
    """The lookup records inside a contextual subtable."""
    if isinstance(node, (ot.SubstLookupRecord, ot.PosLookupRecord)):
        yield node
    elif isinstance(node, (list, tuple)):
        for item in node:
            yield from walk(item)
    elif hasattr(node, "__dict__"):
        for item in vars(node).values():
            if isinstance(item, (list, tuple)) or hasattr(item, "__dict__"):
                yield from walk(item)


def offer(font, forms):
    """Offer the regional shapes to text marked with their language. Their lookups run before all others."""
    table = font["GSUB"].table
    if getattr(table, "FeatureVariations", None):
        raise ValueError("feature variations are not renumbered")
    for record in table.FeatureList.FeatureRecord:
        record.Feature.LookupListIndex = [i + len(forms) for i in record.Feature.LookupListIndex]
    for lookup in table.LookupList.Lookup:
        for sub in lookup.SubTable:
            for holder in walk(getattr(sub, "ExtSubTable", sub)):
                holder.LookupListIndex += len(forms)
    table.LookupList.Lookup[:0] = [buildLookup([buildSingleSubstSubtable(forms[tag])]) for tag in sorted(forms)]
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    script = script_record(table, "cyrl")
    if script.LangSysRecord:
        raise ValueError("language systems exist")
    for lookup, tag in enumerate(sorted(forms)):
        feature = ot.FeatureRecord()
        feature.FeatureTag, feature.Feature = "locl", ot.Feature()
        feature.Feature.FeatureParams, feature.Feature.LookupListIndex = None, [lookup]
        feature.Feature.LookupCount = 1
        table.FeatureList.FeatureRecord.append(feature)
        table.FeatureList.FeatureCount = len(table.FeatureList.FeatureRecord)
        record = ot.LangSysRecord()
        record.LangSysTag, record.LangSys = tag, ot.LangSys()
        lang = record.LangSys
        lang.LookupOrder, lang.ReqFeatureIndex = None, 0xFFFF
        lang.FeatureIndex = [*script.DefaultLangSys.FeatureIndex, table.FeatureList.FeatureCount - 1]
        lang.FeatureCount = len(lang.FeatureIndex)
        script.LangSysRecord.append(record)
    script.LangSysCount = len(script.LangSysRecord)


class Master:
    """The new letters at one place of our own design space: a static font has one place, a variable font two."""

    def __init__(self, font, donor, data, slant, location):
        self.font, self.location, self.tilt = font, location, math.tan(slant)
        self.edge = round(EDGE * font["head"].unitsPerEm)
        self.fits = {kind: Fit(font, donor, letter, slant, location) for kind, letter in (("upper", "H"), ("lower", "n"))}
        # Descenders are as deep as that of our own p.
        ours, theirs = font.getGlyphSet(location=location), self.fits["lower"]
        depth = bounds(theirs.glyphs, donor.getBestCmap()[ord("p")])[1] * theirs.sy
        self.tail = min(1, bounds(ours, font.getBestCmap()[ord("p")])[1] / depth)
        self.shaper = hb.Font(hb.Face(data))
        self.shaper.set_variations({"wght": self.fits["lower"].weight})
        self.bearings, self.inks = {}, {}
        # A slant moves both letters of a pair alike on each row, so it does not change their distance.
        em = font["head"].unitsPerEm
        self.rows = np.arange(-0.6 * em, 1.6 * em, 2) + 0.5

    def draw(self, source, kind, advance, joined, base=None):
        """The glyph and its advance, with what each side gained over the donor.

        BASE is the letter without its accent. It alone decides the fit where the accent is wider, as on an iota."""
        fit = self.fits[kind]
        matrix = fit.sx, 0, 0, fit.sy, 0, 0
        if joined:
            shape = path_of(fit.glyphs, source, matrix)
            left, _, right, _ = shape.bounds
        else:
            # A variable glyph keeps the donor's points, which correspond from one weight to the next.
            shape = DecomposingRecordingPen(fit.glyphs)
            fit.glyphs[source].draw(TransformPen(shape, matrix))
            box = BoundsPen(None)
            shape.replay(box)
            left, _, right, _ = box.bounds
        whole, natural = (left, right), fit.glyphs[source].width * fit.sx
        if base and abs(fit.glyphs[base].width * fit.sx - natural) < 2:
            left, _, right, _ = (v * fit.sx for v in bounds(fit.glyphs, base))
        before, after, ink = left, natural - right, right - left
        advance = round(natural) if advance is None else advance
        single = ink < SINGLE_STEM * fit.stroke
        # The least bearings. A letter that leans out of its cell keeps its own overhang.
        least = min(before, self.edge), min(after, self.edge)
        spare = advance - ink - sum(least)
        if spare < 0:
            # Narrow the letter only when its ink does not fit with them.
            width, start = advance - sum(least), least[0]
        elif advance < natural:
            # The ink fits. Take what is missing from the side that has more.
            width, start = ink, least[0] + (before - least[0]) * spare / (before + after - sum(least))
        else:
            # Let the letter and its bearings grow into a wider advance. Share what is left between both sides.
            # A letter with one upright stroke keeps its size, because its stem is ours already.
            grown = 1 if single else min(max(advance / natural, 1), GROWTH)
            width, start = ink * grown, before * grown + (advance - natural * grown) / 2
        # Scale across, then give the upright strokes our own weight back. A letter with one upright only scales.
        squeeze, thicker = width / ink, 0
        if not single:
            squeeze = (width - fit.stem) / (ink - fit.stroke)
            thicker = fit.stem - fit.stroke * squeeze
        # The middle of a slanted letter stays over the middle of its advance at half the x-height.
        lean = -self.tilt * self.font["OS/2"].sxHeight / 2
        pen = TTGlyphPen(None)
        if joined:
            # The joined outline runs counterclockwise, and TrueType fills outer contours clockwise.
            shape.draw(Cu2QuPen(pen, 1, reverse_direction=True))
        else:
            shape.replay(pen)
        glyph = pen.glyph()
        points, first = glyph.coordinates, 0
        marks = accents_of(fit.glyphs, source, base) if base else []
        accents, beside, boxes = set(), set(), iter(outline_boxes(glyph))
        for number, end in enumerate(glyph.endPtsOfContours):
            part = range(first, end + 1)
            box = [v / s for v, s in zip(next(boxes), (fit.sx, fit.sy) * 2)]
            if any(max(abs(a - b) for a, b in zip(box, mark)) < 2 for mark in marks):
                accents.update(part)
                beside.add(number)
            first = end + 1
        if min(y for _, y in points) > self.font["OS/2"].sxHeight / 2:
            accents = set(range(len(points)))  # An accent that stands by itself.
        apart = aside(glyph, beside, self.rows) if beside else np.inf
        moved = start + thicker / 2 - left * squeeze
        for part in ([i for i in range(len(points)) if i not in accents], sorted(accents)):
            if not part:
                continue
            # An accent keeps its shape and stays over the same place of its letter.
            middle = (min(points[i][0] for i in part) + max(points[i][0] for i in part)) / 2
            scale, shift = (1, middle * squeeze + moved - middle) if part[0] in accents else (squeeze, moved)
            for i in part:
                points[i] = points[i][0] * scale + shift, points[i][1]
        thicken(glyph, thicker, accents)
        # A capital has its accent on the left. It keeps the donor's distance, also where the letter was narrowed.
        close = apart - aside(glyph, beside, self.rows) if apart < np.inf else 0
        for i in accents if close > 0 else ():
            points[i] = points[i][0] - close, points[i][1]
        if min(y for _, y in points) < -TAIL * self.font["head"].unitsPerEm:
            for i, (x, y) in enumerate(points):
                points[i] = x, y * self.tail if y < 0 else y
        settle(points, accents, self.font["OS/2"].usWinAscent, -self.font["OS/2"].usWinDescent)
        for i, (x, y) in enumerate(points):
            points[i] = x + y * self.tilt + lean, y
        glyph.coordinates.toInt(round=otRound)
        if joined:
            glyph = cleaned(glyph)
        # The gains hold for the outline as it is, with its accent, set upright again.
        box = BoundsPen(None)
        glyph.draw(TransformPen(box, (1, 0, -self.tilt, 1, -lean, 0)), None)
        return glyph, advance, (box.bounds[0] - whole[0], advance - box.bounds[2] - natural + whole[1])

    def ink(self, name, draw, advance, source, kind):
        """Record what our glyph and the donor's letter cover on each row."""
        fit, sides = self.fits[kind], []
        for paint, across, up, width in ((draw, 1, 1, advance),
                                         (fit.glyphs[source].draw, fit.sx, fit.sy, fit.glyphs[source].width * fit.sx)):
            pen = DecomposingRecordingPen(fit.glyphs)
            paint(pen)
            left, right = reach(pen.value, self.rows, across, up)
            sides.append((left, width - right))
        self.inks[name] = sides

    def short(self, a, b, given, found, around=0):
        """How much room the glyphs A and B lack.

        They may stand as close as the donor's letters do, and no closer unless they keep the least bearing. A quote
        always keeps it, also from what stands within AROUND rows above or below it. The donor lets one touch ї."""
        # Rows of different height are compared with the letters set upright.
        lean = self.rows * self.tilt if around else 0
        ours, theirs = ((spread(self.inks[a][i][1] + lean, around) + self.inks[b][i][0] - lean).min() for i in (0, 1))
        if math.isinf(ours):
            return 0  # They share no row, like a spacing accent and a low letter.
        return max(0, math.ceil((self.edge if around else min(theirs + given, self.edge)) - ours - found))

    def kept(self, c, source, kind):
        """The same gains for a character that keeps our own drawing."""
        fit, name = self.fits[kind], self.font.getBestCmap()[ord(c)]
        glyphs = self.font.getGlyphSet(location=self.location)
        a, box = bounds(fit.glyphs, source), BoundsPen(glyphs)
        # Upright, as the donor is, about the middle of the x-height.
        lean = self.tilt * self.font["OS/2"].sxHeight / 2
        glyphs[name].draw(TransformPen(box, (1, 0, -self.tilt, 1, lean, 0)))
        b = box.bounds
        self.bearings[c] = (b[0] - a[0] * fit.sx,
                            glyphs[name].width - b[2] - (fit.glyphs[source].width - a[2]) * fit.sx)
        flat = DecomposingRecordingPen(glyphs)
        glyphs[name].draw(flat)
        self.ink(name, flat.replay, glyphs[name].width, source, kind)

    def kern(self, a, b, language="ru"):
        """The donor's own kerning at our size."""
        value = shaped(self.shaper, a + b, True, language) - shaped(self.shaper, a + b, False, language)
        return value * sum(self.fits["lower" if c.islower() else "upper"].sx for c in (a, b)) / 2

    def gap(self, a, b, value):
        """The kerning that gives the pair the donor's gap."""
        return otRound(value - self.bearings[a][1] - self.bearings[b][0])


def appended(store, rows):
    """Add one row of deltas for each item to a variation store of one region. Return the first variation index."""
    if store.VarRegionList.RegionCount != 1:
        raise ValueError("expected one variation region")
    store.VarData.append(buildVarData([0], [[row] for row in rows], optimize=False))
    store.VarDataCount = len(store.VarData)
    return (store.VarDataCount - 1) << 16


def device(index):
    result = ot.Device()
    result.StartSize, result.EndSize, result.DeltaFormat = index >> 16, index & 0xFFFF, 0x8000
    return result


def extend(font, widths, path, letters, log, plain=()):
    """Add the letters, their mapping, regional shapes, kerning, classes and coverage bits.

    WIDTHS gives the advance of each character of the original. Without any the letters keep the
    donor's proportions. PLAIN names the letters that the original lacks, each with the letter whose advance it takes."""
    with open(path, "rb") as stream:
        data = stream.read()
    donor = TTFont(io.BytesIO(data))
    theirs, cmap = donor.getBestCmap(), dict(font.getBestCmap())
    slant, variable = math.radians(-font["post"].italicAngle), "fvar" in font
    places = [{}]
    if variable:
        [axis] = font["fvar"].axes
        if axis.defaultValue != axis.minValue:
            raise ValueError("expected the default at the light end of the axis")
        places = [{axis.axisTag: axis.minValue}, {axis.axisTag: axis.maxValue}]
    masters = [Master(font, donor, data, slant, place) for place in places]
    for place, master in zip(places, masters):
        for kind, fit in master.fits.items():
            log.append(f"  Greek and Cyrillic, {kind}{f' at {place}' if place else ''}: donor weight {fit.weight:.0f}, "
                       f"scale {fit.sx:.3f} by {fit.sy:.3f}, stem {fit.stroke:.0f} for {fit.stem:.0f}")
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    names, forms, changes = {}, {}, {}
    swaps = regional(donor) if set(letters) & set(CYRILLIC) else {}
    standard = swaps.pop("RUS ", None)
    if standard is not None:
        # This donor draws the Bulgarian shapes by default and the standard ones for Russian.
        if swaps:
            raise ValueError("unexpected regional shapes")
        swaps = {"BGR ": {other: default for default, other in standard.items()}}

    def put(name, source, kind, advance, c, base=None):
        drawn = [master.draw(source, kind, advance, not variable, base) for master in masters]
        glyph, width, _ = drawn[0]
        glyf[name] = glyph
        glyph.recalcBounds(glyf)
        metrics[name] = width, glyph.xMin
        for master, (outline, wide, gains) in zip(masters, drawn):
            if c:
                master.bearings[c] = gains
            master.ink(name, lambda pen: outline.draw(pen, None), wide, source, kind)
        if variable:
            glyph.flags[0] |= 0x40  # The donor's contours overlap.
            other, wide, _ = drawn[1]
            if other.endPtsOfContours != glyph.endPtsOfContours or list(other.flags)[1:] != list(glyph.flags)[1:]:
                raise ValueError(f"points of {name} do not correspond")
            moves = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(glyph.coordinates, other.coordinates)]
            font["gvar"].variations[name] = [TupleVariation(
                {axis.axisTag: (0, 1.0, 1.0)}, [*moves, (0, 0), (wide - width, 0), (0, 0), (0, 0)])]
            changes[name] = wide - width

    kinds = {c: "lower" if c.islower() else "upper" for c in letters}
    for c in letters:
        cp = ord(c)
        source = theirs[cp]
        source = (standard or {}).get(source, source) if c in CYRILLIC else source
        if cp in cmap:
            for master in masters:
                master.kept(c, source, kinds[c])
            names[c] = cmap[cp]
            continue
        names[c] = name = f"uni{cp:04X}"
        if name in metrics:
            raise ValueError(f"already drawn {name}")
        bare = unicodedata.normalize("NFD", c)[0]
        base = theirs[ord(bare)] if bare != c and bare in letters else None
        advance = widths.get(ord(dict(plain).get(c, c)))
        if widths and advance is None:
            raise ValueError(f"no measured width for {name}")
        put(name, source, kinds[c], advance, c, base)
        for tag, swap in swaps.items():
            if source in swap and c not in SINGLE:
                other = f"{name}.locl{tag.strip()}"
                put(other, swap[source], kinds[c], metrics[name][0], None, swap.get(base, base))
                forms.setdefault(tag, {})[name] = other
    added = {ord(c): n for c, n in names.items() if ord(c) not in cmap}
    extra = []
    for new, old in {**(SAME if "α" in letters else {}), **APOSTROPHE}.items():
        if new in cmap:
            continue
        added[new] = cmap[old]
        width, left = metrics[cmap[old]]
        room = widths.get(new, width) - width
        if room:
            # The original spaces this sign differently, so it gets a drawing of its own in the middle of that advance.
            added[new] = name = f"uni{new:04X}"
            glyf[name] = glyph = copy.deepcopy(glyf[cmap[old]])
            shift = round(room / 2)
            if glyph.isComposite():
                for part in glyph.components:
                    part.x += shift
            else:
                glyph.coordinates.translate((shift, 0))
            glyph.recalcBounds(glyf)
            metrics[name] = width + room, left + shift
            extra.append(name)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.update(added)
    font.setGlyphOrder(glyf.glyphOrder)
    font["post"].extraNames = []
    new = [n for n in {**{names[c]: 1 for c in names}, **{f: 1 for m in forms.values() for f in m.values()},
                       **dict.fromkeys(extra)}
           if n not in cmap.values()]
    font["GDEF"].table.GlyphClassDef.classDefs.update({n: 1 for n in new})
    if variable:
        table = font["HVAR"].table
        first = appended(table.VarStore, [changes[n] for n in new])
        table.AdvWidthMap.mapping.update({n: first + i for i, n in enumerate(new)})
    for tag, wanted in (("cyrl", CYRILLIC), ("grek", GREEK)):
        if set(letters) & set(wanted):
            for key in ("GSUB", "GPOS"):
                script_record(font[key].table, tag)
    if forms:
        offer(font, forms)
    pairs = kerning(font, masters, letters, names, theirs, forms, cmap, variable)
    mapped = font.getBestCmap().keys()
    blocks = {bit for bit, wanted in ((7, GREEK), (9, CYRILLIC)) if {ord(c) for c in wanted} <= mapped}
    font["OS/2"].setUnicodeRanges(font["OS/2"].getUnicodeRanges() | blocks)
    pages = {bit for bit, page in PAGES.items() if {ord(c) for c in page_text(page)} <= mapped}
    font["OS/2"].setCodePageRanges(font["OS/2"].getCodePageRanges() | pages)
    log.append(f"  {len(added)} characters added, {sum(map(len, forms.values()))} regional shapes, {pairs} kerned pairs")


def kerning(font, masters, letters, names, theirs, forms, before, variable):
    """Append the donor's kerning as one lookup of the kern feature. Two characters of the release keep their spacing."""
    cmap, known = font.getBestCmap(), dict(names)
    for c in PUNCT:
        if ord(c) in cmap and ord(c) in theirs and (c not in "\u02bc" or cmap[ord(c)] != cmap[ord("’")]):
            known[c] = cmap[ord(c)]
            for master in masters:
                master.kept(c, theirs[ord(c)], "lower")
    values = {}
    for group in (GREEK, CYRILLIC):
        members = [c for c in letters if c in group]
        for a, b in product([*members, *(c for c in PUNCT if c in known)], repeat=2):
            if a in PUNCT and b in PUNCT or ord(a) in before and ord(b) in before:
                continue
            given = [master.kern(a, b) for master in masters]
            found = [0] * len(masters)
            if max(map(abs, given)) >= LEAST:
                found = [master.gap(a, b, value) for master, value in zip(masters, given)]
            if max(map(abs, found)) < LEAST:
                found = [0] * len(masters)
            if a not in PUNCT and b not in PUNCT:
                # One value serves every language, so that a language tag never moves a line break.
                need = [master.short(known[a], known[b], kern, value) for master, kern, value in zip(masters, given, found)]
                for tag, swap in forms.items():
                    left, right = swap.get(known[a], known[a]), swap.get(known[b], known[b])
                    if (left, right) != (known[a], known[b]):
                        need = [max(least, master.short(left, right, master.kern(a, b, LANGUAGES[tag]), value))
                                for least, master, value in zip(need, masters, found)]
                found = [value + more for value, more in zip(found, need)]
            elif a in QUOTES or b in QUOTES:
                # Between small letters the apostrophe is part of a word, and no letter may slide under it.
                inside = bool({a, b} & {"’", "\u02bc"}) and (a + b).strip("’\u02bc").islower()
                around = len(masters[0].rows) if inside else round(NEAR * font["head"].unitsPerEm / 2)
                found = [value + master.short(known[a], known[b], kern, value, around)
                         for master, kern, value in zip(masters, given, found)]
            if any(found):
                for left in {known[a], *(m[known[a]] for m in forms.values() if known[a] in m)}:
                    for right in {known[b], *(m[known[b]] for m in forms.values() if known[b] in m)}:
                        values[left, right] = found
    if not values:
        raise ValueError("donor without kerning")
    first = appended(font["GDEF"].table.VarStore, [b - a for a, b in values.values()]) if variable else 0
    pairs = {pair: (buildValue({"XAdvance": found[0], **({"XAdvDevice": device(first + i)} if variable else {})}), None)
             for i, (pair, found) in enumerate(values.items())}
    table = font["GPOS"].table
    table.LookupList.Lookup.append(buildLookup(buildPairPosGlyphs(pairs, font.getReverseGlyphMap())))
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    kerns = {id(r.Feature): r.Feature for r in table.FeatureList.FeatureRecord if r.FeatureTag == "kern"}
    if not kerns:
        raise ValueError("no kern feature")
    for feature in kerns.values():
        feature.LookupListIndex.append(table.LookupList.LookupCount - 1)
        feature.LookupCount = len(feature.LookupListIndex)
    return len(pairs)
