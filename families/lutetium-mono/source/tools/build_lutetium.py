"""Build the four monospaced styles using the selected family record and verified DejaVu inputs."""
import sys, os, copy, datetime, json, math, unicodedata
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dejavu_stage1 import build
from respace import *
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables.otBase import ValueRecord

def win_split(paths, cps):
    """Deepest descender among the given characters, across all the given fonts."""
    deep = 0
    for p in paths:
        t = TTFont(p); gl = t['glyf']; cm = t.getBestCmap()
        for c in cps:
            if c in cm:
                gg = gl[cm[c]]
                if gg.numberOfContours: gg.recalcBounds(gl); deep = max(deep, -gg.yMin)
    return deep

VERSION = "1.003"
DESC = ("Lutetium Mono is the Impossible OS monospaced sans for terminals, code and documents. "
        "It is a modified version of DejaVu Sans Mono 2.37 (Bitstream Vera licence with DejaVu and Arev additions) "
        "with extra symbols, fraction and figure features and fuller obliques.")
CFG = dict(mono=True, condensed=False, typo_family="Lutetium Mono", desc=DESC,
           replace=(("DejaVu Sans Mono", "Lutetium Mono"), ("DejaVuSansMono", "LutetiumMono"),
                    ("DejaVu Sans", "Lutetium Mono"), ("DejaVuSans", "LutetiumMono")))
STYLES = [
    ("DejaVuSansMono.ttf", "LutetiumMono-Regular", None, "Lutetium Mono", "Regular", "Regular", 400),
    ("DejaVuSansMono-Bold.ttf", "LutetiumMono-Bold", None, "Lutetium Mono", "Bold", "Bold", 700),
    ("DejaVuSansMono-Oblique.ttf", "LutetiumMono-Oblique", "DejaVuSansMono.ttf", "Lutetium Mono", "Italic", "Oblique", 400),
    ("DejaVuSansMono-BoldOblique.ttf", "LutetiumMono-BoldOblique", "DejaVuSansMono-Bold.ttf", "Lutetium Mono", "Bold Italic", "Bold Oblique", 700),
]

WESTERN = ("DFLT", "latn", "grek", "cyrl", "armn", "geor")
MARKS = ("over", "under", "through", "two", "cedilla", "line")


def kind_of_mark(cp):
    """Where a combining character belongs: over the letter, under it, through it, or over two letters."""
    place = unicodedata.combining(chr(cp))
    if cp in (0x332, 0x333):
        return "line"  # Underlines join from cell to cell.
    if not place or not (cp < 0x530 or 0x1AB0 <= cp < 0x1B00 or 0x1DC0 <= cp < 0x1E00 or 0x20D0 <= cp < 0x2100):
        return None
    return {1: "through", 202: "under", 216: "through", 220: "under", 233: "under", 234: "two", 240: "under"}.get(place, "over")


def carriers(font, marks):
    """Every glyph that an accent can follow: all that fill a cell and are no mark themselves, of any script.

    No script is left out. Arabic and Lao also have accents of their own, in lookups that DejaVu already has."""
    cmap, cell = font.getBestCmap(), font["hmtx"]["n"][0]
    none = {".notdef"} | set(marks) | {cmap[cp] for cp in cmap if unicodedata.category(chr(cp))[0] in "MC"}
    none |= {glyph for glyph, kind in font["GDEF"].table.GlyphClassDef.classDefs.items() if kind == 3}
    return [glyph for glyph in font.getGlyphOrder() if font["hmtx"][glyph][0] == cell and glyph not in none]


