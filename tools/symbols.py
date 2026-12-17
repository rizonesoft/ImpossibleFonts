"""Review the pinned Regular 20 px SDK drawings before importing any into Iodine."""
import argparse
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import textwrap
import xml.etree.ElementTree as ET
import zipfile

import freetype as ft
from PIL import Image, ImageDraw, ImageFont
import resvg_py

import ramp
import rebuild

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "families/iodine/source"
SIZES = (16, 20, 24, 32, 48, 80)
THEMES = (("#F3F3F3", "#1B1B1B"), ("#202020", "#FFFFFF"))
METADATA = {"LICENSE", "icons/README.md", "icons/manifest.json",
            "icons/legacy-aliases.json", "icons/review/artists.json"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=rebuild.unique)


def input_file(path):
    path = rebuild.child(ROOT, path.relative_to(ROOT).as_posix())
    require(path.is_file() and path.stat().st_size <= 2**21, f"missing or oversized {path}")
    return path.read_bytes()


def drawing(name):
    return f"icons/regular/{name}.20.svg"


def fetch(pin):
    revision = pin["sdk"]
    old = pin["baseline"]
    require(old["path"] == "system/Iodine-Regular.ttf", "wrong comparison path")
    for commit in (revision, old["commit"]):
        require(re.fullmatch("[0-9a-f]{40}", commit), "expected exact commit")
    cache = rebuild.child(ROOT, "build/symbols")
    cache.mkdir(parents=True, exist_ok=True)

    def download(address, sha, name):
        require(re.fullmatch("[0-9a-f]{64}", sha), f"{name}: invalid hash")
        return rebuild.base(cache, dict(address=address, sha256=sha, name=name), ROOT)

    archive = download(f"https://codeload.github.com/rizonesoft/ImpossibleSDK/zip/{revision}",
                       pin["archive_sha256"], "SDK")
    baseline = download(f"https://raw.githubusercontent.com/rizonesoft/ImpossibleFonts/{old['commit']}/{old['path']}",
                        old["sha256"], "Iodine")
    return archive, baseline


def sources(pin, archive):
    prefix = "ImpossibleSDK-" + pin["sdk"] + "/"
    result = {}
    with zipfile.ZipFile(archive) as z:
        entries = rebuild.unique((e.filename[len(prefix):], e) for e in z.infolist()
                                 if e.filename.startswith(prefix))
        for path, expected in pin["files"].items():
            rebuild.relative(path)
            entry = entries.get(path)
            require(entry and not entry.is_dir() and entry.file_size <= 131072 and
                    stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG), f"bad SDK member {path}")
            data = z.read(entry)
            require(digest(data) == expected, f"wrong hash for {path}")
            result[path] = data
        for path in entries:
            if re.match(r"icons/(regular|filled|accent)/.*\.svg$", path):
                require(path in result, f"unpinned drawing {path}")
    return result


def inventory(files):
    manifest = decode(files["icons/manifest.json"])
    artists = decode(files["icons/review/artists.json"])
    aliases = decode(files["icons/legacy-aliases.json"])
    require(isinstance(manifest, list) and manifest and isinstance(artists, dict) and
            isinstance(aliases, dict), "invalid SDK metadata")
    records = rebuild.unique((row["name"], row) for row in manifest)
    points = rebuild.unique((row["codepoint"], row) for row in manifest)
    require(records.keys() == artists.keys(), "artist coverage")
    expected = METADATA.copy()
    for name, row in records.items():
        require(re.fullmatch("[A-Za-z][A-Za-z0-9]*", name) and set(row) ==
                {"name", "codepoint", "meaning", "styles", "mirror"}, f"invalid entry {name}")
        require(isinstance(row["meaning"], str) and row["meaning"].strip() and
                type(row["mirror"]) is bool and artists[name] == "Claude Opus", f"unreviewed metadata {name}")
        styles = row["styles"]
        require(isinstance(styles, list) and len(set(styles)) == len(styles)
                and "regular" in styles and set(styles) <= {"regular", "accent", "filled"}, f"styles for {name}")
        for style in styles:
            expected.update(f"icons/{style}/{name}{suffix}.svg" for suffix in ("", ".20"))
    require(set(files) == expected, "SDK file coverage")
    for point in (*points, *aliases):
        require(re.fullmatch(r"U\+[EF][0-9A-F]{3}", point), f"invalid mapping {point}")
    require(set(aliases.values()) <= records.keys(), "unknown alias target")
    return records, artists


