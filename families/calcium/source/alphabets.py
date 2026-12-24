"""Fit the open donor's text cut to Calcium and retain language-specific forms."""
from copy import deepcopy
from pathlib import Path
from itertools import product

from fontTools.misc.bezierTools import quadraticPointAtT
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
# The kerning floor compares ink on rows this far apart, in font units.
ROW = 32


def edges(glyphs, name, rows):
    """The first and last ink of a glyph on each row, reaching one row up and down. An empty row holds infinities."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    left, right = np.full(len(rows), np.inf), np.full(len(rows), -np.inf)
    here = first = None
    for op, args in pen.value:
        if op == "moveTo":
            here = first = args[0]
            continue
        for points in decomposeQuadraticSegment(args) if op == "qCurveTo" else [args or (first,)]:
            line = [here, *points] if len(points) == 1 else [
                quadraticPointAtT(here, *points, t / 12) for t in range(13)]
            for (x0, y0), (x1, y1) in zip(line, line[1:]):
                i, j = np.searchsorted(rows, sorted((y0, y1)))
                if i < j:
                    x = x0 + (rows[i:j] - y0) * (x1 - x0) / (y1 - y0)
                    left[i:j], right[i:j] = np.minimum(left[i:j], x), np.maximum(right[i:j], x)
            here = points[-1]
    wide = np.pad(left, 1, constant_values=np.inf), np.pad(right, 1, constant_values=-np.inf)
    return (np.minimum.reduce([wide[0][:-2], left, wide[0][2:]]),
            np.maximum.reduce([wide[1][:-2], right, wide[1][2:]]))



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


def extend(font, ref, style, *, layout=None, partner=None, defer=False):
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
        if not suffix and cp in existing:
            name = existing[cp]
            if metrics[name][0] != ref["widths"][str(cp)]:
                raise ValueError("unmatched existing letter")
            factors[name] = scales["x" if c.islower() else "H"]
            return name
        name = f"uni{cp:04X}" + suffix
        if name in metrics:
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
    rows = np.arange(-ref["win"][1], ref["win"][0], ROW) + 0.5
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
                delta = max(otRound(minimum - gap) if np.isfinite(gap) else delta, delta)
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
