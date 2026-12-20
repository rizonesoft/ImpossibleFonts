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
import re
import uuid
import time
import tempfile
import winreg

import pythoncom
import win32api
import win32com.client.dynamic
import win32event
import win32file
import win32gui
import win32job
import win32process


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from windows_raster import check, fonts, inventory, local, locked, write_owned, g

PINS = json.loads(Path(__file__).with_name("documents").joinpath("word.json").read_bytes())
FACE = "Manganese Math"
SESSION = ctypes.c_ulong()
check(ctypes.windll.kernel32.ProcessIdToSessionId(os.getpid(), ctypes.byref(SESSION)), "session identity")
PREFIX = f"ImpossibleWord-{SESSION.value}-"
MUTEX = r"Local\ImpossibleWordProof"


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
            if test == 'hang':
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
        packet = json.dumps([names, test] if action == 'controller' else [str(folder), names, test]).encode()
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


class RemovalError(RuntimeError):
    pass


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
            return 0
        result = child(folder, 'render', names, test, 300)
        if test == 'interrupt' and result == 0:
            os._exit(76)
        return result
    finally:
        # Exercise the same teardown failure path with a real unregistered resource.
        target = folder/'absent.ttf' if test == 'removal' else font
        if not g.RemoveFontResourceExW(str(target), 0, None):
            raise RemovalError('math removal refused')
        check(test != 'removal', 'failed removal control unexpectedly succeeded')


def owned_folder(path):
    # Both mkdtemp and UUID names are complete at mkdir. A later write,
    # including the obsolete owner file, can be interrupted at any byte.
    suffix = r'(?:[a-z0-9_]{8}|v2-[0-9a-f]{12}4[0-9a-f]{3}[89ab][0-9a-f]{15})'
    return re.fullmatch(re.escape(PREFIX)+suffix, path.name)


def journal(font, before, names):
    return json.dumps(dict(file=str(font), sha256=PINS['math'], before=before, names=names)).encode()


class InstalledFace(RuntimeError):
    pass


def reject_collisions():
    for face in (FACE, 'Sulfur Symbol', 'Tungsten Dings', 'Tungsten Dings 2', 'Tungsten Dings 3', 'Rhodium Web'):
        if fonts(face):
            raise InstalledFace('installed name collision: '+face)


def publish(folder, before, names, interrupt=None):
    draft = folder/'registration.tmp'
    data = journal(folder/'math.ttf', before, names)
    with draft.open('xb') as stream:
        stream.write(data[:1] if interrupt else data)
        stream.flush()
        os.fsync(stream.fileno())
        if interrupt:
            os._exit(interrupt)
    reject_collisions()
    win32api.MoveFileEx(str(draft), str(folder/'registration.json'), 8)


def reconcile(folder):
    check(owned_folder(folder) and folder.parent == local()/'Temp' and folder.is_dir()
          and folder.resolve() == folder and not folder.is_junction(), 'scratch path')
    font, marker = folder/'math.ttf', folder/'registration.json'
    names = set(PINS) - {'math'}
    if marker.exists():
        check(marker.resolve() == marker and marker.is_file() and marker.stat().st_nlink == 1, 'recovery path')
        original = font.stat()
        verify(font, 'math')
        with locked(font, font.read_bytes(), original):
            verify(font, 'math')
            raw = marker.read_bytes()
            published = True
            try:
                record = json.loads(raw)
            except json.JSONDecodeError:
                # Earlier upgrade controls could die during a direct journal write.
                # Only an exact incomplete prefix for an unregistered, verified
                # test font in the older directory format is disposable.
                before = inventory()
                check(not folder.name.startswith(PREFIX+'v2-') and not fonts(FACE)
                      and journal(font, before, []).startswith(raw), 'invalid registration journal')
                published = False
                record = dict(file=str(font), sha256=PINS['math'], before=before, names=[])
            check(record['file'] == str(font) and record['sha256'] == PINS['math'], 'registration record')
            if published and fonts(FACE):
                check(g.RemoveFontResourceExW(str(font), 0, None), 'unconfirmed removal')
            check(not fonts(FACE) and inventory() == record['before'], 'Windows state changed')
            check(set(record['names']) <= names, 'registration inputs')
            names = set(record['names'])

    return names


def cleanup(folder):
    names = reconcile(folder)
    font, marker = folder/'math.ttf', folder/'registration.json'
    # Only an atomically published registration authorizes GDI removal.
    # Validate the entire scratch inventory before deleting any part of it.
    allowed = {'math.ttf', 'registration.tmp', 'registration.json', 'ready',
               *(key+'.docx' for key in names), *(key+'.pdf' for key in names)}
    if not folder.name.startswith(PREFIX+'v2-'):
        allowed.add('owner.json')
    files = list(folder.iterdir())
    for path in files:
        check(path.name in allowed and path.resolve() == path and path.is_file()
              and path.stat().st_nlink == 1, 'unexpected scratch file')
    for path in files:
        if path != marker and path != font:
            path.unlink()
    marker.unlink(missing_ok=True)
    font.unlink(missing_ok=True)
    folder.rmdir()


