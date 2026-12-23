"""Review the pinned Regular 20 px SDK drawings before importing any into Iodine."""
import argparse
import csv
from datetime import date
import os
import hashlib
from importlib.util import find_spec
import io
import json
from pathlib import Path
import re
import fcntl
import resource
import tempfile
import subprocess
import stat
import sys
from contextlib import contextmanager
import textwrap
import xml.etree.ElementTree as ET
import zipfile

# The standalone status command uses the same dependencies as CI.
if (__name__ == "__main__" and sys.argv[1:] == ["status"] and sys.prefix == sys.base_prefix
        and any(find_spec(name) is None for name in ("freetype", "fontTools", "PIL", "resvg_py", "uharfbuzz",
                                                     "pathops", "unicodedata2"))):
    requirements = Path(__file__).resolve().with_name("requirements.txt")
    os.execvp("uv", ["uv", "run", "--isolated", "--no-project", "--with-requirements", str(requirements),
                    "python", __file__, "status"])

import freetype as ft
from PIL import Image, ImageDraw, ImageFont

import ramp
import rebuild

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "families/iodine/source"
SIZES = (16, 20, 24, 32, 48, 80)
THEMES = (("#F3F3F3", "#1B1B1B"), ("#202020", "#FFFFFF"))
sys.path.insert(0, str(SOURCE))
from iodine_inputs import (METADATA, QUESTIONS, decisions, delivery_key, decode, digest, drawing, finding,
                           inventory, judge_of, reconcile, require, svg_mask, validate_svg, check_slots)
from names import slots
import sdk_history
import symbol_review
import molybdenum as transaction
import pack
from iodine_shapes import outline
from fontTools.ttLib import TTFont


def input_file(path):
    path = rebuild.child(ROOT, path.relative_to(ROOT).as_posix())
    require(path.is_file() and path.stat().st_size <= 2**21, f"missing or oversized {path}")
    return transaction.read(ROOT, path.relative_to(ROOT).as_posix(), limit=2**21)


def historical_baseline(pin):
    require(pin["baseline"] == dict(commit="b5ed8bfd8c37f6c32cd62e39b572db10f0def258",
                                    path="system/Iodine-Regular.ttf",
                                    sha256="01e669f19f3af70b8062ecf2354ff9481ea85cf6c4ef753abf0ad1fdc6aa5978"),
            "wrong historical baseline")
    return pin["baseline"]


def fetch(pin):
    revision = pin["sdk"]
    old = historical_baseline(pin)
    require(re.fullmatch("[0-9a-f]{40}", revision), "expected exact commit")
    cache = rebuild.child(ROOT, "build/symbols")
    cache.mkdir(parents=True, exist_ok=True)

    def download(address, sha, name):
        require(re.fullmatch("[0-9a-f]{64}", sha), f"{name}: invalid hash")
        path = rebuild.base(cache, dict(address=address, sha256=sha, name=name), ROOT)
        # Verify exactly the immutable bytes consumed by ZIP and FreeType.
        limit = sdk_history.LIMIT if name == "SDK" else 2**21
        data = transaction.read(ROOT, path.relative_to(ROOT).as_posix(), limit=limit)
        require(digest(data) == sha, f"{name}: changed cache hash")
        return data

    archive = download(f"https://codeload.github.com/rizonesoft/{sdk_history.SDK}/zip/{revision}",
                       pin["archive_sha256"], "SDK")
    baseline = download(f"https://raw.githubusercontent.com/rizonesoft/ImpossibleFonts/{old['commit']}/{old['path']}",
                        old["sha256"], "Iodine")
    return io.BytesIO(archive), baseline


def sources(pin, archive):
    prefix = f"{sdk_history.SDK}-{pin['sdk']}/"
    result = {}
    with zipfile.ZipFile(archive) as z:
        entries = rebuild.unique((e.filename[len(prefix):], e) for e in z.infolist()
                                 if e.filename.startswith(prefix))
        for path, expected in pin["files"].items():
            rebuild.relative(path)
            entry = entries.get(path)
            require(entry and not entry.is_dir() and entry.file_size <= sdk_history.maximum(path) and
                    stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG), f"bad SDK member {path}")
            data = z.read(entry)
            require(digest(data) == expected, f"wrong hash for {path}")
            result[path] = data
        for path in entries:
            if re.match(r"icons/(regular|filled|accent)/.*\.svg$", path):
                require(path in result, f"unpinned drawing {path}")
    return result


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


