"""Windows desktop pack verifier. All registration is process private."""
import ctypes as c
import hashlib
import os
import sys
import tempfile
import time
from contextlib import ExitStack
from ctypes import wintypes as w
from pathlib import Path

import windows_raster as wr
from variable_windows import P, U, acquire, call, guid, read_input, select
from windows_raster import check, g, k, u

PRIVATE = 0x10


def supervise(packet):
    before = wr.inventory()
    manifest = packet["manifest"]
    names = {row[0] for row in wr.fonts()}
    originals = sorted(names.intersection(manifest["substitutes"]))
    reserved = {s[key].casefold() for r in manifest["fonts"] for s in r["faces"]
                for key in ("family", "gdi_family", "full_name") if key in s}
    check(not reserved.intersection(n.casefold() for n in names), "pack already installed")
    local = wr.local()
    names = {r["file"].casefold() for r in manifest["fonts"]}
    for installed in (local / "Microsoft/Windows/Fonts", Path(os.environ["WINDIR"]) / "Fonts"):
        if installed.exists():
            check(not names.intersection(p.name.casefold() for p in installed.iterdir()), "file collision")
    base = local / "Temp"
    check(base.resolve() == base, "unsafe temporary directory")
    root = Path(__file__).resolve().parents[1]
    folder = Path(tempfile.mkdtemp(prefix="ImpossiblePack-", dir=base))
    owned = {}
    try:
        with ExitStack() as locks:
            for record in manifest["fonts"]:
                name = record["file"]
                check(Path(name).name == name and ":" not in name, "invalid filename")
                target = folder / name
                data = read_input(root / "system" / name)
                check(hashlib.sha256(data).hexdigest() == record["sha256"], "input changed")
                wr.write_owned(target, data, owned)
                locks.enter_context(wr.locked(target, data, owned[target]))
            packet["folder"] = str(folder)
            control = packet["control"]
            if control == "sharing":
                first = next(iter(owned))
                handle = w.HANDLE(k.CreateFileW(str(first), 0x40000000, 1, None, 3, 0, None))
                if handle.value != w.HANDLE(-1).value:
                    k.CloseHandle(handle)
                    raise RuntimeError("read lock failed")
                check(c.get_last_error() == 32, "unexpected sharing error")
                raise RuntimeError("sharing violation confirmed")
            if control == "competitor":
                record = next(r for r in manifest["fonts"] if r["file"] == "Titanium-Regular.ttf")
                other = str(folder / record["file"])
                check(g.AddFontResourceExW(other, PRIVATE, None) > 0, "competitor registration")
                locks.callback(remove, other)
                gdi_face(record, record["faces"][0], None, request="Titanium")
            result = wr.worker(packet, "desktop", 10 if control == "hang" else 150)
            if control == "competitor":
                gdi_face(record, record["faces"][0], None, request="Titanium")
                raise RuntimeError("competing registration preserved")
    finally:
        try:
            for path, original in owned.items():
                check(os.path.samestat(original, path.lstat()), "temporary file replaced")
                path.unlink()
            folder.rmdir()
            check(not folder.exists(), "temporary folder survived")
        finally:
            check(before == wr.inventory(), "Windows state changed")
        print("Windows inventory restored", file=sys.stderr)
    return dict(result, originals=originals, restored=True)


def font_data(dc, tag):
    code = int.from_bytes(tag, "little")
    size = g.GetFontData(dc, code, 0, None, 0)
    check(0 < size < 2**26, f"font data {tag}")
    buf = c.create_string_buffer(size)
    check(g.GetFontData(dc, code, 0, buf, size) == size, "font read")
    return buf.raw


F = c.c_float
SIDE = 256
CENTER = SIDE // 2
SIZE = 48


class Run(c.Structure):
    _fields_ = [("face", P), ("size", F), ("count", U), ("glyphs", P),
                ("advances", P), ("offsets", P), ("sideways", U), ("level", U)]


