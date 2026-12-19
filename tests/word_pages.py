"""Check Word's fixed pages, including the actual embedded PDF glyphs."""
from functools import lru_cache
import hashlib
import io

from fontTools.ttLib import TTFont
from PIL import Image, ImageOps
import pymupdf as pdf

from word_documents import ACCENTS, ARROWS, FACES, MATH, assemblies, grids

ORIGINAL = ['SymbolMT', 'Wingdings-Regular', 'Wingdings2', 'Wingdings3', 'Webdings']


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


@lru_cache(maxsize=8192)
def drawing(font, gid):
    glyph = font['glyf'][font.getGlyphName(gid)]
    points, ends, flags = glyph.getCoordinates(font['glyf'])
    return tuple(points), tuple(ends), tuple(flag & 1 for flag in flags)


# Reviewed drawings from 43e9c0b, independent of package pins and rebuilt fonts.
APPROVED = {
    'Sulfur Symbol': 'ceae50a90dd596b772f46c51e51ff841679cb160fd010323dae1b1eab5346bea',
    'Tungsten Dings': 'c428adbfdbd95f74e34d46cd807003deaf336c4671bc7c5ed03965b3bf1159a8',
    'Tungsten Dings 2': '2dcfca73020cba624a0dd1fccd771cc2e77f164c4d0905eabcf5b2b83870638f',
    'Tungsten Dings 3': '8490fa2cb6223f70e9c24e12196a03d110325657fd507c592b36bd32403d8adc',
    'Rhodium Web': '5f5204c2696f6dcf3d4d2ef011c700ccd84badba151d211a410ca8ab3bebfd23',
}


def approved_drawings(name, font):
    cmap = font['cmap'].getcmap(3, 0).cmap
    ordered = [(code, drawing(font, font.getGlyphID(glyph)))
               for code, glyph in sorted(cmap.items()) if code >= 0xf000]
    require(hashlib.sha256(repr(ordered).encode()).hexdigest() == APPROVED[name], name+' unapproved slot drawings')


def raster(page, scale=3):
    pix = page.get_pixmap(matrix=pdf.Matrix(scale, scale), colorspace=pdf.csGRAY)
    return ImageOps.invert(Image.frombytes('L', (pix.width, pix.height), pix.samples))


def face_output(page, name, source):
    fonts = [f for f in page.get_fonts() if not f[3].endswith('+Aptos')]
    require(len(fonts) == 1, f'{name} fallback page {page.number+1}')
    ref, _, _, label, *_ = fonts[0]
    label = label.split('+')[-1]
    if source and name != MATH:
        require(label.startswith('___WRD_EMBED_SUB_'), f'{name} fallback')
    else:
        require(label == ('ManganeseMath-Regular' if source else name), f'{name} fallback')
    rendered = None
    if source:
        rendered = TTFont(io.BytesIO(page.parent.extract_font(ref)[3]))
        require(rendered['name'].getDebugName(5) == source['name'].getDebugName(5), f'{name} version')
    chars = []
    for span in page.get_texttrace():
        if span['font'] == 'Aptos' and all(c[0] == 32 for c in span['chars']):
            continue
        require(span['font'] == label, f'{name} fallback')
        chars.extend(span['chars'])
    return rendered, chars


def installed_face(name):
    import measure
    slug = ('sulfur-symbol' if name == 'Symbol' else 'rhodium-web' if name == 'Webdings'
            else 'tungsten-dings')
    stem = FACES[name].replace(' ', '')+'-Regular'
    record = measure.inventory()[slug][stem]
    path = measure.INSTALLED_FONTS/record['file']
    measure.regular_input(path, reference=(0, None, measure.expected_name(slug, stem)))
    before = path.stat()
    face = TTFont(io.BytesIO(path.read_bytes()))
    after = path.stat()
    require((before.st_ino, before.st_size, before.st_mtime_ns) ==
            (after.st_ino, after.st_size, after.st_mtime_ns) and
            face['name'].getDebugName(1) == name, name+' original identity')
    return face


def reference_ink(name, code, rendered, gid, installed):
    cmap = installed['cmap'].getcmap(3, 0).cmap
    expected = installed.getGlyphID(cmap[0xf000+code])
    require(drawing(rendered, gid) == drawing(installed, expected), f'{name} {code:02X} original drawing')


