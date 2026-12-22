"""Check Bismuth bitmap strikes and Molybdenum window controls through Windows GDI from WSL."""
import argparse
import base64
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "families/bismuth/source"), str(ROOT / "tools")]
from bdflib import parse_bdf
from cp437 import CP437
import windows_host

CELLS = ((4, 6), (6, 8), (8, 8), (16, 8), (5, 12), (7, 12), (8, 12), (16, 12), (12, 16), (10, 18))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source(root, relative, limit=2**22):
    path = root
    for part in Path(relative).parts:
        path /= part
        require(not path.is_symlink(), f"linked input {path}")
    require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size < limit, f"unsafe input {path}")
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
    python = windows_host.python()
    translate = shutil.which("wslpath")
    require(python and translate, "WSL and Windows Python required")
    helper = source(ROOT, "tools/windows_raster.py")
    path = support([translate, "-w", str(helper)], text=True).strip()
    packet = {"font": base64.b64encode(font).decode(), "cells": CELLS, "codes": CP437, "crash": control == "crash", "hang": control == "hang",
                  "stall": control == "stall", "sharing": control == "sharing"}
    # The native supervisor owns the registration and bounds its renderer.
    return invoke([python, "-I", "-B", path], json.dumps(packet).encode())


def support(argv, *, cwd=None, text=False):
    output = run_group(argv, b"", 30, cwd)
    return output.decode() if text else output


def invoke(argv, payload):
    return json.loads(run_group(argv, payload, 240))


def run_group(argv, payload, timeout, cwd=None):
    # Allow the native job watchdog and independent final snapshot to finish first.
    signals = {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, signals)
    try:
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, start_new_session=True, cwd=cwd)
        try:
            output, _ = proc.communicate(payload, timeout=timeout)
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
    return output


def stable(root, relative, limit=2**22):
    path = source(root, relative, limit)
    before = path.lstat()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        opened = os.fstat(stream.fileno())
        require(os.path.samestat(before, opened) and opened.st_nlink == 1, "replaced input")
        data = stream.read(limit)
    after = source(root, relative, limit).lstat()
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
    python = windows_host.python()
    translate = shutil.which("wslpath")
    require(python and translate, "WSL and Windows Python required")
    font = symbol_inputs(ROOT)
    helper = source(ROOT, "tools/windows_raster.py")
    path = support([translate, "-w", str(helper)], text=True).strip()
    payload = json.dumps({"font": base64.b64encode(font).decode(), "control": control}).encode()
    result = invoke([python, "-I", "-B", path, "molybdenum"], payload)
    require(symbol_inputs(ROOT) == font, "changed Molybdenum input")
    check_symbols(result)
    print("36 slots at 13 and 16 px within one pixel, space blank, assembled controls and RTL grips verified")
    print("DrawFrameControl unchanged between selections, explicit GDI captions distinct")
    return 0


def targets(manifest, data):
    import re
    rows = {}
    lines = [line for line in data.decode("utf-8-sig").splitlines() if line and not line.startswith(";")]
    require(lines[:2] == ["Windows Registry Editor Version 5.00",
            r"[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]"],
            "registry header or key missing")
    for line in lines[2:]:
        match = re.fullmatch(r'"([^"]+)"="([^"]+)"', line)
        require(match and match[1] not in rows, "invalid or duplicate substitution")
        rows[match[1]] = match[2]
    require(rows == manifest["substitutes"], "incomplete substitutions")


def originals(names):
    require({"Arial", "Segoe UI", "Courier New", "Times New Roman"} <= set(names), "missing original")


def match_face(expected, actual):
    require(expected == actual, f"wrong face {actual}, expected {expected}")


