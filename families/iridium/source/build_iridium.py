"""Build Iridium from verified open inputs with in-memory layout records."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from geom import drop_hinting, transform_outlines, glyph_bounds, stem_width
from wgl4 import add_box_and_blocks, borrow, BOX, BLOCKS
from additions import Adder
from display_scripts import CYRILLIC, GREEK, PLAIN, extend
from common import respace, vertical, set_names, stat, finish, precondense, VERSION

YS = 22             # horizontal strokes thickened back after squashing
SYMBOLS = [0x2194, 0x2195, 0x21A8, 0x221F, 0x2229, 0x2261, 0x2302, 0x2310, 0x2320, 0x2321, 0x25AA, 0x25AB, 0x25AC,
           0x25BA, 0x25C4, 0x25CB, 0x25CF, 0x25D8, 0x25D9, 0x25E6, 0x263A, 0x263B, 0x263C, 0x2640, 0x2642, 0x2660,
           0x2663, 0x2665, 0x2666, 0x266A, 0x266B, 0x2190, 0x2191, 0x2192, 0x2193, 0x25A0, 0x25A1, 0x25B2, 0x25BC]
COPYRIGHT = ("Copyright 2020 The Anton Project Authors (https://github.com/googlefonts/AntonFont). Symbols from Argon: "
             "Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo). "
             "Greek and Cyrillic: Copyright 2019 The Sofia Sans Project Authors (https://github.com/lettersoup/Sofia-Sans). "
             "Modifications (c) 2026 "
             "Rizonetech / Impossible OS.")
DESC = ("Iridium is a condensed display sans derived from Anton with extended symbols and box drawing. "
        "Greek and Cyrillic from Sofia Sans.")


def main(src, metrics, out):
    log = [f"Iridium {VERSION} build, {datetime.date.today()}", "", "Iridium Regular (from Anton 2.116)"]
    f = TTFont(os.path.join(src, 'Anton-Regular.ttf'))
    drop_hinting(f)
    scale_upem(f, 2048)
    for t in ('STAT',):
        if t in f: del f[t]
    CAP = metrics["Iridium-Regular"]["cap"]
    H = glyph_bounds(f, 'H')[3]
    sy = (CAP - YS) / H
    transform_outlines(f, 1.0, sy, 0, YS)
    log.append(f"  height: outlines squashed to {sy:.4f} so capitals are {CAP} units tall (Anton's are {H}), "
               f"horizontal strokes thickened by {YS} units to keep their weight")
    Adder(f, log).all(sup_ref='uni2077')
    argon = TTFont(os.path.join(src, 'Argon-Bold.ttf'))
    s = CAP / glyph_bounds(argon, 'H')[3]
    stem = stem_width(f, 'l'); astem = stem_width(argon, 'l') * s
    borrow(f, argon, SYMBOLS, s, embolden=round(stem - astem), log=log, label='Argon Bold 1.101')
    R = metrics["Iridium-Regular"]
    widths = {int(k): v for k, v in R['widths'].items()}
    fallback = f['hmtx'][f.getBestCmap()[0x30]][0]
    cell = {cp: widths.get(cp, fallback) for cp in list(BOX) + BLOCKS}
    top, bot = (R['win'][0], -R['win'][1])
    add_box_and_blocks(f, cell, top, bot, round(stem * 0.28), log)
    ref = metrics["Iridium-Regular"]
    precondense(f, ref, stem, log)
    respace(f, ref, log)
    # The new letters are fitted into the final line box.
    vertical(f, R, log)
    extend(f, widths, os.path.join(src, 'SofiaSansExtraCondensed[wght].ttf'), GREEK + CYRILLIC, log, PLAIN)
    f['post'].underlinePosition = -307; f['post'].underlineThickness = 102
    set_names(f, legacy_family='Iridium', legacy_style='Regular', typo_family='Iridium', typo_style='Regular',
              ps='Iridium-Regular', weight=400, italic=False, copyright=COPYRIGHT, description=DESC,
              designer='Vernon Adams (Anton); Impossible OS modifications',
              manufacturer='Rizonetech / Impossible OS (modifications); original by Vernon Adams')
    stat(f, [('wght', 'Weight', 400, 'Regular', True)])
    finish(f, out, 'Iridium-Regular', log)
    os.makedirs(out, exist_ok=True)


if __name__ == '__main__':
    main(sys.argv[1], METRICS, sys.argv[2])
