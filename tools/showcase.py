"""The periodic table of the start page, the small fonts of its tiles, and the family view of each specimen page.

site/elements.json says where an element stands and which group and sample style a family has. Everything else
comes from the catalogue, the manifest of the system pack and the fonts. tools/facts.py puts the table into
site/index.html, and tools/site.py writes the tile fonts.
"""
import base64
import hashlib
import html
import io
import json
import re
from pathlib import Path

import rebuild

ELEMENTS = "site/elements.json"
PLACES = {(row, column) for row, columns in {
    1: (1, 18), 2: (1, 2, *range(13, 19)), 3: (1, 2, *range(13, 19)), 4: range(1, 19), 5: range(1, 19),
    6: (1, 2, *range(4, 19)), 7: (1, 2, *range(4, 19)), 8: range(3, 18), 9: range(3, 18)}.items() for column in columns}
BREAKS = {"Manganese": "Manga\u00adnese", "Germanium": "Germa\u00adnium", "Molybdenum": "Molyb\u00addenum"}  # For narrow tiles.
PLAIN = "".join(map(chr, range(0x20, 0x7F)))
ARROW = "\u2190"  # What the bar and the family view write beyond ASCII.


def elements(root):
    """The file as it stands, with each record checked against the catalogue."""
    import facts
    data = facts.document(root, ELEMENTS, dict)

    def need(ok, reason):
        if not ok:
            raise ValueError(f"{ELEMENTS}: {reason}")

    need(data.keys() == {"elements", "groups", "families"}, "needs elements, groups and families")
    found = data["elements"]
    need([one.get("number") for one in found] == list(range(1, 119)), "needs the elements 1 to 118 in order")
    for one in found:
        need(one.keys() == {"number", "symbol", "name", "row", "column"} and re.fullmatch("[A-Z][a-z]?", str(one["symbol"]))
             and re.fullmatch("[A-Z][a-z]+", str(one["name"])), f"element {one['number']} is not complete")
    need({(one["row"], one["column"]) for one in found} == PLACES, "two elements share a place, or one stands outside the table")
    need(len({one["symbol"] for one in found}) == 118, "a symbol stands twice")
    families = {f["slug"]: f for f in facts.document(root, "pack/families.json", dict)["families"]}
    need(data["families"].keys() == families.keys(),
         f"families differ from the catalogue: {', '.join(sorted(data['families'].keys() ^ families.keys()))}")
    for slug, one in data["families"].items():
        need({"element", "group", "sample"} <= one.keys() <= {"element", "group", "sample", "sign"}, f"{slug} is not complete")
        need(one["group"] in data["groups"], f"{slug} has an unknown group")
        need(type(one["element"]) is int and 1 <= one["element"] <= 118, f"{slug} has no element")
        need(re.fullmatch("[A-Za-z0-9-]+", one["sample"]) and
             rebuild.child(root, f"families/{slug}/fonts/woff2/{one['sample']}.woff2").is_file(), f"{slug} has no style {one['sample']}")
        need(re.fullmatch("[0-9A-F]{4,5}", one.get("sign", "0000")), f"{slug} has an invalid sign")
    return data


def tile_name(slug):
    """The name that a page gives to the small font of a family."""
    return "T-" + slug


def windows_names(root):
    """The Windows names that lead to each family. The best known name stands first, as the catalogue tells it."""
    import facts
    catalogue = facts.document(root, "pack/families.json", dict)["families"]
    names, known = {f["slug"]: f["name"] for f in catalogue}, {f["slug"]: f["replaces"] for f in catalogue}
    stands = facts.document(root, "system/manifest.json", dict)["substitutes"]
    by_name = sorted(((name, slug) for slug, name in names.items()), key=lambda pair: -len(pair[0]))
    asked = {slug: [] for slug in names}
    for windows, ours in stands.items():
        slug = next((slug for name, slug in by_name if ours == name or ours.startswith(name + " ")), None)
        if slug is None:
            raise ValueError(f"system/manifest.json: {windows} leads to no family")
        asked[slug].append(windows)
    for slug, found in asked.items():
        found.sort(key=lambda name: (known[slug].find(name) < 0, known[slug].find(name), name))
    return asked