def grid_check(doc, sources):
    ours = bool(sources)
    require(len(doc) == 18, 'symbol pagination')
    glyphs = {}
    references = {} if ours else {name: installed_face(name) for name in FACES}
    for face in FACES.values():
        if sources:
            approved_drawings(face, sources[face])
    for i, (name, mode, codes) in enumerate(grids(ours)):
        page = doc[i]
        source = sources.get(name)
        font, chars = face_output(page, name if ours else ORIGINAL[i//3], source)
        if not ours:
            record, = [f for f in page.get_fonts() if f[3].split('+')[-1] == ORIGINAL[i//3]]
            font = TTFont(io.BytesIO(doc.extract_font(record[0])[3]))
        require(len(chars) == len(codes), f'{name} {mode} slot count')
        image = raster(page)
        bad = []
        for code, (uni, gid, (x, y), _) in zip(codes, chars):
            col, row = code % 16, code//16 - 2
            left, top = 36 + 36*col, 40 + 40*row
            ink = image.crop((left*3, top*3, (left+36)*3, (top+40)*3)).getbbox()
            reason = f'{name} {mode} {code:02X}'
            require((not ours or uni == 0xf000+code) and gid and left <= x < left+36 and top <= y < top+40, reason+' slot')
            require(glyphs.setdefault((name, code), gid) == gid, reason+" encoding mismatch")
            require(bool(ink) == (code != 32), reason+' ink')
            if ours:
                expected = source.getGlyphID(source['cmap'].getcmap(3, 0).cmap[uni])
                if drawing(font, gid) != drawing(source, expected):
                    bad.append(f'{code:02X}')
            else:
                reference_ink(name, code, font, gid, references[name])
        require(not bad, f'{name} {mode} wrong drawing ' + ','.join(bad))


def wrapping(doc, start, source=None):
    math = start == 7
    expected = '𝑎𝑏𝑐𝑑𝑥𝑦𝑧' if math else '\uf041'*5
    for page in list(doc)[start:]:
        content = ''.join(chr(c[0]) for span in page.get_texttrace() for c in span['chars'] if c[0] != 32)
        require(content == ('Proof' + expected + 'ending')*content.count('Proof') and 'Proof' in content,
                'missing inline content')
        label = ('ManganeseMath-Regular' if source else 'CambriaMath') if math else (
            '___WRD_EMBED_SUB_' if source else 'SymbolMT')
        targets = [f for f in page.get_fonts() if f[3].split('+')[-1].startswith(label)]
        require(len(targets) == 1, 'inline content fallback')
        if source:
            rendered = TTFont(io.BytesIO(page.parent.extract_font(targets[0][0])[3]))
        for span in page.get_texttrace():
            for u, gid, *_ in span['chars']:
                if chr(u) not in expected:
                    continue
                require(gid and span['font'] == targets[0][3].split('+')[-1], 'inline content fallback')
                if source:
                    cmap = source.getBestCmap() if math else source['cmap'].getcmap(3, 0).cmap
                    require(drawing(rendered, gid) == drawing(source, source.getGlyphID(cmap[u])),
                            'inline content drawing')
    markers = [(word[4], page.number, round(word[1])) for page in list(doc)[start:]
               for word in page.get_text('words') if word[4] in ('Proof', 'ending')]
    require([m[0] for m in markers] == ['Proof', 'ending']*13, 'mixed text markers')
    wrapped = [a[1:] != b[1:] for a, b in zip(markers[::2], markers[1::2])]
    return tuple(m[1:] for m in markers), wrapped


def joins(doc, sources):
    scale = 4
    for i in (15, 16):
        page = doc[i]
        name = 'Sulfur Symbol' if sources else 'SymbolMT'
        source = sources.get(name)
        font, chars = face_output(page, name, source)
        vertical = list(assemblies())
        groups = ([(0xd6, 96, 96), (0xac, 0xbe, 0xbe, 0xae)] + vertical[:2] if i == 15 else vertical[2:])
        require(len(chars) == sum(map(len, groups)), 'assembly count')
        image = raster(page, scale)
        offset = 0
        for j, codes in enumerate(groups):
            runs = chars[offset:offset+len(codes)]
            offset += len(codes)
            horizontal = i == 15 and j < 2
            if not sources:
                require(all(gid for _, gid, *_ in runs), 'reference assembly missing')
                continue
            for code, (uni, gid, *_rest) in zip(codes, runs):
                target = source['cmap'].getcmap(3, 0).cmap[0xf000+code]
                require(uni == 0xf000+code and drawing(font, gid) == drawing(source, source.getGlyphID(target)),
                        f'assembly {code:02X} drawing')
            if horizontal:
                y = round(runs[0][2][1])
                strip = image.crop((0, (y-22)*scale, image.width, (y+6)*scale))
                axis = 0
            else:
                strip = image.crop((0, round((runs[0][2][1]-19)*scale), image.width,
                                    round((runs[-1][2][1]+6)*scale)))
                axis = 1
            bounds = strip.getbbox()
            require(bounds, 'missing assembly')
            occupied = strip.crop(bounds).getprojection()[axis]
            if i == 15 and j == 2:
                # The standalone vertical arrows retain their documented short shafts.
                require(occupied.count(0) <= 8*scale, 'vertical arrow gap increased')
            else:
                require(all(occupied), f'broken join {codes[0]:02X}')


def stretch(source, chars, index, previous):
    mark = (ACCENTS+ARROWS)[(index-4)//2]
    require(any(u == ord(mark) for u, *_ in chars), f'{mark} missing')
    boxes = []
    for u, gid, x, size in chars:
        if u in (ord(mark), 32):
            glyph = source['glyf'][source.getGlyphName(gid)]
            factor = size / source['head'].unitsPerEm
            boxes.append((x + glyph.xMin*factor, x + glyph.xMax*factor))
    left, right = min(a for a, b in boxes), max(b for a, b in boxes)
    if index % 2:
        require(right-left >= previous*1.8, f'{mark} insufficient extension')
    require(abs((left+right)/2 - 324) < 2, f'{mark} alignment')
    if mark in ARROWS:
        require(all(a[1]+.5 >= b[0] for a, b in zip(boxes, boxes[1:])), f'{mark} join')
    return right-left


def construct(index, text, rules):
    expected = ('𝑥𝑦', '√𝑥𝑦3', '∫𝑥𝑦10', '(𝑥𝑦𝑦𝑥)')
    require(text == expected[index], f'incomplete construct {index}')
    require(len(rules) == (1, 2, 1, 0)[index] and all(rect.width > 5 and rect.height > 0 for rect in rules),
            f'missing rule {index}')


def math_check(doc, sources):
    require(len(doc) == 8, 'math pagination')
    source = sources.get(MATH)
    previous = None
    for i in range(7):
        page = doc[i]
        image = raster(page, 4)
        bounds = image.getbbox()
        require(bounds and min(bounds[0], bounds[1], image.width-bounds[2], image.height-bounds[3]) > 4,
                f'math clipping page {i+1}')
        font, chars = face_output(page, MATH if source else 'CambriaMath', source)
        if source:
            require(all(gid and drawing(font, gid) == drawing(source, gid) for _, gid, *_ in chars),
                    f'math outline page {i+1}')
        for row in range(2 if i == 6 else 4):
            index = 4*i+row
            top = 36+row*160
            region = image.crop((0, top*4, image.width, (top+160)*4))
            box = region.getbbox()
            require(box and box[1] > 0 and box[3] < region.height, f'math clipping construct {index}')
            group = [(u, g, x, s['size']) for s in page.get_texttrace() if s['font'] != 'Aptos'
                     for u, g, (x, y), _ in s['chars'] if top <= y < top+160]
            require(len(group) >= 2, f'empty construct {index}')
            if not i:
                text = ''.join(chr(u) for u, *_ in group if u != 32)
                rules = [path['rect'] for path in page.get_drawings() if top <= path['rect'].y0 < top+160]
                construct(index, text, rules)
            if source and i:
                previous = stretch(source, group, index, previous)


def rejected(reason, function, *args):
    try:
        function(*args)
    except ValueError as exc:
        if reason not in str(exc):
            raise
        print('Rejected', exc)
        return
    raise ValueError(f'missed control {reason}')


def symbol_wrap(doc, reference, font):
    require(len(doc) == len(reference) and wrapping(doc, 17, font) == wrapping(reference, 17), 'symbol wrap changed')


def verify(documents, fonts):
    sources = {name: TTFont(io.BytesIO(data)) for name, data in fonts.items()}
    docs = {name: pdf.open(stream=data, filetype='pdf') for name, data in documents.items()}
    for suffix, inputs in [('-reference', {}), ('', sources)]:
        grid_check(docs['symbols'+suffix], inputs)
        joins(docs['symbols'+suffix], inputs)
        math_check(docs['equations'+suffix], inputs)
    symbol_wrap(docs['symbols'], docs['symbols-reference'], sources['Sulfur Symbol'])
    results = {}
    for title, start, threshold, face in [('symbols', 17, 7, 'Sulfur Symbol'), ('equations', 7, 1, MATH),
                                          ('equations-reference', 7, 2, None)]:
        locations, flags = wrapping(docs[title], start, sources.get(face))
        results[title] = flags
        require(flags == [i < threshold for i in range(13)], title+' wrap boundary')
        line = locations[0][1]
        for i, wrap in enumerate(flags):
            require(locations[2*i] == (start, line), title+' paragraph position')
            line += 24 * wrap
            require(locations[2*i+1] == (start, line), title+' trailing position')
            line += 24
    delta = [110+5*i for i, pair in enumerate(zip(results['equations'], results['equations-reference']))
             if pair[0] != pair[1]]
    print('Math wrap differences at test widths (points)', delta)
    rejected('wrong drawing 41,42', grid_check, docs['swap'], sources)
    rejected('Sulfur Symbol fallback page 3', grid_check, docs['fallback'], sources)
    rejected('Sulfur Symbol version', grid_check, docs['version'], sources)
    rejected('symbol wrap changed', symbol_wrap, docs['advance'], docs['symbols-reference'], sources['Sulfur Symbol'])
    rejected('broken join E9', joins, docs['join'], sources)
    rejected('math clipping', math_check, docs['clip'], sources)
    rejected('^ insufficient extension', math_check, docs['short'], sources)
    return docs