def window(stack, kind, width, height):
    u.CreateWindowExW.restype = w.HWND
    hwnd = w.HWND(u.CreateWindowExW(0, kind, "", 0x80000000, 0, 0, width, height, None, None, None, None))
    check(hwnd, "desktop window")
    stack.callback(u.DestroyWindow, hwnd)
    return hwnd


def paint(hwnd, source, width, height):
    dest = w.HDC(u.GetDC(hwnd))
    try:
        check(dest and g.BitBlt(dest, 0, 0, width, height, source, 0, 0, 0xCC0020), "window blit")
    finally:
        u.ReleaseDC(hwnd, dest)


def direct_render(factory, face, sample):
    with ExitStack() as stack:
        interop = acquire(stack, factory, 17)
        target = acquire(stack, interop, 7, P(), U(768), U(SIDE))
        call(target, 6, F(1))
        dc = w.HDC(call(target, 4, result=P))
        params = acquire(stack, factory, 10)
        hwnd = window(stack, "STATIC", 768, SIDE)

        def draw(ids):
            indices = (c.c_ushort * len(ids))(*ids)
            advances = (F * len(ids))(*([64] * len(ids)))
            run = Run(face, SIZE, len(ids), c.cast(indices, P), c.cast(advances, P), None, 0, 0)
            rect = w.RECT()
            call(target, 3, F(CENTER), F(CENTER), U(0), c.pointer(run), params, U(0), c.pointer(rect))
            check(0 < rect.left < rect.right < 768 and 0 < rect.top < rect.bottom < SIDE,
                  f"DirectWrite ink missing or clipped {ids} {tuple(getattr(rect,x) for x in ('left','top','right','bottom'))}")

        check(g.PatBlt(dc, 0, 0, 768, SIDE, 0x00FF0062), "DirectWrite prefill")
        draw([gid for cp, gid in sample["line"]])
        paint(hwnd, dc, 768, SIDE)
        for cp, gid in sample["over"]:
            draw([gid])


def render_ink(dc, pixels, gid):
    index = c.c_ushort(gid)
    check(g.SetTextAlign(dc, 24) != -1 and g.SetBkMode(dc, 1), "GDI baseline")
    check(g.PatBlt(dc, 0, 0, SIDE, SIDE, 0x00FF0062), "GDI prefill")
    check(g.ExtTextOutW(dc, CENTER, CENTER, 16, None, c.byref(index), 1, None)
          and g.GdiFlush(), "GDI ink")
    return c.string_at(c.addressof(pixels), SIDE * SIDE * 4)[::4]


def lost_ink(ink, full, top, bottom, label):
    check(b"\0" in full and len(full) == len(ink), f"invalid reference {label}")
    if ink == full:
        return False
    check(ink[top:bottom] == full[top:bottom] and not ink[:top].strip(b"\xff")
          and not ink[bottom:].strip(b"\xff"), f"changed ink {label}")
    return True


def gdi_render(dc, pixels, metrics, sample, face):
    if not sample["over"]:
        return []
    name, digest, folder = sample["reference"]
    raw = read_input(Path(folder) / (name + ".ttf"))
    check(hashlib.sha256(raw).hexdigest() == digest, "reference drift")
    count = w.DWORD()
    g.AddFontMemResourceEx.restype = w.HANDLE
    token = w.HANDLE(g.AddFontMemResourceEx(raw, len(raw), None, c.byref(count)))
    check(token and count.value == (2 if face["family"].startswith("Neodymium ") else 1), f"reference registration {name} {face['family']} {count.value}")
    clipped = []
    try:
        with wr.surface(SIDE, SIDE) as (ref, source):
            font = w.HANDLE(g.CreateFontW(-SIZE, 0, 0, 0, face["weight"], face["italic"], 0, 0,
                                         2 if face["encoding"] == "symbol" else 0, 0, 0, 3, 0, name))
            old = w.HANDLE(g.SelectObject(ref, font))
            try:
                check(font and old and font_data(ref, b"") == raw, f"reference selection {name}")
                top = (CENTER - metrics[1]) * SIDE
                bottom = (CENTER + metrics[2]) * SIDE
                for cp, gid in sample["over"]:
                    ink = render_ink(dc, pixels, gid)
                    full = render_ink(ref, source, gid)
                    if lost_ink(ink, full, top, bottom, f"{face['family']} U+{cp:04X}"):
                        clipped.append(cp)
            finally:
                g.SelectObject(ref, old)
                g.DeleteObject(font)
    finally:
        check(g.RemoveFontMemResourceEx(token), "reference removal")
    return clipped