def legacy_interruption():
    # Reproduce all earlier pre-publication states in private session folders.
    root = local()/'Temp'
    for entry, partial in [(None, None), ('owner.json', b''), ('owner.json', b'{"fold'),
                           ('math.ttf', b'\x00'), ('symbols.docx', b'PK'), ('registration.tmp', b'{')]:
        folder = Path(tempfile.mkdtemp(dir=root, prefix=PREFIX))
        if entry:
            (folder/entry).write_bytes(partial)
    os._exit(80)


def protected_copy(stack, folder, key, encoded):
    path = folder/('math.ttf' if key == 'math' else key+'.docx')
    data = base64.b64decode(encoded, validate=True)
    owned = {}
    write_owned(path, data, owned)
    stack.enter_context(locked(path, data, owned[path]))
    verify(path, key)
    return path


def check_locked(font):
    try:
        handle = win32file.CreateFile(str(font), 0x40000000, 7, None, 3, 0, None)
    except win32api.error as error:
        check(error.winerror == 32, 'expected write sharing violation')
    else:
        handle.Close()
        raise RuntimeError('upgrade font writable')


def upgrade(data, with_owner, interrupt=False):
    reject_collisions()
    folder = Path(tempfile.mkdtemp(dir=local()/'Temp', prefix=PREFIX))
    before = inventory()
    try:
        if with_owner:
            (folder/'owner.json').write_text(json.dumps(dict(folder=str(folder), math=PINS['math'], names=[])))
        with ExitStack() as stack:
            font = protected_copy(stack, folder, 'math', data)
            check_locked(font)
            publish(folder, before, [], 81 if interrupt else None)
            stack.callback(reconcile, folder)
            check(not fonts(FACE) and g.AddFontResourceExW(str(font), 0, None) == 1, 'upgrade registration')
            check(fonts(FACE), 'upgrade enumeration')
            check_locked(font)
            # This checked registration provides the real same-name collision.
            active = set(folder.parent.glob(PREFIX+'*'))
            try:
                upgrade(data, with_owner, interrupt=True)
            except InstalledFace:
                check(set(folder.parent.glob(PREFIX+'*')) == active and fonts(FACE), 'collision changed state')
            else:
                raise RuntimeError('missing upgrade collision refusal')
            check(child(folder, 'release', [], None, 30) == 0, 'upgrade recovery')
            check(not fonts(FACE) and inventory() == before, 'upgrade removal')
            check_locked(font)
        check(child(local(), 'controller', {}, None, 30) == 0, 'upgrade retry')
        check(not folder.exists() and not fonts(FACE) and inventory() == before, 'upgrade cleanup')
    finally:
        if folder.exists():
            cleanup(folder)