def card(root, family, windows):
    """The head of a card in the list. The names that only the search needs are not shown."""
    say, data = html.escape, elements(root)
    group = data["groups"][data["families"][family["slug"]]["group"]]
    more = f'<span class="names" hidden>{say(", ".join(windows))}</span>' if windows else ""
    return f'<h3>{say(family["name"])}</h3><p class="sub">{say(group)} \u00b7 replaces {say(family["replaces"])}</p>{more}'


def grouped(root, text):
    """Each family has one card, and it stands in its group. A new family needs its card first."""
    data, found, group = elements(root), {}, None
    for heading, kind, slug in re.findall(r'<h3 class="group">([^<]*)</h3>|<article class="card ([a-z]+)" id="([a-z0-9-]+)"', text):
        group = html.unescape(heading) if heading else group
        if slug:
            if slug in found:
                raise ValueError(f"site/index.html: {slug} has two cards")
            found[slug] = kind, group
    for slug, one in data["families"].items():
        if found.pop(slug, None) != (one["group"], data["groups"][one["group"]]):
            raise ValueError(f"site/index.html: {slug} has no card in the group {data['groups'][one['group']]}")
    if found:
        raise ValueError(f"site/index.html: a card without a family: {', '.join(sorted(found))}")


def table(root):
    """The table: a link for each family, a menu where families share an element, and faint empty places."""
    import facts
    data, say = elements(root), html.escape
    catalogue = facts.document(root, "pack/families.json", dict)["families"]
    names, asked = {f["slug"]: f["name"] for f in catalogue}, windows_names(root)
    at = {}
    for slug, one in data["families"].items():
        at.setdefault(one["element"], []).append(slug)

    def letters(slug, symbol):
        sign = data["families"][slug].get("sign")
        return f'<span class="s" style="font-family:\'{tile_name(slug)}\'">{f"&#x{sign};" if sign else say(symbol)}</span>'

    def called(slug):
        return f'<span class="nm">{say(" ".join(BREAKS.get(word, word) for word in names[slug].split()))}</span>'

    def line(slug):
        first = asked[slug][0] if asked[slug] else ""
        return f'<span class="r">{say(first)}</span>' if first else ""

    cells = []
    for one in data["elements"]:
        place = f'style="grid-area:{one["row"]}/{one["column"]}"'
        slugs = at.get(one["number"], [])
        number = f'<span class="z">{one["number"]}</span>'
        if not slugs:
            cells.append(f'<span class="e" {place} aria-hidden="true">{one["symbol"]}</span>')
            continue
        group = data["families"][slugs[0]]["group"]
        if len(slugs) == 1:
            slug = slugs[0]
            cells.append(f'<a class="t {group}" {place} href="{slug}/" data-family="{slug}">{number}{letters(slug, one["symbol"])}'
                         f'{called(slug)}{line(slug)}</a>')
            continue
        items = "".join(f'<li><a href="{slug}/" data-family="{slug}" style="font-family:\'{tile_name(slug)}\'">{say(names[slug])}</a></li>'
                        for slug in slugs)
        cells.append(f'<details class="t {group}" {place} data-family="{slugs[0]}"><summary>{number}{letters(slugs[0], one["symbol"])}'
                     f'{called(slugs[0])}<span class="r">{facts.words(len(slugs))} families</span></summary>'
                     f'<ul>{items}</ul></details>')
    key = "".join(f'<span class="{group}">{say(label)}</span>' for group, label in data["groups"].items())
    cells.append('<div class="show" aria-hidden="true"><span class="big"></span><span class="who"></span><span class="for"></span></div>')
    return ('<div class="ptable">' + "\n".join(cells) + "</div>\n" + f'<div class="key">{key}</div>')


