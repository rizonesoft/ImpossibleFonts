"""Add Cyrillic to the three upright weight masters. The italic masters are slanted from them later.

A letter with the shape of a Latin one uses Inconsolata's own drawing, so mixed text keeps one design. Every other
letter comes from Source Code Pro, scaled to Nickel Mono's cell, capital height and x-height."""
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLookup, buildSingleSubstSubtable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib import instancer
import common

UPPER = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
LETTERS = UPPER + UPPER.lower()
LATIN = dict(zip("АВЕКМНОРСТХЅІЈЁЇаеорсухѕіјёї", "ABEKMHOPCTXSIJËÏaeopcyxsijëï", strict=True))
# The donor weight whose stems and ink match each master once scaled.
DONOR_WEIGHT = {200: 200, 400: 400, 900: 800}
# The least space between an upright letter's ink and the edge of its cell.
EDGE = 24
SOUTH_SLAVIC = "SRB ", "MKD "


def ink(glyphs, name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds


def composite(font, parts):
    pen = TTGlyphPen(font.getGlyphSet())
    for name, x, y in parts:
        pen.addComponent(name, (1, 0, 0, 1, x, y))
    return pen.glyph()


def fitted(glyphs, name, sx, sy, cell):
    """Scale a donor drawing, then keep its ink inside the cell so wide neighbours never touch."""
    left, _, right, _ = ink(glyphs, name)
    sx = min(sx, (cell - 2 * EDGE) / (right - left))
    shift = (cell - glyphs[name].width * sx) / 2
    shift = max(EDGE - left * sx, min(shift, cell - EDGE - right * sx))
    outline = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(outline)
    pen = TTGlyphPen(None)
    outline.replay(TransformPen(pen, (sx, 0, 0, sy, shift, 0)))
    glyph = pen.glyph()
    glyph.coordinates.toInt(round=otRound)
    return glyph


def regional(donor):
    """The one-to-one Serbian forms: donor glyph name to alternate."""
    table = donor["GSUB"].table
    script = next(r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == "cyrl")
    language = next(r.LangSys for r in script.LangSysRecord if r.LangSysTag == "SRB ")
    found = {}
    for index in language.FeatureIndex:
        record = table.FeatureList.FeatureRecord[index]
        if record.FeatureTag == "locl":
            for lookup in record.Feature.LookupListIndex:
                for sub in table.LookupList.Lookup[lookup].SubTable:
                    found.update(getattr(sub, "ExtSubTable", sub).mapping)
    return found


def add_locl(font, mapping):
    """Give Cyrillic the default features, plus the regional forms for Serbian and Macedonian."""
    table = font["GSUB"].table
    table.LookupList.Lookup.append(buildLookup([buildSingleSubstSubtable(mapping)]))
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    record = ot.FeatureRecord()
    record.FeatureTag = "locl"
    record.Feature = ot.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [table.LookupList.LookupCount - 1]
    record.Feature.LookupCount = 1
    index = common.append_feature_record(table, record, only_where=set())
    default = next(r.Script.DefaultLangSys for r in table.ScriptList.ScriptRecord if r.ScriptTag == "DFLT")

    def langsys(features):
        lang = ot.LangSys()
        lang.LookupOrder, lang.ReqFeatureIndex = None, default.ReqFeatureIndex
        lang.FeatureIndex, lang.FeatureCount = features, len(features)
        return lang

    script = ot.Script()
    script.DefaultLangSys = langsys(list(default.FeatureIndex))
    script.LangSysRecord = []
    for tag in sorted(SOUTH_SLAVIC):
        entry = ot.LangSysRecord()
        entry.LangSysTag = tag
        entry.LangSys = langsys(sorted([*default.FeatureIndex, index]))
        script.LangSysRecord.append(entry)
    script.LangSysCount = len(script.LangSysRecord)
    entry = ot.ScriptRecord()
    entry.ScriptTag, entry.Script = "cyrl", script
    table.ScriptList.ScriptRecord.append(entry)
    table.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)


def extend(font, weight, cell, path):
    """Draw the 96 letters in one master."""
    donor = instancer.instantiateVariableFont(TTFont(path), {"wght": DONOR_WEIGHT[weight]})
    glyphs, letters = donor.getGlyphSet(), donor.getBestCmap()
    cmap, own = font.getBestCmap(), font.getGlyphSet()
    sx = cell / glyphs[letters[ord("Н")]].width
    scale = {upper: ink(own, sample)[3] / ink(glyphs, letters[ord(sample)])[3]
             for upper, sample in ((True, "H"), (False, "x"))}
    names = {}
    for c in LETTERS:
        cp = ord(c)
        if cp in cmap:
            raise ValueError(f"already drawn U+{cp:04X}")
        names[c] = common.gname_for(font, cp)
        if c in LATIN:
            glyph = composite(font, [(cmap[ord(LATIN[c])], 0, 0)])
        elif c in "Ќў":
            # The accent sits where the same accent sits on a Latin letter of that height and width.
            model, base = (cmap[ord("Ń")], "K") if c == "Ќ" else (cmap[ord("ŭ")], "y")
            accent = font["glyf"][model].components[1]
            glyph = composite(font, [(cmap[ord(base)], 0, 0), (accent.glyphName, accent.x, accent.y)])
        else:
            glyph = fitted(glyphs, letters[cp], sx, scale[c.isupper()], cell)
        common.add_or_replace(font, names[c], glyph, cell, cp)
    forms = regional(donor)
    mapping = {}
    for c in LETTERS:
        alternate = forms.get(letters[ord(c)])
        if alternate and c not in LATIN:
            mapping[names[c]] = names[c] + ".loclSRB"
            common.add_or_replace(font, mapping[names[c]], fitted(glyphs, alternate, sx, scale[c.isupper()], cell), cell)
    if not mapping:
        raise ValueError("missing Serbian forms")
    add_locl(font, mapping)
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].ulCodePageRange1 |= 1 << 2
    return mapping
