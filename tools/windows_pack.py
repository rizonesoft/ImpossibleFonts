"""Windows desktop pack verifier. All registration is process private."""
import ctypes as c
import hashlib
import json
import os
import sys
import time
from contextlib import ExitStack
from ctypes import wintypes as w
from pathlib import Path

import windows_raster as wr
from variable_windows import P, U, acquire, call, guid, read_input, select
from windows_raster import check, g, k, u

PRIVATE = 0x10


def inventory():
    """Only a digest leaves this process. Machine fonts are inventoried by file identity."""
    import winreg
    directory = Path(os.environ["WINDIR"]) / "Fonts"
    files = {}
    for path in directory.iterdir():
        st = path.lstat()
        files[path.name] = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_birthtime_ns,
                            st.st_file_attributes)
    base = r"Software\Microsoft\Windows NT\CurrentVersion"
    values = [wr.registry(base + "\\" + key, winreg.HKEY_LOCAL_MACHINE)
              for key in ("Fonts", "FontSubstitutes")]
    return hashlib.sha256(repr((wr.inventory(), sorted(files.items()), values)).encode()).hexdigest()


def identity(path):
    st = path.lstat()
    check(path.resolve() == path and not path.is_junction() and
          (path.is_dir() or path.is_file() and st.st_nlink == 1), "unsafe temporary object")
    return [st.st_dev, st.st_ino, st.st_birthtime_ns]


def cleanup(prefix, packet, *, sharing=False, legacy=False):
    directory = prefix if legacy else prefix.parent
    stem = "" if legacy else prefix.name
    receipt = directory / (stem + "owned.json")
    check(prefix.parent == wr.local() / "Temp" and prefix.name.startswith("ImpossiblePack-")
          and directory.resolve() == directory and not directory.is_junction() and receipt.is_file(), "unrecognized pack temporary directory")
    ledger = json.loads(read_input(receipt))
    check(identity(directory) == ledger["folder"] and stem == ledger.get("prefix", ""), "temporary directory replaced")
    expected = {r["file"]: r["sha256"] for r in packet["manifest"]["fonts"]}
    pending = dict(ledger["files"])
    conflict = False
    with ExitStack() as blocker:
        if sharing:
            first = staged(prefix, next(iter(pending)))
            blocker.enter_context(wr.locked(first, first.read_bytes(), first.stat()))
        for attempt in range(6):
            for name, (key, digest) in list(pending.items()):
                check(name in expected and Path(name).name == name and digest == expected[name], "unknown copy")
                path = directory / (stem + name)
                try:
                    if path.exists():
                        check(identity(path) == key and hashlib.sha256(read_input(path)).hexdigest() == digest,
                              "temporary file replaced")
                        path.unlink()
                    del pending[name]
                except PermissionError as exc:
                    if getattr(exc, "winerror", None) == 32:
                        conflict = True
            blocker.close()
            if not pending:
                break
            time.sleep(0.2 * (attempt + 1))
    check(not pending and list(directory.glob(stem + "*")) == [receipt], "cleanup incomplete, retry after files close")
    check(json.loads(read_input(receipt)) == ledger, "ownership record changed")
    if legacy:
        # Keep the ownership record discoverable until the directory is gone.
        retiring = directory.with_name(directory.name + ".retiring.json")
        check(not os.path.lexists(retiring), "legacy retirement already pending")
        receipt.rename(retiring)
        finish_legacy(retiring, packet)
    else:
        receipt.unlink()
    if sharing:
        check(conflict, "sharing violation not observed")
        raise RuntimeError("sharing violation 32, retry removed owned files")


def staging_prefix(base):
    import uuid
    return base / ("ImpossiblePack-" + uuid.uuid4().hex + "-")


def staged(prefix, name):
    return prefix.with_name(prefix.name + name)


def finish_legacy(receipt, packet):
    directory = receipt.with_name(receipt.name.removesuffix(".retiring.json"))
    check(receipt.parent == wr.local() / "Temp" and receipt.parent.resolve() == receipt.parent,
          "unexpected retirement location")
    data = read_input(receipt)
    ledger = json.loads(data)
    expected = {r["file"]: r["sha256"] for r in packet["manifest"]["fonts"]}
    check(set(ledger) == {"files", "folder"} and isinstance(ledger["folder"], list) and
          len(ledger["folder"]) == 3 and all(type(n) is int for n in ledger["folder"]) and
          all(name in expected and expected[name] == digest for name, (_, digest) in ledger["files"].items()),
          "invalid legacy receipt")
    if os.path.lexists(directory):
        check(directory.is_dir() and identity(directory) == ledger["folder"], "legacy directory replaced")
        directory.rmdir()
    check(read_input(receipt) == data, "retirement record changed")
    receipt.unlink()


