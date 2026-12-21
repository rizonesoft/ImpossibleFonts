"""Exercise explicit legacy symbol runs and editable equations in desktop Word."""
import base64
import hashlib
import io
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path
import uuid
from xml.sax.saxutils import escape
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ROOT / 'tests/documents'
FACES = {'Symbol': 'Sulfur Symbol', 'Wingdings': 'Tungsten Dings',
         'Wingdings 2': 'Tungsten Dings 2', 'Wingdings 3': 'Tungsten Dings 3',
         'Webdings': 'Rhodium Web'}
MATH = 'Manganese Math'
NS = 'http://schemas.openxmlformats.org/'
REL = NS + 'officeDocument/2006/relationships'
W = '{' + NS + 'wordprocessingml/2006/main}'
M = '{' + NS + 'officeDocument/2006/math}'
XML = f'xmlns:w="{W[1:-1]}" xmlns:m="{M[1:-1]}" xmlns:r="{REL}"'
ARROWS = '⇄⇆⇉⇇⇌⇋'
ACCENTS = '^~ˆ˜ˇ'


def slots(index, ours):
    return [x for x in range(32, (255, 256, 250, 241, 256)[index])
            if x != 127 and (index or (x < 127 or x >= 160 and x != 240 and (ours or x != 160)))]


def props(face, size=40):
    return (f'<w:rPr><w:rFonts w:ascii="{face}" w:hAnsi="{face}" w:eastAsia="{face}" w:cs="{face}"/>'
            f'<w:noProof/><w:sz w:val="{size}"/></w:rPr>')


def symbol(face, slot, mode):
    if mode == 'sym':
        content = f'<w:sym w:font="{face}" w:char="F0{slot:02X}"/>'
    else:
        char = chr(slot + (0 if mode == 'ascii' else 0xf000))
        content = f'<w:t xml:space="preserve">{escape(char)}</w:t>'
    return f'<w:r>{props(face)}{content}</w:r>'


def paragraph(content, height, page=False):
    start = '<w:pageBreakBefore/>' if page else ''
    return (f'<w:p><w:pPr>{start}<w:spacing w:before="0" w:after="0" w:line="{height*20}" '
            f'w:lineRule="exact"/><w:jc w:val="center"/></w:pPr>{content}</w:p>')


def grids(ours):
    for i, (original, replacement) in enumerate(FACES.items()):
        face = replacement if ours else original
        for mode in ('sym', 'pua', 'ascii'):
            yield face, mode, [s for s in slots(i, ours) if mode != 'ascii' or s < 127]


def wrap(content):
    for i, width in enumerate(range(110, 171, 5)):
        left = '<w:r>' + props('Arial', 24) + '<w:t xml:space="preserve">Proof </w:t></w:r>'
        right = '<w:r>' + props('Arial', 24) + '<w:t xml:space="preserve"> ending</w:t></w:r>'
        line = paragraph(left + content + right, 24, i == 0)
        yield line.replace('<w:jc w:val="center"/>', f'<w:ind w:right="{(576-width)*20}"/>'
                           '<w:jc w:val="left"/>')


def assemblies():
    yield [0xad, 0xbd, 0xaf]
    yield [0xe9, 0xea, 0xeb]
    for n in (1, 2):
        yield [0xec] + [0xef]*n + [0xed] + [0xef]*n + [0xee]
        yield [0xf3] + [0xf4]*n + [0xf5]


def symbols(ours, control):
    for page, (face, mode, codes) in enumerate(grids(ours)):
        yield paragraph('', 4, bool(page))
        yield ('<w:tbl><w:tblPr><w:tblW w:w="11520" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
               '</w:tblPr><w:tblGrid>' + '<w:gridCol w:w="720"/>'*16 + '</w:tblGrid>')
        for row in range(32, 256, 16):
            yield '<w:tr><w:trPr><w:trHeight w:val="800" w:hRule="exact"/></w:trPr>'
            for slot in range(row, row+16):
                run = symbol(face, slot, mode) if slot in codes else ''
                if control == 'fallback' and page == 2 and slot == 65:
                    run = symbol('Arial', slot, mode)
                yield ('<w:tc><w:tcPr><w:tcW w:w="720" w:type="dxa"/><w:tcMar>'
                       '<w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tcMar>'
                       '<w:vAlign w:val="center"/></w:tcPr>' + paragraph(run, 30) + '</w:tc>')
            yield '</w:tr>'
        yield '</w:tbl>'
    face = FACES['Symbol'] if ours else 'Symbol'
    for i, codes in enumerate([(0xd6, 96, 96), (0xac, 0xbe, 0xbe, 0xae)]):
        yield paragraph(''.join(symbol(face, s, 'pua') for s in codes), 40, i == 0)
    for j, codes in enumerate(assemblies()):
        yield paragraph('', 8, j == 2)
        for k, code in enumerate(codes):
            height = 32 if control == 'join' and j == k == 1 else 24
            yield paragraph(symbol(face, code, 'pua'), height)
    yield from wrap(''.join(symbol(face, 65, 'pua') for _ in range(5)))