def add_feature(font, tag, name, lookups, everywhere=False):
    """Append lookups, and put them under the feature of all Western scripts and languages in place of the old ones.

    With `everywhere`, each other script of the table gets them after its own lookups of that feature."""
    table = font[tag].table
    first = len(table.LookupList.Lookup)
    table.LookupList.Lookup += lookups
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    known = {r.ScriptTag: r.Script for r in table.ScriptList.ScriptRecord}
    for script in WESTERN:
        if script not in known:  # Until now its text used the general entry, so it starts as a copy of that.
            record = otTables.ScriptRecord()
            record.ScriptTag, record.Script = script, otTables.Script()
            record.Script.LangSysRecord, record.Script.LangSysCount = [], 0
            record.Script.DefaultLangSys = copy.deepcopy(known["DFLT"].DefaultLangSys) if "DFLT" in known else None
            table.ScriptList.ScriptRecord.append(record)
            known[script] = record.Script
        if known[script].DefaultLangSys is None:
            system = known[script].DefaultLangSys = otTables.LangSys()
            system.LookupOrder, system.ReqFeatureIndex = None, 0xFFFF
            system.FeatureIndex, system.FeatureCount = [], 0
    table.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)
    records, numbers = table.FeatureList.FeatureRecord, {}
    for script in sorted(known) if everywhere else WESTERN:
        for system in [known[script].DefaultLangSys] + [one.LangSys for one in known[script].LangSysRecord]:
            if system is None:
                continue
            old = [i for i in system.FeatureIndex if records[i].FeatureTag == name] if script not in WESTERN else []
            own = tuple(sorted({n for i in old for n in records[i].Feature.LookupListIndex}))
            if own not in numbers:  # One feature for each set of own lookups.
                record = otTables.FeatureRecord()
                record.FeatureTag, record.Feature = name, otTables.Feature()
                record.Feature.FeatureParams = None
                record.Feature.LookupListIndex = [*own, *range(first, first + len(lookups))]
                record.Feature.LookupCount = len(record.Feature.LookupListIndex)
                numbers[own] = len(records)
                records.append(record)
            system.FeatureIndex = [i for i in system.FeatureIndex if records[i].FeatureTag != name] + [numbers[own]]
            system.FeatureCount = len(system.FeatureIndex)
    table.FeatureList.FeatureCount = len(records)


def lookup(kind, subtable, flag=0):
    result = otTables.Lookup()
    result.LookupType, result.LookupFlag = kind, flag
    result.SubTable, result.SubTableCount = [subtable], 1
    return result


def coverage(font, glyphs):
    result = otTables.Coverage()
    result.glyphs = sorted(glyphs, key=font.getGlyphID)
    return result


def anchor(x, y):
    result = otTables.Anchor()
    result.Format, result.XCoordinate, result.YCoordinate = 1, x, y
    return result


def place_marks(font):
    """Give every accent a place on every glyph of an upright that fills a cell.

    DejaVu does this for part of its letters, always in the middle of the cell and at the height of the letter. Its own
    places stay, and the rest follow the same rule. Returns how many characters can carry an accent."""
    cmap, glyf, table = font.getBestCmap(), font["glyf"], font["GPOS"].table
    cell = font["hmtx"]["n"][0]
    middle, small, tall = cell // 2, glyf[cmap[ord("x")]].yMax, glyf[cmap[ord("H")]].yMax
    marks = {cmap[cp]: kind_of_mark(cp) for cp in sorted(cmap) if kind_of_mark(cp)}
    marks[cmap[0x327]] = "cedilla"  # DejaVu hangs it from a leg where a letter has one.
    given = {}
    script, = [r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == "latn"]
    for i in script.DefaultLangSys.FeatureIndex:
        record = table.FeatureList.FeatureRecord[i]
        for number in record.Feature.LookupListIndex if record.FeatureTag == "mark" else ():
            for sub in table.LookupList.Lookup[number].SubTable:
                for glyph, one in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if hasattr(sub, "MarkArray") else ():
                    for base, places in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                        if places.BaseAnchor[one.Class] is not None:
                            place = places.BaseAnchor[one.Class]
                            given[base, marks[glyph]] = place.XCoordinate, place.YCoordinate
    drawn = {cmap[cp] for cp in cmap if unicodedata.category(chr(cp)) == "So"}
    bases = carriers(font, marks)

    def place(base, kind):
        if (base, kind) in given:
            return anchor(*given[base, kind])
        glyph = glyf[base]
        top, foot = (glyph.yMax, glyph.yMin) if glyph.numberOfContours else (small, 0)
        top = next((line for line in (small, tall) if abs(top - line) <= 40), top)
        over = given[base, "over"][1] if (base, "over") in given else max(top, small)
        if base in drawn:
            over = min(over, 1600)  # Lines and blocks fill the whole cell, and an accent above it would leave the line.
        foot = 0 if foot > -40 else foot
        return anchor(*{"over": (middle, over), "under": (middle, foot), "through": (middle, 0), "line": (middle, 0),
                        "two": (cell, over), "cedilla": (middle, foot)}[kind])

    sub = otTables.MarkBasePos()
    sub.Format, sub.ClassCount = 1, len(MARKS)
    sub.MarkCoverage, sub.BaseCoverage = coverage(font, marks), coverage(font, bases)
    sub.MarkArray, sub.BaseArray = otTables.MarkArray(), otTables.BaseArray()
    sub.MarkArray.MarkRecord, sub.BaseArray.BaseRecord = [], []
    for glyph in sub.MarkCoverage.glyphs:
        one, kind = otTables.MarkRecord(), marks[glyph]
        one.Class = MARKS.index(kind)
        one.MarkAnchor = anchor(636 if kind == "cedilla" else middle, small if kind in ("over", "two") else 0)
        sub.MarkArray.MarkRecord.append(one)
    for base in sub.BaseCoverage.glyphs:
        one = otTables.BaseRecord()
        one.BaseAnchor = [place(base, kind) for kind in MARKS]
        sub.BaseArray.BaseRecord.append(one)
    sub.MarkArray.MarkCount, sub.BaseArray.BaseCount = len(marks), len(bases)
    close = otTables.SinglePos()  # An accent takes no cell of its own.
    close.Format, close.Coverage, close.ValueFormat = 1, coverage(font, marks), 4
    close.Value = ValueRecord()
    close.Value.XAdvance = -cell
    add_feature(font, "GPOS", "mark", [lookup(1, close), lookup(4, sub)], everywhere=True)
    font["GDEF"].table.GlyphClassDef.classDefs.update(dict.fromkeys(marks, 3))
    return len(bases)


