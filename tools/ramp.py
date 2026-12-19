"""Render the OS menu with the installed Selenium UI faces and the pinned Selawik originals."""
import argparse
import csv
import ctypes
import fcntl
import hashlib
import io
import json
import os
import stat
from pathlib import Path
import sys
import tempfile

import freetype as ft
import uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
# Impossible OS 44d8c16eb89953edea16d23c7c881e3314f305b2, resources/fonts.
REFERENCES = {
    "Regular": ("selawk.ttf", "e9d98518d8ac2817782a9a382430463a2e0793ea68350b695bb727d9a830ee1c"),
    "Semibold": ("selawksb.ttf", "0a9e9d0549a10f24bef9b3a29e06fe6e0b5c21e7a784c503b048a307841a7783"),
    "Bold": ("selawkb.ttf", "f0db5e174a90e0956ad7d2844bdca1d5e6da92ec65b2c04e57ba9b180668c904"),
}
# src/desktop/desktop.c, sm_left_items, sm_right_items and the search field.
LABELS = ("About", "All Programs", "Terminal", "Computer", "Documents", "Pictures",
          "Music", "Downloads", "Control Panel", "Help", "Search programs and files")
# include/desktop/theme_tokens.h, THEME_TYPE_* size, line height and weight.
ROLES = {
    "Caption": (12, 16, "Regular"), "Body": (14, 20, "Regular"),
    "Body Strong": (14, 20, "Semibold"), "Body Large": (18, 24, "Regular"),
    "Subtitle": (20, 28, "Semibold"), "Title": (28, 36, "Semibold"),
    "Title Large": (40, 52, "Semibold"), "Display": (68, 92, "Semibold"),
}
SIZES = sorted(set(range(9, 17)) | {size for size, _, _ in ROLES.values()})
FLAGS = ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_BITMAP | ft.FT_LOAD_TARGET_NORMAL | ft.FT_LOAD_NO_AUTOHINT


def runtime():
    version = ctypes.c_uint()
    err = ft.FT_Property_Get(ft.get_handle(), b"truetype", b"interpreter-version", ctypes.byref(version))
    if err or (ft.version(), hb.version_string(), version.value) != ((2, 13, 2), "15.0.0", 40):
        raise ValueError("requires FreeType 2.13.2, interpreter 40 and HarfBuzz 15.0.0")


def real_directory(path):
    """Walk trusted, stable ancestors in order, including before any .. component."""
    path = path.absolute()
    return all(stat.S_ISDIR(part.lstat().st_mode) for part in (*reversed(path.parents), path))


def font_bytes(path, digest=None):
    """Pin each directory and read one bounded snapshot from a regular file."""
    path = path.absolute()
    error = f"{path}: expected a stable regular font file"

    def identity(info):
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(error)
        return info.st_dev, info.st_ino, info.st_size, info.st_ctime_ns, info.st_mtime_ns

    try:
        if not real_directory(path.parent):
            raise ValueError(error)
        seen = identity(path.lstat())
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        directory = os.open(path.anchor, flags)
        try:
            for part in path.parts[1:-1]:
                child = os.open(part, flags, dir_fd=directory)
                os.close(directory)
                directory = child
            fd = os.open(path.name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory)
        finally:
            os.close(directory)
        with os.fdopen(fd, "rb") as stream:
            if identity(os.fstat(fd)) != seen:
                raise ValueError(error)
            data = stream.read(seen[2] + 1)
            if len(data) != seen[2] or identity(os.fstat(fd)) != seen or identity(path.lstat()) != seen:
                raise ValueError(error)
    except OSError as exc:
        raise ValueError(error) from exc
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{path}: wrong reference")
    return data