REVIEW = ROOT / "docs/reviews/02-fonts/iodine"
RECEIPTS = REVIEW / "receipts.json"


def ordered(rows, names):
    return sorted(names, key=lambda n: (rows[n]["meaning"].casefold(), n))


def review_sheets(files, rows, records, approved):
    initial = approved + [n for n, r in records.items() if r["reopened"]]
    sheets = {"initial": ordered(rows, initial), "approved": ordered(rows, approved),
              "blind": sorted(rows, key=lambda n: digest(files[drawing(n)]))}
    return {name + ".png": grid([files[drawing(n)] for n in names]) for name, names in sheets.items()}


def accepted(pin, files, rows, artists, face, records, receipts=None, proof=None):
    if proof is None:
        def proof(name):
            return input_file(REVIEW / name)
    approved = decisions(pin, rows, artists, records, decode(input_file(RECEIPTS)) if receipts is None else receipts)
    for name, row in rows.items():
        generated = card(row, files[drawing(name)], face)
        require(digest(generated) == records[name]["card_sha256"], f"changed review card {name}")
        if name not in approved:
            require(generated == proof(name + ".png"), f"wrong refusal card {name}")
    for name, image in review_sheets(files, rows, records, approved).items():
        require(proof(name) == image, f"changed {Path(name).stem} sheet")
    return approved


