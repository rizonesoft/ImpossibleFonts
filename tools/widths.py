"""Check the public width ledger against the selected, freshly verified private measurements."""

from datetime import date
from fractions import Fraction
import hashlib
import json
import os
import re
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from fontTools.unicodedata import category, script

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import measure

WEB_NAMES = {
    "Silicon[opsz,wght]": "Silicon-VF",
    "Silicon-Italic[opsz,wght]": "Silicon-Italic-VF",
    "NickelMono[wght]": "NickelMono-Variable",
    "NickelMono-Italic[wght]": "NickelMono-VariableItalic",
}


class Discrepancy(ValueError):
    """Only messages constructed from approved public labels belong here."""


def layout(font, slots=None):
    if slots is None:
        cmap = font.getBestCmap()
    else:
        table = font["cmap"].getcmap(3, 0)
        if not table or any(0xF000 + slot not in table.cmap for slot in slots):
            raise ValueError("missing symbol slot")
        cmap = {slot: table.cmap[0xF000 + slot] for slot in slots}
    if not cmap:
        raise ValueError("empty character map")
    os2, hh, metrics = font["OS/2"], font["hhea"], font["hmtx"]
    return dict(upm=font["head"].unitsPerEm,
                glyph_ids={str(cp): font.getGlyphID(name) for cp, name in cmap.items()},
                widths={str(cp): metrics[name][0] for cp, name in cmap.items()},
                hhea=[hh.ascent, hh.descent, hh.lineGap],
                typo=[os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap],
                win=[os2.usWinAscent, os2.usWinDescent], fsSel=os2.fsSelection)


GERMANIUM_MARKS = (0x300, 0x301, 0x302, 0x306, 0x308, 0x30B, 0x30C, 0x326)


def check_marks(face, ref):
    a, b = face["widths"], ref["widths"]
    differences = {cp for cp in a.keys() & b.keys() if a[cp] * ref["upm"] != b[cp] * face["upm"]}
    if differences != set(map(str, GERMANIUM_MARKS)) or any(a[cp] for cp in differences):
        raise Discrepancy("Germanium combining mark exceptions changed")


def compare(face, ref):
    shared = face["widths"].keys() & ref["widths"].keys()
    if not shared:
        raise ValueError("no shared characters")
    a, b = face["upm"], ref["upm"]
    deltas = [abs(face["widths"][cp] * b - ref["widths"][cp] * a) for cp in shared]
    equal = deltas.count(0)
    fields = [x * b == y * a for key in ("hhea", "typo", "win")
              for x, y in zip(face[key], ref[key], strict=True)]
    fields.append(face["fsSel"] & 128 == ref["fsSel"] & 128)
    return equal, len(shared) - equal, str(Fraction(max(deltas), a*b)), "".join("=" if v else "!" for v in fields)


def files(folder):
    found = {".ttf": {}, ".woff2": {}}
    for root, dirs, names in os.walk(folder, onerror=fail):
        if any((Path(root) / d).is_symlink() for d in dirs):
            raise ValueError("linked directory")
        for name in names:
            path = measure.regular_input(Path(root) / name)
            if path.suffix in found:
                group = found[path.suffix]
                if path.stem in group:
                    raise ValueError("duplicate style")
                group[path.stem] = path
    return found[".ttf"], found[".woff2"]


def fail(error):
    raise error


def check_version(font, expected, style):
    names = [record.toUnicode() for record in font["name"].names if record.nameID == 5]
    version = re.compile(r"Version " + re.escape(expected) + r"(?:$|[; ])")
    if (f"{font['head'].fontRevision:.3f}" != expected or
            not names or not all(version.match(name) for name in names)):
        raise Discrepancy(f"{style}: font version differs")


def layouts(folder, slug, styles, version, errors=None):
    desktop, web = files(folder)
    if desktop.keys() != styles.keys() or web.keys() != {WEB_NAMES.get(s, s) for s in styles}:
        raise Discrepancy(f"{slug}: style inventory differs")
    result = {}
    for style in sorted(styles):
        slots = measure.slots_for(slug, style)
        with TTFont(desktop[style], lazy=True) as ttf, TTFont(web[WEB_NAMES.get(style, style)], lazy=True) as woff:
            if ttf.flavor or woff.flavor != "woff2":
                raise Discrepancy(f"{style}: wrong container")
            check_version(ttf, version, style)
            check_version(woff, version, style)
            face = layout(ttf, slots)
            if face != layout(woff, slots):
                message = f"{style}: desktop and web layout differ"
                if errors is None:
                    raise Discrepancy(message)
                errors.append(message)
            result[style] = face
    return result