class Face:
    def __init__(self, data):
        self.font = hb.Font(hb.Face(data))
        self.face = ft.Face(io.BytesIO(data))

    def draw(self, text, size, script="Latn", language="en"):
        self.font.scale = size * 64, size * 64
        self.face.set_pixel_sizes(0, size)
        buf = hb.Buffer()
        buf.add_str(text)
        buf.direction, buf.script, buf.language = "ltr", script, language
        hb.shape(self.font, buf)
        pen = 0
        images, positions = [], []
        for glyph, pos in zip(buf.glyph_infos, buf.glyph_positions):
            if not glyph.codepoint or pos.y_advance:
                raise ValueError(f"unsupported glyph in {text}")
            positions.append((glyph.codepoint, glyph.cluster, pos.x_advance, pos.y_advance,
                              pos.x_offset, pos.y_offset))
            self.face.load_glyph(glyph.codepoint, FLAGS)
            slot = self.face.glyph
            bitmap = slot.bitmap
            if bitmap.width:
                if bitmap.pixel_mode != ft.FT_PIXEL_MODE_GRAY:
                    raise ValueError("expected grayscale rendering")
                mask = Image.frombytes("L", (bitmap.width, bitmap.rows), bytes(bitmap.buffer),
                                       "raw", "L", bitmap.pitch)
                x = round((pen + pos.x_offset) / 64) + slot.bitmap_left
                y = -round(pos.y_offset / 64) - slot.bitmap_top
                images.append((x, y, mask))
            pen += pos.x_advance
        left = min(x for x, y, mask in images)
        top = min(y for x, y, mask in images)
        right = max(x + mask.width for x, y, mask in images)
        bottom = max(y + mask.height for x, y, mask in images)
        ink = Image.new("L", (right - left, bottom - top))
        for x, y, mask in images:
            ink.paste(255, (x - left, y - top), mask)
        a, b, c, d = ink.getbbox()
        signature = hashlib.sha256(json.dumps(positions).encode()).hexdigest()
        return (pen, left + a, top + b, left + c, top + d, signature), ink.crop((a, b, c, d))


def placement(face, size, line, top, bottom):
    baseline = round((line + size * (face.ascender + face.descender) / face.units_per_EM) / 2)
    return baseline, max(0, -baseline - top), max(0, baseline + bottom - line)