def equations(face, control):
    def run(text):
        return f'<m:r>{props(face, 56)}<m:t>{text}</m:t></m:r>'

    x, y = run('x'), run('y')
    frac = f'<m:f><m:num>{x}</m:num><m:den>{y}</m:den></m:f>'
    yield frac
    yield f'<m:rad><m:deg>{run("3")}</m:deg><m:e>{frac}</m:e></m:rad>'
    yield ('<m:nary><m:naryPr><m:chr m:val="∫"/><m:limLoc m:val="undOvr"/><m:grow m:val="1"/>'
           f'</m:naryPr><m:sub>{run("0")}</m:sub><m:sup>{run("1")}</m:sup><m:e>{frac}</m:e></m:nary>')
    rows = ''.join(f'<m:mr><m:e>{a}</m:e><m:e>{b}</m:e></m:mr>' for a, b in ((x, y), (y, x)))
    yield f'<m:d><m:dPr><m:grow m:val="1"/></m:dPr><m:e><m:m>{rows}</m:m></m:e></m:d>'
    for mark in ACCENTS:
        for text in ('x', 'abcd'):
            if control == 'short' and text == 'abcd' and mark == '^':
                yield f'<m:acc><m:accPr><m:chr m:val="^"/></m:accPr><m:e>{run("a")}</m:e></m:acc>' + run('bcd')
                continue
            yield f'<m:acc><m:accPr><m:chr m:val="{mark}"/></m:accPr><m:e>{run(text)}</m:e></m:acc>'


    for arrow in ARROWS:
        for text in ('a', 'catalyst'):
            yield (f'<m:groupChr><m:groupChrPr><m:chr m:val="{arrow}"/><m:pos m:val="bot"/>'
                   f'</m:groupChrPr><m:e>{run(text)}</m:e></m:groupChr>')


def relationships(rows):
    return (f'<Relationships xmlns="{NS}package/2006/relationships">' +
            ''.join(f'<Relationship Id="r{i}" Type="{REL}/{kind}" Target="{target}"/>'
                    for i, (kind, target) in enumerate(rows)) + '</Relationships>')


def package(title, fonts, control=None):
    math = MATH if fonts else 'Cambria Math'
    if title == 'symbols':
        body = ''.join(symbols(bool(fonts), control))
    else:
        body = ''.join(paragraph(f'<m:oMath>{eq}</m:oMath>', 5 if control == 'clip' and i == 0 else 160,
                                 i > 0 and i % 4 == 0) for i, eq in enumerate(equations(math, control)))
        body += ''.join(wrap(f'<m:oMath><m:r>{props(math, 24)}<m:t>abcdxyz</m:t></m:r></m:oMath>'))
        fonts = {}
    section = ('<w:sectPr><w:pgSz w:w="12960" w:h="15840"/><w:pgMar w:top="720" w:left="720" '
               'w:right="720" w:bottom="720" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>')
    if control == "clip":
        section = section.replace('w:top="720"', 'w:top="0"')
    files = {
        '_rels/.rels': relationships([('officeDocument', 'word/document.xml')]),
        'word/document.xml': f'<w:document {XML}><w:body>{body}{section}</w:body></w:document>',
        'word/settings.xml': (f'<w:settings {XML}><w:embedTrueTypeFonts/><w:embedSystemFonts/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat><m:mathPr>'
                              f'<m:mathFont m:val="{math}"/></m:mathPr></w:settings>'),
        'word/_rels/document.xml.rels': relationships([('settings', 'settings.xml'), ('fontTable', 'fontTable.xml')]),
    }
    entries, links = [], []
    for i, (face, data) in enumerate(fonts.items()):
        key = uuid.uuid5(uuid.NAMESPACE_URL, face)
        target = f'fonts/font{i}.odttf'
        links.append(('font', target))
        files['word/'+target] = bytes(a ^ b for a, b in zip(data[:32], key.bytes[::-1]*2)) + data[32:]
        charset = "02"
        entries.append(f'<w:font w:name="{face}"><w:charset w:val="{charset}"/><w:family w:val="auto"/><w:pitch w:val="variable"/><w:embedRegular r:id="r{i}" w:fontKey="{{{str(key).upper()}}}"/></w:font>')
    files['word/fontTable.xml'] = f'<w:fonts {XML}>' + ''.join(entries) + '</w:fonts>'
    files['word/_rels/fontTable.xml.rels'] = relationships(links)
    files['[Content_Types].xml'] = (
        f'<Types xmlns="{NS}package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="odttf" ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont"/>'
        + ''.join(f'<Override PartName="/word/{part}.xml" ContentType="application/vnd.openxmlformats-'
                  f'officedocument.wordprocessingml.{kind}+xml"/>' for part, kind in
                  [('document', 'document.main'), ('settings', 'settings'), ('fontTable', 'fontTable')]) + '</Types>')
    result = io.BytesIO()
    with zipfile.ZipFile(result, 'w') as output:
        for name, data in files.items():
            output.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_STORED)
    return result.getvalue()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    before = path.lstat()
    if (not path.is_relative_to(ROOT) or path.resolve() != path or not path.is_file()
            or before.st_nlink != 1 or before.st_size > 5_000_000):
        raise ValueError(f'unsafe input {path.name}')
    with open(path, 'rb', opener=lambda name, flags: os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)) as f:
        data = f.read(5_000_001)
        for after in (os.fstat(f.fileno()), path.lstat()):
            if not os.path.samestat(before, after) or before.st_ctime_ns != after.st_ctime_ns:
                raise ValueError(f'changed input {path.name}')
    return data


