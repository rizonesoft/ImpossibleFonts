"""Verified inputs shared by the offline recipe and the SDK review."""

from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image
import resvg_py


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate {key}")
        result[key] = value
    return result


METADATA = {
    "LICENSE",
    "icons/README.md",
    "icons/manifest.json",
    "icons/legacy-aliases.json",
    "icons/review/artists.json",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def drawing(name):
    return f"icons/regular/{name}.20.svg"


def inventory(files, *, offline=False):
    manifest = decode(files["icons/manifest.json"])
    artists = decode(files["icons/review/artists.json"])
    aliases = decode(files["icons/legacy-aliases.json"])
    require(
        isinstance(manifest, list) and manifest and isinstance(artists, dict) and isinstance(aliases, dict),
        "invalid SDK metadata",
    )
    records = unique((row["name"], row) for row in manifest)
    points = unique((row["codepoint"], row) for row in manifest)
    require(records.keys() == artists.keys(), "artist coverage")
    expected = METADATA.copy()
    for name, row in records.items():
        require(
            re.fullmatch("[A-Za-z][A-Za-z0-9]*", name)
            and set(row) == {"name", "codepoint", "meaning", "styles", "mirror"},
            f"invalid entry {name}",
        )
        require(
            isinstance(row["meaning"], str)
            and row["meaning"].strip()
            and type(row["mirror"]) is bool
            and isinstance(artists[name], str) and artists[name].strip() == artists[name] and artists[name],
            f"unreviewed metadata {name}",
        )
        styles = row["styles"]
        require(
            isinstance(styles, list)
            and len(set(styles)) == len(styles)
            and "regular" in styles
            and set(styles) <= {"regular", "accent", "filled"},
            f"styles for {name}",
        )
        for style in styles:
            expected.update(f"icons/{style}/{name}{suffix}.svg" for suffix in ("", ".20"))
    if offline:
        expected = (METADATA - {"icons/README.md"}) | {drawing(n) for n in records}
    require(set(files) == expected, "SDK file coverage")
    for point in (*points, *aliases):
        require(re.fullmatch(r"U\+[EF][0-9A-F]{3}", point), f"invalid mapping {point}")
    require(set(aliases.values()) <= records.keys(), "unknown alias target")
    return records, artists


def validate_svg(data, grid=20, *, accent=False):
    require(b"<!" not in data and b"<?" not in data, "unexpected SVG declaration")
    node = ET.fromstring(data.decode("utf-8"))
    ns = "{http://www.w3.org/2000/svg}"
    require(node.tag == ns + "svg" and node.get("viewBox") == f"0 0 {grid} {grid}", "wrong SVG grid")
    allowed = {
        "viewBox",
        "width",
        "height",
        "fill",
        "stroke",
        "stroke-width",
        "d",
        "x",
        "y",
        "stroke-linecap",
        "stroke-linejoin",
        "maskUnits",
        "id",
        "mask",
    }
    if accent:
        allowed.add("data-layer")
    for element in node.iter():
        require(
            element.tag in {ns + tag for tag in ("svg", "path", "g", "mask", "defs", "rect")}
            and element.attrib.keys() <= allowed,
            "unexpected SVG element or attribute",
        )
        for key in ("fill", "stroke"):
            require(element.get(key) in (None, "currentColor", "#fff", "#000", "none"), "unexpected paint")
        if "mask" in element.attrib:
            require(re.fullmatch(r"url\(#[A-Za-z0-9]+\)", element.get("mask")), "external mask")


def svg_mask(data, size):
    validate_svg(data)
    png = resvg_py.svg_to_bytes(svg_string=data.decode(), width=size, height=size, skip_system_fonts=True)
    alpha = Image.open(io.BytesIO(bytes(png))).getchannel("A")
    require(alpha.size == (size, size) and alpha.getbbox(), "wrong or blank raster")
    return alpha


QUESTIONS = ("meaning", "weight", "sharp16", "geometry", "comparison")


def finding(name, record):
    return (
        f"Iodine SDK symbol {name} {record['entry']['codepoint']} returned for revision\n"
        f"Regular/{name}.20.svg sha256 {record['sha256']}\n"
        f"{record['reopened'] or record['reason']}\n"
        f"Card in Impossible Fonts: docs/reviews/02-fonts/iodine/{name}.png "
        f"(sha256 {record['card_sha256']}).\n"
        "Use the 20 px Regular source scaled to 16 px on light and dark. "
        "Iodine keeps its existing drawing pending a reviewed replacement."
    )


def delivery_key(name, record):
    # Heliograph takes at most 100 characters. For a long name the end of the digest is left out.
    return f"iodine:{name}:{record['sha256']}"[:100]


def reconcile(messages, name, record):
    key = delivery_key(name, record)
    matches = [
        m
        for m in messages
        if m.get("key") == key
        and m.get("kind") == "finding"
        and m.get("from") == "impossible/fonts"
        and m.get("to") == "impossible/apps"
        and m.get("body", "").strip() == finding(name, record)
    ]
    require(len(matches) <= 1, f"duplicate delivery for {name}")
    if not matches:
        return None
    return {k: matches[0][k] for k in ("id", "key", "from", "to", "kind", "body")}


def judge_of(artist):
    """No model judges its own drawing."""
    return "Codex" if re.search(r"\bclaude\b", artist, re.I) else "Claude"


def decisions(pin, rows, artists, records, receipts):
    require(records.keys() == rows.keys() == artists.keys(), "missing or unexpected verdict")
    ids = unique((msg["id"], msg) for msg in receipts)
    approved, used = [], set()
    for name, row in rows.items():
        r = records[name]
        require(r["entry"] == row and r["sha256"] == pin["files"][drawing(name)], f"stale verdict {name}")
        require(
            r["artist"] == artists[name] and r["judge"] == judge_of(artists[name]),
            f"wrong artist or judge for {name}",
        )
        require(
            date.fromisoformat(r["date"]).isoformat() == r["date"]
            and isinstance(r["reason"], str)
            and r["reason"].strip(),
            f"incomplete review {name}",
        )
        answers = r["answers"]
        require(
            answers.keys() == set(QUESTIONS) and all(type(x) is bool for x in answers.values()),
            f"expected five yes/no answers for {name}",
        )
        require(
            r["judgment"] in ("approve", "refuse")
            and r["runner"] in ("approve", "refuse")
            and (r["reopened"] is None or isinstance(r["reopened"], str) and r["reopened"].strip()),
            f"invalid decision {name}",
        )
        passed = (
            all(answers.values())
            and r["judgment"] == "approve"
            and r["runner"] == "approve"
            and not r["reopened"]
        )
        require(r["verdict"] == ("approve" if passed else "refuse"), f"invalid override for {name}")
        require(re.fullmatch("[a-f0-9]{64}", r["card_sha256"]), f"invalid card digest for {name}")
        if passed:
            require(r["message"] is None, f"unexpected refusal for {name}")
            approved.append(name)
        else:
            ident = r["message"]
            require(
                ident in ids
                and ident not in used
                and re.fullmatch("[0-9]{16}-[0-9a-f]{6}", ident)
                and reconcile([ids[ident]], name, r),
                f"missing or unrelated receipt for {name}",
            )
            used.add(ident)
    require(used == ids.keys(), "unused receipt")
    return approved


def load(source, slots):
    def read(relative):
        path = source
        for part in Path(relative).parts:
            path = path / part
            require(not path.is_symlink(), f"linked input {path}")
        require(
            path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size <= 2**21,
            f"invalid input {path}",
        )
        return path.read_bytes()

    pin = decode(read("symbols.json"))
    files = {}
    for item in sorted((source / "sdk").rglob("*")):
        require(not item.is_symlink(), "linked SDK input")
        if item.is_dir():
            continue
        name = item.relative_to(source / "sdk").as_posix()
        data = read("sdk/" + name)
        require(digest(data) == pin["files"].get(name), f"wrong SDK digest {name}")
        files[name] = data
    rows, artists = inventory(files, offline=True)
    approved = decisions(pin, rows, artists, decode(read("approvals.json")), decode(read("receipts.json")))
    aliases = decode(files["icons/legacy-aliases.json"])
    check_slots(rows, aliases, slots)
    return files, rows, approved, aliases


def check_slots(rows, aliases, slots):
    require(all(int(row["codepoint"][2:], 16) in slots for row in rows.values()), "undocumented target")
    # Windows documents some symbols at two points. The SDK gives the second one as an alias of the same name.
    require(all(name in slots.get(int(cp[2:], 16), (name,)) for cp, name in aliases.items()), "alias collision")