def stems(mask, char):
    """Count coverage in the straight part of each stem, including antialiasing."""
    y = mask.height // 4 if char in "Hu" else mask.height - 1
    samples = mask.crop((0, y, mask.width, y + 1)).tobytes()
    peaks = [i for i, alpha in enumerate(samples) if alpha >= 64]
    limits = [0] + [(a + b + 1) // 2 for a, b in zip(peaks, peaks[1:]) if b > a + 1] + [len(samples)]
    return [sum(samples[a:b]) for a, b in zip(limits, limits[1:])]


def fit_baseline(center, line, top, bottom):
    """Use a single baseline for the role, keeping the whole menu in its box."""
    if bottom - top > line:
        raise ValueError("ink cannot fit the line")
    return max(-top, min(center, line - bottom))


def sheet(style, faces, rows, boxes):
    pairs = []
    width = 0
    for size in SIZES:
        for label in ("HIlhimnu", *LABELS):
            pair = [face.draw(label, size) for face in faces]
            pairs.append((size, label, pair))
            for metrics, mask in pair:
                width = max(width, metrics[3], mask.width)
            if label not in LABELS:
                continue
            new, old = (entry[0] for entry in pair)
            rows.append((style, size, label, *new, *old, new[0] - old[0], new[4] - new[2] - old[4] + old[2]))
            for role, (px, line, weight) in ROLES.items():
                if (px, weight) == (size, style):
                    boxes.setdefault(role, []).append((label, new[2], new[4]))
    column = width + 40
    canvas = Image.new("L", (2 * column + 80, 64 + sum(16 + size for size, _, _ in pairs)), 255)
    draw = ImageDraw.Draw(canvas)
    annotation = ImageFont.load_default(size=15)
    for x, name in ((100, "Selenium UI"), (100 + column, "Selawik")):
        draw.text((x, 14), f"{name}   /   {style}", 0, font=annotation)
    y = 48
    for size, label, pair in pairs:
        if label not in LABELS:
            draw.rectangle((0, y, canvas.width, y + size + 15), 235)
            draw.text((12, y + 5), f"{size} px", 40, font=annotation)
        for j, (metrics, mask) in enumerate(pair):
            x = 100 + j * column + metrics[1]
            top = y + 8 + round(.75 * size) + metrics[2]
            if x < 80 + j * column or x + mask.width > 80 + (j + 1) * column or not (
                    y <= top and top + mask.height <= y + size + 16):
                raise ValueError(f"sheet overflow: {style} {size} {label}")
            canvas.paste(0, (x, top), mask)
        y += size + 16
    result = io.BytesIO()
    canvas.save(result, "PNG")
    return result.getvalue()


def table(rows):
    stream = io.StringIO()
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode()


def render(system, references):
    runtime()
    fields = ("advance64", "left", "top", "right", "bottom", "shape")
    rows = [("style", "px", "label", *fields, *("old_" + k for k in fields), "delta64", "delta_height")]
    roles = [("role", "label", "line", "baseline", "above", "below", "recommended")]
    coverage = [("style", "px", "glyph", "left", "middle", "right")]
    boxes = {}
    files = {}
    for style, (name, digest) in REFERENCES.items():
        current = Face(font_bytes(system / f"SeleniumUI-{style}.ttf"))
        original = Face(font_bytes(references / name, digest))
        files[style + ".png"] = sheet(style, (current, original), rows, boxes)
        for size in SIZES:
            for char in "Hhmnu":
                runs = stems(current.draw(char, size)[1], char)
                if len(runs) != (3 if char == "m" else 2):
                    raise ValueError(f"merged or missing stems: {style} {size} {char}")
                coverage.append((style, size, char, runs[0], runs[1] if char == "m" else "", runs[-1]))
        for role, (px, line, weight) in ROLES.items():
            if weight != style:
                continue
            bounds = boxes[role]
            top = min(a for _, a, b in bounds)
            bottom = max(b for _, a, b in bounds)
            center, _, _ = placement(current.face, px, line, top, bottom)
            fitted = fit_baseline(center, line, top, bottom)
            for label, a, b in bounds:
                roles.append((role, label, line, *placement(current.face, px, line, a, b), fitted))
    files["stems.csv"] = table(coverage)
    files["labels.csv"] = table(rows)
    files["roles.csv"] = table(roles)
    return files


def install_directory(source, destination, *, source_fd, destination_fd):
    """Publish the complete study atomically, even when another writer wins."""
    libc = ctypes.CDLL(None, use_errno=True)
    if not hasattr(libc, "renameat2"):
        raise OSError(f"{destination}: Linux renameat2 required")
    noreplace = 1
    if libc.renameat2(source_fd, os.fsencode(source), destination_fd, os.fsencode(destination), noreplace):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), destination)


def write_result(directory, name, data):
    if Path(name).name != name or name in ("", ".", ".."):
        raise ValueError("invalid study filename")
    fd = os.open(name, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=directory)
    with os.fdopen(fd, "w+b") as stream:
        count = stream.write(data)
        stream.seek(0)
        if count != len(data) or stream.read(len(data) + 1) != data:
            raise OSError(f"{name}: incomplete write")


def publish(destination, files):
    build = ROOT / "build"
    if destination.absolute().parent != build or destination.name == ".." or not real_directory(build):
        raise ValueError(f"{destination}: use a fresh directory directly under {build}")
    expected = build.lstat()
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent = os.open(build, flags)
    try:
        def check():
            if not os.path.samestat(expected, os.fstat(parent)) or not os.path.samestat(expected, build.lstat()):
                raise ValueError("study directory changed")

        check()
        # Keep temporary creation and cleanup relative to the same open parent.
        with tempfile.TemporaryDirectory(dir=f"/proc/self/fd/{parent}") as stage:
            check()
            temporary = os.open(Path(stage).name, flags, dir_fd=parent)
            try:
                os.mkdir("ramp", dir_fd=temporary)
                ready = os.open("ramp", flags, dir_fd=temporary)
                try:
                    for name, data in files.items():
                        write_result(ready, name, data)
                    check()
                    if not os.path.samestat(os.fstat(ready), os.stat("ramp", dir_fd=temporary, follow_symlinks=False)):
                        raise ValueError("staging directory changed")
                    install_directory("ramp", destination.name, source_fd=temporary, destination_fd=parent)
                    check()
                    if not os.path.samestat(os.fstat(ready), destination.lstat()):
                        raise ValueError("published directory changed")
                finally:
                    os.close(ready)
            finally:
                os.close(temporary)
    finally:
        os.close(parent)