def fingerprint(faces):
    # Only public font data enters this digest.
    return hashlib.sha256(measure.encode(faces)).hexdigest()


def catalogue(root):
    path = measure.regular_input(root / "pack/families.json")
    return measure.unique((f["slug"], f) for f in json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=measure.unique)["families"])


def check_public(folder, family):
    slug = family["slug"]
    faces = layouts(folder, slug, family["measured_from"], family["version"])
    if fingerprint(faces) != family["layout_sha256"]:
        raise Discrepancy(f"{slug}: public layout changed")


def letter_counts(face, ref, script_code):
    """Count public letters in a claimed script and compare every one."""
    codes = [cp for cp in face["widths"] if script(chr(int(cp))) == script_code
             and category(chr(int(cp))).startswith("L")]
    if not codes or any(cp not in ref["widths"] for cp in codes):
        raise ValueError("incomplete shared script")
    equal = sum(face["widths"][cp] * ref["upm"] == ref["widths"][cp] * face["upm"] for cp in codes)
    return equal, len(codes)


def greek_count(face, reference):
    # The legacy ohm sign is also classified Grek. Verify its width, but
    # never let it replace one of the required monotonic letters in the count.
    required = {str(ord(c)) for c in "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"}
    equal, total = letter_counts(face, reference, "Grek")
    if equal != total or not required <= face["widths"].keys() & reference["widths"].keys():
        raise Discrepancy("incomplete monotonic Greek match")
    return len(required)


DISPLAY_LETTERS = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψωΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"
DISPLAY_SIGNS = "\u037e\u0384\u0385\u0387"
# Reviewed per style: the letters and signs with another advance than the original, and those that the original lacks,
# each with the character whose advance it takes.
UNPAIRED = {"Ѝ": "И", "ѝ": "и", "\u02bc": "\u2019"}
DISPLAY = {
    **{f"Barium-{weight}{width}": ("", {}) for weight in ("Light", "SemiLight", "Regular", "SemiBold", "Bold")
       for width in ("", "SemiCondensed", "Condensed") if weight != "Regular" or not width},
    "Barium-SemiCondensed": ("", {}), "Barium-Condensed": ("", {}),
    **{f"Copper-{style}": ("", UNPAIRED) for style in ("Regular", "Italic", "Bold", "BoldItalic")},
    # Anton's own U+02BC stays as released.
    "Iridium-Regular": ("", {**UNPAIRED, "\u02bc": "\u02bc"}),
    **{f"Francium-{style}": ("", {}) for style in ("Book", "BookItalic", "Medium", "MediumItalic", "MediumCond", "Demi",
                                                   "DemiItalic", "DemiCond", "Heavy", "HeavyItalic")},
}


def display_count(style, face, reference):
    """Count the letters of a display style that match. Only the reviewed differences and gaps are allowed."""
    changed, lacking = DISPLAY[style]
    letters = DISPLAY_LETTERS
    signs = DISPLAY_SIGNS
    if not style.startswith("Francium"):
        upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
        letters += upper + upper.lower()
        signs += "\u02bc"
    own, theirs = face["widths"], reference["widths"]
    if any(str(ord(c)) not in own for c in letters + signs):
        raise Discrepancy("incomplete display inventory")
    if {c for c in letters + signs if str(ord(c)) not in theirs} != set(lacking):
        raise Discrepancy("changed letters without a counterpart")
    if any(own[str(ord(c))] != own[str(ord(base))] for c, base in lacking.items()):
        raise Discrepancy("incorrect advance of a letter without a counterpart")
    shared = [c for c in letters + signs if c not in lacking]
    if {c for c in shared
            if own[str(ord(c))] * reference["upm"] != theirs[str(ord(c))] * face["upm"]} != set(changed):
        raise Discrepancy("changed display letters")
    return sum(c not in lacking and c not in changed for c in letters), len(letters)


def cyrillic_count(face, reference, *, grave_from_base=False):
    # Modern Russian plus the distinct letters used by the other five languages.
    upper = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЃЄЅІЇЈЉЊЋЌЍЎЏҐ"
    required = {str(ord(char)) for char in upper + upper.lower()}
    if grave_from_base:
        # Georgia, Bookman Old Style and Century Schoolbook have no Cyrillic I with grave. Audit the two unpaired
        # advances independently before counting shared letters.
        widths = face["widths"].copy()
        for accented, base in zip("Ѝѝ", "Ии"):
            key = str(ord(accented))
            if (key in reference["widths"] or key not in widths
                    or widths.pop(key) != widths.get(str(ord(base)))):
                raise Discrepancy("incorrect Cyrillic I with grave")
            required.remove(key)
        face = dict(face, widths=widths)
    if not required <= face["widths"].keys() & reference["widths"].keys():
        raise Discrepancy("incomplete Cyrillic inventory")
    if letter_counts(face, reference, "Cyrl") != (len(required), len(required)):
        raise Discrepancy("incomplete Cyrillic match")
    return len(required)


