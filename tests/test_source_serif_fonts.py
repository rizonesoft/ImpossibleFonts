"""The Greek and Cyrillic letters of Calcium and Germanium in every format, against the releases before them."""
import io
from pathlib import Path
import subprocess
import unittest

from fontTools.misc.roundTools import otRound
from fontTools.misc.xmlWriter import XMLWriter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from source_serif_fit import REDRAWN, crowded, loose, misplaced, unlike
from test_calcium import CHARS, CYRILLIC, GREEK, shape, shaper

ROOT = Path(__file__).resolve().parents[1]
BEFORE = "bdbeb9afc145c6114323d4524d0266891f59f533"  # Calcium 1.101 and Germanium 1.103
RELEASED = "2321b57e752ec2bcdb6a459d7ca8504cf892775e"  # Calcium 1.103 and Germanium 1.105
FILES = sorted(path for slug in ("calcium", "germanium") for path in (ROOT / "families" / slug / "fonts").rglob("*.*"))
MASTERS = [path for path in FILES if path.stem.split("-")[-1] not in ("Medium", "MediumItalic", "SemiBold", "SemiBoldItalic")]
GROUPS = (("el", GREEK), *((language, CYRILLIC) for language in ("ru", "bg", "sr", "mk")))
SQUEEZED = "uni0442.loclBGR"  # the upright Bulgarian te, which does not fit into its advance


def before(path, release=BEFORE):
    """The same file in an earlier release. The name of a commit is a digest of all that it holds."""
    name = path.relative_to(ROOT).as_posix()
    return TTFont(io.BytesIO(subprocess.check_output(["git", "show", f"{release}:{name}"], cwd=ROOT)))


def drawings(font):
    """Each glyph with its points, its advance, and how they move with the weight."""
    glyf, moves = font["glyf"], font["gvar"].variations if "gvar" in font else {}
    result = {}
    for name in font.getGlyphOrder():
        points, ends, flags = glyf[name].getCoordinates(glyf)
        result[name] = (list(points), list(ends), [flag & 1 for flag in flags], font["hmtx"][name],
                        [(move.axes, move.coordinates) for move in moves.get(name, [])])
    return result


def drawn_here(path):
    """The characters whose letters come from Source Serif 4. Gelasio has some of its own, and those stay."""
    old = {"calcium": "Calcium-Regular.ttf", "germanium": "Germanium-Regular.ttf"}[path.relative_to(ROOT / "families").parts[0]]
    with TTFont(ROOT / "tests/fixtures" / old.split("-")[0].lower() / old) as base:
        return [c for c in CHARS if ord(c) not in base.getBestCmap() or "germanium" in old.lower() and c in REDRAWN]


def changed(old, new, allowed):
    """The glyphs that differ and may not."""
    return sorted(name for name in old.keys() & new.keys() if old[name] != new[name]
                  and name not in allowed and not name.endswith((".loclBGR", ".loclMKD")))


def faces(path, font):
    """A font as it is, or a variable one at the two weights that are drawn."""
    if "fvar" not in font:
        return [("Bold" in path.stem, font)]
    return [(weight == 700, instantiateVariableFont(font, {"wght": weight})) for weight in (400, 700)]


def unfit(path, font):
    """The letters of each language that do not stand as the donor's do."""
    letters, wrong = drawn_here(path), {}
    for bold, face in faces(path, font):
        shapes, cmap = shaper(face), face.getBestCmap()
        for language, chars in GROUPS:
            names = {c: face.getGlyphName(shape(shapes, c, language)[0][0]) for c in chars}
            chars = [c for c in chars if c in letters and (language in ("el", "ru") or names[c] != cmap[ord(c)])]
            if not chars:
                raise ValueError(f"{path.name}: no letters in {language}")
            wrong[bold, language] = misplaced(face, names.get, chars, language, "Italic" in path.stem, bold)
    return wrong


def kerning(font):
    """The pairs that the last lookup of Greek kerning moves, by the names of their glyphs."""
    table = font["GPOS"].table
    [greek] = [record.Script for record in table.ScriptList.ScriptRecord if record.ScriptTag == "grek"]
    features = [table.FeatureList.FeatureRecord[index] for index in greek.DefaultLangSys.FeatureIndex]
    [kern] = [feature.Feature for feature in features if feature.FeatureTag == "kern"]
    pairs = {}
    for part in table.LookupList.Lookup[kern.LookupListIndex[-1]].SubTable:
        part = getattr(part, "ExtSubTable", part)
        for first, second in zip(part.Coverage.glyphs, part.PairSet, strict=True):
            for record in second.PairValueRecord:
                pairs[first, record.SecondGlyph] = record.Value1.XAdvance
    return kern.LookupListIndex[-1], pairs