GREEK = ("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ", "αβγδεζηθικλμνξοπρςστυφχψω",
         "ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ;΄΅·")
MENUS = ("Άνοιγμα", "Ρυθμίσεις", "Φάκελος", "Έξοδος", "Προβολή", "Μαΐου", "ΰ", "κόσμος")


def check_ink(line, baseline, top, bottom):
    if top + baseline < 0 or bottom + baseline > line:
        raise ValueError("clipped Greek ink")


def selenium_faces(system):
    # Pack publication takes an exclusive lock on this same directory.
    fd = os.open(system.parent, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_SH)
        return read_faces(system)
    finally:
        os.close(fd)


def read_faces(system):
    path = system / "manifest.json"
    snapshot = font_bytes(path)
    manifest = json.loads(snapshot)
    hashes = {}
    for entry in manifest["fonts"]:
        if entry["slug"] == "selenium-ui":
            name = entry["file"]
            if name in hashes or not entry["sha256"]:
                raise ValueError(f"{name}: invalid reference")
            hashes[name] = entry["sha256"]
    faces = {}
    for style in ("Light", "Semilight", "Regular", "Semibold", "Bold",
                               "LightItalic", "SemilightItalic", "Italic", "SemiboldItalic", "BoldItalic"):
        filename = f"SeleniumUI-{style}.ttf"
        if filename not in hashes:
            raise ValueError(f"{filename}: missing reference")
        faces[style] = Face(font_bytes(system / filename, hashes[filename]))
    if snapshot != font_bytes(path):
        raise ValueError(f"{path}: manifest changed during rendering")
    return faces


