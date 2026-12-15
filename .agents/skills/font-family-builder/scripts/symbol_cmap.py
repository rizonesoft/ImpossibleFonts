"""Symbol-encoded cmaps for dingbat/symbol fonts that stand in for fonts like Wingdings or Symbol.

Old documents store such symbols as plain byte codes (0x21-0xFF) in a font with a Windows Symbol
cmap (platform 3, encoding 0). Windows looks them up at U+F020-U+F0FF; some apps use the
U+0020-U+00FF mirror. A stand-in font must put each symbol at the SAME slot the original uses.

Library:  set_symbol_cmap(font, {slot_int: glyph_name})   (slot 0x20-0xFF)
          write_mapping(rows, csv_path, md_path)           rows: dicts with slot, unicode, glyph, source, status
CLI:      symbol_cmap.py check FONT                          coverage of slots and mirror consistency
          symbol_cmap.py apply FONT SLOTS.csv OUT            CSV columns: slot,glyph (slot as 0x41)

Rules (see reference/special-families.md): take the slot list only from public documentation and
Unicode's own mapping tables, never from the proprietary font file; leave a slot empty where the
original leaves it empty; list every gap in a gaps CSV; hint with ttfautohint --symbol.
"""
import sys, csv
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4


def set_symbol_cmap(font, slots):
    cm = {}
    for s, g in slots.items():
        assert 0x20 <= s <= 0xFF, hex(s)
        cm[s] = g; cm[0xF000 + s] = g
    st = cmap_format_4(4); st.platformID, st.platEncID, st.language = 3, 0, 0
    st.cmap = dict(sorted(cm.items()))
    t = newTable('cmap'); t.tableVersion = 0; t.tables = [st]
    font['cmap'] = t
    os2 = font['OS/2']
    os2.ulCodePageRange1 = 1 << 31            # Symbol character set
    os2.ulCodePageRange2 = 0
    os2.usFirstCharIndex = 0xF000 + min(slots); os2.usLastCharIndex = 0xF000 + max(slots)
    return font


def write_mapping(rows, csv_path, md_path=None, title='Slot mapping'):
    cols = ['slot', 'symbol_code_point', 'unicode', 'unicode_name', 'glyph', 'source_font', 'status']
    import unicodedata
    for r in rows:
        s = int(str(r['slot']), 16) if isinstance(r['slot'], str) else r['slot']
        r['slot'] = f'0x{s:02X}'; r['symbol_code_point'] = f'U+{0xF000 + s:04X}'
        u = r.get('unicode')
        if isinstance(u, int):
            r['unicode_name'] = unicodedata.name(chr(u), ''); r['unicode'] = f'U+{u:04X}'
    with open(csv_path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    if md_path:
        lines = [f'# {title}', '', '| Slot | Symbol code point | Unicode | Name | Status |', '|---|---|---|---|---|']
        lines += [f"| {r['slot']} | {r['symbol_code_point']} | {r.get('unicode', '')} | {r.get('unicode_name', '')} | {r.get('status', '')} |" for r in rows]
        open(md_path, 'w').write('\n'.join(lines) + '\n')


def check(path):
    f = TTFont(path)
    sym = [t for t in f['cmap'].tables if t.platformID == 3 and t.platEncID == 0]
    if not sym:
        print('no (3,0) symbol cmap: Windows will not treat this as a symbol font'); return 1
    cm = sym[0].cmap
    hi = {c - 0xF000: g for c, g in cm.items() if 0xF020 <= c <= 0xF0FF}
    lo = {c: g for c, g in cm.items() if 0x20 <= c <= 0xFF}
    print(f'slots filled (U+F020-U+F0FF): {len(hi)} of 224')
    miss_mirror = [f'0x{s:02X}' for s in hi if lo.get(s) != hi[s]]
    print('mirror U+0020-U+00FF matches: ' + ('yes' if not miss_mirror else 'no: ' + ' '.join(miss_mirror)))
    empty = [f'0x{s:02X}' for s in range(0x20, 0x100) if s not in hi]
    print('empty slots: ' + (' '.join(empty) or 'none'))
    uni = [t for t in f['cmap'].tables if t.isUnicode()]
    print('also has a Unicode cmap: ' + ('yes' if uni else 'no'))
    return 1 if miss_mirror else 0


def apply(path, csvp, out):
    f = TTFont(path)
    slots = {int(r['slot'], 16): r['glyph'] for r in csv.DictReader(open(csvp)) if r.get('glyph')}
    missing = [g for g in slots.values() if g not in f.getGlyphOrder()]
    assert not missing, f'glyphs not in font: {missing[:10]}'
    set_symbol_cmap(f, slots); f.save(out); print(f'{len(slots)} slots -> {out}')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'check':
        sys.exit(check(sys.argv[2]))
    if len(sys.argv) == 5 and sys.argv[1] == 'apply':
        apply(*sys.argv[2:5]); sys.exit(0)
    sys.exit(__doc__)
