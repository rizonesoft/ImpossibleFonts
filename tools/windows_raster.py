"""Native Windows supervisor and short-lived classic console renderer for windows_fonts.py."""
import base64
import ctypes as c
from ctypes import wintypes as w
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import winreg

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
    if packet["crash"]:
        os._exit(17)
    hwnd = w.HWND(k.GetConsoleWindow())
    name = c.create_unicode_buffer(128)
    check(hwnd and u.GetClassNameW(hwnd, name, 128) and name.value == "ConsoleWindowClass"
          and not u.IsWindowVisible(hwnd), "expected a fresh hidden classic console")
    owner = (w.DWORD * 1)()
    check(k.GetConsoleProcessList(owner, 1) == 1 and owner[0] == os.getpid(), "shared console")
    position(hwnd)
    handle = w.HANDLE(k.CreateFileW("CONOUT$", 0xc0000000, 3, None, 3, 0, None))
    result = {"GDI": {}, "console": {}}
    try:
        check(k.SetConsoleOutputCP(437) and k.GetConsoleOutputCP() == 437 and
              k.SetConsoleCursorInfo(handle, (w.DWORD * 2)(25, 0)), "console setup")
        for width, height in packet["cells"]:
            key = f"{width}x{height}"
            result["GDI"][key] = gdi(width, height)
            result["console"][key] = console(handle, hwnd, width, height, packet["codes"])
        return result
    finally:
        k.CloseHandle(handle)


def worker(packet):
    hidden = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=subprocess.SW_HIDE)
    with subprocess.Popen([sys.executable, "-I", "-B", __file__, "render"],
                          creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=hidden,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        try:
            output, error = proc.communicate(json.dumps(packet).encode(), timeout=45)
        finally:
            if proc.poll() is None:
                subprocess.run(["taskkill.exe", "/PID", str(proc.pid), "/T", "/F"], check=True,
                               stdout=subprocess.DEVNULL)
        check(not proc.returncode, f"worker exit {proc.returncode}: {error.decode(errors='replace').strip()}")
        return json.loads(output)


def registry(path):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path)
    except FileNotFoundError:
        return None
    with key:
        children, values, _ = winreg.QueryInfoKey(key)
        return ({name: (data, kind) for name, data, kind in
                 (winreg.EnumValue(key, i) for i in range(values))},
                {child: registry(path + "\\" + child) for child in
                 (winreg.EnumKey(key, i) for i in range(children))})


def inventory():
    base = r"Software\Microsoft\Windows NT\CurrentVersion"
    directory = Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts"
    files = {p.name: (p.stat().st_size, p.stat().st_mtime_ns) for p in directory.glob("*")}
    return fonts(), registry("Console"), registry(base + r"\Fonts"), registry(base + r"\FontSubstitutes"), files


def supervise(packet):
    font = base64.b64decode(packet.pop("font"), validate=True)
    # Do not admit arbitrary stdin bytes to the Windows font loader.
    check(hashlib.sha256(font).hexdigest() == "f7a3666ee7bc8544974c279443abb7785e2981e714e24f2dc4102084868b01e1",
          "unrecognized Bismuth.fon")
    check(not fonts("Bismuth"), "already installed")
    temp = Path(tempfile.gettempdir())
    check(k.GetDriveTypeW(temp.anchor) == 3 and temp.resolve() == temp, "local temporary directory required")
    check(not any(temp.glob("ImpossibleBismuth-*/registration.json")), "inspect prior registration journal")
    before = inventory()
    folder = Path(tempfile.mkdtemp(prefix="ImpossibleBismuth-"))
    path = folder / "Bismuth.fon"
    record = folder / "registration.json"
    marker = json.dumps(dict(path=str(path), sha256=hashlib.sha256(font).hexdigest())).encode()
    registered = False
    try:
        with record.open("xb") as stream:
            stream.write(marker)
        with path.open("xb") as stream:
            stream.write(font)
        check(path.read_bytes() == font, "local copy changed")
        count = g.AddFontResourceExW(str(path), 0, None)
        registered = bool(count)
        try:
            check(count == 10 and fonts("Bismuth") == sorted(("Bismuth", x, y, 1) for x, y in packet["cells"]),
                  "GDI enumeration")
            report = worker(packet)
        finally:
            if registered:
                registered = not g.RemoveFontResourceExW(str(path), 0, None)
    finally:
        check(not registered, f"removal failed, see {record}")
        check(not fonts("Bismuth") and before == inventory(), f"inventory changed, see {record}")
        check(folder.resolve() == folder, "temporary directory changed")
        check(set(folder.iterdir()) == {path, record}, f"unexpected temporary files, see {record}")
        for p, content in ((path, font), (record, marker)):
            check(not p.is_symlink() and p.stat().st_nlink == 1 and p.read_bytes() == content, "copy changed")
        for p in (path, record):
            p.unlink()
        folder.rmdir()
        print("Windows state restored", file=sys.stderr)
    report["restored"] = True
    return report


def main():
    packet = json.load(sys.stdin)
    if sys.argv[1:] == ["render"]:
        return render(packet)
    mutex = w.HANDLE(k.CreateMutexW(None, False, r"Local\ImpossibleBismuth"))
    try:
        check(mutex and c.get_last_error() != 183, "another Windows proof is active")
        return supervise(packet)
    finally:
        k.CloseHandle(mutex)


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except Exception as exc:
        sys.exit(str(exc))
