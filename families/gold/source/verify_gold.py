"""Gold checks: every glyph EB Garamond already had keeps its advance width and outline at each weight;
lists what Gold adds, and checks line spacing against the selected private snapshot."""
import io
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from measure import selected


def matches_lines(font, reference):
    upm = font["head"].unitsPerEm
    expected = tuple(round(v * upm / reference["upm"]) for v in reference["hhea"])
    hh = font["hhea"]
    return (hh.ascent, hh.descent, hh.lineGap) == expected


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: verify_gold.py BASE_DIR FONT_DIR")
    base, gold = sys.argv[1:]
    reference = selected("gold")["Gold-Regular"]
    WEIGHTS = [(400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')]
    for italic in (False, True):
        src = f"{base}/EBGaramond{'-Italic' if italic else ''}[wght].ttf"
        for w, wn in WEIGHTS:
            name = f"Gold-{wn}{'Italic' if italic else ''}" if not (italic and w == 400) else 'Gold-Italic'
            e = instantiateVariableFont(TTFont(src), {'wght': w})
            b = io.BytesIO(); e.save(b); b.seek(0); e = TTFont(b)   # saved instance: coordinates rounded, as in Gold's statics
            g = TTFont(f'{gold}/ttf/{name}.ttf')
            eo, go = set(e.getGlyphOrder()), set(g.getGlyphOrder())
            wd = [n for n in eo if e['hmtx'][n][0] != g['hmtx'][n][0]]
            egs, ggs = e.getGlyphSet(), g.getGlyphSet()
            od = []
            for n in eo:
                a = DecomposingRecordingPen(egs); egs[n].draw(a)
                b = DecomposingRecordingPen(ggs); ggs[n].draw(b)
                if a.value != b.value:
                    od.append(n)
            ec, gc = e.getBestCmap(), g.getBestCmap()
            newcp = sorted(set(gc) - set(ec))
            remap = [c for c in ec if gc.get(c) != ec[c]]
            print(f"{name}: {len(eo)} EB Garamond glyphs, advance widths changed: {len(wd)}, outlines changed: {len(od)}"
                  f"{' ' + str(od[:5]) if od else ''}; new glyphs: {sorted(go - eo)}; new characters: {len(newcp)} "
                  f"({' '.join(f'U+{c:04X}' for c in newcp)}); characters remapped: {len(remap)}")
    v = TTFont(f'{gold}/ttf/Gold-Regular.ttf')
    if not matches_lines(v, reference):
        sys.exit("Gold Regular line spacing differs")
    print("Gold Regular line spacing matches")