def recover(base, packet):
    import re
    for receipt in base.glob("ImpossiblePack-*.retiring.json"):
        if re.fullmatch(r"ImpossiblePack-[0-9a-z_]{8}[.]retiring[.]json", receipt.name):
            finish_legacy(receipt, packet)
    # Earlier verifiers kept the receipt and its files in a private directory.
    # Without a valid receipt an old directory is never ours to remove.
    for directory in base.glob("ImpossiblePack-*"):
        if re.fullmatch(r"ImpossiblePack-[0-9a-z_]{8}", directory.name) and directory.is_dir():
            check(directory.resolve() == directory and not directory.is_junction(), "linked staging directory")
            if (directory / "owned.json").is_file():
                cleanup(directory, packet, legacy=True)
    for path in base.glob("ImpossiblePack-*-owned.json"):
        if re.fullmatch(r"ImpossiblePack-[0-9a-f]{32}-owned[.]json", path.name):
            cleanup(path.with_name(path.name.removesuffix("owned.json")), packet)


def guard(packet):
    mutex = w.HANDLE(k.CreateMutexW(None, False, r"Local\ImpossiblePackProof"))
    try:
        check(mutex and c.get_last_error() != 183, "another pack proof is active")
        base = wr.local() / "Temp"
        check(base.resolve() == base and base.is_dir(), "unsafe temporary directory")
        before = wr.worker({}, "pack-snapshot", 20)
        prefix = staging_prefix(base)
        try:
            recover(base, packet)
            packet = {**packet, "prefix": str(prefix), "identity": identity(base)}
            if packet.get("control") == "early":
                pending, stream = temporary(prefix, 0, b"interrupted")
                check(pending.exists() and not stream.closed, "missing temporary file")
                os._exit(50)
            result = wr.worker(packet, "pack-stage", 185)
            if packet.get("control") == "late":
                os._exit(51)
        finally:
            try:
                recover(base, packet)
                check(not any(base.glob(prefix.name + "*")), "staging data left behind")
            finally:
                check(wr.worker({}, "pack-snapshot", 20) == before, "Windows inventory drift")
                print("Windows inventory restored", file=sys.stderr)
        return result
    finally:
        if mutex:
            k.CloseHandle(mutex)


def outer_control(packet):
    base = wr.local() / "Temp"
    before = wr.worker({}, "pack-snapshot", 20)
    prior = set(base.glob("ImpossiblePack-*"))
    try:
        wr.worker(packet, "pack-guard", 100)
    finally:
        check(prior == set(base.glob("ImpossiblePack-*")), "unexpected staging entries")
        check(wr.worker({}, "pack-snapshot", 20) == before, "Windows inventory drift")
        print("Windows inventory restored", file=sys.stderr)
    raise RuntimeError("outer interruption absent")


def temporary(prefix, slot, data):
    """Unpublished NTFS files disappear when the staging process exits."""
    import msvcrt
    path = staged(prefix, f"pending-{slot}")
    handle = k.CreateFileW(str(path), 0xc0010000, 7, None, 1, 0x04000000, None)
    check(handle and handle != w.HANDLE(-1).value, "cannot create delete-on-close file")
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_BINARY | os.O_RDWR)
    except BaseException:
        k.CloseHandle(w.HANDLE(handle))
        raise
    stream = os.fdopen(fd, "wb")
    try:
        check(stream.write(data) == len(data), "short temporary write")
        stream.flush()
        return path, stream
    except BaseException:
        stream.close()
        raise


def stage(prefix, packet, locks):
    root = Path(__file__).resolve().parents[1]
    pending = {}
    ledger = {"folder": identity(prefix.parent), "prefix": prefix.name, "files": {}}
    with ExitStack() as handles:
        for i, record in enumerate(packet["manifest"]["fonts"]):
            name = record["file"]
            check(Path(name).name == name and ":" not in name and name not in pending, "invalid filename")
            data = read_input(root / "system" / name)
            check(hashlib.sha256(data).hexdigest() == record["sha256"], "input changed")
            path, stream = temporary(prefix, i, data)
            handles.callback(stream.close)
            info = os.fstat(stream.fileno())
            ledger["files"][name] = [[info.st_dev, info.st_ino, info.st_birthtime_ns], record["sha256"]]
            pending[name] = (path, stream, info)
            if i == 1 and packet["control"] == "copy":
                os._exit(47)
        # Publish a single complete receipt before any font acquires its final name.
        path, stream = temporary(prefix, "receipt", json.dumps(ledger).encode())
        with stream:
            os.fsync(stream.fileno())
            if packet["control"] == "journal":
                os._exit(48)
            os.link(path, staged(prefix, "owned.json"))
        for name, (path, stream, info) in pending.items():
            target = staged(prefix, name)
            os.link(path, target)
            if packet["control"] == "link":
                os._exit(49)
            stream.close()
            data = read_input(target)
            check(hashlib.sha256(data).hexdigest() == ledger["files"][name][1], "staged file changed")
            locks.enter_context(wr.locked(target, data, info))


