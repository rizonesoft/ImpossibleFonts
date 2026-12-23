"""The generated parts of README.md and site/index.html: numbers from the fonts and links to the family.

A part stands between `<!-- facts:NAME -->` and `<!-- /facts -->`. tools/site.py writes and checks them.
"""
import csv
import html
import json
import re
from pathlib import Path

import rebuild

README, INDEX, FAMILY = "README.md", "site/index.html", "site/family.json"
IODINE, GUIDE = "rizonesoft/Iodine", "families/iodine/docs/README.md"
MARK = re.compile(r"<!-- (/?)facts(?::([^>]*?))? -->")
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
# The fonts whose glyphs a tile counts, below families/<slug>/fonts. Every other tile counts ttf/<Name>-Regular.ttf.
COUNTED = {
    "bismuth": ["ttf/Bismuth8x12-Regular.ttf"],
    "francium": ["ttf/Francium-Medium.ttf"],
    "neodymium": ["otc/Neodymium-Regular.ttc"],
    "neon": ["ttf/Neon-Regular.ttf", "bitmap/Neon-Bitmap.ttf"],
    "silicon": ["ttf/SiliconText-Regular.ttf"],
    "tungsten-dings": ["ttf/TungstenDings-Regular.ttf", "ttf/TungstenDings2-Regular.ttf", "ttf/TungstenDings3-Regular.ttf"],
}
FIELDS = {"name", "short", "repository", "address", "linked", "header"}