def drop_dots(font):
    """The letters i and j lose their dot under an accent, also with one or two marks under the letter."""
    cmap = font.getBestCmap()
    pairs = {cmap[cp]: glyph for cp, glyph in ((0x69, cmap[0x131]), (0x6A, "dotlessj"), (0x456, cmap[0x131]), (0x458, "dotlessj"))}
    over, under = ({cmap[cp] for cp in cmap if kind_of_mark(cp) in kinds} for kinds in (("over", "two"), ("under", "line")))
    change = otTables.SingleSubst()
    change.mapping = pairs
    single = len(font["GSUB"].table.LookupList.Lookup)
    chains = lookup(6, None)
    chains.SubTable = []
    for between in range(3):
        sub, record = otTables.ChainContextSubst(), otTables.SubstLookupRecord()
        record.SequenceIndex, record.LookupListIndex = 0, single
        sub.Format, sub.BacktrackCoverage, sub.InputCoverage = 3, [], [coverage(font, pairs)]
        sub.LookAheadCoverage = [coverage(font, under) for _ in range(between)] + [coverage(font, over)]
        sub.SubstLookupRecord = [record]
        sub.BacktrackGlyphCount, sub.InputGlyphCount = 0, 1
        sub.LookAheadGlyphCount, sub.SubstCount = between + 1, 1
        chains.SubTable.append(sub)
    chains.SubTableCount = len(chains.SubTable)
    font["GSUB"].table.LookupList.Lookup.append(lookup(1, change))
    add_feature(font, "GSUB", "ccmp", [chains])