def supervise(packet):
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
    prefix = Path(packet["prefix"])
    check(prefix.parent == local / "Temp" and identity(prefix.parent) == packet["identity"], "stage owner")
    control = packet["control"]
    registered = False
    try:
        with ExitStack() as locks:
            stage(prefix, packet, locks)
            if control == "supervisor":
                os._exit(46)
            if control:
                record = next(r for r in manifest["fonts"] if r["file"] == "Titanium-Regular.ttf")
                other = str(staged(prefix, record["file"]))
                check(g.AddFontResourceExW(other, PRIVATE, None) > 0, "competitor registration")
                locks.callback(remove, other)
                gdi_face(record, record["faces"][0], None, request="Titanium")
            if control == "hang":
                import uuid
                packet["event"] = "Local\\PackRender-" + uuid.uuid4().hex
                k.CreateEventW.restype = w.HANDLE
                event = w.HANDLE(k.CreateEventW(None, True, False, packet["event"]))
                check(event, "render event")
                locks.callback(k.CloseHandle, event)
            try:
                result = wr.worker(packet, "desktop", 10 if control == "hang" else 150)
                registered = True
            finally:
                if control == "hang":
                    check(k.WaitForSingleObject(event, 0) == 0, "timeout before outline render")
                if control:
                    gdi_face(record, record["faces"][0], None, request="Titanium")
            if control == "competitor":
                raise RuntimeError("competing registration preserved")
    finally:
        if (staged(prefix, "owned.json")).exists():
            cleanup(prefix, packet, sharing=control == "sharing" and registered)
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

        probe, pixels = stack.enter_context(wr.surface(SIDE, SIDE))

        def draw(ids, selected, readback=True):
            check(g.PatBlt(dc, 0, 0, 768, SIDE, 0x00FF0062), "DirectWrite prefill")
            indices = (c.c_ushort * len(ids))(*ids)
            advances = (F * len(ids))(*([64] * len(ids)))
            run = Run(selected, SIZE, len(ids), c.cast(indices, P), c.cast(advances, P), None, 0, 0)
            rect = w.RECT()
            call(target, 3, F(CENTER), F(CENTER), U(0), c.pointer(run), params, U(0), c.pointer(rect))
            check(0 < rect.left < rect.right < 768 and 0 < rect.top < rect.bottom < SIDE,
                  f"DirectWrite ink missing or clipped {ids} {tuple(getattr(rect,x) for x in ('left','top','right','bottom'))}")

            if len(ids) == 1 and readback:
                check(rect.right < SIDE and g.BitBlt(probe, 0, 0, SIDE, SIDE, dc, 0, 0, 0xCC0020)
                      and g.GdiFlush(), "DirectWrite readback")
                return c.string_at(c.addressof(pixels), SIDE * SIDE * 4)

        draw([gid for cp, gid in sample["line"]], face)
        paint(hwnd, dc, 768, SIDE)
        if sample["over"]:
            name, digest, folder = sample["reference"]
            raw = read_input(Path(folder) / (name + ".ttf"))
            check(hashlib.sha256(raw).hexdigest() == digest, "DirectWrite reference changed")
            loader = acquire(stack, factory, 44)
            call(factory, 13, loader)
            stack.callback(call, factory, 14, loader)
            file = acquire(stack, loader, 4, factory, c.c_char_p(raw), U(len(raw)), P())
            reference = acquire(stack, factory, 9, U(0 if raw.startswith(b"OTTO") else 1),
                                U(1), c.pointer(file), U(0), U(0))
            for cp, gid in sample["over"]:
                actual = draw([gid], face)
                expected = draw([gid], reference)
                check(actual == expected and expected[::4].strip(b"\xff"),
                      f"DirectWrite changed ink {name} U+{cp:04X}")
        for gid in letters(sample, "directwrite"):
            draw([gid], face, readback=False)  # The engine reports the box of the ink that it drew.


def draw_ink(dc, gid):
    index = c.c_ushort(gid)
    check(g.SetTextAlign(dc, 24) != -1 and g.SetBkMode(dc, 1), "GDI baseline")
    check(g.PatBlt(dc, 0, 0, SIDE, SIDE, 0x00FF0062), "GDI prefill")
    check(g.ExtTextOutW(dc, CENTER, CENTER, 16, None, c.byref(index), 1, None)
          and g.GdiFlush(), "GDI ink")