def lookups(font, skipped):
    """All that the layout does, but for one lookup of kerning."""
    result = {}
    for tag in ("GSUB", "GPOS"):
        for number, lookup in enumerate(font[tag].table.LookupList.Lookup):
            if (tag, number) != ("GPOS", skipped):
                stream = io.StringIO()
                lookup.toXML(XMLWriter(stream), font)
                result[tag, number] = stream.getvalue()
    return result


class GreekOfOneDesign(unittest.TestCase):
    """Germanium 1.106 draws Δ, π and μ from the donor. Everything else is as in the release before."""

    def test_only_three_letters_changed(self):
        for path in FILES:
            with self.subTest(file=path.name), before(path, RELEASED) as old, TTFont(path) as new:
                was, now = drawings(old), drawings(new)
                letters = {new.getBestCmap()[ord(c)] for c in REDRAWN} if "germanium" in path.parts else set()
                # The two signs that were made of a letter have outlines of their own now, which another test reads.
                signs = {new.getBestCmap()[ord(c)] for c in "µ∆"} if letters else set()
                between = path.stem.split("-")[-1].removesuffix("Italic") in ("Medium", "SemiBold")
                different = {name for name in was.keys() | now.keys() if was.get(name) != now.get(name)}
                self.assertEqual(different - signs, letters)
                if "[" not in path.name and not between:
                    self.assertEqual(different, letters)
                self.assertEqual({name: one[3][0] for name, one in was.items()}, {name: one[3][0] for name, one in now.items()})
                self.assertEqual(old.getBestCmap(), new.getBestCmap())
                for tag, fields in (("hhea", "ascent descent lineGap"),
                                    ("OS/2", "sTypoAscender sTypoDescender sTypoLineGap usWinAscent usWinDescent xAvgCharWidth")):
                    for field in fields.split():
                        self.assertEqual(getattr(old[tag], field), getattr(new[tag], field), field)
                (place, first), (same, second) = kerning(old), kerning(new)
                self.assertEqual(place, same)
                self.assertEqual({pair: value for pair, value in first.items() if not letters & {*pair}},
                                 {pair: value for pair, value in second.items() if not letters & {*pair}})
                if path.suffix == ".ttf":  # and another test holds the web fonts to these
                    self.assertEqual(lookups(old, place), lookups(new, place))

    def test_the_letters_are_the_donors(self):
        for path in (path for path in MASTERS if "germanium" in path.parts):
            for font, wrong in ((TTFont(path), []), (before(path, RELEASED), list(REDRAWN))):
                with self.subTest(file=path.name, wrong=wrong), font:
                    for bold, face in faces(path, font):
                        self.assertEqual(unlike(face, REDRAWN, "Italic" in path.stem, bold), wrong)

    def test_the_variable_letters_are_the_static_ones(self):
        """Each weight, and the two signs beside the letters, which must keep the drawing of the release before."""
        for path in (path for path in FILES if "germanium" in path.parts and "[" in path.name and path.suffix == ".ttf"):
            for weight, style in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")):
                name = (style + ("Italic" if "Italic" in path.stem else "")).replace("RegularItalic", "Italic")
                with (self.subTest(weight=name), TTFont(path) as font, before(path, RELEASED) as old,
                      TTFont(path.parents[1] / "ttf" / f"Germanium-{name}.ttf") as static):
                    now, was = (drawings(instantiateVariableFont(one, {"wght": weight})) for one in (font, old))
                    cmap, fixed = static.getBestCmap(), drawings(static)
                    for c in REDRAWN + "µ∆":
                        a, b, before_ = ([(otRound(x), otRound(y)) for x, y in one[cmap[ord(c)]][0]] for one in (now, fixed, was))
                        self.assertEqual(a, b, c)
                        self.assertEqual(now[cmap[ord(c)]][1:3], fixed[cmap[ord(c)]][1:3], c)
                        self.assertEqual(now[cmap[ord(c)]][1:3] == was[cmap[ord(c)]][1:3], c in "µ∆", c)
                        # Between the masters a sign was rounded in two parts, and now in one: a unit of 2048 at most.
                        moved = [max(abs(x - u), abs(y - v)) for (x, y), (u, v) in zip(a, before_)]
                        self.assertEqual(len(a) == len(before_) and max(moved) <= (weight in (500, 600)), c in "µ∆", (c, max(moved)))
                    self.assertNotEqual(now[cmap[0xB5]][0], now[cmap[0x3BC]][0])
                    self.assertNotEqual(now[cmap[0x2206]][0], now[cmap[0x394]][0])

    def test_no_pair_is_moved_too_far(self):
        for slope in ("", "Italic"):
            styles = [name + slope for name in ("Regular", "Bold")]
            paths = [ROOT / f"families/germanium/fonts/ttf/Germanium-{name.replace('RegularItalic', 'Italic')}.ttf" for name in styles]
            with self.subTest(slope=slope), TTFont(paths[0]) as light, TTFont(paths[1]) as heavy:
                cmap, moved = light.getBestCmap(), kerning(light)[1]
                self.assertEqual(moved, kerning(heavy)[1])
                pairs = {(a, b): moved.get((cmap[ord(a)], cmap[ord(b)]), 0)
                         for a in GREEK for b in GREEK if a in REDRAWN or b in REDRAWN}
                self.assertEqual(loose((light, heavy), GREEK, pairs, bool(slope)), [])
                self.assertEqual(loose((light, heavy), GREEK, {pair: value + 40 for pair, value in pairs.items()}, bool(slope)),
                                 sorted(pairs))

    def test_marks_stay_as_they_were(self):
        """No monotonic Greek word puts a mark on these letters, and no release has had a place for one."""
        for path in (path for path in FILES if "germanium" in path.parts and path.suffix == ".ttf"):
            with self.subTest(file=path.name), TTFont(path) as font:
                shapes = shaper(font)
                for c in REDRAWN:
                    for mark in "\u0301\u0304\u0308":
                        line = shape(shapes, c + mark, "el")
                        self.assertEqual(sum(glyph[1] for glyph in line), shape(shapes, c, "el")[0][1])


