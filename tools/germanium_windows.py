"""Compare two explicit DirectWrite faces in process. Return only public break positions."""
import base64
import ctypes as c
import hashlib
import json
import os
from contextlib import ExitStack
from functools import partial
from pathlib import Path, PureWindowsPath
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from variable_windows import P, U, acquire, call, guid


def shape(analyzer, face, text):
    n, maximum = len(text), 3 * len(text) + 16
    short = c.c_ushort
    clusters, letters = (short * n)(), (short * n)()
    ids, props = (short * maximum)(), (short * maximum)()
    count, script = U(), U()
    source = c.c_wchar_p(text)
    locale = c.c_wchar_p("en-US")
    call(analyzer, 7, source, U(n), face, U(0), U(0), c.pointer(script), locale,
         P(), P(), P(), U(0), U(maximum), clusters, letters, ids, props, c.pointer(count))
    if not 0 < count.value <= maximum or not all(ids[:count.value]):
        raise ValueError("missing glyphs")
    advances, offsets = (c.c_float * maximum)(), (c.c_float * (2 * maximum))()
    call(analyzer, 8, source, clusters, letters, U(n), ids, props, count, face,
         c.c_float(2048), U(0), U(0), c.pointer(script), locale, P(), P(), U(0), advances, offsets)
    return sum(advances[:count.value])


def breaks(first, prefix, whole, measure):
    if not 0 < first <= measure < whole or not first < prefix < whole:
        raise ValueError("invalid wrap control")
    return 2 if prefix <= measure else 1


def compare(left, right):
    return ["".join(str(breaks(*line, anchor[1] + delta)) for delta in (-1, 0, 1))
            for anchor in (left, right) for line in (left, right)]


def rows(style, words, measures):
    """One row for each word. MEASURES are two functions that give the width of a text, ours first."""
    return [[style, word, compare(*(tuple(measure(text) for text in ("We", "We " + word, "We " + word + " today"))
                                    for measure in measures))] for word in words]


def explicit_face(stack, factory, file):
    # One TrueType file, index zero, no simulation. GetGlyphs has no fallback face.
    face = acquire(stack, factory, 9, U(1), U(1), c.pointer(file), U(0), U(0))
    if call(face, 5, result=U) or call(face, 6, result=U):
        raise ValueError("unexpected face index or simulation")
    return face


def reference_path(filename, windows):
    path = PureWindowsPath(filename)
    if not path.is_absolute() or path.parent != PureWindowsPath(windows) / "Fonts":
        raise ValueError("installed reference directory differs from measurement")
    return path


def installed(source):
    """The bytes of a measured reference. DirectWrite gets these bytes, so it cannot open another file."""
    filename, digest = source
    raw = Path(reference_path(filename, os.environ["WINDIR"])).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("installed reference differs from measurement")
    return raw


def opened(source):
    return base64.b64decode(source, validate=True)


def run(packet, original=installed):
    result = []
    with ExitStack() as stack:
        factory = P()
        create = c.WinDLL("dwrite").DWriteCreateFactory
        create.restype = c.HRESULT
        create(1, guid("F3744D80-21F7-42EB-B35D-995BC72FC223"), c.byref(factory))
        stack.callback(call, factory, 2, result=U)
        analyzer = acquire(stack, factory, 21)
        loader = acquire(stack, factory, 44)
        call(factory, 13, loader)
        stack.callback(call, factory, 14, loader)
        for style, source, encoded in packet["pairs"]:
            with ExitStack() as pair:
                data = opened(encoded), original(source)
                faces = [explicit_face(pair, factory, acquire(
                    pair, loader, 4, factory, c.c_char_p(raw), U(len(raw)), P())) for raw in data]
                result.extend(rows(style, packet["words"], [partial(shape, analyzer, face) for face in faces]))
    return result


if __name__ == "__main__":
    try:
        # Tests compare two open fonts with --open. The audit never passes it.
        print(json.dumps(run(json.load(sys.stdin), opened if sys.argv[1:] == ["--open"] else installed)))
    except Exception:
        sys.exit("Germanium DirectWrite comparison failed")