def render_ink(dc, pixels, gid):
    draw_ink(dc, gid)
    return c.string_at(c.addressof(pixels), SIDE * SIDE * 4)[::4]


def lost_ink(ink, full, top, bottom, label):
    check(b"\0" in full and len(full) == len(ink), f"invalid reference {label}")
    if ink == full:
        return False
    check(ink[top:bottom] == full[top:bottom] and not ink[:top].strip(b"\xff")
          and not ink[bottom:].strip(b"\xff"), f"changed ink {label}")
    return True


def letters(sample, engine):
    """The Greek and Cyrillic glyphs to draw. The control of one engine adds the space, which leaves no ink."""
    return [*sample.get("scripts", ()), *([sample["space"]] if sample.get("blank") == engine else [])]


def gdi_letters(dc, pixels, sample, face):
    """Run this after the clipping comparison: the letters drawn earlier can change how GDI draws a later glyph."""
    size = SIDE * SIDE * 4
    check(g.PatBlt(dc, 0, 0, SIDE, SIDE, 0x00FF0062) and g.GdiFlush(), "GDI prefill")
    blank = c.string_at(c.addressof(pixels), size)
    for gid in letters(sample, "gdi"):
        draw_ink(dc, gid)
        check(c.string_at(c.addressof(pixels), size) != blank, f"GDI ink missing {face['family']} glyph {gid}")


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


def verify_member(raw, index, selected):
    import struct
    offset, = struct.unpack_from(">I", raw, 12 + 4 * index)
    count, = struct.unpack_from(">H", raw, offset + 4)
    for i in range(count):
        tag, _, start, size = struct.unpack_from(">4sIII", raw, offset + 12 + 16 * i)
        if tag == b"name":
            check(selected == raw[start:start+size], f"GDI collection index {index}")
            return
    raise ValueError("missing TTC names")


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
                verify_member(raw, face["index"], font_data(dc, b"name"))
            if request:
                return [record["file"], face["index"]]
            clipped = gdi_render(dc, pixels, metrics, sample, face)
            gdi_letters(dc, pixels, sample, face)
            edit_line(font, sample["line"], name)
            if name.startswith("Neodymium "):
                edit_line(font, [(ord(ch), None) for ch in "AgTy 123"], name, numeric=True)
            return clipped
        finally:
            g.SelectObject(dc, old)
            g.DeleteObject(font)


def desktop(packet):
    prefix = Path(packet["prefix"])
    records = packet["manifest"]["fonts"]
    control = packet["control"]
    result = {"gdi": [], "directwrite": [], "bitmap": {}}
    result["clipped"] = {}
    with ExitStack() as resources:
        if control == "missing":
            records = sorted(records, key=lambda r: r["slug"] != "titanium")
        for i, record in enumerate(records):
            path = str(staged(prefix, record["file"]))
            if control == "missing" and record["slug"] == "titanium":
                continue
            count = g.AddFontResourceExW(path, PRIVATE, None)
            check(count > 0, f"registration failed {record['file']}")
            resources.callback(remove, path)
            if i == 0 and control == "stall":
                resources.callback(os._exit, 45)
            if i == 1 and control == "crash":
                os._exit(44)
        if control in ("competitor", "sharing", "late"):
            record = next(r for r in records if r["file"] == "Titanium-Regular.ttf")
            gdi_face(record, record["faces"][0], None, request="Titanium")
            return result
        if control == "stall":
            return result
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
                call(builder, 9, c.c_wchar_p(str(staged(prefix, record["file"]))))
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
                if control == "hang":
                    sample = {"line": [[ord(ch), None] for ch in "Hamburg"], "over": []}
                if control == "missing":
                    gdi_face(record, face, None, request=face["gdi_family"])
                    raise RuntimeError("missing family unexpectedly available")
                clipped = gdi_face(record, face, sample)
                if control == "hang":
                    k.OpenEventW.restype = w.HANDLE
                    check(k.SetEvent(w.HANDLE(k.OpenEventW(2, False, packet["event"]))), "render signal")
                    time.sleep(180)
                if clipped:
                    result["clipped"][key] = clipped
                result["gdi"].append([record["file"], face["index"]])
                actual = select(collection, face["family"], face["weight"], face["italic"], face["width"], "Oblique" in face["style"],
                                lambda obj, sample=sample: direct_render(factory, obj, sample))
                expected = (staged(prefix, record["file"]), face["index"], False, face["weight"], int(face["italic"]), None)
                check(actual == expected, f"DirectWrite {actual[0].name} {actual[1:]} expected {record['file']}")
                result["directwrite"].append([record["file"], actual[1]])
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
