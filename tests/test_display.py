"""Coverage, drawing, spacing, language and preservation checks for Barium, Copper, Iridium and Francium."""
import copy
from functools import lru_cache
import hashlib
import io
from itertools import product
import json
import math
from pathlib import Path
import sys
import unicodedata
import unittest

from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildValue
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
import numpy as np
import pathops
from test_calcium import CHARS, CYRILLIC, GREEK, shape, shaper
from test_serif import apart, box, recorded, rooms, script_features, strokes, traced

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from molybdenum import read

OLD = "tests/fixtures/display"
# The number of new characters and those that every font had already, which keep their drawing.
EXPECTED = {"barium": (165, "ΔΩμπ\u02bc"), "copper": (168, "\u037e\u0387"), "iridium": (165, "ΔΣΩπ\u02bc"),
            "francium": (69, "ΔΩμπ")}
SOFIA = "families/barium/source/sofiasans/SofiaSans{}[wght].ttf"
COPPER = "Light", "LightItalic", "Regular", "Italic", "Bold", "BoldItalic"
FRANCIUM = ("Book", "BookItalic", "Medium", "MediumItalic", "Demi", "DemiItalic", "Heavy", "HeavyItalic",
            "MediumCond", "DemiCond")
WEIGHTS = "Light", "SemiLight", "Regular", "SemiBold", "Bold"
# Each family: style, and the donor of its letters.
STYLES = {
    "barium": {(w if w != "Regular" or not ours else "") + ours: SOFIA.format(donor) for w in WEIGHTS for ours, donor in
               (("", "SemiCondensed"), ("SemiCondensed", "Condensed"), ("Condensed", "ExtraCondensed"))},
    "copper": dict.fromkeys(COPPER, "families/copper/source/base/PlaypenSans[wght].ttf"),
    "iridium": {"Regular": "families/iridium/source/sofiasans/SofiaSansExtraCondensed[wght].ttf"},
    "francium": dict.fromkeys(FRANCIUM, "families/francium/source/commissioner/Commissioner[FLAR,VOLM,slnt,wght].ttf"),
}
VARIABLE = "FranciumVariable[wght]", "FranciumVariable-Italic[wght]"
PLACES = 100, 250, 400, 650, 900
FACES = [(slug, style) for slug in STYLES for style in STYLES[slug]]
LANGUAGES = {"ru": "RUS", "uk": "UKR", "be": "BEL", "bg": "BGR", "sr": "SRB", "mk": "MKD"}
# The letters with a form of their own for a language.
FORMS = {"barium": {"bg": "ДЛФЉвгѓґджзийѝкќлпцшщџьъыљњю"}, "copper": {"bg": "Фгджкпю", "mk": "ѓ", "sr": "бгдп"},
         "iridium": {"bg": "ДЛФЉвгѓґджзийѝкќлпцшщџьъыљњю"}, "francium": {}}
LIKE = 0.06  # Most ink that may differ between our letter and the donor's fitted letter, as a part of the letter.
BENT = 0.35  # Most ink that may differ on one cut, as a part of the stem.
SINGLE = "т"  # The form with three stems does not fit the cell of the standard letter, so no language gets it.
PAGES = {2: "cp1251", 3: "cp1253", 48: "cp869", 49: "cp866", 57: "cp855", 60: "cp737"}
REVIEW = "No native reader has reviewed the Greek{} letters."


def letters_of(slug):
    return GREEK + ("" if slug == "francium" else CYRILLIC)


def inventory(slug):
    return set(CHARS) if slug != "francium" else set(GREEK) | set("\u037e\u0384\u0385\u0387")


def path_of(slug, style, folder="ttf"):
    name = style if folder in ("variable", "woff2v") else f"{slug.title()}-{style}"
    ext = "ttf" if folder in ("ttf", "variable") else "woff2"
    return f"families/{slug}/fonts/{'woff2' if folder == 'woff2v' else folder}/{name}.{ext}"


FILES = [path_of(slug, style, folder) for slug, style in FACES for folder in ("ttf", "woff2")]
FILES += [path_of("francium", name, folder) for name in VARIABLE for folder in ("variable", "woff2v")]


def font_at(key):
    return TTFont(io.BytesIO(read(ROOT, key, limit=2**22)))


def upright(points, slant):
    return points - np.stack([points[:, 1] * math.tan(slant), 0 * points[:, 1]], axis=1)


def slant_of(font):
    return math.radians(-font["post"].italicAngle)


def straight(contours, slant):
    """The steps of a slanted letter, set upright."""
    lean = math.tan(slant)
    return [[(op, [(x - y * lean, y) for x, y in points]) for op, points in contour] for contour in contours]


def path_at(glyphs, name, slant=0):
    """The outline of a glyph, upright and without the overlaps that a variable font keeps."""
    path = pathops.Path()
    glyphs[name].draw(TransformPen(path.getPen(glyphSet=glyphs), (1, 0, -math.tan(slant), 1, 0, 0)))
    path.simplify(fix_winding=True)
    return path


def split(path, c):
    """The letter and the accents of a character. An accent is a smaller part with its middle in the upper half."""
    parts, half = (pathops.Path(), pathops.Path()), (path.bounds[1] + path.bounds[3]) / 2
    if unicodedata.normalize("NFD", c) == c:
        return path, parts[1]
    outer = [contour for contour in path.contours if contour.area and contour.clockwise == max(path.contours, key=lambda one: one.area).clockwise]
    body = max(outer, key=lambda one: abs(one.area)).bounds
    boxes = [box for box in (contour.bounds for contour in outer) if box != body and (box[1] + box[3]) / 2 > half]
    for contour in path.contours:
        contour.draw(parts[contour.bounds in boxes].getPen())
    return parts


