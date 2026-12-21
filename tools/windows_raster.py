"""Native Windows supervisor and GDI and console renderers for windows_fonts.py."""
import base64
import ctypes as c
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import winreg
from contextlib import contextmanager
from ctypes import wintypes as w
from pathlib import Path

k = c.WinDLL("kernel32", use_last_error=True)
g = c.WinDLL("gdi32", use_last_error=True)
u = c.WinDLL("user32", use_last_error=True)
for fn in (k.GetConsoleWindow, k.CreateFileW, k.CreateMutexW, u.GetDC, g.CreateCompatibleDC,
           g.CreateDIBSection, g.SelectObject, g.CreateFontW):
    fn.restype = w.HANDLE


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


class Coord(c.Structure):
    _fields_ = [("x", c.c_short), ("y", c.c_short)]


class Rect(c.Structure):
    _fields_ = [(n, c.c_short) for n in "LTRB"]


class Font(c.Structure):
    _fields_ = [("cb", w.DWORD), ("index", w.DWORD), ("cell", Coord),
                ("family", w.UINT), ("weight", w.UINT), ("name", w.WCHAR * 32)]


class Info(c.Structure):
    _fields_ = [("cb", w.DWORD), ("size", Coord), ("cursor", Coord), ("attr", w.WORD),
                ("window", Rect), ("maximum", Coord), ("popup", w.WORD), ("full", w.BOOL),
                ("colors", w.DWORD * 16)]


def fonts(name=None):
    dc = w.HDC(u.GetDC(None))
    check(dc, "no desktop DC")
    found = []

    @c.WINFUNCTYPE(c.c_int, c.c_void_p, c.POINTER(c.c_long), w.DWORD, w.LPARAM)
    def collect(logfont, metrics, kind, unused):
        # LOGFONTW's face name follows five LONGs and eight BYTEs.
        found.append((c.wstring_at(logfont + 28), metrics[5], metrics[0], kind))
        return 1

    try:
        g.EnumFontsW(dc, name, collect, 0)
        check(name or found, "empty Windows font enumeration")
        return sorted(found)
    finally:
        u.ReleaseDC(None, dc)


@contextmanager
def surface(width, height):
    dc = w.HDC(g.CreateCompatibleDC(None))
    check(dc, "memory DC")
    pixels = c.c_void_p()
    # Top-down 32-bit BI_RGB DIB, one DWORD per pixel.
    header = (w.DWORD * 10)(40, width, -height, 1 | (32 << 16))
    bitmap = w.HBITMAP(g.CreateDIBSection(dc, header, 0, c.byref(pixels), None, 0))
    previous = w.HANDLE(g.SelectObject(dc, bitmap))
    try:
        check(bitmap and pixels and previous, "DIB selection")
        yield dc, (w.DWORD * (width * height)).from_address(pixels.value)
    finally:
        g.SelectObject(dc, previous)
        g.DeleteObject(bitmap)
        g.DeleteDC(dc)