def tile_font(data, sign, more=""):
    """The letters of ASCII, the sign of the tile and the fixed sample of a family as a WOFF2 of its own."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    with TTFont(io.BytesIO(data), recalcTimestamp=False) as font:
        wanted = set(map(ord, PLAIN + more)) | {ord(c) + 0xF000 for c in PLAIN}
        if sign:
            wanted.add(int(sign, 16))
        known = set().union(*(t.cmap.keys() for t in font["cmap"].tables))
        if sign and int(sign, 16) not in known:
            raise ValueError(f"the font has no sign {sign}")
        options = subset.Options(layout_features=["*"], notdef_outline=True, hinting=False, symbol_cmap=True, drop_tables=["EBDT", "EBLC", "EBSC"])
        cut = subset.Subsetter(options)
        cut.populate(unicodes=wanted & known)
        cut.subset(font)
        font.flavor = "woff2"
        out = io.BytesIO()
        font.save(out)
    return out.getvalue()


def script(root):
    """tools/site/showcase.js with the letters of Selenium UI in it, so the view has its words without one more font file."""
    root = Path(root)
    text = (root / "tools/site/showcase.js").read_text(encoding="utf-8")
    place = "const FACES = {};"
    if text.count(place) != 1:
        raise ValueError(f"tools/site/showcase.js: expected one {place}")
    faces = {weight: base64.b64encode(tile_font((root / f"families/selenium-ui/fonts/woff2/SeleniumUI-{name}.woff2").read_bytes(), None, ARROW)).decode()
             for weight, name in ((400, "Regular"), (600, "Semibold"))}
    return text.replace(place, f"const FACES = {json.dumps(faces)};").encode()


def tiles(root, samples=None):
    """The tile font of each family, by its place in the site."""
    root = Path(root)
    return {f"site/assets/tiles/{slug}.woff2": tile_font(
        rebuild.child(root, f"families/{slug}/fonts/woff2/{one['sample']}.woff2").read_bytes(), one.get("sign"),
        (samples or {}).get(slug, "")) for slug, one in elements(root)["families"].items()}


# The faces of Neodymium that have no web font of their own are shown in some letters. Each region has its own sample.
REGIONS = {
    "SC": "设置 › 显示 › 缩放与布局", "TC": "設定 › 顯示 › 縮放與版面配置",
    "HK": "設定 › 顯示 › 縮放及版面配置", "JP": "設定 › ディスプレイ › 拡大縮小",
    "KR": "설정 › 디스플레이 › 배율 및 레이아웃",
}
# The characters of each regional web font, as a digest of their list. A release that changes them changes this line.
CHARACTERS = {
    "NeodymiumSC-VF": "27394bcee43ef3d9",
    "NeodymiumTC-VF": "410398db39ea6d09",
    "NeodymiumHK-VF": "76686fae349ae1c0",
    "NeodymiumJP-VF": "bb6415ca9d2217f5",
    "NeodymiumKR-VF": "420410a087bbdec4",
}
NO_WEB_FONT = {"Neon-Bitmap"}  # Bitmaps for old Windows programs. The browser uses the colour font.
HEAVY = 1_000_000  # A larger file has a button that says its size, unless the specimen of the page loads it anyway.
WORDS = {
    "Latn": "Hamburgefonstiv", "Cyrl": "Съешь ещё этих булок", "Grek": "Ξεσκεπάζω την ψυχή", "Hebr": "דג סקרן שט בים",
    "Arab": "نص حكيم له سر", "Armn": "Բարեւ աշխարհ", "Geor": "გამარჯობა მსოფლიო", "Thai": "เป็นมนุษย์สุดประเสริฐ", "Kana": "アイウエオ",
    "Hira": "いろはにほへと", "Hani": "天地玄黄宇宙洪荒", "Hang": "다람쥐 헌 쳇바퀴", "Deva": "ऋषियों को सताने", "Copt": "ϣⲟⲣⲡ",
}
PANGRAM = "The quick brown fox jumps over the lazy dog 0123456789"


def nothing():
    """A font in which each character is empty and seven em wide. It tells the page which letters another font lacks."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import otTables
    build = FontBuilder(1000, isTTF=True)
    build.setupGlyphOrder([".notdef", "wide"])
    build.setupCharacterMap({})
    pen = TTGlyphPen(None)  # A contour without an area, because a font needs at least one.
    pen.moveTo((0, 0))
    pen.lineTo((0, 0))
    pen.lineTo((0, 0))
    pen.closePath()
    dot = pen.glyph()
    build.setupGlyf({".notdef": dot, "wide": dot})
    build.setupHorizontalMetrics({".notdef": (7000, 0), "wide": (7000, 0)})
    build.setupHorizontalHeader(ascent=800, descent=-200)
    build.setupNameTable({"familyName": "Impossible Nothing", "styleName": "Regular"})
    build.setupOS2()
    build.setupPost()
    many = CmapSubtable.newSubtable(13)
    many.platformID, many.platEncID, many.language = 3, 10, 0
    many.cmap = dict.fromkeys([*range(0x20, 0xD800), *range(0xE000, 0xFFFE), *range(0x10000, 0x20000), *range(0x20000, 0x32000)], "wide")
    first = CmapSubtable.newSubtable(4)
    first.platformID, first.platEncID, first.language, first.cmap = 3, 1, 0, {0x20: "wide"}
    font = build.font
    font["cmap"].tables = [first, many]
    # Browsers take the width of a mark away. A mark is a mark here only if this table says so, and it says that it is a letter.
    gdef = newTable("GDEF")
    gdef.table = otTables.GDEF()
    gdef.table.Version = 0x00010000
    gdef.table.GlyphClassDef = otTables.GlyphClassDef()
    gdef.table.GlyphClassDef.classDefs = {"wide": 1}
    gdef.table.AttachList = gdef.table.LigCaretList = gdef.table.MarkAttachClassDef = None
    font["GDEF"] = gdef
    font["head"].created = font["head"].modified = 3_600_000_000
    font.recalcTimestamp = False
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def mono_samples(root):
    """The five Mono faces of Neodymium in the letters of ASCII and of all regions."""
    from fontTools import subset
    from fontTools.ttLib import TTCollection
    found, text = {}, PLAIN + PANGRAM + "".join(REGIONS.values())
    with TTCollection(rebuild.child(Path(root), "families/neodymium/fonts/otc/Neodymium-Regular.ttc"), lazy=True) as faces:
        for font in faces.fonts:
            name = font["name"].getDebugName(1)
            if " Mono " not in name:
                continue
            font.recalcTimestamp = False
            cut = subset.Subsetter(subset.Options(layout_features=["*"], notdef_outline=True, hinting=False, name_IDs=["*"]))
            cut.populate(text=text)
            cut.subset(font)
            font.flavor = "woff2"
            out = io.BytesIO()
            font.save(out)
            found[name.replace(" ", "")] = out.getvalue()
    return found