def edit_line(font, line, name, numeric=False):
    """Compare an EDIT control's client pixels with the verified HFONT."""
    width, height = 960, SIDE
    with ExitStack() as stack:
        hwnd = window(stack, "EDIT", width, height)
        text = "".join(chr(cp) for cp, gid in line)
        u.SendMessageW.restype = c.c_ssize_t
        u.SendMessageW(hwnd, 0x30, font, 0)  # WM_SETFONT
        check(w.HANDLE(u.SendMessageW(hwnd, 0x31, 0, 0)).value == font.value, "edit control font")
        check(u.SetWindowTextW(hwnd, text), "edit text")
        rect = w.RECT()
        u.SendMessageW(hwnd, 0xb2, 0, c.byref(rect))  # EM_GETRECT
        images = []
        for control in (True, False):
            dc, pixels = stack.enter_context(wr.surface(width, height))
            check(g.PatBlt(dc, 0, 0, width, height, 0x00FF0062), "line prefill")
            if control:
                u.SendMessageW(hwnd, 0x318, dc, 12)  # WM_PRINTCLIENT
            else:
                old = w.HANDLE(g.SelectObject(dc, font))
                try:
                    check(old, "edit reference font")
                    if numeric:
                        check(u.DrawTextW(dc, text, -1, c.byref(rect), 0x820), "numeric text run")
                    else:
                        for i, char in enumerate(text):
                            pos = u.SendMessageW(hwnd, 0xd6, i, 0)  # EM_POSFROMCHAR
                            check(pos != -1 and g.SetBkMode(dc, 1) and
                                  g.TextOutW(dc, pos & 65535, pos >> 16, char, 1), "line rendering")
                    paint(hwnd, dc, width, height)
                finally:
                    g.SelectObject(dc, old)
            check(g.GdiFlush(), "line flush")
            images.append(c.string_at(c.addressof(pixels), width * height * 4)[::4])
        starts = [(im.find(bytes(1)), im.rfind(bytes(1))) for im in images]
        check(b"\0" in images[0] and images[0] == images[1],
              f"edit line {starts} {name} {text!r} {rect.left},{rect.top} {images[0].count(bytes(1))} {images[1].count(bytes(1))}")


def gdi_face(record, face, sample, *, request=None):
    name = request or face["gdi_family"]
    with wr.surface(SIDE, SIDE) as (dc, pixels):
        font = w.HANDLE(g.CreateFontW(-SIZE, 0, 0, 0, 400 if request else face["weight"], face["italic"], 0, 0,
                                     2 if face["encoding"] == "symbol" else 0, 0, 0, 3, 0, name))
        old = w.HANDLE(g.SelectObject(dc, font))
        try:
            actual = c.create_unicode_buffer(128)
            check(font and old and g.GetTextFaceW(dc, 128, actual) and actual.value == name,
                  f"GDI substitution {name} -> {actual.value}")
            metrics = (c.c_long * 16)()
            check(g.GetTextMetricsW(dc, metrics) and metrics[7] == face["weight"]
                  and bool(bytes(metrics)[52]) == face["italic"], f"GDI style {record['file']} {metrics[7]}")
            ttc = record["file"].endswith(".ttc")
            raw = font_data(dc, b"ttcf" if ttc else b"")
            check(hashlib.sha256(raw).hexdigest() == record["sha256"], f"GDI bytes {record['file']} {len(raw)} expected {record['bytes']}")
            if ttc:
                import struct
                offset, = struct.unpack_from(">I", raw, 12 + 4 * face["index"])
                count, = struct.unpack_from(">H", raw, offset + 4)
                for i in range(count):
                    tag, _, start, size = struct.unpack_from(">4sIII", raw, offset + 12 + 16 * i)
                    if tag == b"name":
                        check(font_data(dc, tag) == raw[start:start+size], f"GDI index {name}")
                        break
                else:
                    raise ValueError("missing TTC names")
            if request:
                return [record["file"], face["index"]]
            clipped = gdi_render(dc, pixels, metrics, sample, face)
            edit_line(font, sample["line"], name)
            if name.startswith("Neodymium "):
                edit_line(font, [(ord(ch), None) for ch in "AgTy 123"], name, numeric=True)
            return clipped
        finally:
            g.SelectObject(dc, old)
            g.DeleteObject(font)