def rows(family, faces, records):
    entries = []
    direct = []
    for style, ref in family["measured_from"].items():
        if ref is None:
            entries.append(f"| {style} | unpaired | null | null | null | null |")
            continue
        record = records[style]
        if family["slug"] == "germanium":
            check_marks(faces[style], record)
        equal, different, largest, line = compare(faces[style], record)
        kind = "borrowed" if record.get("borrowed") else "direct"
        if kind == "direct":
            direct.append((equal, different, largest, line))
        entries.append(f"| {style} | {kind} | {equal} | {different} | {largest} | {line} |")
    if not direct:
        raise ValueError("missing direct measurements")
    return ("partial" if any(row[1] for row in direct) else "exact"), entries, summary(family["slug"], direct)


def summary(slug, direct):
    """Describe per-style results without counting borrowed or unpaired faces."""
    def span(seq):
        return str(min(seq)) if min(seq) == max(seq) else f"{min(seq)} to {max(seq)}"

    n = len(direct)
    equal = [item[0] for item in direct]
    totals = [item[0] + item[1] for item in direct]
    chars = "slots" if slug in ("sulfur-symbol", "rhodium-web", "tungsten-dings") else "characters"
    if len(set(totals)) == 1:
        text = f"{span(equal)} of {totals[0]} shared {chars} match in width"
    else:
        text = f"{span(equal)} shared {chars} match in width per style"
    text += f" across {n} directly compared style" + ("s" if n > 1 else "") + "."
    text += " All line fields match." if all(row[3] == "=========" for row in direct) else " Some line fields differ."
    return text + {
        "vanadium": " ExtraLight borrows Regular.",
        "argon-rounded": " Only Bold has a direct counterpart.",
        "sulfur-symbol": " The added Euro has no counterpart.",
        "copper": " Light has no direct counterpart.",
        "thallium": " Only Regular and Bold have counterparts.",
    }.get(slug, "")


def report(root, records, day):
    sections = []
    coverage = {}
    errors = []
    count = 0
    for slug, family in catalogue(root).items():
        if slug not in measure.REFERENCE_FAMILIES:
            if family["width_claim"] != "none":
                raise Discrepancy("unexpected claim for an unmeasured family")
            continue
        faces = layouts(root / "families" / slug / "fonts", slug, family["measured_from"], family["version"], errors)
        # One aggregate over shared public characters only. No widths, private
        # identifiers, or characters absent from the public fonts enter it.
        for style, face in faces.items():
            if family["measured_from"][style] is not None:
                coverage[style] = sorted(face["widths"].keys() & records[style]["widths"].keys())
        claim, entries, text = rows(family, faces, records)
        count += claim == "exact"
        digest = fingerprint(faces)
        if family["width_claim"] != claim or family["widths"] != text or family["layout_sha256"] != digest:
            errors.append(slug)
        if slug in ("selenium-ui", "calcium", "germanium"):
            for style, face in faces.items():
                if family["measured_from"][style] is not None:
                    total = greek_count(face, records[style])
                    entries.extend(["", f"{style} matches all {total} monotonic Greek letters."])
                    count_cyrl = cyrillic_count(face, records[style], grave_from_base=slug == "germanium")
                    shared = "shared " if slug == "germanium" else ""
                    entries.extend(["", f"{style} matches all {count_cyrl} {shared}Cyrillic letters."])
        if slug == "nickel-mono":
            for style, face in faces.items():
                if family["measured_from"][style] is not None:
                    entries.extend(["", f"{style} matches all {cyrillic_count(face, records[style])} Cyrillic letters."])
        if slug in ("platinum", "boron", "cerium"):
            for style, face in faces.items():
                total = cyrillic_count(face, records[style], grave_from_base=slug != "platinum")
                shared = "" if slug == "platinum" else "shared "
                entries.extend(["", f"{style} matches all {total} {shared}Cyrillic letters."])
        if slug in ("barium", "copper", "iridium", "francium"):
            for style, face in faces.items():
                if family["measured_from"][style] is not None:
                    equal, total = display_count(style, face, records[style])
                    kind = "Greek" if slug == "francium" else "Greek and Cyrillic"
                    entries.extend(["", f"{style} matches {equal} of {total} {kind} letters."])
        if slug == "cesium":
            # The guide makes a separate per-style assertion for this alphabet.
            for style in faces:
                equal, total = letter_counts(faces[style], records[style], "Cyrl")
                entries.extend(["", f"{style} matches {equal} of {total} shared Cyrillic letters."])
                if equal != total:
                    errors.append(style)
        sections.extend([f"## {family['name']} {family['version']} ({claim})", "",
                         f"Public layout SHA-256 \x60{digest}\x60", "",
                         "| Style | Source | Equal | Different | Max em | Lines |",
                         "| --- | --- | ---: | ---: | ---: | --- |", *entries, ""])
    header = ["# Widths and line metrics", "", f"Measured on {date.fromisoformat(day).isoformat()}.",
              "", f"{count} families match every shared advance across directly compared styles. "
              "The counts cover the listed desktop and web pairs. Variable files use the default instance. "
              "A match does not guarantee the same line breaks. Kerning, shaping and fallback also affect layout.",
              "", "Exact means every shared advance matches. Partial means at least one differs. "
              "Unpaired styles have no counterpart. Borrowed styles use another style's measurements. "
              "Neither contributes to the family verdict. For symbol faces the comparison uses public Windows slots.",
              "", "Max em is the largest absolute advance difference as a fraction of an em. "
              "The nine line indicators use = for agreement and ! for a difference. "
              "Read them as hhea ascent, descent and gap, then typographic ascent, descent and gap, "
              "Windows ascent and descent, then the useTypoMetrics flag.", ""]
    membership = hashlib.sha256(measure.encode(coverage)).hexdigest()
    header.extend([f"Shared character coverage SHA-256 `{membership}`", ""])
    return "\n".join(header + sections), errors


