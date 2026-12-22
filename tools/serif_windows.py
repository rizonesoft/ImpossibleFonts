"""Set Cyrillic text in two DirectWrite faces, ours and the installed original. Return agreement and our own kerning."""
import ctypes as c
import json
from contextlib import ExitStack
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from germanium_windows import explicit_face, installed, opened
from variable_windows import P, U, acquire, call, guid

LOCALES = {"ru": "ru-RU", "uk": "uk-UA", "be": "be-BY", "bg": "bg-BG", "sr": "sr-Cyrl-RS", "mk": "mk-MK"}
MEASURES = tuple(em * 2048 for em in (8, 11, 14, 17, 20, 25, 30, 40))


class Script(c.Structure):
    _fields_ = [("script", c.c_uint16), ("shapes", c.c_uint32)]


class Properties(c.Structure):
    _fields_ = [("iso", U), ("number", U), ("lookahead", U), ("justification", U), ("flags", U)]


class Feature(c.Structure):
    _fields_ = [("tag", U), ("value", U)]


class Features(c.Structure):
    _fields_ = [("items", c.POINTER(Feature)), ("count", U)]


def cyrillic(analyzer):
    """DirectWrite's own number for the Cyrillic script, found by its ISO 15924 code."""
    for number in range(512):
        found = Properties()
        try:
            call(analyzer, 14, Script(number, 0), c.pointer(found))
        except OSError:
            break
        if found.iso == int.from_bytes(b"Cyrl", "little"):
            return Script(number, 0)
    raise ValueError("no Cyrillic script")


def shape(analyzer, face, text, locale, script, kerning):
    """The glyph and the advance of each letter. Every other default feature stays on."""
    n, maximum = len(text), 3 * len(text) + 16
    clusters, letters = (c.c_ushort * n)(), (c.c_ushort * n)()
    ids, props = (c.c_ushort * maximum)(), (c.c_ushort * maximum)()
    count = U()
    feature = Feature(int.from_bytes(b"kern", "little"), int(kerning))
    chosen = (c.POINTER(Features) * 1)(c.pointer(Features(c.pointer(feature), 1)))
    lengths = (U * 1)(n)
    source, where = c.c_wchar_p(text), c.c_wchar_p(locale)
    call(analyzer, 7, source, U(n), face, U(0), U(0), c.pointer(script), where, P(),
         chosen, lengths, U(1), U(maximum), clusters, letters, ids, props, c.pointer(count))
    if count.value != n or list(clusters) != list(range(n)) or not all(ids[:n]):
        raise ValueError("text is not one drawn glyph for each letter")
    advances, offsets = (c.c_float * n)(), (c.c_float * (2 * n))()
    call(analyzer, 8, source, clusters, letters, U(n), ids, props, count, face,
         c.c_float(2048), U(0), U(0), c.pointer(script), where, chosen, lengths, U(1), advances, offsets)
    return list(ids[:n]), list(advances)


def wrapped(text, advances, measure):
    """Where a paragraph breaks at its spaces. A space at the end of a line hangs."""
    result, start, width, space = [], 0, 0, None
    at = 0
    while at < len(text):
        if text[at] == " ":
            space = at
        elif width + advances[at] > measure and space is not None and space > start:
            result.append(space)
            start, width, at, space = space + 1, 0, space + 1, None
            continue
        width += advances[at]
        at += 1
    return result


def row(text, ours, original):
    """Ours and the original, each as (glyphs, advances) without and with kerning."""
    for plain, kerned in (ours, original):
        if plain[0] != kerned[0]:
            raise ValueError("kerning changed a glyph")
    left, right = ours[0][1], original[0][1]
    same = all(abs(a - b) < 0.01 for a, b in zip(left, right, strict=True))
    lines = all(wrapped(text, left, m) == wrapped(text, right, m) for m in MEASURES)
    return [same, lines, round(sum(ours[1][1]) - sum(left))]


def run(packet, original=installed):
    result = []
    with ExitStack() as stack:
        factory = P()
        create = c.WinDLL("dwrite").DWriteCreateFactory
        create.restype = c.HRESULT
        create(1, guid("F3744D80-21F7-42EB-B35D-995BC72FC223"), c.byref(factory))
        stack.callback(call, factory, 2, result=U)
        base = acquire(stack, factory, 21)
        analyzer = acquire(stack, base, 0, c.cast(guid("80DAD800-E21F-4E83-96CE-BFCCE500DB7C"), P))
        script = cyrillic(analyzer)
        loader = acquire(stack, factory, 44)
        call(factory, 13, loader)
        stack.callback(call, factory, 14, loader)
        for style, source, encoded in packet["pairs"]:
            with ExitStack() as pair:
                data = opened(encoded), original(source)
                faces = [explicit_face(pair, factory, acquire(
                    pair, loader, 4, factory, c.c_char_p(raw), U(len(raw)), P())) for raw in data]
                for language, text in packet["texts"].items():
                    shaped = [[shape(analyzer, face, text, LOCALES[language], script, on) for on in (False, True)]
                              for face in faces]
                    result.append([style, language, *row(text, *shaped)])
    return result


if __name__ == "__main__":
    try:
        # Tests compare two open fonts with --open. The audit never passes it.
        print(json.dumps(run(json.load(sys.stdin), opened if sys.argv[1:] == ["--open"] else installed)))
    except Exception:
        sys.exit("Serif DirectWrite comparison failed")