def slanted_marks(font, upright):
    """Give an oblique the mark positions of its upright, slanted. DejaVu's obliques have them for Lao only.

    Returns how many base letters can carry a mark."""
    source = upright["GPOS"].table
    glyphs, slant = set(font.getGlyphOrder()), math.tan(math.radians(-font["post"].italicAngle))

    def order(pair):  # A coverage lists its glyphs by number, and the obliques number them in their own way.
        return font.getGlyphID(pair[0])

    def middle(one, name, lean=0):
        points = one["glyf"][name].getCoordinates(one["glyf"])[0]
        across = [x - lean * y for x, y in points] or [0]
        return (min(across) + max(across)) / 2

    scripts = {r.ScriptTag: r.Script.DefaultLangSys for r in source.ScriptList.ScriptRecord}
    numbers = [i for k in scripts["latn"].FeatureIndex if source.FeatureList.FeatureRecord[k].FeatureTag == "mark"
               for i in source.FeatureList.FeatureRecord[k].Feature.LookupListIndex]
    cmap, theirs = font.getBestCmap(), upright.getBestCmap()
    # A character that only the oblique has takes the place of the one before it, and any other such glyph that of H.
    extra = {glyph: theirs[ord("H")] for glyph in carriers(font, ()) if glyph not in upright["glyf"].keys()}
    extra.update({cmap[cp]: theirs[cp - 1] for cp in cmap if cp not in theirs and cp - 1 in theirs})
    added, placed = [], set()
    # The font must say which glyphs are accents.
    classes = upright["GDEF"].table.GlyphClassDef.classDefs
    own = font["GDEF"].table.GlyphClassDef.classDefs
    own.update({g: 3 for g, kind in classes.items() if kind == 3 and g in glyphs})
    for number in numbers:
        lookup = copy.deepcopy(source.LookupList.Lookup[number])
        if lookup.LookupType not in (1, 4):
            raise ValueError(f"lookup {number} does not place marks on letters")
        for sub in lookup.SubTable:
            if lookup.LookupType == 1:  # It takes the cell of the accent away.
                values = sub.Value if sub.Format == 2 else [sub.Value] * len(sub.Coverage.glyphs)
                pairs = sorted(((g, v) for g, v in zip(sub.Coverage.glyphs, values) if g in glyphs), key=order)
                sub.Coverage.glyphs = [g for g, _ in pairs]
                if sub.Format == 2:
                    sub.Value, sub.ValueCount = [v for _, v in pairs], len(pairs)
                continue
            for coverage, array, record in ((sub.MarkCoverage, sub.MarkArray, "MarkRecord"),
                                            (sub.BaseCoverage, sub.BaseArray, "BaseRecord")):
                known = dict(zip(coverage.glyphs, getattr(array, record)))
                pairs = [(g, one) for g, one in known.items() if g in glyphs]
                if record == "BaseRecord":
                    pairs += [(g, copy.deepcopy(known[like])) for g, like in extra.items() if like in known]
                pairs.sort(key=order)
                coverage.glyphs = [g for g, _ in pairs]
                setattr(array, record, [one for _, one in pairs])
                setattr(array, record[:4] + "Count", len(pairs))
                for glyph, one in pairs:
                    # The obliques do not all lean around the same height, so follow the drawing.
                    shift = middle(font, glyph, slant) - middle(upright, extra.get(glyph, glyph))
                    places = {one.Class: one.MarkAnchor} if record == "MarkRecord" else dict(enumerate(one.BaseAnchor))
                    for kind, anchor in places.items():
                        if anchor is not None and MARKS[kind] != "line":  # An underline is level and stays in its cell.
                            anchor.XCoordinate += round(anchor.YCoordinate * slant + shift)
            placed.update(sub.BaseCoverage.glyphs)
        added.append(lookup)
    add_feature(font, "GPOS", "mark", added, everywhere=True)
    return len(placed)


def close_marks(font, cell):
    """The lookup that takes the cell of an accent away must take all of the wider cell."""
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable if lookup.LookupType == 1 else ():
            for value in [sub.Value] if sub.Format == 1 else sub.Value:
                if getattr(value, "XAdvance", 0) < 0:
                    value.XAdvance = -cell


def fit_terminal(before, font):
    """Extend joining edges only when the target grid exceeds the original ink."""
    glyf, metrics = font["glyf"], font["hmtx"]
    o = font["OS/2"]
    for name in ("underscore", "bar"):
        glyph = glyf[name]
        glyph.recalcBounds(glyf)
        dy = -o.usWinDescent - glyph.yMin
        if dy > 0:
            if glyph.yMax + dy > o.usWinAscent:
                raise ValueError(f"{name} cannot fit inside the line box")
            glyph.coordinates.translate((0, dy))
            glyph.recalcBounds(glyf)

    cmap = before.getBestCmap()
    block = before["glyf"][cmap[0x2588]]
    for cp in range(0x2500, 0x25A0):
        # The three stippled shades have intentional gaps between dots.
        if cp not in cmap or cp in (0x2591, 0x2592, 0x2593):
            continue
        name = cmap[cp]
        source, glyph = before["glyf"][name], glyf[name]
        if glyph.isComposite():
            continue
        glyph.recalcBounds(glyf)
        width = metrics[name][0]
        left = min(glyph.xMin, 0) if source.xMin <= 0 else glyph.xMin
        right = max(glyph.xMax, width) if source.xMax >= before["hmtx"][name][0] else glyph.xMax
        top = max(glyph.yMax, o.usWinAscent) if source.yMax >= block.yMax else glyph.yMax
        bottom = min(glyph.yMin, -o.usWinDescent) if source.yMin <= block.yMin else glyph.yMin
        if (left, right, top, bottom) == (glyph.xMin, glyph.xMax, glyph.yMax, glyph.yMin):
            continue
        edges_x = {glyph.xMin: left, glyph.xMax: right}
        edges_y = {glyph.yMin: bottom, glyph.yMax: top}
        for index, (x, y) in enumerate(glyph.coordinates):
            glyph.coordinates[index] = (edges_x.get(x, x), edges_y.get(y, y))
        glyph.recalcBounds(glyf)
        metrics[name] = (width, glyph.xMin)


