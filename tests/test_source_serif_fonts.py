"""The Greek and Cyrillic letters of Calcium and Germanium in every format, against the releases before them."""
import io
from pathlib import Path
import subprocess
import unittest

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from source_serif_fit import crowded, misplaced
from test_calcium import CHARS, CYRILLIC, GREEK, shape, shaper

ROOT = Path(__file__).resolve().parents[1]
BEFORE = "bdbeb9afc145c6114323d4524d0266891f59f533"  # Calcium 1.101 and Germanium 1.103
FILES = sorted(path for slug in ("calcium", "germanium") for path in (ROOT / "families" / slug / "fonts").rglob("*.*"))
MASTERS = [path for path in FILES if path.stem.split("-")[-1] not in ("Medium", "MediumItalic", "SemiBold", "SemiBoldItalic")]
GROUPS = (("el", GREEK), *((language, CYRILLIC) for language in ("ru", "bg", "sr", "mk")))
SQUEEZED = "uni0442.loclBGR"  # the upright Bulgarian te, which does not fit into its advance


def before(path):
    """The same file in the releases before. The name of a commit is a digest of all that it holds."""
    name = path.relative_to(ROOT).as_posix()
    return TTFont(io.BytesIO(subprocess.check_output(["git", "show", f"{BEFORE}:{name}"], cwd=ROOT)))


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
        return [c for c in CHARS if ord(c) not in base.getBestCmap()]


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


class Fonts(unittest.TestCase):
    def test_nothing_else_changed(self):
        self.assertEqual(len(FILES), 28)
        for path in FILES:
            with self.subTest(file=path.name), before(path) as old, TTFont(path) as new:
                was, now = drawings(old), drawings(new)
                allowed = {new.getBestCmap()[ord(c)] for c in drawn_here(path)}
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