def step(low, high, value):
    """A step of the slider that reaches both ends and the start. Without one, the slider moves freely."""
    for one in (1, 0.5, 0.1, 0.01):
        if (high - low) / one >= 20 and all(abs(part / one - round(part / one)) < 1e-6 for part in (high - low, value - low)):
            return one
    return "any"


def style(path, data):
    """What the view says about one font file, read from the font."""
    from fontTools.ttLib import TTFont
    with TTFont(io.BytesIO(data), lazy=True) as font:
        name = font["name"].getDebugName
        family, kind = name(16) or name(1), name(17) or name(2)
        one = {"file": path, "label": family if kind == "Regular" else f"{family} {kind}", "bytes": len(data)}
        known = [name(1), name(2), name(4)]
        if "fvar" in font:
            # A font that rests at Thin starts at Regular here, as every other family does.
            one["axes"] = [{"tag": a.axisTag, "name": name(a.axisNameID), "min": a.minValue, "max": a.maxValue,
                            "value": 400 if a.axisTag == "wght" and a.minValue <= 400 <= a.maxValue else a.defaultValue} for a in font["fvar"].axes]
            for axis in one["axes"]:
                axis["step"] = step(axis["min"], axis["max"], axis["value"])
            if any(a.axisTag == "wght" and a.defaultValue != 400 for a in font["fvar"].axes):
                one["label"] = family
            one["label"] += "" if "Variable" in one["label"] else " Variable"
        cmap = set().union(*(t.cmap.keys() for t in font["cmap"].tables))
        os2 = font["OS/2"]
        order = ("fvar" in font, os2.usWidthClass != 5, bool(os2.fsSelection & 1), abs(os2.usWeightClass - 400), path)
    return one, known, cmap, order