class Fonts(unittest.TestCase):
    def test_nothing_else_changed(self):
        self.assertEqual(len(FILES), 28)
        for path in FILES:
            with self.subTest(file=path.name), before(path) as old, TTFont(path) as new:
                was, now = drawings(old), drawings(new)
                allowed = {new.getBestCmap()[ord(c)] for c in drawn_here(path)}
                if "germanium" in path.parts:
                    allowed |= {new.getBestCmap()[ord(c)] for c in "µ∆"}  # GreekOfOneDesign reads both more closely
                self.assertEqual(changed(was, now, allowed), [])
                self.assertEqual(was.keys() - now.keys(), set() if "Italic" in path.stem else {SQUEEZED})
                self.assertEqual(now.keys() - was.keys(), set())
                self.assertEqual({name: old["hmtx"][name][0] for name in now}, {name: new["hmtx"][name][0] for name in now})
                self.assertEqual(old.getBestCmap(), new.getBestCmap())
                for tag, fields in (("hhea", "ascent descent lineGap"),
                                    ("OS/2", "sTypoAscender sTypoDescender sTypoLineGap usWinAscent usWinDescent")):
                    for field in fields.split():
                        self.assertEqual(getattr(old[tag], field), getattr(new[tag], field), field)
                # One point of a drawing that must stay, and that no other glyph is made of.
                points = new["glyf"]["ampersand"].coordinates
                points[0] = (points[0][0] + 1, points[0][1])
                self.assertEqual(changed(was, drawings(new), allowed), ["ampersand"])

    def test_the_web_fonts_are_the_desktop_fonts(self):
        web = [path for path in FILES if path.suffix == ".woff2"]
        self.assertEqual(len(web), 14)
        for path in web:
            folder = "variable" if "[" in path.name else "ttf"
            with self.subTest(file=path.name), TTFont(path) as one, TTFont(path.parents[1] / folder / f"{path.stem}.ttf") as other:
                self.assertEqual(drawings(one), drawings(other))
                self.assertEqual(one.getBestCmap(), other.getBestCmap())
                for tag in ("GSUB", "GPOS", "GDEF"):
                    self.assertEqual(one[tag].compile(one), other[tag].compile(other), tag)

    def test_every_language_stands_as_in_the_donor(self):
        self.assertEqual(len(MASTERS), 20)
        for path in MASTERS:
            with self.subTest(file=path.name), TTFont(path) as font:
                self.assertEqual({key: wrong for key, wrong in unfit(path, font).items() if wrong}, {})

    def test_the_releases_before_are_refused(self):
        """The same reading finds the fault that 1.102 and 1.104 repair, in each file."""
        for path in MASTERS:
            with self.subTest(file=path.name), before(path) as font:
                wrong = unfit(path, font)
                self.assertTrue(any(wrong.values()))
                if "Italic" in path.stem:
                    self.assertTrue(any("б" in letters for (_, language), letters in wrong.items() if language == "ru"))
                else:
                    self.assertTrue(all("т" in letters for (_, language), letters in wrong.items() if language == "bg"))

    def test_the_letters_of_a_variable_font_keep_their_room(self):
        for path in (path for path in FILES if "[" in path.name and path.suffix == ".woff2"):
            with TTFont(path) as font:
                for bold, face in faces(path, font):
                    with self.subTest(file=path.name, bold=bold):
                        shapes = shaper(face)
                        self.assertEqual(crowded(face, lambda text, language: shape(shapes, text, language), GROUPS), [])


if __name__ == "__main__":
    unittest.main()