def svg_mask(data, size):
    require(b"<!" not in data and b"<?" not in data, "unexpected SVG declaration")
    node = ET.fromstring(data)
    ns = "{http://www.w3.org/2000/svg}"
    require(node.tag == ns + "svg" and node.get("viewBox") == "0 0 20 20", "wrong SVG grid")
    allowed = {"viewBox", "width", "height", "fill", "stroke", "stroke-width", "d", "x", "y",
               "stroke-linecap", "stroke-linejoin", "maskUnits", "id", "mask"}
    for element in node.iter():
        require(element.tag in {ns + tag for tag in ("svg", "path", "g", "mask", "defs", "rect")} and
                element.attrib.keys() <= allowed, "unexpected SVG element or attribute")
        for key in ("fill", "stroke"):
            require(element.get(key) in (None, "currentColor", "#fff", "#000", "none"), "unexpected paint")
        if "mask" in element.attrib:
            require(re.fullmatch(r"url\(#[A-Za-z0-9]+\)", element.get("mask")), "external mask")
    png = resvg_py.svg_to_bytes(svg_string=data.decode(), width=size, height=size, skip_system_fonts=True)
    alpha = Image.open(io.BytesIO(bytes(png))).getchannel("A")
    require(alpha.size == (size, size) and alpha.getbbox(), "wrong or blank raster")
    return alpha


def comparison(face, point, size):
    index = face.get_char_index(int(point[2:], 16))
    if not index:
        return None
    face.set_pixel_sizes(0, size)
    face.load_glyph(index, ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_BITMAP)
    slot = face.glyph
    b = slot.bitmap
    mask = Image.frombytes("L", (b.width, b.rows), bytes(b.buffer), "raw", "L", b.pitch)
    cell = Image.new("L", (size, size))
    cell.paste(mask, (slot.bitmap_left, round(face.ascender * size / face.units_per_EM) - slot.bitmap_top))
    require(cell.getbbox() and sum(cell.tobytes()) == sum(mask.tobytes()), f"clipped or blank {point} at {size}")
    return cell


def png(image):
    stream = io.BytesIO()
    image.save(stream, "PNG")
    return stream.getvalue()


