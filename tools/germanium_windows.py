"""Compare two explicit DirectWrite faces in process. Return only public break positions."""
import base64
import ctypes as c
import json
import os
from contextlib import ExitStack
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


def run(packet):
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
        for style, filename, encoded in packet["pairs"]:
            with ExitStack() as pair:
                raw = base64.b64decode(encoded, validate=True)
                public = acquire(pair, loader, 4, factory, c.c_char_p(raw), U(len(raw)), P())
                path = reference_path(filename, os.environ["WINDIR"])
                installed = acquire(pair, factory, 7, c.c_wchar_p(str(path)), P())
                faces = [explicit_face(pair, factory, source) for source in (public, installed)]
                for word in packet["words"]:
                    lines = [tuple(shape(analyzer, face, text) for text in
                                   ("We", "We " + word, "We " + word + " today")) for face in faces]
                    result.append([style, word, compare(*lines)])
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(run(json.load(sys.stdin))))
    except Exception:
        sys.exit("Germanium DirectWrite comparison failed")