def rings(path):
    return [traced([contour], 8) for contour in joined(path)]


def cuts(outline, height):
    """The stretches of ink of an outline without overlaps at one height, from left to right."""
    found = []
    for points in outline:
        after = np.roll(points, -1, axis=0)
        cross = (points[:, 1] <= height) != (after[:, 1] <= height)
        one, two = points[cross], after[cross]
        found.extend(one[:, 0] + (height - one[:, 1]) / (two[:, 1] - one[:, 1]) * (two[:, 0] - one[:, 0]))
    found.sort()
    return list(zip(found[::2], found[1::2]))


def joined(path):
    pen = RecordingPen()
    path.draw(pen)
    result = []
    for step in pen.value:
        if step[0] == "moveTo":
            result.append([])
        result[-1].append(step)
    return result


def signed_area(contours):
    """Negative for outer contours that run clockwise, as TrueType fills them."""
    total = 0
    for contour in contours:
        points = traced([contour], 16)
        total += sum(np.roll(points[:, 0], 1) * points[:, 1] - points[:, 0] * np.roll(points[:, 1], 1))
    return total


def left_stem(contours):
    """The leftmost stroke a third of the way up a letter such as H or n."""
    whole = box(np.concatenate([traced([contour], 8) for contour in contours]))
    return strokes(contours, [whole[1] + 0.3 * (whole[3] - whole[1])])[0][0]


@lru_cache(None)
def donor_font(path):
    return font_at(path)


@lru_cache(None)
def donor_at(path, weight):
    donor = donor_font(path)
    return donor.getGlyphSet(location={"wght": weight})


def weight_for(path, letter, ours, slant):
    """The donor's weight whose stem is as wide as ours when both letters have one width."""
    donor = donor_font(path)
    name = donor.getBestCmap()[ord(letter)]
    own = straight(ours, slant)
    left, _, right, _ = box(np.concatenate([traced([contour], 8) for contour in own]))
    part = left_stem(own) / (right - left)
    [axis] = [a for a in donor["fvar"].axes if a.axisTag == "wght"]
    low, high = axis.minValue, axis.maxValue
    for _ in range(12):
        weight = (low + high) / 2
        steps = recorded(donor_at(path, weight), name)
        a, _, b, _ = box(np.concatenate([traced([contour], 8) for contour in steps]))
        if left_stem(steps) / (b - a) < part:
            low = weight
        else:
            high = weight
    return round(weight)


def pair_sum(face, text, kern, lang="ru"):
    return sum(glyph[1] for glyph in shape(face, text, lang, kern=kern, liga=False, calt=False))


def source_names(path, slug):
    """The donor glyph behind each letter, and behind its form for a language."""
    donor = donor_font(path)
    cmap, found = donor.getBestCmap(), {}
    table = donor["GSUB"].table
    for script in table.ScriptList.ScriptRecord:
        if script.ScriptTag == "cyrl":
            for record in script.Script.LangSysRecord:
                for i in record.LangSys.FeatureIndex:
                    feature = table.FeatureList.FeatureRecord[i]
                    if feature.FeatureTag == "locl":
                        for k in feature.Feature.LookupListIndex:
                            for sub in table.LookupList.Lookup[k].SubTable:
                                sub = getattr(sub, "ExtSubTable", sub)
                                found.setdefault(record.LangSysTag.strip(), {}).update(getattr(sub, "mapping", {}))
    result = {c: cmap[ord(c)] for c in letters_of(slug)}
    forms = {}
    if "RUS" in found:  # Sofia Sans draws the Bulgarian shapes by default.
        forms["bg"] = {c: name for c, name in result.items() if name in found["RUS"]}
        result = {c: found["RUS"].get(name, name) for c, name in result.items()}
    else:
        for lang in ("bg", "sr", "mk"):
            swap = {c: found.get(LANGUAGES[lang], {}).get(name) for c, name in result.items()}
            if any(swap.values()) and slug != "francium":
                forms[lang] = {c: name for c, name in swap.items() if name}
    return result, {lang: {c: name for c, name in table.items() if c not in SINGLE} for lang, table in forms.items()}


def released(font, chars, location=None):
    """One digest over the outline and advance of every character that the release mapped."""
    glyphs, cmap, digest = font.getGlyphSet(location=location or {}), font.getBestCmap(), hashlib.sha256()
    for cp in sorted(chars):
        pen = DecomposingRecordingPen(glyphs)
        glyphs[cmap[cp]].draw(pen)
        digest.update(repr((cp, glyphs[cmap[cp]].width, pen.value)).encode())
    return digest.hexdigest()


def released_chars(slug, font):
    """The code points that the release of this file mapped."""
    return json.loads(read(ROOT, f"{OLD}/characters.json"))[slug + ("v" if "fvar" in font else "")]