def desktop(packet):
    folder = Path(packet["folder"])
    records = packet["manifest"]["fonts"]
    control = packet["control"]
    result = {"gdi": [], "directwrite": [], "bitmap": {}}
    result["clipped"] = {}
    with ExitStack() as resources:
        if control == "missing":
            records = sorted(records, key=lambda r: r["slug"] != "titanium")
        for i, record in enumerate(records):
            path = str(folder / record["file"])
            if control == "missing" and record["slug"] == "titanium":
                continue
            count = g.AddFontResourceExW(path, PRIVATE, None)
            check(count > 0, f"registration failed {record['file']}")
            resources.callback(remove, path)
            if i == 0 and control == "stall":
                resources.callback(os._exit, 45)
            if i == 1 and control == "crash":
                os._exit(44)
        if control == "competitor":
            record = next(r for r in records if r["file"] == "Titanium-Regular.ttf")
            gdi_face(record, record["faces"][0], None, request="Titanium")
            return result
        if control == "stall":
            return result
        if control == "hang":
            check(wr.gdi(8, 12), "bitmap drawing")
            time.sleep(180)
        factory = P()
        create = c.WinDLL("dwrite").DWriteCreateFactory
        create.restype = c.HRESULT
        create(1, guid("F3744D80-21F7-42EB-B35D-995BC72FC223"), c.byref(factory))
        resources.callback(call, factory, 2, result=U)
        builder = acquire(resources, factory, 53)
        for record in records:
            if control == "missing" and record["slug"] == "titanium":
                continue
            if not record["file"].endswith(".fon"):
                call(builder, 9, c.c_wchar_p(str(folder / record["file"])))
        fonts = acquire(resources, builder, 6)
        collection = acquire(resources, factory, 52, fonts, U(0))
        for record in records:
            for face in record["faces"]:
                if "cell" in face:
                    width, height = face["cell"]
                    result["bitmap"][f"{width}x{height}"] = wr.gdi(width, height)
                    continue
                key = f"{record['file']}#{face['index']}"
                sample = packet["samples"].get(key)
                if control == "missing":
                    gdi_face(record, face, None, request=face["gdi_family"])
                    raise RuntimeError("missing family unexpectedly available")
                clipped = gdi_face(record, face, sample)
                if clipped:
                    result["clipped"][key] = clipped
                result["gdi"].append([record["file"], face["index"]])
                actual = select(collection, face["family"], face["weight"], face["italic"], face["width"], "Oblique" in face["style"],
                                lambda obj, sample=sample: direct_render(factory, obj, sample))
                expected = (folder / record["file"], face["index"], False, face["weight"], int(face["italic"]), None)
                check(actual == expected, f"DirectWrite {actual[0].name} {actual[1:]} expected {record['file']}")
                result["directwrite"].append([expected[0].name, actual[1]])
        result["targets"] = {}
        for original, target in packet["manifest"]["substitutes"].items():
            if target == "Bismuth":
                check(wr.gdi(8, 12) == result["bitmap"]["8x12"], "Bismuth target")
                result["targets"][original] = ["Bismuth.fon", [8, 12]]
                continue
            choices = [(r, f) for r in records for f in r["faces"]
                       if f.get("gdi_family") == target and not f["italic"]]
            record, face = min(choices, key=lambda pair: abs(pair[1]["weight"] - 400))
            result["targets"][original] = gdi_face(record, face, None, request=target)
    return result


def remove(path):
    check(g.RemoveFontResourceExW(path, PRIVATE, None), "registration removal failed")