def bits(pixels, width, height, bg, fg):
    check(g.GdiFlush(), "flush")
    palette = {bg: 0, fg: 1}
    check(bg != fg, "no contrast")
    data = bytearray()
    for code in range(256):
        for row in range(height):
            start = ((code // 16 * height + row) * 16 + code % 16) * width
            for pixel in pixels[start:start + width]:
                color = pixel & 0xffffff
                check(color in palette, f"unexpected color {color:x} at {code}")
                data.append(palette[color])
    return base64.b64encode(data).decode()


def gdi(width, height):
    with surface(16 * width, 16 * height) as (dc, pixels):
        font = w.HANDLE(g.CreateFontW(height, width, 0, 0, 400, 0, 0, 0, 255, 6, 0, 3, 0x31, "Bismuth"))
        old = w.HANDLE(g.SelectObject(dc, font))
        try:
            name = c.create_unicode_buffer(64)
            size = w.SIZE()
            check(font and old and g.GetTextFaceW(dc, 64, name) and name.value == "Bismuth", "GDI substitution")
            check(g.GetTextExtentPoint32W(dc, "A", 1, c.byref(size)) and
                  (size.cx, size.cy) == (width, height), f"GDI scaling {width}x{height}")
            check(g.PatBlt(dc, 0, 0, width * 16, height * 16, 0x00FF0062), "GDI prefill")
            g.SetBkColor(dc, 0)
            g.SetTextColor(dc, 0xffffff)
            for code in range(256):
                check(g.TextOutA(dc, code % 16 * width, code // 16 * height, bytes([code]), 1),
                      f"GDI write byte {code}")
            return bits(pixels, width, height, 0, 0xffffff)
        finally:
            g.SelectObject(dc, old)
            g.DeleteObject(font)


def console(handle, hwnd, width, height, codes):
    requested = Font(c.sizeof(Font), 0, Coord(width, height), 0x30, 400, "Bismuth")
    actual = Font(c.sizeof(Font))
    check(k.SetCurrentConsoleFontEx(handle, 0, c.byref(requested)) and
          k.GetCurrentConsoleFontEx(handle, 0, c.byref(actual)), "console selection")
    check((actual.name, actual.cell.x, actual.cell.y) == ("Bismuth", width, height),
          f"console substitution or scaling at {width}x{height}")
    info = Info(c.sizeof(Info))
    check(k.GetConsoleScreenBufferInfoEx(handle, c.byref(info)), "console bounds")
    x, y = info.window.L, info.window.T
    check(info.window.R >= x + 15 and info.window.B >= y + 15, "short viewport")
    grid = w.DWORD * 256  # CHAR_INFO, UTF-16 code unit and attributes
    for cells in (grid(*([0xf0041] * 256)), grid(*(0xf0000 + cp for cp in codes))):
        area = Rect(x, y, x + 15, y + 15)
        read = grid()
        check(k.WriteConsoleOutputW(handle, cells, Coord(16, 16), Coord(), c.byref(area)) and
              k.ReadConsoleOutputW(handle, read, Coord(16, 16), Coord(), c.byref(area)), "console write/read")
        for code, value in enumerate(cells):
            check(read[code] == value, f"console readback byte {code} got {read[code]:x}")
    time.sleep(.35)
    check(u.IsWindowVisible(hwnd) and u.GetDpiForWindow(hwnd) == 96, "invisible or scaled console")
    client = w.RECT()
    check(u.GetClientRect(hwnd, c.byref(client)) and
          client.right == (info.window.R - x + 1) * width and
          client.bottom == (info.window.B - y + 1) * height, "console physical scaling")
    with surface(width * 16, height * 16) as (dc, pixels):
        check(g.PatBlt(dc, 0, 0, width * 16, height * 16, 0x00FF0062), "console prefill")
        check(u.PrintWindow(hwnd, dc, 1), "console capture")
        colors = [int.from_bytes(info.colors[i].to_bytes(3, "little"), "big") for i in (0, 15)]
        return bits(pixels, width, height, *colors)


def position(hwnd):
    # Classic consoles interpret the requested cell at 96 DPI, then pick
    # the nearest raster strike at the monitor DPI. Require a native scale.
    displays = []

    @c.WINFUNCTYPE(w.BOOL, w.HANDLE, w.HDC, c.POINTER(w.RECT), w.LPARAM)
    def collect(monitor, dc, rect, unused):
        r = rect.contents
        displays.append((r.left, r.top, r.right, r.bottom))
        return 1

    check(u.EnumDisplayMonitors(None, None, collect, 0) and displays, "no display")
    for left, top, right, bottom in displays:
        for x, y in ((left - 5000, top), (right + 100, top), (left, top - 5000), (left, bottom + 100)):
            if any(x < r and x + 4800 > l and y < b and y + 4800 > t for l, t, r, b in displays):
                continue
            # A hidden window must intersect the monitor to receive its DPI change.
            check(u.SetWindowPos(hwnd, None, left, top, 0, 0, 0x15), "hidden")
            time.sleep(.15)
            check(u.SetWindowPos(hwnd, None, x, y, 0, 0, 0x15), "position console")
            if u.GetDpiForWindow(hwnd) == 96:
                u.ShowWindow(hwnd, 4)
                return
    raise RuntimeError("need an offscreen classic console at 96 DPI")


def render(packet):
    check(u.SetProcessDpiAwarenessContext(w.HANDLE(-4)), "per monitor DPI")
    hwnd = w.HWND(k.GetConsoleWindow())
    name = c.create_unicode_buffer(128)
    check(hwnd and u.GetClassNameW(hwnd, name, 128) and name.value == "ConsoleWindowClass"
          and not u.IsWindowVisible(hwnd), "expected a fresh hidden classic console")
    owner = (w.DWORD * 1)()
    check(k.GetConsoleProcessList(owner, 1) == 1 and owner[0] == os.getpid(), "shared console")
    position(hwnd)
    handle = w.HANDLE(k.CreateFileW("CONOUT$", 0xc0000000, 3, None, 3, 0, None))
    result = {}
    try:
        check(k.SetConsoleOutputCP(437) and k.GetConsoleOutputCP() == 437 and
              k.SetConsoleCursorInfo(handle, (w.DWORD * 2)(25, 0)), "console setup")
        for width, height in packet["cells"]:
            key = f"{width}x{height}"
            result[key] = console(handle, hwnd, width, height, packet["codes"])
        return result
    finally:
        k.CloseHandle(handle)


def worker(packet, action, timeout=45):
    """The child waits on stdin until its whole process tree belongs to our job."""
    k.CreateJobObjectW.restype = w.HANDLE
    job = w.HANDLE(k.CreateJobObjectW(None, None))
    check(job, "job creation")
    try:
        # JOBOBJECT_EXTENDED_LIMIT_INFORMATION on 64-bit Windows.
        limits = (w.DWORD * 36)()
        limits[4] = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        check(c.sizeof(w.HANDLE) == 8 and k.SetInformationJobObject(job, 9, limits, c.sizeof(limits)), "job limits")
        hidden = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=subprocess.SW_HIDE)
        proc = subprocess.Popen([sys.executable, "-I", "-B", __file__, action],
                                creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=hidden,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            if not k.AssignProcessToJobObject(job, w.HANDLE(proc._handle)):
                proc.stdin.close()
                raise RuntimeError("job assignment")
            try:
                output, error = proc.communicate(json.dumps(packet).encode(), timeout=timeout)
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"{action} timeout") from None
            check(not proc.returncode, f"{action} exit {proc.returncode}: {error.decode(errors='replace').strip()}")
            return json.loads(output)
        finally:
            if proc.poll() is None:
                k.TerminateJobObject(job, 1)
            k.CloseHandle(job)
            job = None
            proc.wait(timeout=5)
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                stream.close()
    finally:
        if job:
            k.CloseHandle(job)


def registry(path, hive=winreg.HKEY_CURRENT_USER):
    try:
        key = winreg.OpenKey(hive, path)
    except FileNotFoundError:
        return None
    with key:
        children, values, _ = winreg.QueryInfoKey(key)
        return ({name: (data, kind) for name, data, kind in
                 (winreg.EnumValue(key, i) for i in range(values))},
                {child: registry(path + "\\" + child, hive) for child in
                 (winreg.EnumKey(key, i) for i in range(children))})


def local():
    buf = c.create_unicode_buffer(260)
    check(c.windll.shell32.SHGetFolderPathW(None, 28, None, 0, buf) == 0, "local profile")
    root = Path(buf.value)
    check(root.is_absolute() and root.resolve() == root and k.GetDriveTypeW(root.anchor) == 3,
          "local user profile required")
    return root


def inventory():
    base = r"Software\Microsoft\Windows NT\CurrentVersion"
    directory = local() / "Microsoft/Windows/Fonts"
    files = {}
    if directory.exists():
        for path in directory.iterdir():
            st = path.stat()
            check(path.resolve() == path and path.is_file(), "unexpected user font entry")
            with path.open("rb") as stream:
                files[path.name] = (st.st_size, st.st_mtime_ns, hashlib.file_digest(stream, "sha256").digest())
    state = (fonts(), registry("Console"), registry(base + r"\Fonts"), registry(base + r"\FontSubstitutes"), files)
    return hashlib.sha256(repr(state).encode()).hexdigest()


def registered(packet):
    path = packet["path"]
    count = g.AddFontResourceExW(path, 0, None)
    try:
        check(count == 10 and fonts("Bismuth") == sorted(("Bismuth", x, y, 1) for x, y in packet["cells"]),
              "GDI enumeration")
        if packet.get("hang"):
            time.sleep(30)
        if packet["crash"]:
            os._exit(17)
        report = {"GDI": {}, "console": {}}
        for width, height in packet["cells"]:
            report["GDI"][f"{width}x{height}"] = gdi(width, height)
        try:
            report["console"] = render(packet)
        except (OSError, RuntimeError, ValueError, TypeError, KeyError, c.ArgumentError, subprocess.SubprocessError) as exc:
            report["console_error"] = str(exc)
        return report
    finally:
        if count:
            check(g.RemoveFontResourceExW(path, 0, None), "worker removal failed")


def write_owned(path, data, owned):
    with path.open("xb") as stream:
        owned[path] = os.fstat(stream.fileno())
        check(stream.write(data) == len(data), "short write")


@contextmanager
def locked(path, data, original):
    # FILE_SHARE_READ denies writers and removal throughout registration.
    handle = w.HANDLE(k.CreateFileW(str(path), 0x80000000, 1, None, 3, 0x00200000, None))
    check(handle and handle.value != w.HANDLE(-1).value, "exclusive read lock")
    try:
        check(path.resolve() == path and path.stat().st_nlink == 1 and os.path.samestat(original, path.stat())
              and path.read_bytes() == data, "local copy changed")
        yield
    finally:
        k.CloseHandle(handle)


def supervise(packet):
    font = base64.b64decode(packet.pop("font"), validate=True)
    digest = hashlib.sha256(font).hexdigest()
    check(digest == "89e1270b3c83aee3a5ff2b2343e83df48594e76e4d1f1f313cc63817f6bf3057",
          "unrecognized Bismuth.fon")
    # Windows Python 3.13+ applies a user and administrators only ACL for mode 0700.
    root = local() / "Temp"
    check(root.resolve() == root and root.is_dir(), "local profile temporary folder required")
    check(not any(root.glob("ImpossibleBismuth-*/registration.json")), "inspect prior registration journal")
    if packet.get("stall"):
        time.sleep(30)
    folder = Path(tempfile.mkdtemp(prefix="ImpossibleBismuth-", dir=root))
    path = folder / "Bismuth.fon"
    record = folder / "registration.json"
    packet["path"] = str(path)
    owned = {}
    pending = False
    try:
        write_owned(path, font, owned)
        marker = json.dumps({"path": str(path), "sha256": digest}).encode()
        write_owned(record, marker, owned)
        with locked(path, font, owned[path]), locked(record, marker, owned[record]):
            pending = True
            try:
                report = worker(packet, "registered", 3 if packet.get("hang") else 45)
            finally:
                # The worker may have died between loading the resource and returning its receipt.
                worker({"path": str(path)}, "recover", 15)
                pending = False
    finally:
        check(not pending, f"unconfirmed removal, see {record}")
        check(folder.resolve() == folder, "temporary directory changed")
        sharing = None
        if packet.get("sharing") and path in owned:
            with locked(path, font, owned[path]):
                try:
                    path.unlink()
                except PermissionError as error:
                    sharing = error.winerror
        for p, original in owned.items():
            check(p.resolve() == p and p.stat().st_nlink == 1 and os.path.samestat(original, p.stat()), "copy changed")
            p.unlink()
        check(not any(folder.iterdir()), "unexpected temporary files")
        folder.rmdir()
        if packet.get("sharing"):
            check(sharing == 32, "expected Windows sharing violation")
            raise RuntimeError("Windows sharing violation 32, retry removed owned files")
    return report


def guard(packet):
    before = worker({}, "snapshot", 25)
    try:
        report = worker(packet, "supervise", 3 if packet.get("stall") else 150)
    finally:
        # Even failed unlink, directory checks and timeouts must reach this comparison.
        check(worker({}, "snapshot", 25) == before, "inventory changed")
        print("Windows state restored", file=sys.stderr)
    report["restored"] = True
    return report


@contextmanager
def selected(dc, name, data, size):
    font = w.HANDLE(g.CreateFontW(-size, 0, 0, 0, 400, 0, 0, 0, 2, 0, 0, 3, 0, name))
    check(font, "symbol font")
    previous = w.HANDLE(g.SelectObject(dc, font))
    try:
        label = c.create_unicode_buffer(64)
        check(previous and g.GetTextFaceW(dc, 64, label) and label.value == name, f"{name} selection")
        length = g.GetFontData(dc, 0, 0, None, 0)
        check(length == len(data), f"{name} length")
        buf = c.create_string_buffer(length)
        check(g.GetFontData(dc, 0, 0, buf, length) == length and buf.raw == data, f"{name} identity")
        yield
    finally:
        g.SelectObject(dc, previous)
        g.DeleteObject(font)


def symbols(name, data, size):
    result = {}
    width = size * 3
    with surface(width, width) as (dc, pixels), selected(dc, name, data, size):
        for ch in ' 0123456789Wabcdefghijklmnopqrstuvwxy':
            code = chr(0xf000 + ord(ch))
            index = w.WORD()
            extent = w.SIZE()
            check(g.GetGlyphIndicesW(dc, code, 1, c.byref(index), 1) == 1, "slot lookup")
            if ch == " " and name == "Marlett" and index.value in (0, 65535):
                continue  # The installed reference need not encode a space.
            check(index.value not in (0, 65535), f"{name} missing {ch}")
            check(g.GetTextExtentPoint32W(dc, code, 1, c.byref(extent)), "extent")
            c.memset(pixels, 255, c.sizeof(pixels))
            check(g.TextOutW(dc, size, size, code, 1) and g.GdiFlush(), "text")
            ink = {(i % width - size, i // width - size) for i, value in enumerate(pixels) if value & 0xffffff != 0xffffff}
            check(bool(ink) == (ch != ' '), f"{name} ink {ch}")
            result[ch] = (extent.cx, ink)
    return result


def box(row):
    advance, ink = row
    if not ink:
        return [advance]
    x, y = zip(*ink)
    return [advance, min(x), min(y), max(x), max(y)]


def reference():
    directory = c.create_unicode_buffer(32768)
    check(0 < k.GetSystemWindowsDirectoryW(directory, len(directory)) < len(directory), "Windows directory")
    root = Path(directory.value)
    path = root / "Fonts" / "marlett.ttf"
    return read_reference(root, path)


def read_reference(root, path):
    check(path == root / "Fonts" / "marlett.ttf", "misplaced reference")
    for part in (root, path.parent, path):
        check(not part.lstat().st_file_attributes & 0x400, "reference reparse point")
    info = path.stat()
    check(path.is_file() and 0 < info.st_size < 2**22, "Marlett reference")
    # Only the system-managed file at this exact location can have hard links.
    with path.open("rb") as stream:
        check(os.path.samestat(info, os.fstat(stream.fileno())), "reference replaced")
        data = stream.read(info.st_size + 1)
    check(len(data) == info.st_size and os.path.samestat(info, path.stat()), "reference changed")
    return data


def controls(name, data, size, slots, control):
    # DFC_CAPTION and DFC_SCROLL. Draw the same buttons via explicit text too.
    width = size * 5
    with surface(width, size) as (dc, pixels), selected(dc, name, data, size):
        def grab():
            check(g.GdiFlush(), "flush")
            return tuple(v & 0xffffff for v in pixels)

        c.memset(pixels, 255, c.sizeof(pixels))
        for i, style in enumerate((1, 2, 3, 0, 4)):
            rect = w.RECT(i * size, 0, (i + 1) * size, size)
            check(u.DrawFrameControl(dc, c.byref(rect), 1, style), "caption control")
        frame = grab()
        c.memset(pixels, 255, c.sizeof(pixels))
        for i, ch in enumerate("012rs"):
            if control == "missing" and ch == "r":
                continue
            check(g.TextOutW(dc, i * size, 0, chr(0xf000 + ord(ch)), 1), "caption text")
        text = grab()
        captions = {}
        for i, ch in enumerate("012rs"):
            indices = [y * width + i * size + x for y in range(size) for x in range(size)]
            button = tuple(frame[j] for j in indices)
            check(len(set(button)) > 1, f"empty frame {ch}")
            mask = {(j % size, j // size) for j, source in enumerate(indices) if text[source] != 0xffffff}
            check(mask and mask == slots[ch][1], f"caption rectangle {ch}")
            captions[ch] = (button, mask)
        grips = []
        for style in (8, 16):
            c.memset(pixels, 255, c.sizeof(pixels))
            rect = w.RECT(0, 0, size, size)
            check(u.DrawFrameControl(dc, c.byref(rect), 3, style), "size grip")
            grips.append(grab())
        check(all(len(set(image)) > 1 for image in (frame, text, *grips)), "empty control")
        check(grips[0] != grips[1], "RTL grip indistinguishable")
        return captions, grips


def molybdenum(packet):
    font = base64.b64decode(packet["font"], validate=True)
    ref = reference()
    g.AddFontMemResourceEx.restype = w.HANDLE
    count = w.DWORD()
    token = w.HANDLE(g.AddFontMemResourceEx(c.create_string_buffer(font), len(font), None, c.byref(count)))
    check(token, "Molybdenum registration")
    try:
        check(count.value == 1, "expected one face")
        if packet["control"] == "hang":
            time.sleep(10)
        if packet["control"] == "competitor":
            # Simulate Windows resolving the supplied family to a different revision.
            font = font[:-1] + bytes([font[-1] ^ 1])
        result = {}
        for size in (13, 16):
            base = symbols("Marlett", ref, size)
            ours = symbols("Molybdenum", font, size)
            check(ours[" "][0] == size and not ours[" "][1], "blank cell")
            for slots in (base, ours):
                for left, right in zip("xy", "op"):
                    check(slots[left][1] == {(size - 1 - x, y) for x, y in slots[right][1]}, "RTL reflection")
            slots = {}
            for ch in base:
                original = box(base[ch])
                current = box(ours[ch])
                if packet["control"] == "shift" and ch == "1":
                    current[1] = original[1] + 2
                matches = all(abs(a - b) <= 1 for a, b in zip(original, current, strict=True))
                if ch != " ":
                    slots[ch] = matches
                else:
                    check(matches, "space advance")
            frames, grips = controls("Marlett", ref, size, base, None)
            candidate, directions = controls("Molybdenum", font, size, ours, packet["control"])
            captions = {ch: frame == candidate[ch][0] for ch, (frame, _) in frames.items()}
            check(any(mask != candidate[ch][1] for ch, (_, mask) in frames.items()), "identical explicit captions")
            # Only open layers leave this process. No reference pixels or raw metrics.
            result[str(size)] = {"slots": slots, "space": ours[" "][0] == size and not ours[" "][1],
                                     "grips": grips == directions, "captions": captions,
                                     "layers": {ch: sorted(ours[ch][1]) for ch in "bcdefgijklmnopxy"}}
        check(reference() == ref, "Marlett changed")
        return result
    finally:
        check(g.RemoveFontMemResourceEx(token), "Molybdenum removal")


def main():
    check(sys.version_info >= (3, 13), "Windows Python 3.13 or later required")
    packet = json.load(sys.stdin)
    if sys.argv[1:] in (["pack"], ["desktop"], ["pack-snapshot"], ["pack-stage"], ["pack-guard"]):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import windows_pack
        if sys.argv[1] == "pack-snapshot":
            return windows_pack.inventory()
        if sys.argv[1] == "pack" and packet["control"] in ("early", "late"):
            return windows_pack.outer_control(packet)
        return {"pack": windows_pack.guard, "pack-guard": windows_pack.guard, "desktop": windows_pack.desktop,
                "pack-stage": windows_pack.supervise}[sys.argv[1]](packet)
    if sys.argv[1:] == ["molybdenum"]:
        return worker(packet, "symbols", 2 if packet["control"] == "hang" else 45)
    if sys.argv[1:] == ["symbols"]:
        return molybdenum(packet)
    if sys.argv[1:] == ["supervise"]:
        return supervise(packet)
    if sys.argv[1:] == ["snapshot"]:
        check(not fonts("Bismuth"), "already installed")
        return inventory()
    if sys.argv[1:] in (["registered"], ["recover"]):
        path = Path(packet["path"])
        check(path.name == "Bismuth.fon" and path.parent.name.startswith("ImpossibleBismuth-")
              and path.parent.parent == local() / "Temp" and path.resolve() == path
              and hashlib.sha256(path.read_bytes()).hexdigest() ==
              "89e1270b3c83aee3a5ff2b2343e83df48594e76e4d1f1f313cc63817f6bf3057", "registration path")
        if sys.argv[1] == "registered":
            return registered(packet)
        if fonts("Bismuth"):
            check(g.RemoveFontResourceExW(str(path), 0, None) and not fonts("Bismuth"), "recovery failed")
        return True
    mutex = w.HANDLE(k.CreateMutexW(None, False, r"Local\ImpossibleBismuth"))
    try:
        check(mutex and c.get_last_error() != 183, "another Windows proof is active")
        return guard(packet)
    finally:
        k.CloseHandle(mutex)


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, c.ArgumentError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