if __name__ == "__main__":
    SRC, OUT = sys.argv[1:]
    os.makedirs(f"{OUT}/ttf", exist_ok=True); os.makedirs(f"{OUT}/stage1", exist_ok=True)
    ref = METRICS["LutetiumMono-Regular"]
    cell = Counter(ref['widths'].values()).most_common(1)[0][0]
    log = [f"Lutetium Mono {VERSION} build, {datetime.date.today()}"]
    DEEP = win_split([os.path.join(SRC, st[0]) for st in STYLES], [c for c in range(0x41, 0x7B) if chr(c).isalpha()])  # y extents are DejaVu's own
    upright = {src: out for src, out, upf, *_ in STYLES if not upf}
    for src, out, upf, fam, st2, typo, w in STYLES:
        f, added = build(SRC, CFG, src, out, upf, fam, st2, typo, w, VERSION)
        # The uprights come first in the list, so the oblique finds its upright finished.
        placed = slanted_marks(f, TTFont(f"{OUT}/stage1/{upright[upf]}.ttf")) if upf else place_marks(f)
        drop_dots(f)
        f.save(f"{OUT}/stage1/{out}.ttf")
        log.append(f"\n{out}\n  stage 1 added: " + "; ".join(f"{k} {len(v)}" for k, v in added.items()))
        log.append(f"  glyphs that carry a combining accent: {placed}")
        before = TTFont(f"{OUT}/stage1/{out}.ttf"); f = TTFont(f"{OUT}/stage1/{out}.ttf")
        hm = f['hmtx'].metrics
        tg = {g: cell for g in f.getGlyphOrder() if hm[g][0] != 0}
        plan = make_plan(f, tg)
        stats = apply_plan(f, plan)
        # combining marks are drawn inside the cell in DejaVu Sans Mono (they are not zero width); widen
        # their cell too, outline and anchors unmoved, so every non-empty glyph has the same advance
        marks_widened = 0
        for g, (a, l) in list(f['hmtx'].metrics.items()):
            if a and a != cell:
                f['hmtx'].metrics[g] = (cell, l); marks_widened += 1
        if 'GPOS' in f:
            dL, dR = side_changes(before, f); kst = rekern_exact(f, dL, dR)
        else:
            kst = {}
        close_marks(f, cell)
        set_vertical(f, ref)
        f['OS/2'].recalcAvgCharWidth(f)
        f['hhea'].advanceWidthMax = cell
        f['post'].isFixedPitch = 1
        widths = Counter(v[0] for v in f['hmtx'].metrics.values())
        log.append(f"  cell width: Lucida Console's, {len(plan['newadv'])} glyphs widened; every glyph now one width apart from {sum(v for k, v in widths.items() if k == 0)} empty zero-width glyph(s): {len([k for k in widths if k]) == 1}")
        log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append(f"  combining marks given the same cell (outlines and anchors unmoved): {marks_widened}")
        if kst: log.append("  kerning/mark positions: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
        log.append("  line metrics (hhea, typo, win): Lucida Console's values, USE_TYPO_METRICS off")
        # Windows (GDI) clips anything outside usWinAscent/usWinDescent. DejaVu's descenders go deeper than
        # Lucida Console's, so the Windows descent is made deep enough for the letters A to Z and a to z in every style and the
        # Windows ascent lowered by the same amount: the Windows line height (ascent + descent) stays Lucida Console's.
        o2 = f['OS/2']; tot = o2.usWinAscent + o2.usWinDescent
        if DEEP > o2.usWinDescent:
            o2.usWinDescent = DEEP; o2.usWinAscent = tot - DEEP
            i = max(k for k, l in enumerate(log) if 'line metrics' in l)
            log[i] = log[i].replace("line metrics (hhea, typo, win): Lucida Console's values", "line metrics: hhea and typo Lucida Console's values; win values with the same total, moved down so descenders are not clipped")
        fit_terminal(before, f)
        f.save(f"{OUT}/ttf/{out}.ttf")
        print('\n'.join(log[-6:]))
    open(f"{OUT}/build-log.txt", "w").write('\n'.join(log) + '\n')