GERMANIUM_SEPARATE = ["aq" + chr(cp) + "ua" for cp in GERMANIUM_MARKS]
GERMANIUM_COMBINED = ["w" + base + chr(cp) + "rk" for base, cp in zip("aaaaaocs", GERMANIUM_MARKS, strict=True)]
GERMANIUM_WORDS = ["work", *GERMANIUM_COMBINED, *GERMANIUM_SEPARATE]
GERMANIUM_STYLES = ["Germanium-" + suffix for suffix in ("Bold", "BoldItalic", "Italic", "Regular")]
GERMANIUM_PAGE = "families/germanium/docs/README.md"


def verify_breaks(rows):
    expected = [[style, word, ["122", "111", "222", "122"] if word in GERMANIUM_SEPARATE else ["122"] * 4]
                for style in GERMANIUM_STYLES for word in GERMANIUM_WORDS]
    if rows != expected:
        raise Discrepancy("Germanium line breaks changed")


def break_table(rows):
    """The published table and its counts, written from the measured rows."""
    lines = ["| Text | Boundary | Germanium | Georgia |", "| --- | --- | --- | --- |"]
    counts = []
    for label, sentence, words in (
            ("Ordinary control", "The control", ["work"]),
            ("Each mark that joins its letter", "comparisons with a joined mark", GERMANIUM_COMBINED),
            ("Each separate mark", "comparisons with a separate mark", GERMANIUM_SEPARATE)):
        found = [result for _, word, result in rows if word in words]
        if len(found) != len(words) * len(GERMANIUM_STYLES) or any(result != found[0] for result in found):
            raise Discrepancy("Germanium line breaks differ within a group")
        cells = [", ".join(result) for result in found[0]]
        if cells[:2] == cells[2:]:
            lines.append(f"| {label} | Either font | {cells[0]} | {cells[1]} |")
        else:
            lines.extend(f"| {label} | {font} | {cells[i]} | {cells[i + 1]} |" for font, i in (("Germanium", 0), ("Georgia", 2)))
        agreed = sum(a == b for i in (0, 2) for a, b in zip(found[0][i], found[0][i + 1], strict=True))
        start = sentence if len(words) == 1 else f"Each of the {len(found)} {sentence}"
        counts.append(f"{start} agreed at {agreed} of 6 measures{' in all four styles' if len(words) == 1 else ''}.")
    return "\n".join([*lines, "", " ".join(counts)]) + "\n"


def bound_reference(style, slug, file, record):
    """Digest of the installed file, taken around a measurement that equals the selected record."""
    from pathlib import Path
    path = measure.INSTALLED_FONTS / file

    def digest():
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()

    before = digest()
    if measure.read(path, expected=measure.expected_name(slug, style)) != record or digest() != before:
        raise Discrepancy(f"{style}: installed reference differs from the selection")
    return before