def layout_digests(font, chars):
    """For each Latin feature, one digest over shaped text, so that a lost feature shows by its name.

    The last ones hold every pair of released characters with a Greek letter or sign in it, with kerning and without."""
    face, order = shaper(font), font.getGlyphOrder()
    latin = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,'-"
    text = "".join(a + b for a, b in product(latin, repeat=2)) + " 1/2 0123456789 ffi fl (H) Q\u0301 a\u0308 \u1ebf"
    tags = sorted({r.FeatureTag for t in ("GSUB", "GPOS") for r in font[t].table.FeatureList.FeatureRecord} - {"locl"})
    result = {}
    for tag in ("none", *tags):
        for on in (True, False):
            run = [(order[gid], *rest) for gid, *rest in shape(face, text, "en", **({} if tag == "none" else {tag: on}))]
            result[f"{tag} {on}"] = hashlib.sha256(repr(run).encode()).hexdigest()[:16]
    greek = [chr(c) for c in chars if 0x370 <= c < 0x400]
    others = [*greek, *(chr(c) for c in chars if 0x20 < c < 0x7F or c in (0xAB, 0xBB, 0x2BC) or 0x2010 < c < 0x2020)]
    text = " ".join(x + y for a, b in product(greek, others) for x, y in ((a, b), (b, a)))
    for on in (True, False):
        run = [(order[gid], *rest) for gid, *rest in shape(face, text, "el", kern=on)]
        result[f"Greek pairs {on}"] = hashlib.sha256(repr(run).encode()).hexdigest()[:16]
    return result


def metrics(font):
    h, o = font["hhea"], font["OS/2"]
    return dict(line=[h.ascent, h.descent, h.lineGap, o.usWinAscent, o.usWinDescent, o.sTypoAscender, o.sTypoDescender,
                      o.sTypoLineGap, o.sxHeight, o.sCapHeight],
                ranges=sorted(o.getUnicodeRanges()), pages=sorted(o.getCodePageRanges()))


def kept(key):
    """What a released file looks like, for the fixture and for the comparison."""
    with font_at(key) as font:
        places = [{"wght": w} for w in PLACES] if "fvar" in font else [None]
        chars = released_chars(key.split("/")[1], font)
        return dict(drawings=[released(font, chars, place) for place in places], layout=layout_digests(font, chars),
                    metrics=metrics(font))


