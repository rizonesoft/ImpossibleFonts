"""Windows-only Word probe. Run through word_documents.py."""
import base64
import ctypes
import gc
import hashlib
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import winreg

import pythoncom
import win32api
import win32com.client.dynamic
import win32event
import win32gui
import win32job
import win32process


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from windows_raster import check, fonts, inventory, local, locked, write_owned, g

PINS = json.loads(Path(__file__).with_name("documents").joinpath("word.json").read_bytes())
FACE = "Manganese Math"


def windows(pid):
    found = []

    def child(hwnd, _):
        if win32gui.GetClassName(hwnd) == '_WwG' and win32process.GetWindowThreadProcessId(hwnd)[1] == pid:
            found.append(hwnd)
        return True

    def top(hwnd, _):
        if win32process.GetWindowThreadProcessId(hwnd)[1] == pid and win32gui.GetClassName(hwnd) == 'OpusApp':
            win32gui.EnumChildWindows(hwnd, child, None)
        return True
    win32gui.EnumWindows(top, None)
    return found


def connect(proc):
    deadline = time.monotonic() + 35
    iid = (ctypes.c_byte * 16).from_buffer_copy(bytes(pythoncom.IID_IDispatch))
    while time.monotonic() < deadline and proc.poll() is None:
        for hwnd in windows(proc.pid):
            ptr = ctypes.c_void_p()
            if ctypes.oledll.oleacc.AccessibleObjectFromWindow(hwnd, -16, ctypes.byref(iid), ctypes.byref(ptr)) == 0:
                obj = pythoncom.ObjectFromAddress(ptr.value, pythoncom.IID_IDispatch)
                table = ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
                ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(table[2])(ptr)
                window = win32com.client.dynamic.Dispatch(obj)
                if proc.poll() is not None or win32process.GetWindowThreadProcessId(window.Hwnd)[1] != proc.pid:
                    raise RuntimeError('Word window owner')
                return window.Application
        time.sleep(.25)
    raise RuntimeError('Word startup')