def words(number):
    """A number below one hundred in words."""
    if not 0 <= number < 100:
        raise ValueError(f"no words for {number}")
    if number < 20:
        return WORDS[number]
    return TENS[number // 10] + ("-" + WORDS[number % 10] if number % 10 else "")


def document(root, name, kind, data=None):
    data = data or rebuild.child(root, name).read_bytes()
    data = json.loads(data, object_pairs_hook=rebuild.unique)
    if not isinstance(data, kind):
        raise ValueError(f"{name}: expected {kind.__name__}")
    return data


def members(root, data=None):
    """The family list, from the bytes of a new one when given. Its text goes into pages and its addresses are fetched, so each field has one narrow form."""
    found = document(root, FAMILY, list, data)
    for number, one in enumerate(found):
        if not isinstance(one, dict) or one.keys() != FIELDS or {type(one["linked"]), type(one["header"])} != {bool}:
            raise ValueError(f"{FAMILY}: record {number} needs {', '.join(sorted(FIELDS))}")
        forms = {"name": r"[A-Za-z0-9]+(?: [A-Za-z0-9]+)*", "short": r"[A-Za-z0-9]+(?: [A-Za-z0-9]+)*",
                 "repository": r"rizonesoft/[A-Za-z0-9-]+", "address": r"https://(?:[a-z0-9]+\.)?impossibleos\.co/"}
        for field, form in forms.items():
            if not isinstance(one[field], str) or len(one[field]) > 60 or not re.fullmatch(form, one[field]):
                raise ValueError(f"{FAMILY}: record {number} has an invalid {field}")
    for field in ("name", "repository", "address"):
        if len({one[field] for one in found}) != len(found):
            raise ValueError(f"{FAMILY}: a {field} stands twice")
    return found


def glyphs(root, name):
    if not re.fullmatch(r"families/[a-z0-9-]+/fonts/(?:ttf|otc|bitmap)/[A-Za-z0-9-]+\.(?:ttf|ttc)", name):
        raise ValueError(f"no font of this repository: {name}")
    from fontTools.ttLib import TTFont
    with TTFont(rebuild.child(root, name), fontNumber=0, lazy=True) as font:
        return f"{font['maxp'].numGlyphs:,}"


def slots(root):
    """How many of the documented code points Iodine fills, from the table of its build."""
    with rebuild.child(root, "families/iodine/docs/sources.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    asked = [row for row in rows if row["inventory"] == "base"]
    filled = sum(row["source"] != "empty" for row in asked)
    foreign = sum(row["source"] == "Fluent" for row in asked)
    drawn = "all with the drawings of Impossible Symbols" if not foreign else f"{foreign:,} of them with Fluent drawings"
    return (f"Covers {filled:,} of {len(asked):,} documented Segoe slots, {drawn}. "
            f"Includes {len(rows) - len(asked)} additional legacy aliases.")


def agreed(root):
    """The families of the catalogue and the fonts of the system pack, which must agree about the families."""
    families, fonts = document(root, "pack/families.json", dict)["families"], document(root, "system/manifest.json", dict)["fonts"]
    slugs, packed = [f["slug"] for f in families], {f["slug"] for f in fonts}
    if len(set(slugs)) != len(slugs):
        raise ValueError("pack/families.json: a family stands twice")
    odd = set(slugs) ^ packed
    if odd:
        raise ValueError(f"system/manifest.json: catalogue and system pack disagree about {', '.join(sorted(odd))}")
    return families, fonts


def values(root, listed=None):
    """What each part says, by its name. The glyphs of a font are read when a page asks for them."""
    families, fonts = agreed(root)
    linked = [one for one in members(root, listed) if one["linked"]]
    import showcase
    asked = showcase.windows_names(root)
    symbols = next((one["address"] for one in linked if one["repository"] == IODINE), None)
    named = "All symbols and their names"
    return {
        "families": str(len(families)),
        "families-in-words": words(len(families)).capitalize(),
        "files": str(len(fonts)),
        "matches": str(sum(f["width_claim"] == "exact" for f in families)),
        "family-markdown": " \u00b7 ".join(f"[{one['name']}]({one['address']})" for one in linked),
        "family-html": "".join(f'<a href="{html.escape(one["address"])}">{html.escape(one["short"])}</a>' for one in linked if one["header"]),
        "family-footer": " \u00b7 ".join(f'<a href="{html.escape(one["address"])}">{html.escape(one["short"])}</a>' for one in linked),
        "table": showcase.table(root),
        **{f"card {f['slug']}": showcase.card(root, f, asked[f["slug"]]) for f in families},
        "iodine-link": f'<a href="{html.escape(symbols)}">{named}</a>' if symbols else named,
    }


def strays(root):
    """Addresses of the family in hand-written guides that differ from the list. A person corrects them."""
    if not any(f["slug"] == "iodine" for f in document(root, "pack/families.json", dict)["families"]):
        return []
    right = [one["address"] for one in members(root) if one["repository"] == IODINE]
    named = re.findall(r"\]\((https://[^)\s]*impossibleos\.co[^)\s]*)\)", rebuild.child(root, GUIDE).read_text(encoding="utf-8"))
    return [] if right and named == right else [f"{GUIDE}: its link to the symbols is not the address of {FAMILY}"]


PARTS = {README: {"families", "files", "matches", "family-markdown"},
         INDEX: {"families-in-words", "matches", "family-html", "family-footer", "iodine-link", "table"}}


def fill(root, page, text, known):
    """The text with each part made anew. Every byte outside the parts stays."""
    pieces, seen, end, name = [], set(), 0, None
    for mark in MARK.finditer(text):
        closing, label = mark[1], mark[2]
        line = text.count("\n", 0, mark.start()) + 1
        if bool(closing) != (name is not None) or bool(closing) == bool(label):
            raise ValueError(f"{page}:{line}: a part opens or closes in the wrong place")
        if closing:
            pieces.append(known[name] if name in known else slots(root) if name == "slots iodine" else glyphs(root, name.removeprefix("glyphs ")))
            name, end = None, mark.start()
            continue
        if label in seen:
            raise ValueError(f"{page}:{line}: {label} stands twice")
        if label not in PARTS[page] and not (page == INDEX and label.startswith(("glyphs ", "card ", "slots "))):
            raise ValueError(f"{page}:{line}: unknown part {label}")
        pieces.append(text[end:mark.end()])
        seen.add(label)
        name = label
    if name is not None:
        raise ValueError(f"{page}: {name} is never closed")
    if "facts" in MARK.sub("", "".join(re.findall(r"<!--.*?-->", text, re.S))):
        raise ValueError(f"{page}: a damaged marker")
    missing = sorted(PARTS[page] - seen)
    if page == INDEX:
        counted = {f"glyphs families/{f['slug']}/fonts/{name}" for f in document(root, "pack/families.json", dict)["families"]
                   for name in COUNTED.get(f["slug"], [f"ttf/{f['name'].replace(' ', '')}-Regular.ttf"])}
        counted |= {label for label in known if label.startswith("card ")}
        counted |= {"slots iodine"} & {f"slots {label.removeprefix('card ')}" for label in known}
        missing += sorted(counted - seen)
        other = sorted(label for label in seen - counted if label.startswith(("glyphs ", "card ", "slots ")))
        if other:
            raise ValueError(f"{page}: a tile does not count {', '.join(other)}")
    if missing:
        raise ValueError(f"{page}: no part for {', '.join(missing)}")
    return "".join(pieces) + text[end:]


def pages(root, listed=None):
    """Both pages as they must be. Nothing is written."""
    import showcase
    root, known = Path(root), values(root, listed)
    showcase.grouped(root, rebuild.child(root, INDEX).read_bytes().decode("utf-8"))
    return {root / page: fill(root, page, rebuild.child(root, page).read_bytes().decode("utf-8"), known).encode()
            for page in PARTS}