def diagnostic(raw, index, folder, number):
    """Give an isolated test face extra line space while preserving every glyph."""
    from io import BytesIO

    from fontTools.ttLib import TTFont
    name = f"PackReference{number}"
    path = folder / f"{name}.ttf"
    with TTFont(BytesIO(raw), fontNumber=index, recalcTimestamp=False, recalcBBoxes=False) as font:
        for row in font["name"].names:
            if row.nameID in (1, 3, 4, 6, 16, 21):
                row.string = name.encode(row.getEncoding())
        metrics = font["OS/2"]
        metrics.usWinAscent = metrics.usWinDescent = font["head"].unitsPerEm * 2
        font.save(path)
        with TTFont(path) as proof:
            for tag in font.reader.keys() - {"OS/2", "head", "name"}:
                require(proof.reader[tag] == font.reader[tag], f"reference changed {tag}")
    return [name, hashlib.sha256(path.read_bytes()).hexdigest()]


def script_letters(tt):
    """The glyph of every Greek and Cyrillic letter, with the forms that a language selects."""
    import unicodedata
    names = {name for cp, name in (tt.getBestCmap() or {}).items()
             if unicodedata.name(chr(cp), "").startswith(("GREEK ", "COPTIC ", "CYRILLIC "))
             and unicodedata.category(chr(cp)).startswith("L")}
    if "GSUB" in tt and tt["GSUB"].table.FeatureList:
        table = tt["GSUB"].table
        lookups = {i for r in table.FeatureList.FeatureRecord if r.FeatureTag == "locl" for i in r.Feature.LookupListIndex}
        for i in lookups:
            for part in table.LookupList.Lookup[i].SubTable:
                part = getattr(part, "ExtSubTable", part)
                if part.LookupType == 1:
                    names |= {form for letter, form in part.mapping.items() if letter in names}
    return sorted(map(tt.getGlyphID, names))


def samples(raw, face):
    from io import BytesIO

    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    with TTFont(BytesIO(raw), fontNumber=face["index"]) as tt:
        os2 = tt["OS/2"]
        font = hb.Font(hb.Face(raw, face["index"]))
        cmap = tt.getBestCmap() or tt["cmap"].getcmap(3, 0).cmap
        over = []
        line = []
        for cp, name in cmap.items():
            gid = tt.getGlyphID(name)
            ext = font.get_glyph_extents(gid)
            if not ext or not ext.width or not ext.height:
                continue
            if len(line) < 8 and 33 <= cp <= 65535 and font.get_glyph_h_advance(gid) > 0:
                line.append([cp, gid])
            if ext.y_bearing > os2.usWinAscent or ext.y_bearing + ext.height < -os2.usWinDescent:
                over.append([cp, gid])
        if all(ord(ch) in cmap for ch in "Hamburg"):
            line = [[ord(ch), tt.getGlyphID(cmap[ord(ch)])] for ch in "Hamburg"]
        require(line, "missing line")
        return {"line": line, "over": over, "scripts": script_letters(tt), "space": tt.getGlyphID(cmap[32]) if 32 in cmap else None}


def reviewed_clips(root):
    path = "docs/reviews/02-fonts/windows/clipped.json"
    data = stable(root, path)
    require(data == support(["git", "show", "HEAD:" + path], cwd=root), "clipping drift")
    return json.loads(data)


def inventory_paths(folder, expected):
    actual = set()
    for directory, children, files in os.walk(folder, onerror=lambda e: require(False, str(e))):
        for name in children + files:
            path = Path(directory) / name
            require(not path.is_symlink() and
                    (path.is_dir() if name in children else path.is_file() and path.stat().st_nlink == 1),
                    "linked input or unexpected file type")
            actual.add(path.relative_to(folder).as_posix())
    require(actual == expected, "unsafe input or missing system path")


