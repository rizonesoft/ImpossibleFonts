import unittest
import io
import zipfile
import xml.etree.ElementTree as ET

import word_documents as word


class Fixtures(unittest.TestCase):
    def test_originals(self):
        for title in ('symbols', 'equations'):
            data = word.package(title, {})
            self.assertEqual(data, (word.DOCUMENTS / (title + '.docx')).read_bytes())
            with zipfile.ZipFile(io.BytesIO(data)) as doc:
                body = ET.fromstring(doc.read('word/document.xml'))
                if title == 'symbols':
                    for name, n in zip(word.FACES, [188, 223, 217, 208, 223]):
                        slots = [s.get(word.W+'char') for s in body.iter(word.W+'sym')
                                 if s.get(word.W+'font') == name]
                        self.assertEqual(len(set(slots)), n, name)
                else:
                    for kind in ('f', 'rad', 'nary', 'm', 'd', 'acc'):
                        self.assertTrue(list(body.iter(word.M + kind)))

    def test_explicit_slots(self):
        for i, (face, count) in enumerate(zip(word.FACES.values(), (189, 223, 217, 208, 223))):
            symbols = word.slots(i, True)
            self.assertEqual(len(symbols), count)
            self.assertEqual(sorted(set(symbols)), symbols)
            self.assertNotIn(127, symbols)
            self.assertEqual(symbols[:95], list(range(32, 127)))
            for mode in ('ascii', 'pua', 'sym'):
                for code in symbols[:95] if mode == 'ascii' else symbols:
                    run = ET.fromstring(f'<test {word.XML}>{word.symbol(face, code, mode)}</test>')
                    self.assertEqual(run.find('.//'+word.W+'rFonts').get(word.W+'ascii'), face)
                    if mode == 'sym':
                        self.assertEqual(run.find('.//'+word.W+'sym').get(word.W+'char'), f'F0{code:02X}')
                    else:
                        self.assertEqual(run.find('.//'+word.W+'t').text, chr(code if mode == 'ascii' else 61440+code))

    def test_reviewed_inputs(self):
        fonts = word.inputs()
        word.payload(fonts)
        fonts[word.MATH] += b'x'
        with self.assertRaisesRegex(ValueError, 'unreviewed'):
            word.payload(fonts)

    def test_no_links_or_macros(self):
        for key, data in word.cases(word.inputs()):
            with zipfile.ZipFile(io.BytesIO(data)) as doc:
                self.assertEqual(len(set(doc.namelist())), len(doc.namelist()))
                for name in doc.namelist():
                    if name.endswith('.odttf'):
                        continue
                    xml = doc.read(name)
                    ET.fromstring(xml)
                    self.assertNotIn(b'External', xml)
                    self.assertNotIn(b'macroEnabled', xml)
                content = ET.fromstring(doc.read('word/document.xml'))
                if key in ('equations', 'equations-reference'):
                    self.assertEqual(len(list(content.iter(word.M+'oMath'))), 39)
                    marks = [node.get(word.M+'val') for node in content.iter(word.M+'chr')]
                    for char in '^~ˆ˜ˇ⇄⇆⇉⇇⇌⇋':
                        self.assertEqual(marks.count(char), 2)

    def test_missing_host(self):
        from unittest.mock import patch
        with patch.object(word.shutil, 'which', return_value=None):
            with self.assertRaisesRegex(RuntimeError, 'Windows python'):
                word.bridge()
        for host in ('windows', 'desktop', 'word'):
            with patch.object(word.shutil, 'which', return_value='unavailable'):
                import sys
                sys.path.insert(0, str(word.ROOT/'tools'))
                with patch('windows_host.met', side_effect=lambda name: name != host):
                    with self.assertRaisesRegex(RuntimeError, 'unavailable: '+host):
                        word.bridge()

    def test_missing_windows_modules(self):
        from unittest.mock import patch
        with patch.object(word.subprocess, 'Popen') as process:
            process.return_value.communicate.return_value = b'', b'ModuleNotFoundError'
            process.return_value.returncode = 1
            with self.assertRaisesRegex(RuntimeError, 'pywin32'):
                word.windows([], b'')

    def test_refuse_special_inputs(self):
        for path in (word.DOCUMENTS, word.DOCUMENTS/'../documents/word.json'):
            with self.assertRaises((OSError, ValueError)):
                word.read(path)

    def test_controls_must_reach_expected_stage(self):
        from word_pages import rejected
        with self.assertRaisesRegex(ValueError, 'missed control'):
            rejected('wrong drawing', lambda: True)
        with self.assertRaisesRegex(ValueError, 'startup'):
            rejected('wrong drawing', int, 'startup')

    def test_source_tables(self):
        import csv
        import re
        source = word.ROOT/'families'
        with (source/'sulfur-symbol/source/symbol-slots.csv').open(newline='') as stream:
            self.assertEqual([int(row['code'], 16) for row in csv.DictReader(stream)], word.slots(0, True))
        for index, stem in enumerate(('wingdings', 'wingdings2', 'wingdings3', 'webdings'), 1):
            text = (source/'tungsten-dings/source/data'/(stem+'.txt')).read_text()
            codes = [int(a, 16) for a in re.findall(r'(?:^|\|)([0-9A-F]{2}) ', text, re.MULTILINE)]
            if index == 1:
                codes.append(255)  # Separate framed window in the build recipe.
            self.assertEqual(codes, word.slots(index, True))


