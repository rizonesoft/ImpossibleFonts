"""Select the static and variable files together in a private DirectWrite collection."""
import ctypes as c
import os
import stat
import tempfile
import uuid
from contextlib import ExitStack
from pathlib import Path

P, U = c.c_void_p, c.c_uint32


class Axis(c.Structure):
    _fields_ = [("tag", c.c_char * 4), ("value", c.c_float)]


def guid(value):
    return c.create_string_buffer(uuid.UUID(value).bytes_le)


def call(obj, slot, *args, result=None):
    # COM slots follow the inherited interface order in dwrite.h through dwrite_3.h.
    address = c.cast(obj, c.POINTER(c.POINTER(P)))[0][slot]
    method = c.WINFUNCTYPE(result or c.HRESULT, P, *(type(a) for a in args))(address)
    return method(obj, *args)


def acquire(stack, obj, slot, *args):
    pointer = P()
    call(obj, slot, *args, c.pointer(pointer))
    if not pointer.value:
        raise RuntimeError(f"missing DirectWrite result at slot {slot}")
    stack.callback(call, pointer, 2, result=U)
    return pointer


WIDTHS = (0, 50, 62.5, 75, 87.5, 100, 112.5, 125, 150, 200)


def verify_width(coords, width):
    if coords.get(b"wdth") != WIDTHS[width]:
        raise ValueError(f"DirectWrite width {coords.get(b'wdth')} expected {WIDTHS[width]}")


def select(collection, family, weight, italic, width=None, oblique=False, render=None):
    with ExitStack() as stack:
        axes = (Axis * 3)(Axis(b"wght", weight or 0), Axis(b"slnt", -12) if oblique else Axis(b"ital", int(italic)),
                          Axis(b"wdth", WIDTHS[width or 5]))
        matches = acquire(stack, collection, 10, c.c_wchar_p(family), c.cast(axes, P), U(3 if width else 2 if weight else 0))
        if not call(matches, 4, result=U):
            raise ValueError(f"missing family {family}")
        ref = acquire(stack, matches, 8, U(0))  # IDWriteFontList1.GetFontFaceReference
        if call(ref, 7, result=U):
            raise ValueError(f"simulated face for {family}")
        file = acquire(stack, ref, 8)
        key, size = P(), U()
        call(file, 3, c.pointer(key), c.pointer(size))
        loader = acquire(stack, file, 4)
        local = acquire(stack, loader, 0, c.cast(guid("b2d9f3ec-c9fe-4a11-a2ec-d86208f7c0a2"), P))
        path = c.create_unicode_buffer(32768)
        call(local, 5, key, size, c.cast(path, P), U(len(path)))
        face = acquire(stack, ref, 3)
        face5 = acquire(stack, face, 0, c.cast(guid("98EFF3A5-B667-479A-B145-E2FA5B9FDC29"), P))
        if render:
            render(face5)
        count = call(face5, 53, result=U)
        values = (Axis * count)()
        call(face5, 54, c.cast(values, P), U(count))
        coords = {a.tag: a.value for a in values}
        if width:
            verify_width(coords, width)
        default = None
        if weight is None:
            resource = acquire(stack, face5, 56)
            count = call(resource, 5, result=U)
            defaults = (Axis * count)()
            call(resource, 6, c.cast(defaults, P), U(count))
            default = {a.tag: a.value for a in defaults}[b"wght"]
        return (Path(path.value), call(ref, 6, result=U), bool(call(face5, 55, result=U)),
                coords[b"wght"], (int(bool(coords.get(b"slnt"))) if oblique else coords.get(b"ital", 0)), default)