def render(folder, names, test):
    path = winreg.QueryValue(winreg.HKEY_LOCAL_MACHINE, r'Software\Microsoft\Windows\CurrentVersion\App Paths\Winword.exe')
    hidden = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=0)
    with subprocess.Popen([path, '/a', '/q', '/w'], startupinfo=hidden, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
        try:
            app = connect(proc)
            app.Visible = False
            app.DisplayAlerts = 0
            app.AutomationSecurity = 3
            if test:
                (folder / "ready").touch(exist_ok=False)
                time.sleep(60)
                raise RuntimeError('hang')
            for key in names:
                path = folder / (key + ".docx")
                verify(path, key)
                doc = app.Documents.Open(str(path), False, True, False, Visible=False, OpenAndRepair=False,
                                         NoEncodingDialog=True)
                try:
                    if key in ("equations", "equations-reference", "clip", "short"):
                        check(doc.OMaths.Count == 39 and doc.OMathFontName == (FACE if key != "equations-reference" else "Cambria Math"), "Word math face or count")
                    doc.Repaginate()
                    doc.ExportAsFixedFormat(str(path.with_suffix('.pdf')), 17, OpenAfterExport=False,
                                            IncludeDocProps=False, BitmapMissingFonts=False)
                finally:
                    doc.Close(0)
                    del doc
            app.Quit(0)
            del app
            gc.collect()
            proc.wait(timeout=45)
        finally:
            if proc.poll() is None:
                proc.kill()


def verify(path, key):
    check(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1
          and hashlib.sha256(path.read_bytes()).hexdigest() == PINS[key], 'unverified ' + key)


def child(folder, action, names, test, timeout):
    job = win32job.CreateJobObject(None, '')
    limits = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
    limits['BasicLimitInformation']['LimitFlags'] = win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, limits)
    worker = subprocess.Popen([sys.executable, '-I', '-B', __file__, action], stdin=subprocess.PIPE,
                              creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        win32job.AssignProcessToJobObject(job, int(worker._handle))
        packet = json.dumps([str(folder), names, test]).encode()
        if action == 'render' and test == 'hang':
            worker.stdin.write(packet)
            worker.stdin.close()
            for _ in range(450):
                if (folder/'ready').exists():
                    try:
                        worker.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        return 72
                check(worker.poll() is None, 'hang control startup')
                time.sleep(.1)
            raise RuntimeError('Word hang control did not connect')
        worker.communicate(packet, timeout=timeout)
        return worker.returncode
    finally:
        win32job.TerminateJobObject(job, 1)
        worker.stdin.close()
        worker.wait(timeout=10)
        for _ in range(100):
            if not win32job.QueryInformationJobObject(job, win32job.JobObjectBasicAccountingInformation)['ActiveProcesses']:
                break
            time.sleep(.05)
        else:
            raise RuntimeError('Word job cleanup')
        job.Close()


def register(folder, names, test):
    font = folder/'math.ttf'
    verify(font, 'math')
    check(not fonts(FACE), 'Manganese Math already installed')
    check(g.AddFontResourceExW(str(font), 0, None) == 1, 'math registration')
    if test == 'crash':
        os._exit(71)
    try:
        check(fonts(FACE), 'math enumeration')
        if test == 'removal':
            return 73
        return child(folder, 'render', names, test, 300)
    finally:
        if test != 'removal':
            check(g.RemoveFontResourceExW(str(font), 0, None), 'math removal')


def recover(folder):
    marker = folder/'registration.json'
    if marker.exists():
        font = folder/'math.ttf'
        check(folder.resolve() == folder and marker.resolve() == marker and marker.stat().st_nlink == 1,
              'recovery path')
        verify(font, 'math')
        record = json.loads(marker.read_bytes())
        check(record['file'] == str(font) and record['sha256'] == PINS['math'], 'registration record')
        if fonts(FACE):
            check(g.RemoveFontResourceExW(str(font), 0, None), 'unconfirmed removal')
        check(not fonts(FACE) and inventory() == record['before'], 'Windows state changed')
        marker.unlink()


def session(packet, test):
    root = local()/'Temp'
    check(root.resolve() == root and root.is_dir(), 'local scratch')
    for prior in root.glob('ImpossibleWord-*/registration.json'):
        recover(prior.parent)
    before = inventory()
    check(not any(fonts(face) for face in (FACE, 'Sulfur Symbol', 'Tungsten Dings', 'Tungsten Dings 2',
                                          'Tungsten Dings 3', 'Rhodium Web')), 'installed name collision')
    folder = Path(tempfile.mkdtemp(dir=root, prefix='ImpossibleWord-'))
    owned = {}
    marker = folder/'registration.json'
    names = [key for key in packet if key != 'math']
    try:
        with ExitStack() as stack:
            for key, encoded in packet.items():
                check(key in PINS, 'unexpected input')
                path = folder/('math.ttf' if key == 'math' else key+'.docx')
                data = base64.b64decode(encoded, validate=True)
                write_owned(path, data, owned)
                stack.enter_context(locked(path, data, owned[path]))
                verify(path, key)
            draft = folder/'registration.tmp'
            with draft.open('xb') as stream:
                if test == 'partial':
                    stream.write(b'{')
                    return {}
                stream.write(json.dumps(dict(file=str(folder/'math.ttf'), sha256=PINS['math'], before=before)).encode())
                stream.flush()
                os.fsync(stream.fileno())
            win32api.MoveFileEx(str(draft), str(marker), 8)
            result = child(folder, 'register', names, test, 340)
            check(result == {'crash': 71, 'hang': 72, 'removal': 73, None: 0}[test], 'Word supervisor exit '+str(result))
            if test:
                return {}
            return {key: base64.b64encode((folder/(key+'.pdf')).read_bytes()).decode() for key in names}
    finally:
        recover(folder)
        check(inventory() == before, 'Windows inventory')
        for path in folder.iterdir():
            check(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1 and
                  path.name in {'math.ttf', 'registration.tmp', 'ready', *(n+'.docx' for n in names),
                                *(n+'.pdf' for n in names)}, 'unexpected scratch file')
            path.unlink()
        folder.rmdir()


def existing_windows():
    result = set()

    def record(hwnd, _):
        if win32gui.GetClassName(hwnd) == 'OpusApp':
            result.add((hwnd, win32process.GetWindowThreadProcessId(hwnd)[1]))
        return True

    win32gui.EnumWindows(record, None)
    return result


def main():
    check(sys.version_info >= (3, 13), 'Windows Python 3.13 or later required')
    if sys.argv[1:]:
        name, keys, fault = json.load(sys.stdin)
        folder = Path(name)
        check(folder.parent == local()/'Temp' and folder.name.startswith('ImpossibleWord-')
              and folder.resolve() == folder and all(key in PINS and key != 'math' for key in keys), 'worker input')
        if sys.argv[1] == 'register':
            sys.exit(register(folder, keys, fault))
        render(folder, keys, fault)
        return
    mutex = win32event.CreateMutex(None, False, r'Local\ImpossibleWordProof')
    try:
        check(win32api.GetLastError() != 183, 'another Word proof is active')
        packet = json.load(sys.stdin)
        check(set(packet) == set(PINS), 'incomplete Word cases')
        initial = existing_windows()
        for fault in ('partial', 'crash', 'removal', 'hang'):
            session({'math': packet['math']}, fault)
            check(initial == existing_windows(), 'existing Word windows changed')
            print('recovered ' + fault, file=sys.stderr)
        pages = session(packet, None)
        check(initial == existing_windows(), 'Word windows changed')
        print(json.dumps(pages))
    finally:
        mutex.Close()


if __name__ == '__main__':
    main()