class Display(unittest.TestCase):
    def coverage(self, font, slug):
        cmap = font.getBestCmap()
        self.assertEqual(sorted(inventory(slug) - set(map(chr, cmap))), [], "missing letters")
        for new, old in (("\u037e", ";"), ("\u0387", "·"), ("\u02bc", "’")):
            if new not in inventory(slug) or new in EXPECTED[slug][1] or cmap[ord(new)] == cmap[ord(old)]:
                continue
            # Only the raised dot may have another advance than the Latin sign. The drawing is the same, in the middle.
            self.assertEqual(new, "\u0387", hex(ord(new)))
            (one, two), glyf = (cmap[ord(c)] for c in (new, old)), font["glyf"]
            widths = [font["hmtx"][name][0] for name in (one, two)]
            self.assertNotEqual(*widths, "raised dot")
            first, second = (glyf[name].getCoordinates(glyf) for name in (one, two))
            shift = {(a[0] - b[0], a[1] - b[1]) for a, b in zip(first[0], second[0], strict=True)}
            self.assertEqual({y for _, y in shift}, {0}, "raised dot")
            for x, _ in shift:
                self.assertAlmostEqual(x, (widths[0] - widths[1]) / 2, delta=2, msg="raised dot")
            self.assertEqual((list(first[1]), list(first[2])), (list(second[1]), list(second[2])), "raised dot")

    def bits(self, font, before, slug):
        """OS/2 gains the blocks and pages that are complete now, and loses none."""
        mapped, after = font.getBestCmap(), metrics(font)
        self.assertEqual(after["line"], before["line"], "line metrics")
        blocks = {7} if slug == "francium" else {7, 9}
        self.assertEqual(set(after["ranges"]), set(before["ranges"]) | blocks, "ranges")
        full = {bit for bit, page in PAGES.items()
                if {ord(c) for c in bytes(range(32, 256)).decode(page, "ignore") if c.isprintable()} <= mapped.keys()}
        self.assertEqual(set(after["pages"]), set(before["pages"]) | full, "code pages")
        self.assertIn(3, full, "code pages")
        if slug != "francium":
            self.assertIn(2, full, "code pages")

    def fitted(self, own, theirs, stem, stroke, c):
        """Our letter is the donor's letter, scaled in both directions, with the stems of our own font.

        OWN and THEIRS are upright outlines without overlaps. Both are cut at the same heights. Each stretch of ink in
        the donor's scaled letter gains or loses the width that brings its stem to ours."""
        (l, b, r, t), (x0, y0, x1, y1) = own.bounds, theirs.bounds
        sy, wide, ink = t / y1, r - l, x1 - x0
        squeeze, gain = wide / ink, 0
        if ink >= 2 * stroke:
            squeeze = (wide - stem) / (ink - stroke)
            gain = stem - stroke * squeeze
        found, own, theirs = [], rings(own), rings(theirs)
        for part in np.linspace(0.02, 0.98, 49):
            height = y0 + (y1 - y0) * part
            # What lies below the baseline may be shorter, to fit the line box. An accent has its own height.
            ours = cuts(own, b + (t - b) * part if y0 > 0 else height * (sy if height > 0 else b / y0))
            fit = [(x - x0) * squeeze + l + gain / 2 + side * gain / 2
                   for pair in cuts(theirs, height) for x, side in zip(pair, (-1, 1))]
            marks = sorted([(x, 0) for pair in ours for x in pair] + [(x, 1) for x in fit])
            inside, different = [False, False], 0
            for (x, which), (following, _) in zip(marks, marks[1:]):
                inside[which] = not inside[which]
                different += (following - x) * (inside[0] != inside[1])
            found.append((different, sum(high - low for low, high in ours)))
        # A cut may meet a level edge in one outline and pass it in the other, so the four worst cuts do not count.
        found = sorted(found)[:-4]
        self.assertLess(found[-1][0], BENT * stem, (c, "drawing"))
        self.assertLess(sum(d for d, _ in found) / sum(w for _, w in found), LIKE, (c, "drawing"))
        return sy

    def drawings(self, font, slug, path, places=({},)):
        """Every new letter and every form of a language, at each place, against the donor at the weight of our stems."""
        cmap, slant = font.getBestCmap(), slant_of(font)
        base, forms = source_names(path, slug)
        self.assertEqual({k: "".join(sorted(v)) for k, v in forms.items()},
                         {k: "".join(sorted(v)) for k, v in FORMS[slug].items()}, "forms")
        self.assertGreater(len(base), 60)
        ours = self.chosen(font, slug)
        for place in places:
            glyphs, scales = font.getGlyphSet(location=place), {}
            fits = {}
            for kind, letter in (("upper", "H"), ("lower", "n")):
                steps = recorded(glyphs, cmap[ord(letter)])
                weight = weight_for(path, letter, steps, slant)
                donor = donor_at(path, weight)
                fits[kind] = (weight, left_stem(straight(steps, slant)),
                              left_stem(joined(path_at(donor, donor_font(path).getBestCmap()[ord(letter)]))))
            depths = {c: path_at(glyphs, cmap[ord(c)]).bounds[1] for c in "p" + ("ρ" if slug == "francium" else "ρр")}
            for c, depth in depths.items():
                self.assertAlmostEqual(depth, depths["p"], delta=12, msg=(c, "descender"))
            for lang, table in {"": base, **forms}.items():
                for c, name in table.items():
                    if c in EXPECTED[slug][1]:
                        continue
                    kind = "lower" if c.islower() else "upper"
                    weight, stem, stroke = fits[kind]
                    self.assertLess(signed_area(recorded(glyphs, ours[lang][c])), 0, (c, "direction"))
                    pair = path_at(glyphs, ours[lang][c], slant), path_at(donor_at(path, weight), name)
                    self.assertLessEqual(pair[0].bounds[3], font["OS/2"].usWinAscent + 1, (c, "line box"))
                    self.assertGreaterEqual(pair[0].bounds[1], -font["OS/2"].usWinDescent - 1, (c, "line box"))
                    (one, first), (two, second) = (split(one, c) for one in pair)
                    scales.setdefault(kind, []).append(self.fitted(one, two, stem, stroke, (c, lang)))
                    self.assertEqual(len(list(first.contours)), len(list(second.contours)), (c, "accent"))
                    if len(list(first.contours)):
                        # An accent keeps the donor's shape.
                        (_, b, _, t), (x0, y0, x1, y1) = first.bounds, second.bounds
                        size = (t - b) / (y1 - y0) / scales[kind][-1]
                        # An accent that reaches the top of the line box may be flatter.
                        self.assertGreater(size, 0.5 if t > font["OS/2"].usWinAscent - 3 else 0.9, (c, "accent"))
                        self.assertLess(size, 1.1, (c, "accent"))
                        self.fitted(first, second, stem, x1 - x0, (c, "accent"))
            for c in "\u0384\u0385":
                # An accent by itself has the donor's parts, and it fits the line box too.
                one, two = path_at(glyphs, cmap[ord(c)], slant), path_at(donor_at(path, fits["upper"][0]), donor_font(path).getBestCmap()[ord(c)])
                self.assertLessEqual(one.bounds[3], font["OS/2"].usWinAscent + 1, (c, "line box"))
                self.assertEqual(len(list(one.contours)), len(list(two.contours)), (c, "drawing"))
            for kind, found in scales.items():
                # All letters of one kind have one height scale.
                self.assertLess(np.ptp(found) / np.median(found), 0.03, (kind, "scale"))

    def chosen(self, font, slug):
        """The glyph that each language selects for each letter, and the plain one under ''."""
        face, order, result = shaper(font), font.getGlyphOrder(), {}
        for lang in ("", *FORMS[slug]):
            result[lang] = {c: order[shape(face, c, lang or "ru")[0][0]] for c in letters_of(slug)}
        return result

    def languages(self, font, slug):
        """A language changes exactly its own letters, never an advance, and composed and decomposed text agree."""
        face = shaper(font)
        plain = {c: shape(face, c, "ru") for c in letters_of(slug)}
        for lang in LANGUAGES:
            changed = ""
            for c in CYRILLIC if slug != "francium" else "":
                with_form, without = shape(face, c, lang), shape(face, c, lang, locl=False)
                self.assertEqual(without, plain[c], (c, lang, "form"))
                self.assertEqual(with_form[0][1], without[0][1], (c, lang, "form advance"))
                changed += c if with_form != without else ""
                self.assertEqual(with_form, shape(face, unicodedata.normalize("NFD", c), lang), (c, lang, "NFD"))
            self.assertEqual(sorted(changed), sorted(FORMS[slug].get(lang, "")), (lang, "form"))
        if slug != "francium":
            # With kerning on, a language tag moves nothing in any pair of letters.
            text = " ".join(a + b for a, b in product(CYRILLIC, repeat=2))
            standard = [glyph[1] for glyph in shape(face, text, "ru")]
            for lang in LANGUAGES:
                self.assertEqual([glyph[1] for glyph in shape(face, text, lang)], standard, (lang, "language kerning"))
        for c in GREEK:
            self.assertEqual(shape(face, c, "el"), shape(face, unicodedata.normalize("NFD", c), "el"), (c, "NFD"))

    def features(self, font, slug):
        default = script_features(font, "DFLT")
        for tag in ("grek", "cyrl"):
            if tag == "cyrl" and slug == "francium":
                continue
            for name, languages in script_features(font, tag).items():
                for found in languages:
                    own = [f for f in found if f[0] != "locl"]
                    self.assertEqual(sorted(own), sorted(f for f in default[name][0] if f[0] != "locl"), "script features")
                    self.assertEqual(len(found), len({t for t, _ in found}), "script features")

    def spacing(self, font, slug, path, places=(None,)):
        """A pair that the donor kerns keeps the donor's gap, and no pair stands closer than the donor's.

        Letters that the donor keeps apart keep a bearing of 2/100 em, or the donor's own room where that is less.
        Kerning opens a pair that far and no further. Two released letters keep the spacing of the release, which
        layout_digests holds."""
        import uharfbuzz as hb
        before = {chr(c) for c in released_chars(slug, font)}
        cmap, slant = font.getBestCmap(), slant_of(font)
        base, forms = source_names(path, slug)
        own, theirs = shaper(font), hb.Font(hb.Face(read(ROOT, path, limit=2**22)))
        for place in places:
            glyphs = font.getGlyphSet(location={"wght": place} if place else {})
            if place:
                own.set_variations({"wght": place})
            fits = {}
            for kind, letter in (("upper", "H"), ("lower", "n")):
                steps = recorded(glyphs, cmap[ord(letter)])
                weight = weight_for(path, letter, steps, slant)
                a, b = (box(np.concatenate([traced([contour], 8) for contour in x])) for x in (
                    straight(steps, slant), recorded(donor_at(path, weight), donor_font(path).getBestCmap()[ord(letter)])))
                fits[kind] = weight, (a[2] - a[0]) / (b[2] - b[0]), (a[3] - a[1]) / (b[3] - b[1])
            theirs.set_variations({"wght": fits["lower"][0]})
            kerned = 0
            for group in (GREEK, "" if slug == "francium" else CYRILLIC):
                bearings, inks = {}, {}
                variants = {"ru": {}, **(forms if group == CYRILLIC else {})}
                for c in group:
                    weight, scale, height = fits["lower" if c.islower() else "upper"]
                    lean = math.tan(slant) * font["OS/2"].sxHeight / 2
                    mine = box(upright(traced(recorded(glyphs, cmap[ord(c)]), 16), slant))
                    donor = donor_at(path, weight)
                    other = box(traced(recorded(donor, base[c]), 8))
                    bearings[c] = ((mine[0] + lean, glyphs[cmap[ord(c)]].width - mine[2] - lean),
                                   (other[0] * scale, (donor[base[c]].width - other[2]) * scale))
                    for lang, swap in variants.items():
                        form = f"{cmap[ord(c)]}.locl{LANGUAGES[lang]}" if c in swap else cmap[ord(c)]
                        name = swap.get(c, base[c])
                        inks.setdefault(lang, []).append((
                            ([traced([part], 8) for part in recorded(glyphs, form)], glyphs[form].width),
                            ([traced([part], 4) * (scale, height) for part in recorded(donor, name)],
                             donor[name].width * scale)))
                distances = {lang: [rooms(side, 1) for side in zip(*pairs)] for lang, pairs in inks.items()}
                for i, x in enumerate(group):
                    gaps = [[pair_sum(face, x + y, True) - pair_sum(face, x + y, False) for y in group]
                            for face in (own, theirs)]
                    sizes = [fits["lower" if c.islower() else "upper"][1] for c in group]
                    for j, (y, found, wanted) in enumerate(zip(group, *gaps, strict=True)):
                        if {x, y} <= before:
                            continue
                        wanted *= sum(fits["lower" if c.islower() else "upper"][1] for c in x + y) / 2
                        spare = []
                        for lang, (mine, donors) in distances.items():
                            given = wanted
                            if x in variants[lang] or y in variants[lang]:
                                given = (pair_sum(theirs, x + y, True, lang) - pair_sum(theirs, x + y, False, lang)
                                         ) * (sizes[i] + sizes[j]) / 2
                            spare.append(mine[i][j] + found - min(donors[i][j] + given, 0.02 * font["head"].unitsPerEm))
                        # The test finds the donor's weight and scale by itself, which leaves up to 0.4 percent of the em.
                        # Between two weights of the variable font it is less exact.
                        self.assertGreaterEqual(min(spare), -16 if place else -8, (x + y, "closer"))
                        # At a weight between the masters the kerning of both is mixed.
                        opened = min(spare) <= 0.02 * font["head"].unitsPerEm or place not in (None, 100, 900)
                        if abs(wanted) < 6 and not place:
                            self.assertTrue(found == 0 or found > 0 and opened, (x + y, "kern"))
                        if abs(wanted) < 10 and (not found or found > 0 and opened):
                            continue  # Kerning of less than 8 units is not kept.
                        wanted += bearings[x][1][1] + bearings[y][1][0]
                        kerned += 1
                        gap = bearings[x][0][1] + found + bearings[y][0][0]
                        self.assertTrue(abs(gap - wanted) <= 16 or (gap > wanted or found > 0) and opened, (x + y, "kern"))
            self.assertGreater(kerned, 300, "kern")

    def apostrophe(self, font):
        """In Ukrainian and Belarusian words the apostrophe stands clear of the letters beside it, and none is under it."""
        em, glyphs, face = font["head"].unitsPerEm, font.getGlyphSet(), shaper(font)
        ink = {c: traced(recorded(glyphs, font.getBestCmap()[ord(c)]), 16) for c in "бпвмфркдзшяюєїеёі’\u02bc"}
        upright = {c: points[:, 0] - points[:, 1] * math.tan(slant_of(font)) for c, points in ink.items()}

        def clearance(a, b, advance):
            return np.hypot(*(ink[a][:, None] - ink[b][None] - (advance, 0)).transpose(2, 0, 1)).min()

        for before, sign, after in product("бпвмфркдзш", "’\u02bc", "яюєїеёі"):
            word = before + sign + after
            first, second, _ = [glyph[1] for glyph in shape(face, word, "uk")]
            for a, b, advance in ((before, sign, first), (sign, after, second)):
                self.assertGreater(clearance(a, b, advance), 0.015 * em, (word, "apostrophe"))
                self.assertGreater(advance + upright[b].min() - upright[a].max(), 0.015 * em, (word, "apostrophe"))

    def names(self, font, slug):
        name = font["name"]
        donor = {"barium": "Sofia Sans", "iridium": "Sofia Sans", "copper": "Playpen Sans", "francium": "Commissioner"}[slug]
        self.assertIn(donor, name.getDebugName(0))
        self.assertIn(donor, name.getDebugName(10))
        for key in (1, 3, 4, 6, 16, 25):
            self.assertNotRegex(name.getDebugName(key) or "", "Sofia|Playpen|Commissioner")

    def test_all(self):
        baseline = json.loads(read(ROOT, f"{OLD}/released.json", limit=2**22))
        self.assertEqual((len(FILES), set(FILES)), (68, set(baseline)))
        for key in FILES:
            slug = key.split("/")[1]
            with self.subTest(key=key), font_at(key) as font:
                self.coverage(font, slug)
                self.names(font, slug)
                self.features(font, slug)
                self.languages(font, slug)
                now = kept(key)
                self.assertEqual(now["drawings"], baseline[key]["drawings"], "released characters")
                self.assertEqual(now["layout"], baseline[key]["layout"], "released layout")
                self.bits(font, baseline[key]["metrics"], slug)

    def test_counts(self):
        """The numbers of new and of kept characters, against the released character maps."""
        chars = json.loads(read(ROOT, f"{OLD}/characters.json"))
        for slug, (new, old) in EXPECTED.items():
            wanted = {ord(c) for c in inventory(slug)}
            for before in (chars[slug], *([chars["franciumv"]] if slug == "francium" else [])):
                self.assertEqual(wanted & set(before), {ord(c) for c in old if c in inventory(slug)}, slug)
                self.assertEqual(len(wanted - set(before)), new, slug)

    def test_drawings(self):
        for slug, style in FACES:
            with self.subTest(slug=slug, style=style), font_at(path_of(slug, style)) as font:
                self.drawings(font, slug, STYLES[slug][style])

    def test_spacing(self):
        for slug, style in FACES:
            with self.subTest(slug=slug, style=style), font_at(path_of(slug, style)) as font:
                self.spacing(font, slug, STYLES[slug][style])

    def test_apostrophe(self):
        for slug, style in FACES:
            if slug != "francium":
                with self.subTest(slug=slug, style=style), font_at(path_of(slug, style)) as font:
                    self.apostrophe(font)

    def test_variable(self):
        """At five weights the variable files draw, space and kern like Commissioner at that weight, inside their line."""
        donor = STYLES["francium"]["Book"]
        for name in VARIABLE:
            with self.subTest(name=name), font_at(path_of("francium", name, "variable")) as font:
                places = [{"wght": w} for w in PLACES]
                self.drawings(font, "francium", donor, places)
                self.spacing(font, "francium", donor, PLACES)
                cmap = font.getBestCmap()
                for place in places:
                    glyphs = font.getGlyphSet(location=place)
                    for c in GREEK:
                        box_ = box(traced(recorded(glyphs, cmap[ord(c)]), 16))
                        with self.subTest(c=c, place=place):
                            self.assertLessEqual(box_[3], font["OS/2"].usWinAscent, "line box")
                            self.assertGreaterEqual(box_[1], -font["OS/2"].usWinDescent, "line box")

    def same_file(self, desktop, web):
        """A web font has the outlines, advances and characters of its desktop file, point for point."""
        self.assertEqual(desktop.getBestCmap(), web.getBestCmap(), "web")
        self.assertEqual(desktop["hmtx"].metrics, web["hmtx"].metrics, "web")
        for name in desktop.getGlyphOrder():
            a, b = desktop["glyf"][name], web["glyf"][name]
            self.assertEqual(a, b, (name, "web"))
        if "gvar" in desktop:
            for name, variations in desktop["gvar"].variations.items():
                self.assertEqual(variations, web["gvar"].variations[name], (name, "web"))

    def test_web(self):
        pairs = [(path_of(slug, style), path_of(slug, style, "woff2")) for slug, style in FACES]
        pairs += [(path_of("francium", name, "variable"), path_of("francium", name, "woff2v")) for name in VARIABLE]
        for desktop, web in pairs:
            with self.subTest(web=web), font_at(desktop) as a, font_at(web) as b:
                self.same_file(a, b)
                points = b["glyf"]["uni03B1" if "uni03B1" in b["glyf"].glyphs else b.getBestCmap()[0x3B1]].coordinates
                points[0] = points[0][0] + 1, points[0][1]
                with self.assertRaisesRegex(AssertionError, "web"):
                    self.same_file(a, b)

    def test_released_control(self):
        """The released fonts fail the coverage check that the new ones pass."""
        found = sorted((ROOT / OLD).glob("*.ttf"))
        self.assertEqual(len(found), 5)
        digests = json.loads(read(ROOT, f"{OLD}/digests.json"))
        self.assertEqual(digests.keys(), {path.name for path in found} | {f"{slug.title()}-OFL.txt" for slug in STYLES})
        for name, digest in digests.items():
            self.assertEqual(hashlib.sha256(read(ROOT, f"{OLD}/{name}", limit=2**22)).hexdigest(), digest, name)
        for path in found:
            with self.subTest(path=path.name), TTFont(path) as font:
                with self.assertRaisesRegex(AssertionError, "missing letters"):
                    self.coverage(font, path.name.split("-")[0].removesuffix("Variable[wght].ttf").lower())

    def test_documents(self):
        """The docs, both specimens and the catalogue agree on the counts and admit that no native reader has looked."""
        counts = {family["slug"]: family["widths"].split(" shared")[0]
                  for family in json.loads(read(ROOT, "pack/families.json", limit=2**22))["families"]}
        for slug in STYLES:
            kind = "Greek" if slug == "francium" else "Greek and Cyrillic"
            docs = read(ROOT, f"families/{slug}/docs/README.md").decode()
            pages = [read(ROOT, f"{folder}/index.html", limit=2**22).decode()
                     for folder in (f"families/{slug}/specimen", f"site/{slug}")]
            with self.subTest(slug=slug):
                for text in (docs, *pages):
                    self.assertIn(f"No native reader has reviewed the {kind} letters", text)
                self.assertIn(counts[slug] + " shared characters", docs)
                ledger = read(ROOT, "docs/widths.md", limit=2**22).decode().split(f"## {slug.title()} ")[1].split("\n## ")[0]
                equal = [int(row.split("|")[3]) for row in ledger.splitlines() if "| direct |" in row]
                self.assertIn(str(min(equal)), counts[slug])
                self.assertIn(str(max(equal)), counts[slug])
                shared = {"barium": "All 647 characters", "copper": f"{min(equal)} to {max(equal)} of 598 shared",
                          "francium": f"{min(equal)} to {max(equal)} shared characters", "iridium": f"all {max(equal)} characters"}
                for text in pages:
                    self.assertIn(shared[slug], text)
                self.assertTrue(slug != "barium" or set(equal) == {647})

    def test_planted_drawings(self):
        """In every style, a bent letter and a letter of the next style are refused."""
        for i, (slug, style) in enumerate(FACES):
            styles = list(STYLES[slug])
            with self.subTest(slug=slug, style=style):
                with font_at(path_of(slug, style)) as font:
                    # The left arm leans out by half a stem.
                    points = font["glyf"][font.getBestCmap()[0x3C9]].coordinates
                    (left, low), (right, high) = np.min(points, axis=0), np.max(points, axis=0)
                    lean = left_stem(straight(recorded(font.getGlyphSet(), font.getBestCmap()[ord("n")]), slant_of(font))) / 2
                    for i, (x, y) in enumerate(points):
                        if x < left + (right - left) / 3:
                            points[i] = x - round(lean * (y - low) / (high - low)), y
                    with self.assertRaisesRegex(AssertionError, "drawing"):
                        self.drawings(font, slug, STYLES[slug][style])
                if len(styles) > 1:
                    other = next(s for s in styles if ("Light" in s) != ("Light" in style) or ("Bold" in s) != ("Bold" in style)
                                 or ("Heavy" in s) != ("Heavy" in style))
                    with font_at(path_of(slug, style)) as font, font_at(path_of(slug, other)) as wrong:
                        font["glyf"].glyphs[font.getBestCmap()[0x3C9]] = wrong["glyf"][wrong.getBestCmap()[0x3C9]]
                        with self.assertRaisesRegex(AssertionError, "drawing|scale"):
                            self.drawings(font, slug, STYLES[slug][style])


    def refuse(self, slug, style, change, message, check):
        """One change in the built font, and the message of the check that has to find it."""
        with self.subTest(change=message), font_at(path_of(slug, style)) as font:
            change(font)
            with self.assertRaisesRegex(AssertionError, message):
                check(font)

    def test_planted_faults(self):
        baseline = json.loads(read(ROOT, f"{OLD}/released.json", limit=2**22))
        for slug, style in (("barium", "Regular"), ("copper", "Regular"), ("iridium", "Regular"), ("francium", "Book")):
            key, donor = path_of(slug, style), STYLES[slug][style]
            before = baseline[key]["metrics"]

            def swap(font):
                pair = {0x3B1: font.getBestCmap()[0x3B2], 0x3B2: font.getBestCmap()[0x3B1]}
                for table in font["cmap"].tables:
                    table.cmap.update({cp: name for cp, name in pair.items() if cp in table.cmap})

            def kern(font):
                lookup = font["GPOS"].table.LookupList.Lookup[-1]
                lookup.SubTable, lookup.SubTableCount = lookup.SubTable[:0], 0

            def bit(font, on):
                font["OS/2"].ulUnicodeRange1 = (font["OS/2"].ulUnicodeRange1 | 1 << 13 if on else
                                                font["OS/2"].ulUnicodeRange1 & ~(1 << 7))

            def lost(font):
                [latin] = [r.Script for r in font["GPOS"].table.ScriptList.ScriptRecord if r.ScriptTag == "DFLT"]
                latin.DefaultLangSys.FeatureIndex = latin.DefaultLangSys.FeatureIndex[1:]

            with self.subTest(slug=slug):
                self.refuse(slug, style, swap, "drawing|scale", lambda f: self.drawings(f, slug, donor))
                self.refuse(slug, style, kern, "kern|closer", lambda f: self.spacing(f, slug, donor))
                self.refuse(slug, style, lambda f: bit(f, True), "ranges", lambda f: self.bits(f, before, slug))
                self.refuse(slug, style, lambda f: bit(f, False), "ranges", lambda f: self.bits(f, before, slug))
                self.refuse(slug, style, lost, "script features", lambda f: self.features(f, slug))
                if slug == "francium":
                    continue

                def form(font, wider=False):
                    table = font["GSUB"].table
                    records = [r for r in table.FeatureList.FeatureRecord if r.FeatureTag == "locl"]
                    [mapping] = [t.mapping for r in records for i in r.Feature.LookupListIndex
                                 for t in (getattr(t, "ExtSubTable", t) for t in table.LookupList.Lookup[i].SubTable)
                                 if t.LookupType == 1 and font.getBestCmap()[ord("г")] in t.mapping][:1]
                    name = font.getBestCmap()[ord("г")]
                    if wider:
                        width, left = font["hmtx"][mapping[name]]
                        font["hmtx"][mapping[name]] = width + 1, left
                    else:
                        del mapping[name]

                def pair(font):
                    """A kern for the Bulgarian forms alone."""
                    order = font.getGlyphOrder()
                    ids = [shape(shaper(font), c, "bg")[0][0] for c in "дк"]
                    lookup = buildLookup(buildPairPosGlyphs({tuple(order[i] for i in ids): (buildValue({"XAdvance": 9}), None)},
                                                            font.getReverseGlyphMap()))
                    table = font["GPOS"].table
                    table.LookupList.Lookup[:0] = [lookup]
                    table.LookupList.LookupCount += 1
                    for record in table.FeatureList.FeatureRecord:
                        record.Feature.LookupListIndex = [i + 1 for i in record.Feature.LookupListIndex]
                        if record.FeatureTag == "kern":
                            record.Feature.LookupListIndex.insert(0, 0)
                            record.Feature.LookupCount += 1
                self.refuse(slug, style, form, "form", lambda f: self.languages(f, slug))
                self.refuse(slug, style, lambda f: form(f, True), "form advance", lambda f: self.languages(f, slug))
                self.refuse(slug, style, pair, "language kerning", lambda f: self.languages(f, slug))

                def ukrainian(font):
                    """A kern that only Ukrainian text gets, through a language system of its own."""
                    table, order = font["GPOS"].table, font.getGlyphOrder()
                    ids = [shape(shaper(font), c, "uk")[0][0] for c in "дк"]
                    table.LookupList.Lookup.append(buildLookup(buildPairPosGlyphs(
                        {tuple(order[i] for i in ids): (buildValue({"XAdvance": 9}), None)}, font.getReverseGlyphMap())))
                    table.LookupList.LookupCount += 1
                    [script] = [r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == "cyrl"]
                    record = ot.LangSysRecord()
                    record.LangSysTag, record.LangSys = "UKR ", copy.deepcopy(script.DefaultLangSys)
                    script.LangSysRecord = sorted([*script.LangSysRecord, record], key=lambda r: r.LangSysTag)
                    script.LangSysCount = len(script.LangSysRecord)
                    [at] = [i for i in record.LangSys.FeatureIndex if table.FeatureList.FeatureRecord[i].FeatureTag == "kern"]
                    kern = copy.deepcopy(table.FeatureList.FeatureRecord[at])
                    kern.Feature.LookupListIndex.append(table.LookupList.LookupCount - 1)
                    kern.Feature.LookupCount += 1
                    table.FeatureList.FeatureRecord.append(kern)
                    table.FeatureList.FeatureCount += 1
                    record.LangSys.FeatureIndex[record.LangSys.FeatureIndex.index(at)] = table.FeatureList.FeatureCount - 1
                self.refuse(slug, style, ukrainian, "'uk', 'language kerning'", lambda f: self.languages(f, slug))

    def test_moved_point(self):
        """A moved point of a released letter changes the digest in every family."""
        baseline = json.loads(read(ROOT, f"{OLD}/released.json", limit=2**22))
        chars = json.loads(read(ROOT, f"{OLD}/characters.json"))
        for slug, style in (("barium", "Bold"), ("copper", "Italic"), ("iridium", "Regular"), ("francium", "Heavy")):
            key = path_of(slug, style)
            with self.subTest(slug=slug), font_at(key) as font:
                self.assertEqual([released(font, chars[slug], None)], baseline[key]["drawings"])
                points = font["glyf"][font.getBestCmap()[ord("l")]].coordinates
                points[0] = points[0][0] + 1, points[0][1]
                self.assertNotEqual([released(font, chars[slug], None)], baseline[key]["drawings"])


if __name__ == "__main__":
    unittest.main()