class PageChecks(unittest.TestCase):
    def test_words_without_equations(self):
        import pymupdf
        from word_pages import wrapping
        with pymupdf.open() as doc:
            page = doc.new_page()
            for i in range(13):
                page.insert_text((40, 40+50*i), 'Proof')
                page.insert_text((180, 40+50*i+24*(i < 2)), 'ending')
            with self.assertRaisesRegex(ValueError, 'inline content'):
                wrapping(doc, 0)

    def test_lost_rule(self):
        from word_pages import construct
        with self.assertRaisesRegex(ValueError, 'rule'):
            construct(0, '𝑥𝑦', [])

    def test_swapped_pack(self):
        from word_pages import approved_drawings
        from fontTools.ttLib import TTFont
        for face, data in word.inputs().items():
            if face == word.MATH:
                continue
            approved_drawings(face, TTFont(io.BytesIO(data)))
            with self.assertRaisesRegex(ValueError, 'approved'):
                approved_drawings(face, TTFont(io.BytesIO(word.mutant(data, 'swap'))))

    def test_wrong_reference_ink(self):
        from word_pages import reference_ink
        from fontTools.ttLib import TTFont
        import copy
        data = word.inputs()['Sulfur Symbol']
        source = TTFont(io.BytesIO(data))
        rendered = copy.deepcopy(source)
        glyphs = rendered['glyf']
        cmap = rendered['cmap'].getcmap(3, 0).cmap
        a, b = cmap[0xf041], cmap[0xf042]
        glyphs[a], glyphs[b] = glyphs[b], glyphs[a]
        with self.assertRaisesRegex(ValueError, 'original drawing'):
            reference_ink('Symbol', 65, rendered, rendered.getGlyphID(a), source)


@unittest.skipUnless(hasattr(word.signal, 'pthread_sigmask'), 'WSL controller only')
class Shutdown(unittest.TestCase):
    def test_termination_waits_for_controller(self):
        from unittest.mock import patch
        sig = word.signal.SIGTERM
        events = []
        previous = word.signal.signal(sig, lambda *_: events.append('terminated'))

        def finish(*args, **kwargs):
            word.signal.raise_signal(sig)
            events.append('clean')
            return b'', b''

        try:
            with patch.object(word.subprocess, 'Popen') as process:
                process.return_value.communicate.side_effect = finish
                process.return_value.returncode = 1
                with self.assertRaises(RuntimeError):
                    word.windows([], b'')
        finally:
            word.signal.signal(sig, previous)
        self.assertEqual(events, ['clean', 'terminated'])