def pack_inputs(root, probes=None, folder=None):
    def committed(path):
        return support(["git", "show", "HEAD:" + path], cwd=root)

    data = stable(root, "system/manifest.json")
    require(data == committed("system/manifest.json"), "manifest drift")
    manifest = json.loads(data)
    reg = stable(root, "substitution/impossible-os-font-substitutes.reg")
    require(reg == stable(root, "system/impossible-os-font-substitutes.reg") ==
            committed("system/impossible-os-font-substitutes.reg"), "registry drift")
    targets(manifest, reg)
    entries = support(["git", "ls-tree", "-rtz", "--name-only", "HEAD:system"], cwd=root)
    inventory_paths(root / "system", set(entries.decode().rstrip("\0").split("\0")))
    if folder:
        host = support(["wslpath", "-w", str(folder)], text=True).strip()
    seen = set()
    for record in manifest["fonts"]:
        name = record["file"]
        require(name not in seen and Path(name).name == name and 0 < record["bytes"] < 2**26, "invalid file")
        seen.add(name)
        raw = stable(root, "system/" + name, limit=record["bytes"] + 1)
        require(len(raw) == record["bytes"] and hashlib.sha256(raw).hexdigest() == record["sha256"],
                f"changed {name}")
        if probes is not None:
            for face in record["faces"]:
                if "cell" not in face:
                    sample = samples(raw, face)
                    if sample["over"]:
                        sample["reference"] = diagnostic(raw, face["index"], folder, len(probes)) + [host]
                    probes[f"{name}#{face['index']}"] = sample
    return manifest


def verify_clipping(report, expected):
    actual = {key: [f"U+{cp:04X}" for cp in values] for key, values in report.items()}
    for key in sorted(actual.keys() | expected.keys()):
        require(actual.get(key) == expected.get(key), f"clipping changed for {key}")


def pack_check(control):
    require(control in (None, "missing", "crash", "hang", "stall", "sharing", "competitor", "supervisor", "copy", "journal", "link", "early", "late", "blank-gdi", "blank-directwrite"), "invalid pack control")
    python = windows_host.python()
    require(python, "Windows Python required")
    baseline = reviewed_clips(ROOT)
    probes = {}
    path = support(["wslpath", "-w", str(source(ROOT, "tools/windows_raster.py"))], text=True).strip()
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        blank = control and control.startswith("blank-")
        manifest = pack_inputs(ROOT, probes if blank or not control else None, Path(tmp))
        if blank:
            next(probe for probe in probes.values() if probe["scripts"] and probe["space"])["blank"] = control.removeprefix("blank-")
        packet = {"manifest": manifest, "control": control, "samples": probes}
        report = invoke([python, "-I", "-B", path, "pack"], json.dumps(packet).encode())
    require(manifest == pack_inputs(ROOT), "pack drift")
    originals(report["originals"])
    require(report["restored"] and not control, "incomplete proof")
    expected = [[r["file"], s["index"]] for r in manifest["fonts"] for s in r["faces"] if "cell" not in s]
    for engine in ("gdi", "directwrite"):
        match_face(expected, report[engine])
    for original, target in manifest["substitutes"].items():
        if target == "Bismuth":
            expected_face = ["Bismuth.fon", [8, 12]]
        else:
            options = [(abs(f["weight"] - 400), r["file"], f["index"]) for r in manifest["fonts"]
                       for f in r["faces"] if f.get("gdi_family") == target and not f["italic"]]
            expected_face = list(min(options)[1:])
        match_face(expected_face, report["targets"][original])
    _, strikes = inputs(ROOT)
    for (width, height), data in strikes.items():
        actual = base64.b64decode(report["bitmap"][f"{width}x{height}"], validate=True)
        compare("GDI", (width, height), data, actual)
    require(baseline == reviewed_clips(ROOT), "clipping changed during proof")
    verify_clipping(report["clipped"], baseline)
    print(f'{len(report["targets"])} targets, {len(strikes)} strikes, {sum(map(len, report["clipped"].values()))} GDI clips')
    print(f'{len(expected)} outlines, {len(report["originals"])} original names, Windows state restored')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["bismuth", "molybdenum", "check"])
    parser.add_argument("--control", choices=["GDI", "console", "crash", "hang", "stall", "sharing", "shift", "competitor", "missing", "supervisor", "copy", "journal", "link", "early", "late", "blank-gdi", "blank-directwrite"])
    args = parser.parse_args(argv)
    try:
        if args.action == "check":
            return pack_check(args.control)
        if args.action == "molybdenum":
            return molybdenum(args.control)
        require(args.control in (None, "GDI", "console", "hang", "crash", "stall", "sharing"), "invalid bitmap control")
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