def scripts(cmaps, names):
    """A sample of each script, in letters of the first style that has them, and the styles that hold them all."""
    from fontTools import unicodedata
    found = []
    for script in names:
        for cmap in cmaps:
            text = WORDS.get(script, "")
            if not text or not {ord(c) for c in text if not c.isspace()} <= cmap:
                text = "".join(chr(c) for c in sorted(cmap) if unicodedata.script(chr(c)) == script and unicodedata.category(chr(c)) in
                               ("Lo", "Lu", "Ll"))[:14]
            if text:
                need = {ord(c) for c in text if not c.isspace()}
                found.append((script, unicodedata.script_name(script).replace("_", " "), text, [n for n, held in enumerate(cmaps) if need <= held]))
                break
    return found


def view(root, slug, files, fixed=None):
    """The view as a shadow root. files gives the address of each font file of the family, seen from its page."""
    import facts
    say = html.escape
    record = next(f for f in facts.document(root, "pack/families.json", dict)["families"] if f["slug"] == slug)
    manifest = facts.document(root, "system/manifest.json", dict)
    chosen = elements(root)["families"][slug]["sample"]
    read = {path: style(address, data) for path, (address, data) in files.items()}
    ranked = sorted(read, key=lambda path: (Path(path).stem.startswith("sample "), Path(path).stem != chosen, read[path][3]))
    names = {name for _, known, _, _ in read.values() for name in (known[0], known[2])}
    styles, start = [], 0
    for path in ranked:
        one, known, _, _ = read[path]
        windows = []
        for theirs, ours in manifest["substitutes"].items():
            if ours in (known[0], known[2]) and "axes" not in one:
                windows.append(theirs if known[1] == "Regular" or ours == known[2] else f"{theirs} {known[1]}")
            elif f"{ours} Variable" == known[0] and "axes" in one:  # Neodymium has its regions as variable web fonts alone.
                windows.append(theirs)
            elif ours == record["name"] and Path(path).stem == chosen and ours not in names:  # Bismuth: one font file of ten sizes.
                windows.append(theirs)
        styles.append({**one, **({"windows": windows} if windows else {}), **({"heavy": True} if len(files[path][1]) > HEAVY and files[path][0].startswith("../") else {})})
        if Path(path).stem.startswith("sample "):
            styles[-1]["label"] += ", sample letters"
            start = len(styles) - 1 if Path(path).stem == f"sample {chosen.removesuffix('-VF')}" else start
        region = re.match("Neodymium (?:UI |Mono )?(SC|TC|HK|JP|KR)\\b", one["label"])
        if region:
            styles[-1]["sample"] = REGIONS[region[1]]
    cmap = read[ranked[0]][2]
    codes = sorted({code for f in manifest["fonts"] if f["slug"] == slug for face in f.get("faces", []) for code in face["scripts"]})
    letters = scripts([read[path][2] for path in ranked], codes)
    latin = {ord("a"), ord("Z")} <= cmap or {0xF061, 0xF05A} <= cmap
    signs = "".join(chr(code) for code in sorted(cmap) if code > 0xFF)[:12]
    sample = PANGRAM if latin and not fixed else fixed or (letters[0][2] if letters else signs)
    data = {"name": record["name"], "sample": sample, "word": "Handgloves 28" if latin and not fixed else sample[:16], "start": start,
            "none": "../assets/none.woff2", "styles": styles}
    packed = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    options = "".join(f'<option value="{n}">{say(one["label"])}</option>' for n, one in enumerate(styles))
    links = "".join(f'<li><a href="{say(one["file"])}" download>{say(one["label"])}</a></li>' for one in styles if "sample letters" not in one["label"])
    tries = ""
    for script, label, text, held in letters:
        only = "" if len(held) == len(styles) else f' data-styles="{" ".join(map(str, held))}"'  # The slanted Tellurium Mono has no Hebrew.
        tries += f'<button type="button" data-script="{script}" data-sample="{say(text)}"{only}>{say(label)}</button>'
    light = [one["bytes"] for one in styles if "heavy" not in one]  # What the button shows. A heavy font has a button of its own.
    licences = " ".join(f'<a href="{say(name)}">{say(name)}</a>' for name in record["licence_files"]
                        if name != "AUTHORS" and not name.startswith("CHANGES-"))
    p = 'data-ifv="{}"'.format
    return f'''<div id="ifv"><template shadowrootmode="open"><link rel="stylesheet" href="../assets/showcase.css">
<section aria-label="Try {say(record["name"])}">
<h2>Try {say(record["name"])}</h2>
<div class="row"><label>Style <select {p("style")}>{options}</select></label>
<label>Size <input type="range" min="9" max="160" value="32" {p("size")}> <output {p("px")}>32px</output></label>
<button type="button" {p("reset")}>Start again</button></div>
<div class="row axes" {p("axes")}></div>
<label class="text">Your text <textarea rows="2" spellcheck="false" {p("text")}>{say(sample)}</textarea></label>
<p class="note"><span role="status" {p("state")}></span> <button type="button" hidden {p("heavy")}></button><button type="button" hidden {p("retry")}>Try again</button></p>
<div class="sheet" tabindex="0" role="group" aria-label="Your text in {say(record["name"])}"><div class="out" {p("out")}></div><div class="over" aria-hidden="true" hidden {p("over")}></div></div>
<p class="note" role="status" {p("missing")}></p>
<div class="row" role="group" aria-label="Scripts">{tries}</div>
<div class="row" hidden {p("overlay")}><label>Windows font <select {p("windows")}></select></label>
<button type="button" aria-pressed="false" {p("lay")}>Lay the font of this computer over it</button> <span role="status" {p("difference")}></span></div>
<p{" hidden" if len(light) < 2 else ""}><button type="button" aria-expanded="false" {p("all")}>Show {"all " if len(light) == len(styles) else ""}{len(light)} styles, {sum(light) / 1e6:.1f} MB</button></p>
<ul class="every" hidden {p("every")}></ul>
<details><summary>Font files and licence</summary><ul class="files">{links}</ul><p>Licence: {licences}</p></details>
</section><script type="application/json">{packed}</script></template></div>'''