def cases():
    styles = {200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
              600: "SemiBold", 700: "Bold", 800: "ExtraBold"}
    for name in ("Argon", "Germanium", "Gold", "Tellurium Mono"):
        slug = name.lower().replace(" ", "-")
        stem = name.replace(" ", "")
        weights = [400, 500, 600, 700]
        if name == "Gold":
            weights.append(800)
        if name == "Tellurium Mono":
            weights = [200, 300, 400, 600, 700]
        for italic in (False, True):
            for weight in weights:
                style = styles[weight] + ("Italic" if italic else "")
                yield slug, name, weight, italic, stem + "-" + style.replace("RegularItalic", "Italic") + ".ttf", 0
                yield slug, name + " Variable", weight, italic, stem + ("-Italic" if italic else "") + "[wght].ttf", 0
    for ui in (False, True):
        for i, region in enumerate(("JP", "KR", "SC", "TC", "HK")):
            name = ("Neodymium UI " if ui else "Neodymium ") + region
            for weight in (300, 400, 700):
                index = i + (5 if weight == 300 else 10) * ui
                yield "neodymium", name, weight, False, "Neodymium-" + styles[weight] + ".ttc", index
            for weight in (None, 100, 300, 350, 400, 500, 700, 900):
                yield "neodymium", name + " Variable", weight, False, "Neodymium-VF.ttc", i + 5 * ui


def check_selection(collection, folder, name, weight, italic, filename, index):
    actual = select(collection, name, weight, italic)
    expected = (folder / filename, index, name.endswith(" Variable"), weight or 400, int(italic), 100 if weight is None else None)
    if actual != expected:
        raise ValueError(f"{name} {weight} italic={italic}: {actual} expected {expected}")


def read_input(path, *, confirm=True):
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"linked input {part}")
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"unsafe source {path}")
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError(f"replaced source {path}")
        data = stream.read()
    # A first read through WSL can update access time without changing the file.
    after = path.lstat()
    if (not os.path.samestat(info, after) or len(data) != info.st_size
            or any(getattr(info, key) != getattr(after, key) for key in (
                "st_size", "st_mode", "st_nlink", "st_uid", "st_gid", "st_mtime_ns"))):
        raise ValueError(f"changed source {path}")
    # WSL can recompute Windows creation time on first access. Require
    # a second stable and identical read in that one case.
    if info.st_ctime_ns != after.st_ctime_ns and (
            not confirm or os.name != "nt" or info.st_atime_ns == after.st_atime_ns
            or info.st_birthtime_ns == after.st_birthtime_ns
            or read_input(path, confirm=False) != data or not os.path.samestat(info, path.lstat())):
        raise ValueError(f"changed source {path}")
    return data


def verify(root, folder, *, requests=None, model=0):
    if requests is None:
        requests = list(cases())
        if len(requests) != 182:
            raise ValueError("incomplete Windows selection test")
    with ExitStack() as stack:
        factory = P()
        create = c.WinDLL("dwrite").DWriteCreateFactory
        create.restype = c.HRESULT
        create(1, guid("F3744D80-21F7-42EB-B35D-995BC72FC223"), c.byref(factory))
        stack.callback(call, factory, 2, result=U)
        builder = acquire(stack, factory, 53)  # IDWriteFactory6.CreateFontSetBuilder
        for slug, filename in sorted({(s, f) for s, _, _, _, f, _ in requests}):
            kind = "variable" if "[" in filename or "-VF" in filename else "otc" if filename.endswith(".ttc") else "ttf"
            source = root / "families" / slug / "fonts" / kind / filename
            target = folder / filename
            data = read_input(source)
            with target.open("xb") as stream:
                stream.write(data)
            if target.read_bytes() != data:
                raise ValueError(f"copy changed for {filename}")
            call(builder, 9, c.c_wchar_p(str(target)))
        fonts = acquire(stack, builder, 6)
        collection = acquire(stack, factory, 52, fonts, U(model))
        for slug, name, weight, italic, filename, index in requests:
            check_selection(collection, folder, name, weight, italic, filename, index)
        print(f"DirectWrite verified {len(requests)} selections")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        verify(Path(__file__).resolve().parents[1], Path(tmp))
