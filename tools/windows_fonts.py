"""Check Bismuth bitmap strikes and Molybdenum window controls through Windows GDI from WSL."""
import argparse
import base64
import hashlib
import json
import os
import signal
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "families/bismuth/source"))
from bdflib import parse_bdf
from cp437 import CP437

CELLS = ((4, 6), (6, 8), (8, 8), (16, 8), (5, 12), (7, 12), (8, 12), (16, 12), (12, 16), (10, 18))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source(root, relative):
    path = root
    for part in Path(relative).parts:
        path /= part
        require(not path.is_symlink(), f"linked input {path}")
    require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size < 2**22, f"unsafe input {path}")
    return path


def inputs(root):
    manifest = json.loads(source(root, "system/manifest.json").read_bytes())
    record, = [r for r in manifest["fonts"] if r["file"] == "Bismuth.fon"]
    font = source(root, "system/Bismuth.fon").read_bytes()
    require(hashlib.sha256(font).hexdigest() == record["sha256"] and len(font) == record["bytes"],
            "Bismuth.fon integrity failure")
    expected = {}
    for face in record["faces"]:
        cell = tuple(face["cell"])
        require(face["family"] == "Bismuth" and face["encoding"] == "cp437" and face["charset"] == 255
                and cell in CELLS and cell not in expected, "unexpected manifest strike")
        width, height = cell
        path = source(root, f"families/bismuth/fonts/bdf/Bismuth-{width}x{height}.bdf")
        before = path.read_bytes()
        props, glyphs = parse_bdf(before.decode("latin-1").splitlines())
        box = (width, height, 0, face["descent"])
        require(props["FBB"] == box and props["FONT_ASCENT"] == face["ascent"] and
                props["FONT_DESCENT"] == -face["descent"] and path.read_bytes() == before, f"invalid BDF {path}")
        bits = bytearray()
        for cp in CP437:
            glyph = glyphs[cp]
            require(glyph.dw == width and glyph.bbx == box and len(glyph.rows) == height, f"bad cell {path}")
            for row in glyph.rows:
                bits.extend(row)
        expected[cell] = bytes(bits)
    require(set(expected) == set(CELLS), "missing strike")
    return font, expected


def compare(renderer, cell, expected, actual):
    w, h = cell
    require(len(actual) == len(expected), f"{renderer} {w}x{h}: wrong dimensions")
    for code in range(256):
        span = slice(code * w * h, (code + 1) * w * h)
        count = sum(a != b for a, b in zip(expected[span], actual[span]))
        require(not count, f"{renderer} {w}x{h} byte {code}: {count} pixel difference(s)")


def windows(font, control=None):
    python = shutil.which("python.exe")
    translate = shutil.which("wslpath")
    require(python and translate, "WSL and Windows Python required")
    helper = source(ROOT, "tools/windows_raster.py")
    path = subprocess.check_output([translate, "-w", str(helper)], text=True).strip()
    packet = dict(font=base64.b64encode(font).decode(), cells=CELLS, codes=CP437, crash=control == "crash", hang=control == "hang",
                  stall=control == "stall", sharing=control == "sharing")
    # The native supervisor owns the registration and bounds its renderer.
    return invoke([python, "-I", "-B", path], json.dumps(packet).encode())


def invoke(argv, payload):
    # Allow the native job watchdog and independent final snapshot to finish first.
    signals = {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, signals)
    try:
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, start_new_session=True)
        try:
            output, _ = proc.communicate(payload, timeout=240)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait(timeout=5)
            raise
    finally:
        # Deliver an operator interrupt only after the cleanup owner has finished.
        signal.pthread_sigmask(signal.SIG_SETMASK, previous)
    require(proc.returncode == 0, "Windows proof failed")
    return json.loads(output)


def stable(root, relative):
    path = source(root, relative)
    before = path.lstat()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        opened = os.fstat(stream.fileno())
        require(os.path.samestat(before, opened) and opened.st_nlink == 1, "replaced input")
        data = stream.read(2**22)
    after = source(root, relative).lstat()
    require(os.path.samestat(before, after) and before.st_ctime_ns == after.st_ctime_ns
            and 0 < len(data) == before.st_size, "unstable input")
    return data


def symbol_inputs(root):
    name = "Molybdenum-Regular.ttf"
    manifest = json.loads(stable(root, "system/manifest.json"))
    record, = [r for r in manifest["fonts"] if r["file"] == name]
    font = stable(root, "system/" + name)
    require(record["slug"] == "molybdenum" and len(font) == record["bytes"]
            and hashlib.sha256(font).hexdigest() == record["sha256"]
            and font == stable(root, "families/molybdenum/fonts/ttf/" + name), "Molybdenum integrity failure")
    return font