def styles(root):
    """Each web font of each family with the desktop font that it is made from, as (slug, style, web font, desktop font, face).

    A static style has the same file name. A variable font is found by its full name, because its files are named differently.
    A desktop font without its web font has None in its place."""
    import facts
    from fontTools.ttLib import TTCollection, TTFont
    root, found = Path(root), []
    for family in facts.document(root, "pack/families.json", dict)["families"]:
        slug, fonts = family["slug"], root / "families" / family["slug"] / "fonts"
        static = {path.stem: path for path in sorted(fonts.rglob("*")) if path.suffix in (".ttf", ".otf")}
        by_name = {}

        def names(path):
            """The full name of each face with its number. A font that cannot be read has none, and its web font then stands alone."""
            try:
                if path.suffix == ".ttc":
                    with TTCollection(path, lazy=True) as faces:
                        return [(face["name"].getDebugName(4), number) for number, face in enumerate(faces.fonts)]
                with path.open("rb") as stream, TTFont(stream, lazy=True) as font:
                    return [(font["name"].getDebugName(4), None)]
            except Exception:  # fontTools raises many kinds for a damaged font.
                return []

        for path in sorted((fonts / "variable").glob("*")):
            by_name.update({name: (path, number) for name, number in names(path)})
        for path in sorted((fonts / "woff2").glob("*.woff2")):
            if path.stem in static:
                found.append((slug, path.stem, path, static[path.stem], None))
                continue
            name = next((name for name, _ in names(path)), None)
            found.append((slug, path.stem, path, *by_name.pop(name, (None, None))))
        used = {(path, face) for _, _, _, path, face in found}
        found += [(slug, stem, None, path, None) for stem, path in static.items() if (path, None) not in used and stem not in NO_WEB_FONT]
        # The UI faces of Neodymium differ from the regions in their line alone, and the site shows them in some letters.
        found += [(slug, name, None, path, number) for name, (path, number) in by_name.items()
                  if number is not None and " UI " not in name]
    return found