def inputs():
    manifest = json.loads(read(ROOT/'system/manifest.json'))
    result = {}
    for face in [*FACES.values(), MATH]:
        name = face.replace(' ', '') + '-Regular.ttf'
        record, = [item for item in manifest['fonts'] if item['file'] == name]
        data = read(ROOT/'system'/name)
        if digest(data) != record['sha256'] or len(data) != record['bytes']:
            raise ValueError(f'pack mismatch {name}')
        result[face] = data
    return result


def mutant(data, control):
    from fontTools.ttLib import TTFont
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    cmap = font['cmap'].getcmap(3, 0).cmap
    if control == 'swap':
        cmap[0xf041], cmap[0xf042] = cmap[0xf042], cmap[0xf041]
    elif control == 'advance':
        name = cmap[0xf041]
        width, bearing = font['hmtx'][name]
        font['hmtx'][name] = width*2, bearing
    elif control == 'version':
        for entry in font['name'].names:
            if entry.nameID == 5:
                entry.string = 'Version 0.999'.encode(entry.getEncoding())
    else:
        raise ValueError('unknown font control')
    result = io.BytesIO()
    font.save(result)
    return result.getvalue()


def cases(fonts):
    for title in ('symbols', 'equations'):
        original = package(title, {})
        if original != read(DOCUMENTS/(title+'.docx')):
            raise ValueError(f'stale {title} fixture')
        yield title+'-reference', original
        selected = {face: fonts[face] for face in (FACES.values() if title == 'symbols' else [MATH])}
        yield title, package(title, selected)
        controls = ('swap', 'advance', 'version', 'fallback', 'join') if title == 'symbols' else ('clip', 'short')
        for control in controls:
            candidate = selected.copy()
            if control in ('swap', 'advance', 'version'):
                candidate['Sulfur Symbol'] = mutant(candidate['Sulfur Symbol'], control)
            yield control, package(title, candidate, control)


def bridge():
    sys.path.insert(0, str(ROOT/'tools'))
    import windows_host
    from windows_host import met
    python = windows_host.python()
    translate = shutil.which('wslpath')
    if not python or not translate:
        raise RuntimeError('Word requires WSL and Windows python.exe')
    for host in ('windows', 'desktop', 'word'):
        if not met(host):
            raise RuntimeError(f'Windows prerequisite unavailable: {host}')
    worker = ROOT/'tests/word_windows.py'
    read(worker)
    path = subprocess.check_output([translate, '-w', str(worker)], text=True).strip()
    return [python, '-I', '-B', path]


def windows(command, packet):
    # WSL termination must not abandon an active Windows registration.
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})
    try:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   start_new_session=True)
        try:
            out, err = process.communicate(packet, timeout=960)
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous)
    if process.returncode:
        error = err.decode(errors='replace')
        if 'ModuleNotFoundError' in error:
            raise RuntimeError('Windows requires python.exe -m pip install pywin32==312')
        raise RuntimeError('Windows Word probe failed: '+error[-1200:])
    if err.decode().splitlines() != ['recovered '+name for name in ('contention', 'legacy', 'upgrade-draft', 'collision', 'upgrade', 'sharing', 'restart', 'created', 'first-write', 'partial', 'crash', 'removal', 'hang')]:
        raise RuntimeError('incomplete Windows recovery checks')
    return {name: base64.b64decode(data, validate=True) for name, data in json.loads(out).items()}


def payload(fonts):
    files = dict(cases(fonts), math=fonts[MATH])
    pins = json.loads(read(DOCUMENTS/'word.json'))
    if {key: digest(data) for key, data in files.items()} != pins:
        raise ValueError('unreviewed Word fixture or font')
    return json.dumps({key: base64.b64encode(data).decode() for key, data in files.items()}).encode()


def main():
    from word_pages import verify
    command = bridge()
    fonts = inputs()
    documents = windows(command, payload(fonts))
    verify(documents, fonts)
    print('Word passed both document pairs, seven rendered controls and thirteen recovery checks')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        sys.exit(f'Word proof failed: {error}')
