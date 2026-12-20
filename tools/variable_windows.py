"""Select the static and variable files together in a private DirectWrite collection."""
import ctypes as c
from contextlib import ExitStack
from pathlib import Path
import tempfile
import shutil
import uuid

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


def select(collection, family, weight, italic):
    with ExitStack() as stack:
        axes = (Axis * 2)(Axis(b"wght", weight or 0), Axis(b"ital", int(italic)))
        matches = acquire(stack, collection, 10, c.c_wchar_p(family), c.cast(axes, P), U(2 if weight else 0))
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
        count = call(face5, 53, result=U)
        values = (Axis * count)()
        call(face5, 54, c.cast(values, P), U(count))
        coords = {a.tag: a.value for a in values}
        if weight is None:
            resource = acquire(stack, face5, 56)
            count = call(resource, 5, result=U)
            defaults = (Axis * count)()
            call(resource, 6, c.cast(defaults, P), U(count))
            if {a.tag: a.value for a in defaults}[b"wght"] != 100:
                raise ValueError(f"wrong Thin resource default for {family}")
        return (Path(path.value), call(ref, 6, result=U), bool(call(face5, 55, result=U)),
                coords[b"wght"], coords.get(b"ital", 0))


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
    expected = (folder / filename, index, name.endswith(" Variable"), weight or 400, int(italic))
    if actual != expected:
        raise ValueError(f"{name} {weight} italic={italic}: {actual} expected {expected}")


def verify(root, folder):
    requests = list(cases())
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
            shutil.copyfile(source, target)
            if target.read_bytes() != source.read_bytes():
                raise ValueError(f"copy changed for {filename}")
            call(builder, 9, c.c_wchar_p(str(target)))
        fonts = acquire(stack, builder, 6)
        collection = acquire(stack, factory, 52, fonts, U(0))  # typographic model
        for slug, name, weight, italic, filename, index in requests:
            check_selection(collection, folder, name, weight, italic, filename, index)
        if len(requests) != 182:
            raise ValueError("incomplete Windows selection test")
        print(f"DirectWrite verified {len(requests)} selections")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        verify(Path(__file__).resolve().parents[1], Path(tmp))