def drift(root, outlines=False):
    """Each web font that is not its desktop font any more, as (style, what is wrong). The outlines take minutes, so only the daily job reads them."""
    from fontTools.ttLib import TTFont

    def same_drawings(web, desktop, face):
        """Each character of a regional font at both ends of its axis."""
        import uharfbuzz as hb
        out, points = io.BytesIO(), hb.DrawFuncs()
        with TTFont(web, lazy=True, recalcBBoxes=False, recalcTimestamp=False) as font:
            codes, font.flavor = sorted(font.getBestCmap()), None
            font.save(out, reorderTables=False)
        points.set_move_to_func(lambda *part: part[-1].append(part[:-1]))
        points.set_line_to_func(lambda *part: part[-1].append(part[:-1]))
        points.set_quadratic_to_func(lambda *part: part[-1].append(part[:-1]))
        points.set_cubic_to_func(lambda *part: part[-1].append(part[:-1]))
        points.set_close_path_func(lambda path: path.append(None))
        pair = hb.Font(hb.Face(out.getvalue())), hb.Font(hb.Face(hb.Blob.from_file_path(str(desktop)), face or 0))
        for weight in (100, 900):
            for font in pair:
                font.set_variations({"wght": weight})
            for code in codes:
                paths = [], []
                for font, path in zip(pair, paths):
                    font.draw_glyph(font.get_nominal_glyph(code) or 0, points, path)
                if paths[0] != paths[1]:
                    return False
        return True

    def drawn(font):
        digest, table = hashlib.sha256(), font["glyf"]
        for name in font.getGlyphOrder():
            points, ends, flags = table[name].getCoordinates(table)
            digest.update(repr((list(points), list(ends), [flag & 1 for flag in flags])).encode())
        return digest.digest()

    faults = []
    for slug, name, web, desktop, face in styles(root):
        if desktop is None:
            faults.append((name, f"{slug} {name}: a web font without a desktop font"))
            continue
        if web is None:
            faults.append((name, f"{slug} {name}: {desktop.relative_to(root).as_posix()} has no web font"))
            continue
        try:
            with TTFont(web, lazy=True) as ours, TTFont(desktop, fontNumber=-1 if face is None else face, lazy=True) as right:
                if "CFF2" in right:  # Neodymium: the web fonts are regional parts of one large font.
                    known, more, wide = ours.getBestCmap(), right.getBestCmap(), right["hmtx"]
                    same = all(ours.reader[tag] == right.reader[tag] for tag in ("name", "fvar")) and all(
                        code in more and ours["hmtx"][glyph][0] == wide[more[code]][0] for code, glyph in known.items())
                    same = same and hashlib.sha256(json.dumps(sorted(known)).encode()).hexdigest()[:16] == CHARACTERS.get(name)
                    same = same and (not outlines or same_drawings(web, desktop, face))
                else:
                    loose = {"glyf", "loca", "head", "DSIG"}  # WOFF2 packs the outlines anew.
                    same = set(ours.reader.keys()) - loose == set(right.reader.keys()) - loose
                    same = same and all(ours.reader[tag] == right.reader[tag] for tag in set(right.reader.keys()) - loose)
                    if same and outlines and "glyf" in right:
                        same = drawn(ours) == drawn(right)
        except Exception as error:  # fontTools raises many kinds for a damaged font, and each is a fault of this style.
            faults.append((name, f"{slug} {name}: a font cannot be read ({type(error).__name__})"))
            continue
        if not same:
            faults.append((name, f"{slug} {name}: the web font differs from {desktop.relative_to(root).as_posix()}"))
    return faults


def named(path):
    """A file of the site by its family and style, for a message."""
    slug, _, name = path.removeprefix("type/").partition("/")
    if path.startswith("assets/tiles/"):
        return f"{path} ({Path(path).stem}, the letters of its tile)"
    return f"{path} ({slug}, {Path(name).stem})" if name.endswith(".woff2") and slug != "assets" else path