def session(packet, test):
    root = local()/'Temp'
    check(root.resolve() == root and root.is_dir(), 'local scratch')
    for prior in root.glob(PREFIX+'*'):
        if owned_folder(prior):
            cleanup(prior)
    if test == 'restart':
        check(not any(owned_folder(p) for p in root.glob(PREFIX+'*')), 'stale probe directory')
        return {}
    before = inventory()
    reject_collisions()
    folder = root/(PREFIX+'v2-'+uuid.uuid4().hex)
    folder.mkdir(mode=0o700)
    if test == 'created':
        os._exit(78)
    names = [key for key in packet if key != 'math']
    try:
        if test == 'first-write':
            with (folder/'math.ttf').open('xb') as stream:
                stream.write(b'\x00')
                stream.flush()
                os.fsync(stream.fileno())
                os._exit(79)
        with ExitStack() as stack:
            for key, encoded in packet.items():
                check(key in PINS, 'unexpected input')
                protected_copy(stack, folder, key, encoded)
            publish(folder, before, names, 77 if test == 'partial' else None)
            stack.callback(reconcile, folder)
            result = child(folder, 'register', names, test, 340 if not test else 120)
            if test == 'interrupt':
                check(result == 76 and (folder/'equations-reference.pdf').stat().st_size > 0, 'restart export')
                os._exit(74)
            check(result == {'crash': 71, 'hang': 72, 'removal': 73, None: 0}[test], 'Word supervisor exit '+str(result))
            if test:
                return {}
            return {key: base64.b64encode((folder/(key+'.pdf')).read_bytes()).decode() for key in names}
    finally:
        cleanup(folder)
        check(inventory() == before, 'Windows inventory')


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
    if sys.argv[1:] == ['contend']:
        lock = win32event.CreateMutex(None, False, MUTEX)
        try:
            sys.exit(75 if win32api.GetLastError() == 183 else 1)
        finally:
            lock.Close()
    if sys.argv[1:] == ['controller']:
        packet, test = json.load(sys.stdin)
        if test == 'upgrade-draft':
            upgrade(packet['math'], True, interrupt=True)
            raise RuntimeError('missed interrupted upgrade')
        if test == 'legacy':
            legacy_interruption()
        if not packet:
            session({}, 'restart')
            return
        session(packet, test)
        raise RuntimeError('missing controller interruption')
    if sys.argv[1:]:
        name, keys, fault = json.load(sys.stdin)
        folder = Path(name)
        check(folder.parent == local()/'Temp' and owned_folder(folder)
              and folder.resolve() == folder and all(key in PINS and key != 'math' for key in keys), 'worker input')
        if sys.argv[1] == 'release':
            reconcile(folder)
            return
        if sys.argv[1] == 'register':
            try:
                sys.exit(register(folder, keys, fault))
            except RemovalError:
                if fault == 'removal':
                    sys.exit(73)
                raise
        render(folder, keys, fault)
        return
    mutex = win32event.CreateMutex(None, False, MUTEX)
    try:
        check(win32api.GetLastError() != 183, 'another Word proof is active')
        packet = json.load(sys.stdin)
        check(set(packet) == set(PINS), 'incomplete Word cases')
        initial = existing_windows()
        session({}, 'restart')
        reject_collisions()
        before = inventory()
        previous = set((local()/'Temp').glob(PREFIX+'*'))
        check(child(local(), 'contend', [], None, 15) == 75, 'mutex contention')
        print('recovered contention', file=sys.stderr)
        check(child(local(), 'controller', {}, 'legacy', 30) == 80, 'legacy interruption')
        abandoned = set((local()/'Temp').glob(PREFIX+'*')) - previous
        check(len(abandoned) == 6, 'legacy control folders')
        check(child(local(), 'controller', {}, None, 30) == 0, 'legacy controller restart')
        check(previous == set((local()/'Temp').glob(PREFIX+'*')) and inventory() == before, 'legacy cleanup')
        print('recovered legacy', file=sys.stderr)
        check(child(local(), 'controller', {'math': packet['math']}, 'upgrade-draft', 30) == 81,
              'upgrade publication interruption')
        upgrade_dir, = set((local()/'Temp').glob(PREFIX+'*')) - previous
        check((upgrade_dir/'registration.tmp').read_bytes() == b'{' and
              not (upgrade_dir/'registration.json').exists(), 'premature publication')
        check(child(local(), 'controller', {}, None, 30) == 0 and not upgrade_dir.exists()
              and before == inventory(), 'upgrade draft recovery')
        print('recovered upgrade-draft', file=sys.stderr)
        for with_owner in (False, True):
            upgrade(packet['math'], with_owner)
        reject_collisions()
        print('recovered collision', file=sys.stderr)
        print('recovered upgrade', file=sys.stderr)
        probe = {key: packet[key] for key in ('math', 'equations-reference')}
        check(child(local(), 'controller', probe, 'interrupt', 150) == 74, 'controller interruption')
        artifact, = (local()/'Temp').glob(PREFIX+'*/equations-reference.pdf')
        check(fonts(FACE), 'interrupted registration missing')
        with locked(artifact, artifact.read_bytes(), artifact.stat()):
            try:
                session({}, 'restart')
            except PermissionError as error:
                check(error.winerror == 32, 'expected sharing violation')
            else:
                raise RuntimeError('missed locked export')
            check(not fonts(FACE) and inventory() == before and artifact.exists(), 'locked export removal')
        print('recovered sharing', file=sys.stderr)
        check(child(local(), 'controller', {}, None, 30) == 0, 'fresh controller recovery')
        check(previous == set((local()/'Temp').glob(PREFIX+'*')) and before == inventory(), 'restart cleanup')
        print('recovered restart', file=sys.stderr)
        for fault, code in [('created', 78), ('first-write', 79), ('partial', 77)]:
            check(child(local(), 'controller', {'math': packet['math']}, fault, 30) == code, fault+' interruption')
            abandoned, = set((local()/'Temp').glob(PREFIX+'*')) - previous
            if fault == 'created':
                check(not list(abandoned.iterdir()), 'expected empty folder')
            elif fault == 'first-write':
                check((abandoned/'math.ttf').read_bytes() == b'\x00', 'expected interrupted font write')
            else:
                check((abandoned/'registration.tmp').read_bytes() == b'{', 'missing incomplete journal')
            check(child(local(), 'controller', {}, None, 30) == 0, fault+' recovery')
            check(previous == set((local()/'Temp').glob(PREFIX+'*')) and before == inventory(), fault+' cleanup')
            print('recovered ' + fault, file=sys.stderr)
        for fault in ('crash', 'removal', 'hang'):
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
