"""Fit the open donor's text cut to Calcium and retain language-specific forms."""
from copy import deepcopy
from math import ceil
from pathlib import Path
from itertools import product

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildSingleSubstSubtable, buildValue
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
import numpy as np
import uharfbuzz as hb

GREEK = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"
UPPER = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
CYRILLIC = UPPER + UPPER.lower()
PUNCT = ";΄΅·ʼ"


# A regional form that must shrink below this part of its natural width gives way to the plain letter.
NARROWEST = 0.75
# The kerning floor compares the ink of two letters on every row, and on each of these rows with the next ones above and below.
REACH = 32


def edges(glyphs, name, rows):
    """The first and last ink of a glyph on each row. An empty row holds infinities.

    ROWS are one unit apart. The rows that are REACH apart follow once more, each as wide as it is with its neighbours,
    so that two letters keep their distance slantwise too."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    here = first = None
    for op, args in pen.value:
        if op == "moveTo":
            here = first = args[0]
            continue
        for points in decomposeQuadraticSegment(args) if op == "qCurveTo" else [args or (first,)]:
            # Where the segment crosses each row: the roots of a t^2 + b t = row - y0, a line being a curve without a.
            (x0, y0), (x1, y1), (x2, y2) = here, points[0] if len(points) == 2 else np.add(here, points[-1]) / 2, points[-1]
            low, high = np.searchsorted(rows, (min(y0, y1, y2), max(y0, y1, y2)))
            a, b, c = y0 - 2 * y1 + y2, 2 * (y1 - y0), y0 - rows[low:high]
            with np.errstate(divide="ignore", invalid="ignore"):
                q = -(b + np.copysign(np.sqrt(b * b - 4 * a * c), b)) / 2
                for t in (c / q, q / a):
                    x = x0 + t * (2 * (x1 - x0) + t * (x0 - 2 * x1 + x2))
                    on = (t >= 0) & (t <= 1)
                    left[low:high] = np.where(on, np.minimum(left[low:high], x), left[low:high])
                    right[low:high] = np.where(on, np.maximum(right[low:high], x), right[low:high])
            here = points[-1]
    far = [np.pad(side[::REACH], 1, constant_values=end) for side, end in ((left, np.inf), (right, -np.inf))]
    return (np.concatenate([left, np.minimum.reduce([far[0][:-2], far[0][1:-1], far[0][2:]])]),
            np.concatenate([right, np.maximum.reduce([far[1][:-2], far[1][1:-1], far[1][2:]])]))



def register(table, script, feature, subtables, language=None):
    """Add a self-contained lookup without rebuilding existing Latin layout."""
    index = table.LookupList.LookupCount
    table.LookupList.Lookup.append(buildLookup(subtables))
    table.LookupList.LookupCount += 1
    item = ot.FeatureRecord()
    item.FeatureTag = feature
    item.Feature = ot.Feature()
    item.Feature.FeatureParams = None
    item.Feature.LookupCount = 1
    item.Feature.LookupListIndex = [index]
    features = table.FeatureList
    position = sum(r.FeatureTag <= feature for r in features.FeatureRecord)
    features.FeatureRecord.insert(position, item)
    features.FeatureCount += 1
    scripts = table.ScriptList
    target = None
    for record in scripts.ScriptRecord:
        if record.ScriptTag == script:
            target = record.Script
        for lang in [record.Script.DefaultLangSys, *(r.LangSys for r in record.Script.LangSysRecord)]:
            if lang:
                lang.FeatureIndex = [i + (i >= position) for i in lang.FeatureIndex]
                if position <= lang.ReqFeatureIndex < 65535:
                    lang.ReqFeatureIndex += 1
    if target is None:
        record = ot.ScriptRecord()
        record.ScriptTag = script
        target = record.Script = ot.Script()
        fallback = next(r.Script.DefaultLangSys for r in scripts.ScriptRecord if r.ScriptTag == "DFLT")
        target.DefaultLangSys = deepcopy(fallback)
        target.LangSysRecord = []
        target.LangSysCount = 0
        scripts.ScriptRecord.append(record)
        scripts.ScriptRecord.sort(key=lambda r: r.ScriptTag)
        scripts.ScriptCount += 1
    # A script or language record replaces the fallback rather than augmenting it.
    lang = deepcopy(target.DefaultLangSys)
    for i in lang.FeatureIndex.copy():
        previous = features.FeatureRecord[i]
        if previous.FeatureTag == feature:
            item.Feature.LookupListIndex[:0] = previous.Feature.LookupListIndex
            item.Feature.LookupCount = len(item.Feature.LookupListIndex)
            lang.FeatureIndex.remove(i)
    lang.FeatureIndex = sorted([*lang.FeatureIndex, position])
    lang.FeatureCount = len(lang.FeatureIndex)
    if language:
        record = ot.LangSysRecord()
        record.LangSysTag, record.LangSys = language, lang
        target.LangSysRecord.append(record)
        target.LangSysRecord.sort(key=lambda r: r.LangSysTag)
        target.LangSysCount += 1
    else:
        target.DefaultLangSys = lang


def extend(font, ref, style, *, layout=None, partner=None, defer=False, redraw=""):
    """Draw both alphabets from the donor. A letter that the font already has stays, but for those in REDRAW."""
    if any(str(ord(c)) not in ref["widths"] for c in GREEK + CYRILLIC + PUNCT):
        raise ValueError("incomplete script measurements")
    layout = font if layout is None else layout
    existing = font.getBestCmap().copy()
    suffix = "-Italic" if "Italic" in style else ""
    path = Path("base") / f"SourceSerif4{suffix}[opsz,wght].ttf"
    location = {"opsz": 12, "wght": 700 if "Bold" in style else 400}
    shaper = hb.Font(hb.Face(path.read_bytes()))
    shaper.set_variations(location)
    donor = TTFont(path)
    source = donor.getGlyphSet(location=location)
    mapping = donor.getBestCmap()
    glyf = font["glyf"]
    metrics = font["hmtx"].metrics
    scales = {}
    for sample in ("H", "x"):
        pen = BoundsPen(source)
        source[mapping[ord(sample)]].draw(pen)
        scales[sample] = glyf[sample].yMax / pen.bounds[3]

    def shape(text, lang):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language = lang
        hb.shape(shaper, buf, {"liga": False})
        return [(donor.getGlyphName(i.codepoint), p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    drawings = {}
    factors = {}

    def add(c, original, suffix=""):
        cp = ord(c)
        if (c, original) in drawings:
            return drawings[c, original]
        kept = existing.get(cp) if not suffix else None
        if kept and metrics[kept][0] != ref["widths"][str(cp)]:
            raise ValueError("unmatched existing letter")
        if kept and c not in redraw:
            factors[kept] = scales["x" if c.islower() else "H"]
            return kept
        name = kept or f"uni{cp:04X}" + suffix
        if not kept and name in metrics:
            raise ValueError(f"duplicate glyph {name}")
        outlines = DecomposingRecordingPen(source)
        source[original].draw(outlines)
        bounds = BoundsPen(None)
        outlines.replay(bounds)
        _, bottom, _, top = bounds.bounds
        sy = scales["x" if c.islower() else "H"]
        width = source[original].width
        advance = ref["widths"][str(cp)]
        # Keep the donor's own bearings. The tail of an italic letter reaches past its advance by design, and a letter
        # that is moved or narrowed until its tail fits stands apart from its neighbours.
        sx = min(sy, advance / width)
        if suffix and sx < sy * NARROWEST:
            return None
        offset = (advance - width * sx) / 2
        pen = TTGlyphPen(None)
        outlines.replay(TransformPen(pen, (sx, 0, 0, sy, offset, 0)))
        glyph = pen.glyph()
        # Shorten only the part above the cap line or below the baseline.
        # This keeps accented bases and descenders on the same x-height.
        high, low = ref["win"][0] - 2, -ref["win"][1] + 2
        cap = glyf["H"].yMax
        if top * sy > high or bottom * sy < low:
            for index, (x, y) in enumerate(glyph.coordinates):
                if y > cap and top * sy > high:
                    y = cap + otRound((y-cap) * (high-cap) / (top*sy-cap))
                elif y < 0 and bottom * sy < low:
                    y = otRound(y * low / (bottom*sy))
                glyph.coordinates[index] = x, y
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        metrics[name] = advance, glyph.xMin
        drawings[c, original] = name
        factors[name] = sx
        if not suffix:
            for sub in font["cmap"].tables:
                if sub.isUnicode():
                    sub.cmap[cp] = name
        return name

    defaults = {c: add(c, mapping[ord(c)]) for c in GREEK + CYRILLIC + PUNCT}
    variants = {}
    adjustments = {}
    for lang, tag in (("bg", "BGR "), ("mk", "MKD "), ("sr", "SRB ")):
        substitutions = {}
        for c in CYRILLIC:
            [(alt, _)] = shape(c, lang)
            if alt != mapping[ord(c)]:
                name = add(c, alt, ".locl" + tag.strip())
                if name:
                    substitutions[defaults[c]] = name
        variants[lang] = substitutions
        if not defer:
            register(layout["GSUB"].table, "cyrl", "locl", [buildSingleSubstSubtable(substitutions)], tag)

    font.setGlyphOrder(glyf.glyphOrder)
    font["post"].extraNames = []
    rows = np.arange(-ref["win"][1], ref["win"][0]) + 0.5
    glyphs = font.getGlyphSet()
    ink = {name: edges(glyphs, name, rows) for name in factors}
    for script, chars, languages in (("grek", GREEK, ("el",)), ("cyrl", CYRILLIC, ("ru", "bg", "mk", "sr"))):
        pairs = {}
        for lang in languages:
            plain = {c: shape(c, lang)[0][1] for c in chars}
            for a, b in product(chars, repeat=2):
                left, right = (variants.get(lang, {}).get(defaults[c], defaults[c]) for c in (a, b))
                if lang in variants and left == defaults[a] and right == defaults[b]:
                    continue
                pair = shape(a + b, lang)
                if len(pair) != 2:
                    continue
                delta = otRound((pair[0][1] - plain[a]) * min(factors[left], factors[right]))
                # Leave ink space even at the tightest pair, measured where both letters have ink.
                gap = metrics[left][0] + float((ink[right][0] - ink[left][1]).min())
                # Interpolation rounds the advance and both ink edges
                # independently. Reserve two units across variable masters.
                minimum = 58 if defer or partner is not None else 56
                delta = max(ceil(minimum - gap) if np.isfinite(gap) else delta, delta)
                if defer:
                    adjustments[left, right] = delta
                    continue
                if partner is not None:
                    delta = max(delta, partner[left, right])
                if delta:
                    pairs[left, right] = buildValue({"XAdvance": delta}), None
        if not defer:
            register(layout["GPOS"].table, script, "kern", buildPairPosGlyphs(pairs, font.getReverseGlyphMap()))
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].ulCodePageRange1 |= (1 << 2) | (1 << 3)
    return adjustments