def check_join(layers, keys, size):
    points = set()
    for key in keys:
        require(not points.intersection(layers[key]), f"{keys} overlap")
        points.update(layers[key])
    for y in range(size):
        xs = [x for x, row in points if row == y]
        require(xs and len(xs) == max(xs) - min(xs) + 1, f"{keys} gap")
        if keys == "efcdg":
            require(len(xs) == size, "check box edge")


def check_ridges(light, shadow, size):
    # Each of three diagonal highlights has two parallel rows of shadow.
    def diagonals(points):
        return {x + y for x, y in points}

    starts = diagonals(light)
    require(len(starts) == 3 and diagonals(shadow) == {d + step for d in starts for step in (1, 2)},
            "missing grip ridge")
    for points in (light, shadow):
        for d in diagonals(points):
            require(size - 1 <= d < 2 * size - 1 and
                    all((x, d - x) in points for x in range(d - size + 1, size)), "broken grip ridge")


def check_observations(result, label):
    require(isinstance(result, dict), "invalid observations")
    for key, chars in (("slots", "0123456789Wabcdefghijklmnopqrstuvwxy"), ("captions", "012rs")):
        outcomes = result.get(key)
        require(isinstance(outcomes, dict) and set(outcomes) == set(chars), f"{label} px incomplete {key}")
        for ch, passed in outcomes.items():
            require(passed is True, f"{label} px {key} mismatch at {ch}")
    require(result.get("space") is True and result.get("grips") is True, "space or grip failure")


def check_symbols(report):
    require(isinstance(report, dict) and set(report) == {"13", "16"}, "missing sizes")
    for label, result in report.items():
        check_observations(result, label)
        size = int(label)
        raw = result["layers"]
        require(isinstance(raw, dict) and set(raw) == set("bcdefgijklmnopxy"), "missing layers")
        layers = {}
        for ch, pairs in raw.items():
            require(isinstance(pairs, list) and 0 < len(pairs) <= size**2 and
                    all(isinstance(p, list) and len(p) == 2 and
                        all(type(i) is int and 0 <= i < size for i in p) for p in pairs), "invalid coordinates")
            layers[ch] = set(map(tuple, pairs))
            require(len(layers[ch]) == len(pairs), "duplicate pixel")
        check_join(layers, "efcdg", size)
        check_join(layers, "jklmn", size)
        for face, mark in ("gb", "ni"):
            require(layers[mark] < layers[face], "mark outside face")
        for top, bottom in ("ef", "cd", "jk", "lm"):
            require(min(x + y for x, y in layers[top]) < min(x + y for x, y in layers[bottom]), "reversed edges")
        check_ridges(layers["o"], layers["p"], size)
        check_ridges(*({(size - 1 - x, y) for x, y in layers[key]} for key in "xy"), size)
        for light, shadow in ("op", "xy"):
            require(layers[light].isdisjoint(layers[shadow]) and
                    min(y for _, y in layers[light]) < min(y for _, y in layers[shadow]), "grip shading")


def molybdenum(control):
    require(control in (None, "shift", "hang", "competitor", "missing"), "invalid symbol control")
    python = shutil.which("python.exe")
    translate = shutil.which("wslpath")
    require(python and translate, "WSL and Windows Python required")
    font = symbol_inputs(ROOT)
    helper = source(ROOT, "tools/windows_raster.py")
    path = subprocess.check_output([translate, "-w", str(helper)], text=True).strip()
    payload = json.dumps(dict(font=base64.b64encode(font).decode(), control=control)).encode()
    result = invoke([python, "-I", "-B", path, "molybdenum"], payload)
    require(symbol_inputs(ROOT) == font, "changed Molybdenum input")
    check_symbols(result)
    print("36 slots at 13 and 16 px within one pixel, space blank, assembled controls and RTL grips verified")
    print("DrawFrameControl unchanged between selections, explicit GDI captions distinct")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["bismuth", "molybdenum"])
    parser.add_argument("--control", choices=["GDI", "console", "crash", "hang", "stall", "sharing", "shift", "competitor", "missing"])
    args = parser.parse_args(argv)
    try:
        if args.action == "molybdenum":
            return molybdenum(args.control)
        require(args.control not in ("shift", "competitor", "missing"), "invalid bitmap control")
        font, strikes = inputs(ROOT)
        report = windows(font, args.control)
        require(report["restored"] is True, "Windows state not restored")
        require(inputs(ROOT) == (font, strikes), "inputs changed during Windows proof")
        for renderer in ("GDI", "console"):
            if renderer == "console" and "console_error" in report:
                raise ValueError(f"console: {report['console_error']}")
            for cell, expected in strikes.items():
                if renderer == args.control and cell == (8, 12):
                    expected = bytearray(expected)
                    expected[65 * 8 * 12] ^= 1
                raw = base64.b64decode(report[renderer][f"{cell[0]}x{cell[1]}"], validate=True)
                compare(renderer, cell, expected, raw)
            print(f"{renderer}: 10 strikes, 2560 cells, zero differing pixels")
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(f"{args.action}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