def card(row, svg, face):
    image = Image.new("RGB", (624, 260), "white")
    draw = ImageDraw.Draw(image)
    draw.text((12, 6), row["name"] + "   " + row["codepoint"], "#182636", font=ImageFont.load_default(size=17))
    draw.multiline_text((12, 30), textwrap.fill(row["meaning"], 69), "#263e54", spacing=1,
                        font=ImageFont.load_default(size=12))
    masks = [(svg_mask(svg, px), comparison(face, row["codepoint"], px)) for px in SIZES]
    for j, (bg, fg) in enumerate(THEMES):
        left = j * 312
        draw.rectangle((left, 76, left + 311, 259), bg)
        for y, title in ((138, "SDK"), (219, "Iodine")):
            draw.text((left + 5, y), title, fg, anchor="lm", font=ImageFont.load_default(size=11))
        for k, (size, center) in enumerate(zip(SIZES, (54, 78, 105, 138, 184, 264), strict=True)):
            x = left + center
            draw.text((x, 87), str(size), fg, anchor="mm", font=ImageFont.load_default(size=11))
            for i, mask in enumerate(masks[k]):
                y = 138 + 81 * i
                if mask is None:
                    if not k:
                        draw.text((left + 135, y), "Iodine: empty slot", fg, anchor="mm", font=ImageFont.load_default(size=14))
                else:
                    image.paste(fg, (x - size // 2, y - size // 2), mask)
    return png(image)


def grid(entries):
    image = Image.new("RGB", (12 * 90, ((len(entries) + 11) // 12) * 90), "#ffffff")
    for i, svg in enumerate(entries):
        image.paste("#182636", (90 * (i % 12) + 17, 90 * (i // 12) + 17), svg_mask(svg, 56))
    return png(image)


QUESTIONS = ("meaning", "weight", "sharp16", "geometry", "comparison")
REVIEW = ROOT / "docs/reviews/02-fonts/iodine"
RECEIPTS = REVIEW / "receipts.json"


def finding(name, record):
    return (f"Iodine SDK symbol {name} {record['entry']['codepoint']} returned for revision\n"
            f"Regular/{name}.20.svg sha256 {record['sha256']}\n"
            f"{record['reopened'] or record['reason']}\n"
            f"Card in Impossible Fonts: docs/reviews/02-fonts/iodine/{name}.png "
            f"(sha256 {record['card_sha256']}).\n"
            "Use the 20 px Regular source scaled to 16 px on light and dark. "
            "Iodine keeps its existing drawing pending a reviewed replacement.")


def reconcile(messages, name, record):
    key = f"iodine:{name}:{record['sha256']}"
    matches = [m for m in messages if m.get("key") == key and m.get("kind") == "finding"
               and m.get("from") == "impossible/fonts"
               and m.get("to") == "impossible/apps" and m.get("body", "").strip() == finding(name, record)]
    require(len(matches) <= 1, f"duplicate delivery for {name}")
    if not matches:
        return None
    return {k: matches[0][k] for k in ("id", "key", "from", "to", "kind", "body")}


def decisions(pin, rows, artists, records, receipts):
    require(records.keys() == rows.keys() == artists.keys(), "missing or unexpected verdict")
    ids = rebuild.unique((msg["id"], msg) for msg in receipts)
    approved, used = [], set()
    for name, row in rows.items():
        r = records[name]
        require(r["entry"] == row and r["sha256"] == pin["files"][drawing(name)], f"stale verdict {name}")
        require(r["artist"] == artists[name] == "Claude Opus" and r["judge"] == "Codex",
                f"wrong artist or judge for {name}")
        require(date.fromisoformat(r["date"]).isoformat() == r["date"] and
                isinstance(r["reason"], str) and r["reason"].strip(), f"incomplete review {name}")
        answers = r["answers"]
        require(answers.keys() == set(QUESTIONS) and all(type(x) is bool for x in answers.values()),
                f"expected five yes/no answers for {name}")
        require(r["judgment"] in ("approve", "refuse") and r["runner"] in ("approve", "refuse") and
                (r["reopened"] is None or isinstance(r["reopened"], str) and r["reopened"].strip()),
                f"invalid decision {name}")
        passed = all(answers.values()) and r["judgment"] == "approve" and r["runner"] == "approve" and not r["reopened"]
        require(r["verdict"] == ("approve" if passed else "refuse"), f"invalid override for {name}")
        require(re.fullmatch("[a-f0-9]{64}", r["card_sha256"]), f"invalid card digest for {name}")
        if passed:
            require(r["message"] is None, f"unexpected refusal for {name}")
            approved.append(name)
        else:
            ident = r["message"]
            require(ident in ids and ident not in used and re.fullmatch("[0-9]{16}-[0-9a-f]{6}", ident)
                    and reconcile([ids[ident]], name, r), f"missing or unrelated receipt for {name}")
            used.add(ident)
    require(used == ids.keys(), "unused receipt")
    return approved


def ordered(rows, names):
    return sorted(names, key=lambda n: (rows[n]["meaning"].casefold(), n))


def accepted(pin, files, rows, artists, face, records):
    approved = decisions(pin, rows, artists, records, decode(input_file(RECEIPTS)))
    for name, row in rows.items():
        generated = card(row, files[drawing(name)], face)
        require(digest(generated) == records[name]["card_sha256"], f"changed review card {name}")
        if name not in approved:
            require(generated == input_file(REVIEW / (name + ".png")), f"wrong refusal card {name}")
    initial = approved + [n for n, r in records.items() if r["reopened"]]
    sheets = {"initial": ordered(rows, initial), "approved": ordered(rows, approved),
              "blind": sorted(rows, key=lambda n: digest(files[drawing(n)]))}
    for name, names in sheets.items():
        image = grid([files[drawing(n)] for n in names])
        require(input_file(REVIEW / (name + ".png")) == image, f"changed {name} sheet")
    return approved


def validate(pin, records):
    archive, baseline = fetch(pin)
    files = sources(pin, archive)
    return accepted(pin, files, *inventory(files), ft.Face(str(baseline)), records)


def install(draft):
    """Validate both proposed records before replacing either tracked file."""
    require(draft.parent == ROOT / "build" and draft.name != "..", "expected build subdirectory")
    names = ("symbols.json", "approvals.json")
    proposed = {n: input_file(draft / n) for n in names}
    approved = validate(*(decode(proposed[n]) for n in names))
    previous = {n: input_file(SOURCE / n) for n in names}
    stage = Path(tempfile.mkdtemp(dir=SOURCE))
    keep = False
    try:
        for name in names:
            for path, data in ((stage / name, proposed[name]), (stage / ("old-" + name), previous[name])):
                if path.write_bytes(data) != len(data) or path.read_bytes() != data:
                    raise OSError(f"{path}: incomplete write")
                path.chmod(stat.S_IMODE((SOURCE / name).stat().st_mode))
        try:
            for name in names:
                (stage / name).replace(SOURCE / name)
        except (OSError, KeyboardInterrupt):
            keep = True
            try:
                for name in names:
                    if not (stage / name).exists():
                        (stage / ("old-" + name)).replace(SOURCE / name)
            except (OSError, KeyboardInterrupt) as exc:
                raise OSError(f"recover previous records from {stage}") from exc
            keep = False
            raise
    finally:
        if not keep:
            shutil.rmtree(stage)
    return approved


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("card", "blind", "approvals", "group", "install"))
    parser.add_argument("name", nargs="?", help="one symbol or all for card, build subdirectory for install")
    parser.add_argument("--output", type=Path, help="fresh direct child of build")
    args = parser.parse_args(argv)
    try:
        if args.action == "install":
            require(args.name and not args.output, "use install build/<draft>")
            approved = install(Path(args.name).absolute())
            print(f"installed review with {len(approved)} approvals")
            return 0
        pin = decode(input_file(SOURCE / "symbols.json"))
        archive, baseline = fetch(pin)
        files = sources(pin, archive)
        rows, artists = inventory(files)
        face = ft.Face(str(baseline))
        if args.action == "card":
            names = rows if args.name == "all" else [args.name]
            result = {n + ".png": card(rows[n], files[drawing(n)], face) for n in names}
        elif args.action == "blind":
            names = sorted(rows, key=lambda n: digest(files[drawing(n)]))
            result = {"blind.png": grid([files[drawing(n)] for n in names])}
        else:
            names = accepted(pin, files, rows, artists, face, decode(input_file(SOURCE / "approvals.json")))
            if args.action == "approvals":
                print(f"{len(rows)} reviewed, {len(names)} approved, {len(rows) - len(names)} returned")
                return 0
            names = ordered(rows, names)
            result = {"approved.png": grid([files[drawing(n)] for n in names])}
        ramp.publish(args.output or ROOT / "build" / args.action, result)
    except KeyboardInterrupt:
        print("symbols: interrupted, retry with a fresh destination", file=sys.stderr)
        return 130
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ET.ParseError, zipfile.BadZipFile, ft.FT_Exception) as exc:
        print(f"symbols: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