def greek(system):
    """Render every static master and the eight OS roles without a fallback face."""
    runtime()
    canvas = Image.new("L", (900, 10 * 151), 255)
    draw = ImageDraw.Draw(canvas)
    annotation = ImageFont.load_default(size=15)
    faces = selenium_faces(system)
    for i, (style, face) in enumerate(faces.items()):
        y = i * 151
        draw.rectangle((0, y, 899, y + 22), 231)
        draw.text((16, y + 2), style, 25, font=annotation)
        for j, label in enumerate(GREEK):
            (_, left, top, right, bottom, _), mask = face.draw(label, 33, "Grek", "el")
            check_ink(42, 31, top, bottom)
            if left < -16 or right > canvas.width - 16:
                raise ValueError("Greek proof too wide")
            canvas.paste(0, (16 + left, y + 55 + j * 42 + top), mask)
    rows = [("role", "label", "size", "line", "baseline", "top", "bottom", "shape")]
    lines = []
    for role, (size, line, style) in ROLES.items():
        face = faces[style]
        samples = [(s, *face.draw(s, size, "Grek", "el")) for s in MENUS]
        # Share the existing role baseline with the English menu.
        latin = [face.draw(s, size)[0] for s in LABELS]
        top, bottom = min(r[2] for r in latin), max(r[4] for r in latin)
        center, _, _ = placement(face.face, size, line, top, bottom)
        baseline = fit_baseline(center, line, top, bottom)
        x = 125
        for label, (advance, left, top, right, bottom, signature), mask in samples:
            check_ink(line, baseline, top, bottom)
            rows.append((role, label, size, line, baseline, top, bottom, signature))
            lines.append((role, x + left, baseline + top, mask))
            x += max(right, round(advance / 64)) + 14
    image = Image.new("L", (max(x + mask.width for _, x, _, mask in lines) + 16,
                            sum(line + 8 for _, line, _ in ROLES.values())), 255)
    draw = ImageDraw.Draw(image)
    y = 0
    for role, (size, line, _) in ROLES.items():
        draw.rectangle((0, y, image.width - 1, y + line - 1), 241)
        draw.text((6, y + line // 2), f"{role} {size}", 40, font=annotation, anchor="lm")
        for name, x, offset, mask in lines:
            if name == role:
                image.paste(0, (x, y + offset), mask)
        y += line + 8
    files = {"greek.csv": table(rows)}
    for name, sheet in (("alphabet", canvas), ("menu", image)):
        stream = io.BytesIO()
        sheet.save(stream, "PNG")
        files[name + ".png"] = stream.getvalue()
    return files


def cyrillic(system):
    """Render every regional form and both slopes at the English OS baselines."""
    runtime()
    samples = {
        "ru": "Открыть", "uk": "пʼять Її Ґґ", "be": "ўваход",
        "bg": "ДЛФ вгджзийклптфцшщюѝ", "sr": "бгдпт ЉЊЋЂ", "mk": "бгдптѓ ЌЅЏ",
    }
    faces = selenium_faces(system)
    rows = [("role", "style", "language", "label", "size", "line", "baseline", "top", "bottom", "shape")]
    sheets = {}
    annotation = ImageFont.load_default(size=14)
    for name, lines in (("roles", list(ROLES.items())), ("languages", [
            (style, (27, 40, style)) for style in ("Light", "Semilight", "Regular", "Semibold", "Bold")])):
        positions = []
        y = 0
        for role, (size, line, style) in lines:
            face = faces[style]
            latin = [face.draw(s, size)[0] for s in LABELS]
            top, bottom = min(r[2] for r in latin), max(r[4] for r in latin)
            center, _, _ = placement(face.face, size, line, top, bottom)
            baseline = fit_baseline(center, line, top, bottom)
            for actual in (style, "Italic" if style == "Regular" else style + "Italic"):
                x = 163
                for lang, text in samples.items():
                    result, mask = faces[actual].draw(text, size, "Cyrl", lang)
                    advance, left, top, right, bottom, signature = result
                    if top + baseline < 0 or bottom + baseline > line:
                        raise ValueError(f"clipped {role} {actual} {lang}: {top}, {bottom} at {baseline}")
                    if name == "roles":
                        rows.append((role, actual, lang, text, size, line, baseline, top, bottom, signature))
                    positions.append((f"{role} {size}" + (" i" if actual != style else ""),
                                      x + left, y, line, top + baseline, mask))
                    x += max(right, round(advance / 64)) + 18
                y += line + 5
        image = Image.new("L", (max(x + mask.width for _, x, *_, mask in positions) + 16, y), 255)
        draw = ImageDraw.Draw(image)
        for label, x, y, line, offset, mask in positions:
            if x < 180:
                draw.rectangle((0, y, image.width - 1, y + line - 1), 241)
                draw.text((6, y + line // 2), label, 40, font=annotation, anchor="lm")
            image.paste(0, (x, y + offset), mask)
        stream = io.BytesIO()
        image.save(stream, "PNG")
        sheets[name + ".png"] = stream.getvalue()
    return dict(sheets, **{"cyrillic.csv": table(rows)})


SOURCE_ITALIC = "39e3ab05ccd7cb94907c31005bb5bec1d5432f0b096a2b782976e217a540eb6c"
SILICON_ITALIC = "55ed2ee4641fd6eacf81f827a460c5847449ba48c5c21440a9df49e92e151206"


def regional(face, language):
    """Require the three cursive forms and their actual regional substitutions."""
    def ids(lang):
        buf = hb.Buffer()
        buf.add_str("дтп")
        buf.direction, buf.script, buf.language = "ltr", "Cyrl", lang
        hb.shape(face.font, buf)
        return [g.codepoint for g in buf.glyph_infos]

    default, local = ids("ru"), ids(language)
    different = [i for i, pair in enumerate(zip(default, local)) if pair[0] != pair[1]]
    expected = {"bg": [0], "sr": [0, 1, 2], "mk": [0, 1, 2]}.get(language, [])
    if (len(local) != 3 or not all(local) or len(set(local)) != 3 or different != expected
            or (language == "mk" and local != ids("sr"))):
        raise ValueError(f"wrong regional italic forms for {language}")
    return face.draw("дтп", 54, "Cyrl", language)[1]


def italic(system, source):
    """Render fitted Latin forms at OS baselines and compare localized Cyrillic."""
    runtime()
    faces = selenium_faces(system)
    annotation = ImageFont.load_default(size=14)
    rows = [("role", "style", "size", "line", "baseline", "top", "bottom", "shape")]
    samples = []
    for role, (size, line, style) in ROLES.items():
        upright = faces[style]
        latin = [upright.draw(s, size)[0] for s in LABELS]
        top, bottom = min(r[2] for r in latin), max(r[4] for r in latin)
        center, _, _ = placement(upright.face, size, line, top, bottom)
        baseline = fit_baseline(center, line, top, bottom)
        name = "Italic" if style == "Regular" else style + "Italic"
        result, mask = faces[name].draw("Verify new keys   off file fly   æ œ ę   xy wz   To Te Ty", size)
        _, left, top, _, bottom, signature = result
        if top + baseline < 0 or bottom + baseline > line:
            raise ValueError(f"clipped italic {role}")
        rows.append((role, name, size, line, baseline, top, bottom, signature))
        samples.append((role, line, left, baseline + top, mask))
    image = Image.new("L", (max(x + mask.width for _, _, x, _, mask in samples) + 150,
                            sum(line + 12 for _, line, *_ in samples)), 255)
    draw = ImageDraw.Draw(image)
    y = 6
    for label, line, left, dy, mask in samples:
        draw.text((8, y + line // 2), label, 56, font=annotation, anchor="lm")
        image.paste(0, (130 + left, y + dy), mask)
        y += line + 12
    stream = io.BytesIO()
    image.save(stream, "PNG")
    result = {"roles.png": stream.getvalue(), "italic.csv": table(rows)}
    font_bytes(ROOT / "families/selenium-ui/OFL.txt", "a17d01f054de7d13af45e0a2d5d8df2130c57891abf89e28c9b314e3593a167d")
    font_bytes(ROOT / "families/silicon/OFL.txt", "5f94c3fd3a23131a417ab5a0c8452de57e70c3cfb9f604d88241f7065ebf9fd9")
    silicon = ROOT / "families/silicon/fonts/ttf/SiliconText-Italic.ttf"
    columns = (("Selenium UI", faces["Italic"]), ("Source Sans 3", Face(font_bytes(source, SOURCE_ITALIC))),
               ("Silicon Text", Face(font_bytes(silicon, SILICON_ITALIC))))
    image = Image.new("L", (720, 460), 255)
    draw = ImageDraw.Draw(image)
    for i, (name, face) in enumerate(columns):
        x = 65 + i * 220
        draw.text((x, 10), name, 40, font=annotation)
        for j, language in enumerate(("ru", "uk", "be", "bg", "sr", "mk")):
            y = 38 + j * 70
            draw.text((10, y + 15), language, 40, font=annotation)
            image.paste(0, (x, y), regional(face, language))
    stream = io.BytesIO()
    image.save(stream, "PNG")
    result["regional.png"] = stream.getvalue()
    return result


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory directly under the checkout’s build directory")
    parser.add_argument("--references", type=Path, default=ROOT / "tests/fixtures/selawik")
    script = parser.add_mutually_exclusive_group()
    script.add_argument("--greek", action="store_true")
    script.add_argument("--cyrillic", action="store_true")
    script.add_argument("--italic", action="store_true")
    options = parser.parse_args(args)
    try:
        system = ROOT / "system"
        if options.italic:
            files = italic(system, ROOT / "build/bases" / SOURCE_ITALIC)
        else:
            files = cyrillic(system) if options.cyrillic else greek(system) if options.greek else render(system, options.references)
        publish(options.output, files)
    except KeyboardInterrupt:
        print(f"ramp: interrupted writing {options.output}", file=sys.stderr)
        return 130
    except (OSError, ValueError, KeyError, TypeError, ft.FT_Exception) as exc:
        print(f"ramp: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
