"""FontBakery entry point for a private, network-isolated family workspace."""
from copy import deepcopy
import sys

import freetype
from types import SimpleNamespace

import fontbakery.checks.conditions  # registers Font.outlines_dict
import fontbakery.checks.unreachable_glyphs as reachable

from fontbakery import cli, testable
from fontbakery.checks.opentype.monospace import check_monospace
from fontTools.ttLib import TTFont


class OutlineCache:
    # WORKAROUND: FontBakery 1.1 retains every CJK outline dictionary until
    # exit, even on CFF faces. Evaluate the original condition unchanged and
    # let those dictionaries go when their checks finish.
    def __init__(self):
        self.original = testable.Font.outlines_dict

    def __get__(self, face, owner):
        if face is None:
            return self
        cached = self.original
        if "CFF " in face.ttFont:
            return cached.func(face)
        return cached.__get__(face, owner)


testable.Font.outlines_dict = OutlineCache()


class PackFont(TTFont):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "cmap" not in self:
            return
        table = self["cmap"]
        if table.getBestCmap() is None and table.getcmap(3, 0) is not None:
            # WORKAROUND: FontBakery 1.1 assumes a Unicode map exists. Read
            # the real Windows symbol slots on symbol-only inputs. No table
            # bytes, check outcomes or checker selection are modified.
            lookup = table.getBestCmap
            defaults = TTFont.getBestCmap.__defaults__[0]

            def best(cmapPreferences=defaults):
                return lookup(((3, 0),) if cmapPreferences == defaults else cmapPreferences)

            table.getBestCmap = best


def reachability_copy(font):
    # WORKAROUND: FontBakery 1.1 walks optional OpenType MATH coverage
    # records unconditionally. Absent coverage references zero glyphs.
    # This affects only the copy made by unreachable_glyphs.
    result = deepcopy(font)
    if "MATH" in result:
        info = result["MATH"].table.MathGlyphInfo
        if info.MathTopAccentAttachment is None:
            info.MathTopAccentAttachment = SimpleNamespace(TopAccentCoverage=SimpleNamespace(glyphs=[]))
        if info.ExtendedShapeCoverage is None:
            info.ExtendedShapeCoverage = SimpleNamespace(glyphs=[])
    return result


class CFFMetrics:
    # WORKAROUND: FontBakery 1.1 enumerates only glyf names when checking
    # monospaced widths. Use the actual CFF order for that iteration alone.
    def __init__(self, font):
        self.font = font

    def __contains__(self, tag):
        return tag in self.font

    def __getitem__(self, tag):
        if tag == "glyf":
            return SimpleNamespace(glyphs=self.font.getGlyphOrder())
        return self.font[tag]


monospace = check_monospace.__wrapped__


def check_widths(ttFont, glyph_metrics_stats):
    if "CFF " in ttFont and "glyf" not in ttFont:
        ttFont = CFFMetrics(ttFont)
    yield from monospace(ttFont, glyph_metrics_stats)


def render_symbols(path):
    face = freetype.Face(path)
    if not any(c.encoding == freetype.FT_ENCODING_MS_SYMBOL for c in face.charmaps):
        return
    face.select_charmap(freetype.FT_ENCODING_MS_SYMBOL)
    face.set_pixel_sizes(0, 48)
    for char, index in face.get_chars():
        if index:
            face.load_char(char, freetype.FT_LOAD_RENDER)


if __name__ == "__main__":
    import resource
    resource.setrlimit(resource.RLIMIT_FSIZE, (512 * 1024**2, 512 * 1024**2))
    for path in sys.argv[1:]:
        if path.endswith(".ttf"):
            render_symbols(path)
    check_monospace.__wrapped__ = check_widths
    reachable.deepcopy = reachability_copy
    testable.TTFont = PackFont
    sys.exit(cli.main())