def compare_installed(root, name, helper, proof_key, styles, docs, packet, records):
    """Run a Windows helper on reviewed public fonts and their measured originals. Return its rows and the documents."""
    import base64
    from pathlib import PureWindowsPath
    import windows_fonts as win
    import windows_host
    from calcium import read

    python = os.environ.get("IMPOSSIBLE_WINDOWS_PYTHON") or windows_host.python()
    if not python:
        raise Discrepancy(f"Windows Python required for {name} comparison")
    proof = json.loads(read(root, proof_key), object_pairs_hook=measure.unique)

    def reviewed(key):
        data = read(root, key)
        if hashlib.sha256(data).hexdigest() != proof[key][1]:
            raise Discrepancy(f"{name} publication changed")
        return data

    installed = PureWindowsPath(win.support(["wslpath", "-w", str(measure.INSTALLED_FONTS)], text=True).strip())
    pairs = [[style, [str(installed / file), bound_reference(style, slug, file, records[style])], base64.b64encode(
        reviewed(f"families/{slug}/fonts/ttf/{style}.ttf")).decode()] for style, (slug, file) in styles.items()]
    path = win.support(["wslpath", "-w", str(win.source(root, helper))], text=True).strip()
    rows = win.invoke([python, "-I", "-B", path], json.dumps(dict(pairs=pairs, **packet)).encode())
    pages = {key: reviewed(key).decode() for key in docs}
    if json.loads(read(root, proof_key), object_pairs_hook=measure.unique) != proof:
        raise Discrepancy(f"{name} publication changed during comparison")
    return rows, pages


def audit_breaks(root, records):
    from germanium import PROOF
    inventory = measure.inventory()["germanium"]
    if sorted(style for style, ref in inventory.items() if ref) != GERMANIUM_STYLES:
        raise Discrepancy("Germanium paired styles changed")
    rows, pages = compare_installed(
        root, "Germanium", "tools/germanium_windows.py", PROOF,
        {style: ("germanium", inventory[style]["file"]) for style in GERMANIUM_STYLES},
        [GERMANIUM_PAGE], dict(words=GERMANIUM_WORDS), records)
    verify_breaks(rows)
    if pages[GERMANIUM_PAGE].count("\n" + break_table(rows)) != 1:
        raise Discrepancy("published Germanium line breaks differ from the comparison")


SERIF_KERNING = "docs/reviews/02-fonts/serif/kerning.json"


def verify_serif(rows, kerning):
    from serif_text import TEXTS
    if rows != [[style, language, True, True, kerning[style][language]] for style in sorted(kerning) for language in TEXTS]:
        raise Discrepancy("serif Cyrillic lines changed")


def audit_serif(root, records):
    """Set Cyrillic text in the 12 serif styles and their originals, with kerning off and on."""
    from serif import FAMILIES, PROOF
    from serif_text import TEXTS
    inventory = measure.inventory()
    styles = {style: (slug, ref["file"]) for slug in FAMILIES for style, ref in sorted(inventory[slug].items()) if ref}
    kerning = json.loads(measure.regular_input(root / SERIF_KERNING).read_bytes(), object_pairs_hook=measure.unique)
    if len(styles) != 12 or styles.keys() != kerning.keys():
        raise Discrepancy("serif paired styles changed")
    rows, _ = compare_installed(
        root, "serif", "tools/serif_windows.py", PROOF, dict(sorted(styles.items())),
        [f"families/{slug}/docs/README.md" for slug in FAMILIES], dict(texts=TEXTS), records)
    verify_serif(rows, kerning)


def audit(root, records, *, emit=True):
    saved = measure.regular_input(root / "docs/widths.md").read_text(encoding="utf-8")
    day = saved.splitlines()[2].removeprefix("Measured on ").removesuffix(".")
    current, errors = report(root, records, day)
    if emit:
        print(current, end="")
    if current != saved or errors:
        raise Discrepancy("width ledger or public layout differs" + (" for " + ", ".join(errors) if errors else ""))

    audit_breaks(root, records)
    audit_serif(root, records)


def main(argv):
    try:
        if argv:
            raise Discrepancy("usage: python tools/widths.py")
        audit(ROOT, measure.selected(tuple(measure.REFERENCE_FAMILIES)))
        return 0
    except KeyboardInterrupt:
        return 130
    except Discrepancy as exc:
        print(f"widths: {exc}", file=sys.stderr)
    except Exception:
        print("widths: check selection, reference inventory, fonts and ledger", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
