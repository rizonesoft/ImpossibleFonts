"""Compare real Windows Bismuth rasters with the open BDF strikes from WSL."""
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["bismuth"])
    parser.add_argument("--control", choices=["GDI", "console", "crash", "hang", "stall", "sharing"])
    args = parser.parse_args(argv)
    try:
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
        print(f"bismuth: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