@contextmanager
def exclusive():
    lock = os.open(ROOT, os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(lock)


JOURNAL = "build/symbols-recovery.json"
# Pictures of the finished font. They belong to its review, so installing a new set keeps them.
FINISHED = {"icons16.png", "icons20.png", "icons32.png", "icons48.png", "changed.png", "houses.png"}


def installed():
    paths = [SOURCE / "symbols.json", SOURCE / "approvals.json", REVIEW / "receipts.json",
             *rebuild.tree(rebuild.child(ROOT, "families/iodine/source/sdk"))]
    paths += [p for p in REVIEW.glob("*.png") if p.name not in FINISHED]
    return {p.relative_to(ROOT).as_posix(): input_file(p) for p in sorted(paths)}


def allowed(keys):
    for name in keys:
        require(re.fullmatch(
            r"families/iodine/source/(?:symbols\.json|approvals\.json|sdk/(?:LICENSE|icons/"
            r"(?:manifest\.json|legacy-aliases\.json|review/artists\.json|regular/[A-Za-z][A-Za-z0-9]*\.20\.svg)))"
            r"|docs/reviews/02-fonts/iodine/(?:receipts\.json|[A-Za-z][A-Za-z0-9]*\.png)", name)
            and Path(name).name not in FINISHED, "unexpected publication path")
    return set(keys)


def recover():
    with exclusive():
        keys = allowed(decode(transaction.read(ROOT, JOURNAL)).keys())
        transaction.recover(ROOT, JOURNAL, keys)


def publish(before, after):
    keys = allowed(before.keys() | after.keys())
    with exclusive():
        require(installed() == before, "symbol inputs changed during review")
        changed = sorted(k for k in keys if before.get(k) != after.get(k))
        def verified():
            require(installed() == after, "symbol inputs changed during publication")

        transaction.publish(ROOT, {k: before.get(k) for k in changed}, {k: after.get(k) for k in changed},
                            JOURNAL, keys, verify=verified)
        verified()


def dispositions(previous, records, pin):
    # An approval ends when the SDK drops the symbol, or draws it anew and the new drawing is refused.
    ended = {name for name, old in previous.items() if old["verdict"] == "approve"
             and records.get(name, {}).get("verdict") != "approve"}
    for name in ended & records.keys():
        require(records[name].get("verdict") == "refuse" and records[name]["sha256"] != previous[name]["sha256"],
                f"retain prior approved drawing for {name}")
    receipts = rebuild.unique((r["name"], r) for r in pin.get("removals", []))
    require(receipts.keys() == ended, "missing or unexpected removal decisions")
    for name, r in receipts.items():
        require(r["previous"] == previous[name]["sha256"] and r["sdk"] == pin["sdk"]
                and r["judge"] == records.get(name, {}).get("judge", "Codex") and r["verdict"] == "remove"
                and isinstance(r["reason"], str) and r["reason"].strip(), f"invalid removal {name}")


def proposed_inputs(pin):
    files, _, _ = sdk_history.compare(pin["sdk"])
    require(pin["files"] == {k: digest(v) for k, v in files.items()}, "wrong pinned hashes")
    archive, baseline = fetch(pin)
    require(sources(pin, archive) == files, "archive differs from Git")
    population(files)
    rows, artists = inventory(files)
    check_slots(rows, decode(files["icons/legacy-aliases.json"]), slots)
    return files, rows, artists, baseline


def render_draft(draft, action, output):
    require(draft.parent == ROOT / "build" and draft.name != "..", "expected build subdirectory")
    inputs = {}

    def load(path):
        inputs[path] = input_file(path)
        return decode(inputs[path])

    pin = load(draft / "symbols.json")
    old = load(SOURCE / "symbols.json")
    historical_baseline(old)
    historical_baseline(pin)
    files, rows, artists, baseline = proposed_inputs(pin)
    if action == "draft-cards":
        face = ft.Face(io.BytesIO(baseline))
        images = {n + ".png": card(rows[n], files[drawing(n)], face) for n in rows}
    else:
        records = load(draft / "approvals.json")
        receipts = load(draft / "receipts.json")
        approved = decisions(pin, rows, artists, records, receipts)
        images = review_sheets(files, rows, records, approved)
    require(all(input_file(path) == data for path, data in inputs.items()), "draft changed during review")
    ramp.publish(output, images)


def judge_draft(draft, ask=symbol_review.ask):
    """Judge the new and changed drawings of a draft and write its approvals and removal decisions."""
    require(draft.parent == ROOT / "build" and draft.name != "..", "expected build subdirectory")
    pin = decode(input_file(draft / "symbols.json"))
    previous = decode(input_file(SOURCE / "approvals.json"))
    historical_baseline(pin)
    files, rows, artists, baseline = proposed_inputs(pin)
    aliases = decode(files["icons/legacy-aliases.json"])
    names = symbol_review.worklist(pin, rows, artists, previous, aliases,
                                   decode(input_file(SOURCE / "sdk/icons/legacy-aliases.json")))
    face = ft.Face(io.BytesIO(baseline))
    cards = {n: card(rows[n], files[drawing(n)], face) for n in names}
    subjects = {n: symbol_review.subject(rows[n], artists[n], aliases, files[drawing(n)], cards[n]) for n in names}
    used = [r["reason"] for n, r in previous.items() if n in rows and n not in cards]

    def optional(name, empty):
        return decode(input_file(draft / name)) if os.path.lexists(draft / name) else empty

    # The reviewer judges Claude's drawings. Claude, the runner, judges the others and saves the verdicts itself.
    own = [n for n in names if judge_of(artists[n]) == "Claude"]
    given = optional("claude.json", {"verdicts": []})
    require([v["name"] for v in given["verdicts"]] == own,
            f"claude.json must hold Claude's verdicts on {', '.join(own) or 'nothing'}, in this order")
    found = {v["name"]: v for v in symbol_review.check(own, given)}
    found |= symbol_review.judge(ROOT, draft / "answers", {n: c for n, c in cards.items() if n not in found}, subjects,
                                 files["icons/README.md"].decode(), aliases,
                                 [*used, *(v["reason"] for v in found.values())], ask)

    # The runner's own refusals after the group view, by name with the reason.
    vetoes = optional("vetoes.json", {})
    receipts = optional("receipts.json", [])
    records = symbol_review.records(pin, rows, artists, previous, names, found, cards, vetoes, receipts,
                                    date.today().isoformat(), reconcile)
    refused = {n: r for n, r in records.items() if r["verdict"] == "refuse"}
    pin["removals"] = [dict(name=n, previous=old["sha256"], sdk=pin["sdk"], judge=records[n]["judge"], verdict="remove",
                            reason=records[n]["reopened"] or records[n]["reason"])
                       for n, old in previous.items() if old["verdict"] == "approve" and n in refused]
    evidence = {n + ".png": cards[n] for n in refused if n in cards}
    for name, data in {"symbols.json": (json.dumps(pin, indent=2) + "\n").encode(),
                       "approvals.json": (json.dumps(records, indent=2) + "\n").encode(),
                       "receipts.json": (json.dumps(receipts, indent=2) + "\n").encode(), **evidence}.items():
        symbol_review.save(draft / name, data)
    unsent = [n for n, r in refused.items() if not r["message"]]
    print(f"{len(names)} judged, {len(rows) - len(refused)} of {len(rows)} approved, {len(refused)} refused, "
          f"{len(unsent)} not sent: {', '.join(unsent)}")


def install(draft):
    """Commit the reviewed records, evidence and exact offline recipe inputs together."""
    require(draft.parent == ROOT / "build" and draft.name != "..", "expected build subdirectory")
    before = installed()
    initial = {}
    def reviewed(name):
        data = input_file(draft / name)
        initial[name] = data
        return data

    proposed = {n: reviewed(n) for n in ("symbols.json", "approvals.json", "receipts.json")}
    pin, records, receipts = (decode(data) for data in proposed.values())
    old = decode(before["families/iodine/source/symbols.json"])
    historical_baseline(old)
    historical_baseline(pin)
    dispositions(decode(before["families/iodine/source/approvals.json"]), records, pin)
    files, rows, artists, baseline = proposed_inputs(pin)
    evidence = {"receipts.json": proposed.pop("receipts.json")}

    def proof(name):
        evidence[name] = reviewed(name)
        return evidence[name]

    approved = accepted(pin, files, rows, artists, ft.Face(io.BytesIO(baseline)), records, receipts, proof)
    for name in (METADATA - {"icons/README.md"}) | {drawing(n) for n in rows}:
        proposed["sdk/" + name] = files[name]
    after = {"families/iodine/source/" + k: v for k, v in proposed.items()}
    after.update({"docs/reviews/02-fonts/iodine/" + k: v for k, v in evidence.items()})
    require(all(input_file(draft / name) == data for name, data in initial.items()), "draft changed during review")
    publish(before, after)
    return approved


def population(files):
    rows, artists = inventory(files)
    aliases = decode(files["icons/legacy-aliases.json"])
    require(not set(aliases).intersection(row["codepoint"] for row in rows.values()), "alias collision")
    groups = {name: [row, artists[name], [], {}] for name, row in rows.items()}
    for point, name in sorted(aliases.items()):
        groups[name][2].append(point)
    for path, data in files.items():
        if path.endswith(".svg"):
            validate_svg(data, 20 if path.endswith(".20.svg") else 16, accent=path.startswith("icons/accent/"))
            groups[Path(path).name.split(".")[0]][3][path] = digest(data)
    return groups


def changes(old, main):
    before, after = population(old), population(main)
    return {"new": sorted(after.keys() - before.keys()),
            "changed": sorted(name for name in before.keys() & after.keys() if before[name] != after[name]),
            "removed": sorted(before.keys() - after.keys())}


def check_ink(face, name, point, svg):
    from PIL import ImageChops
    face.set_pixel_sizes(0, 20)
    face.load_char(point, ft.FT_LOAD_RENDER)
    slot = face.glyph
    require((slot.bitmap_left, slot.bitmap_top, slot.bitmap.pitch, slot.bitmap.rows) == (0, 20, 20, 20)
            and bytes(slot.bitmap.buffer) == svg_mask(svg, 20).tobytes(), f"changed bitmap {name}")
    face.set_pixel_sizes(0, 200)
    face.load_char(point, ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_BITMAP | ft.FT_LOAD_NO_HINTING)
    bitmap = slot.bitmap
    ink = Image.frombytes("L", (bitmap.width, bitmap.rows), bytes(bitmap.buffer), "raw", "L", bitmap.pitch)
    cell = Image.new("L", (200, 200))
    cell.paste(ink, (slot.bitmap_left, 200-slot.bitmap_top))
    target = svg_mask(svg, 200)
    require(sum(cell.tobytes()) == sum(ink.tobytes()) and
            sum(ImageChops.difference(target, cell).tobytes()) < 0.025 * sum(target.tobytes()),
            f"changed outline {name}")


def verify_assignments(files, rows, approved, table, data):
    expected = {int(rows[n]["codepoint"][2:], 16): n for n in approved}
    aliases = {int(p[2:], 16): n for p, n in decode(files["icons/legacy-aliases.json"]).items() if n in approved}
    expected.update(aliases)
    seen = set()
    for row in csv.DictReader(io.StringIO(table.decode())):
        point = int(row["codepoint"], 16)
        require(point not in seen, "duplicate CSV point")
        seen.add(point)
        if point in expected:
            name = expected[point]
            require(row == dict(codepoint=f"{point:04X}", source="SDK", iodine_glyph="sdk."+name,
                                drawing=name, inventory="base" if point in slots else "alias"),
                    f"changed SDK row {name}")
        else:
            require(row["source"] != "SDK" and not row["iodine_glyph"].startswith("sdk."),
                    f"extra SDK row {row['drawing'] or row['codepoint']}")
    require(expected.keys() <= seen, "missing SDK row")
    with TTFont(io.BytesIO(data)) as font:
        cmap = font.getBestCmap()
        require({p: n[4:] for p, n in cmap.items() if n.startswith("sdk.")} == expected, "SDK cmap mismatch")
        require(font["head"].unitsPerEm == 2048, "wrong em")
        face = ft.Face(io.BytesIO(data))
        for name in approved:
            glyph = "sdk." + name
            svg = files[drawing(name)]
            glyf = font["glyf"]
            require(glyf[glyph].compile(glyf) == outline(svg, 2048).compile(glyf), f"changed outline {name}")
            require(font["hmtx"][glyph] == (2048, glyf[glyph].xMin), f"changed metrics {name}")
            check_ink(face, name, int(rows[name]["codepoint"][2:], 16), svg)


@contextmanager
def descriptors(count):
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    needed = count + len(os.listdir("/proc/self/fd")) + 32
    if needed > hard:
        raise sdk_history.Unavailable(f"need {needed} file descriptors")
    try:
        if soft < needed:
            resource.setrlimit(resource.RLIMIT_NOFILE, (needed, hard))
        yield
    finally:
        if soft < needed:
            resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))


def archive_digest(pin):
    url = f"https://codeload.github.com/rizonesoft/{sdk_history.SDK}/zip/{pin['sdk']}"
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "archive.zip"
        try:
            rebuild.command(["curl", "-q", "--fail", "--silent", "--max-filesize", str(sdk_history.LIMIT),
                             "-o", str(file), url], tmp, 180, label="SDK archive", env={"PATH": os.defpath},
                            stdin=subprocess.DEVNULL, preexec_fn=sdk_history.limits)
            with file.open("rb") as stream:
                return hashlib.file_digest(stream, "sha256").hexdigest()
        except (ValueError, OSError) as exc:
            raise sdk_history.Unavailable(str(exc)) from exc


def provenance(pin):
    historical_baseline(pin)
    require(pin["archive_sha256"] == archive_digest(pin), "wrong SDK archive digest")


def status():
    try:
        require(not rebuild.child(ROOT, JOURNAL).exists(), "pending symbol recovery")
        sdk = rebuild.child(ROOT, "families/iodine/source/sdk")
        paths = [SOURCE / "symbols.json", SOURCE / "approvals.json", RECEIPTS,
                 SOURCE.parent / "docs/sources.csv", ROOT / "system/Iodine-Regular.ttf", *rebuild.tree(sdk)]
        snapshot = {}
        for path in paths:
            info = rebuild.child(ROOT, path.relative_to(ROOT).as_posix()).lstat()
            require(stat.S_ISREG(info.st_mode) and info.st_size <= 2**21, "bad local input")
            snapshot[path] = (info.st_dev, info.st_ino)
        with descriptors(len(snapshot)), pack.publication_watch(ROOT, snapshot) as watch:
            def read(path):
                return transaction.read(ROOT, path.relative_to(ROOT).as_posix(), limit=2**21)

            require(set(rebuild.tree(sdk)) == set(paths[5:]), "vendored inputs changed")
            pin = decode(read(paths[0]))
            old, main, tip = sdk_history.compare(pin["sdk"])
            require({key: digest(data) for key, data in old.items()} == pin["files"], "wrong pinned hashes")
            provenance(pin)
            files = {p.relative_to(sdk).as_posix(): read(p) for p in paths[5:]}
            rows, artists = inventory(files, offline=True)
            check_slots(rows, decode(files["icons/legacy-aliases.json"]), slots)
            require(all(data == old[key] for key, data in files.items()), "vendored SDK differs")
            approved = decisions(pin, rows, artists, decode(read(paths[1])), decode(read(paths[2])))
            verify_assignments(files, rows, approved, read(paths[3]), read(paths[4]))
            try:
                delta = changes(old, main)
            except Exception as exc:
                raise sdk_history.Unavailable("invalid SDK main inventory") from exc
            pack.require_quiet(watch)
    except sdk_history.Unavailable as exc:
        print(f"unavailable: {exc}. Retry SDK status.", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"drift: {str(exc)[:180]!r}", file=sys.stderr)
        return 1
    count = sum(map(len, delta.values()))
    print("behind" if count else "current", f"{count} symbol changes at {tip}")
    for kind, names in delta.items():
        if names:
            print(f"{kind} ({len(names)}):", ", ".join(names))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("draft-pin", "draft-cards", "draft-sheets", "card", "blind", "approvals", "group", "judge", "install", "status", "recover"))
    parser.add_argument("name", nargs="?", help="symbol, SDK commit or draft directory")
    parser.add_argument("--output", type=Path, help="fresh direct child of build")
    args = parser.parse_args(argv)
    try:
        if args.action == "status":
            require(not args.name and not args.output, "use symbols.py status")
            return status()
        if args.action == "recover":
            require(not args.name and not args.output, "use symbols.py recover")
            recover()
            return 0
        if args.action == "draft-pin":
            require(args.name and args.output, "supply the SDK commit and --output build/<fresh>")
            baseline = historical_baseline(decode(input_file(SOURCE / "symbols.json")))
            files, _, _ = sdk_history.compare(args.name)
            population(files)
            pin = {"sdk": args.name, "files": {k: digest(v) for k, v in files.items()},
                   "baseline": baseline}
            pin["archive_sha256"] = archive_digest(pin)
            archive, _ = fetch(pin)
            require(sources(pin, archive) == files, "archive differs from Git")
            ramp.publish(args.output, {"symbols.json": (json.dumps(pin, indent=2) + "\n").encode()})
            return 0
        if args.action in ("draft-cards", "draft-sheets"):
            require(args.name and args.output, "supply build/<draft> and --output build/<fresh>")
            render_draft(Path(args.name).absolute(), args.action, args.output)
            return 0
        if args.action == "judge":
            require(args.name and not args.output, "use judge build/<draft>")
            judge_draft(Path(args.name).absolute())
            return 0
        if args.action == "install":
            require(args.name and not args.output, "use install build/<draft>")
            approved = install(Path(args.name).absolute())
            print(f"installed review with {len(approved)} approvals")
            return 0
        pin = decode(input_file(SOURCE / "symbols.json"))
        archive, baseline = fetch(pin)
        files = sources(pin, archive)
        rows, artists = inventory(files)
        face = ft.Face(io.BytesIO(baseline))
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
    except (sdk_history.Unavailable, OSError, ValueError, KeyError, TypeError, AttributeError, ET.ParseError, zipfile.BadZipFile, ft.FT_Exception) as exc:
        print(f"symbols: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
