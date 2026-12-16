"""Reject Windows reference fonts and private measurements in changed Git blobs."""
import json
import re
import struct
import subprocess
import sys

# Family labels from https://learn.microsoft.com/en-us/typography/fonts/windows_11_font_list
# plus collection aliases and the pack's Office references. Match complete family prefixes.
WINDOWS_NAMES = (
    "Aharoni|Aldhabi|Andalus|Angsana New|AngsanaUPC|Aparajita|Arabic Typesetting|Arial|BIZ UDGothic|"
    "BIZ UDMincho|BIZ UDPGothic|BIZ UDPMincho|Bahnschrift|Batang|BatangChe|Bookman Old Style|"
    "Browallia New|BrowalliaUPC|Calibri|Cambria|Candara|Cascadia Code|Cascadia Mono|Century Gothic|"
    "Century Schoolbook|Comic Sans MS|Consolas|Constantia|Corbel|Cordia New|CordiaUPC|Courier New|"
    "DFKai-SB|DaunPenh|David|DengXian|DilleniaUPC|DokChampa|Dotum|DotumChe|Ebrima|Estrangelo Edessa|"
    "EucrosiaUPC|Euphemia|FangSong|FrankRuehl|Franklin Gothic|FreesiaUPC|Gabriola|Gadugi|"
    "Garamond|Gautami|Georgia|Gill Sans Nova|Gisha|Gulim|GulimChe|Gungsuh|GungsuhChe|HoloLens MDL2 Assets|"
    "Impact|Ink Free|IrisUPC|Iskoola Pota|JasmineUPC|Javanese Text|KaiTi|Kalinga|Kartika|"
    "Khmer UI|KodchiangUPC|Kokila|Lao UI|Latha|Leelawadee|Levenim MT|LilyUPC|Lucida Console|"
    "Lucida Sans Unicode|MS Gothic|MS Mincho|MS PGothic|MS PMincho|MS UI Gothic|MV Boli|"
    "Malgun Gothic|Mangal|Marlett|Meiryo|Microsoft|MingLiU|MingLiU_HKSCS|Miriam|Mongolian Baiti|"
    "MoolBoran|Myanmar Text|NSimSun|Narkisim|Neue Haas Grotesk Text Pro|Nirmala UI|Nyala|"
    "PMingLiU|Palatino Linotype|Plantagenet Cherokee|Raavi|Rockwell Nova|Rod|Sakkal Majalla|"
    "Sanskrit Text|Segoe|Shonar Bangla|Shruti|SimHei|SimSun|Simplified Arabic|Sitka|Sylfaen|"
    "Symbol|Tahoma|Terminal|Times New Roman|Traditional Arabic|Trebuchet MS|Tunga|UD Digi Kyokasho|"
    "Urdu Typesetting|Utsaah|Vani|Verdana|Vijaya|Vrinda|Webdings|Wingdings|Yu Gothic|Yu Mincho"
).split("|")
FAMILIES = re.compile(r"^(?:" + "|".join(map(re.escape, WINDOWS_NAMES)) + r")(?:[ _-]|$)", re.I)


def measurements(obj):
    if isinstance(obj, dict):
        if ("advance_widths_outside_combining_marks" in obj or "arial_narrow_check" in obj and "hhea" in obj
                or "private_metrics" in obj or "widths" in obj and ("upm" in obj or "vert" in obj)
                or "slots" in obj and "upm" in obj and "ascent" in obj):
            return True
        return any(map(measurements, obj.values()))
    return isinstance(obj, list) and any(map(measurements, obj))


def bitmap_reference(data):
    """Check only the NE resource directory and FNT family metadata."""
    header = struct.unpack_from("<I", data, 0x3C)[0]
    if data[header:header + 2] != b"NE":
        return False
    table = header + struct.unpack_from("<H", data, header + 0x24)[0]
    shift = struct.unpack_from("<H", data, table)[0]
    pos = table + 2
    while kind := struct.unpack_from("<H", data, pos)[0]:
        count = struct.unpack_from("<H", data, pos + 2)[0]
        if kind == 0x8008:
            for index in range(count):
                offset, length = struct.unpack_from("<HH", data, pos + 8 + index * 12)
                start, end = offset << shift, (offset + length) << shift
                if end > len(data) or end - start < 109:
                    return True
                name = start + struct.unpack_from("<I", data, start + 105)[0]
                if data[name:min(name + 8, end)] != b"Bismuth\0":
                    return True
        pos += 8 + count * 12
    return False


def reference(data):
    """Read just the SFNT family labels, including every collection face."""
    def u32(pos):
        return struct.unpack_from(">I", data, pos)[0]

    def u16(pos):
        return struct.unpack_from(">H", data, pos)[0]

    if data[:2] == b"MZ":
        return bitmap_reference(data)
    if data[:4] == b"ttcf":
        offsets = (u32(12 + i * 4) for i in range(u32(8)))
    elif data[:4] in (b"OTTO", b"\0\1\0\0", b"true"):
        offsets = [0]
    else:
        return False
    for base in offsets:
        for i in range(u16(base + 4)):
            entry = base + 12 + 16 * i
            if data[entry:entry + 4] != b"name":
                continue
            table = u32(entry + 8)
            start = table + u16(table + 4)
            for j in range(u16(table + 2)):
                platform, _, _, key, size, offset = struct.unpack_from(">6H", data, table + 6 + 12 * j)
                if key in (1, 16, 21):
                    raw = data[start + offset:start + offset + size]
                    text = raw.decode("mac_roman" if platform == 1 else "utf-16-be", "replace")
                    if FAMILIES.match(text.strip()):
                        return True
    return False


def private(data):
    # These older comparison reports predate the structured snapshots.
    if b"\0" not in data and re.search(
            rb"^[^\n\r\x22\x27]*?\bhhea[ \t]+(?:(?:and typo|ascent:|descent:|lineGap:)[ \t]+)?"
            rb"(?:\[?-?\d+[.,/]|-?\d+ -> )"
            rb"|^- [^\n]+win ascent and descent \(\d+ / \d+\)"
            rb"|^U\+code char  Cambria  Calcium|^OpenType MATH constants, in em \(percent values as stored\)",
            data, re.MULTILINE):
        return True
    if data.lstrip()[:1] in (b"{", b"[") or data.startswith((b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")):
        try:
            return measurements(json.loads(data))
        except (ValueError, UnicodeError):
            # A truncated write can retain a recognizable measurement header.
            keys = set(re.findall(rb'"([a-zA-Z_]+)"\s*:', data))
            return (b"families" in keys and bool({b"avg", b"hhea", b"fsSel", b"upm", b"widths"} & keys)
                    or b"advance_widths_outside_combining_marks" in keys or {b"arial_narrow_check", b"hhea"} <= keys
                    or b"private_metrics" in keys or {b"slots", b"upm"} <= keys
                    or b"widths" in keys and bool({b"upm", b"vert"} & keys))
    return reference(data)


def git(*args):
    return subprocess.check_output(["git", *args])


def check(revision):
    args = (["diff", "--cached"] if revision == "staged" else
            ["diff-tree", "--root", "--no-commit-id", "-r", "-m", revision])
    entries = git(*args, "--raw", "--no-abbrev", "-z", "--no-renames", "--diff-filter=ACMT", "--").split(b"\0")
    for header, path in zip(entries[::2], entries[1::2]):
        _, mode, _, oid, _ = header.split()
        if mode == b"160000":
            continue
        data = git("cat-file", "blob", oid.decode())
        if private(data):
            raise ValueError(f"{revision}: private reference or measurements in {path.decode(errors='replace')}")


if __name__ == "__main__":
    try:
        for rev in sys.argv[1:] or sys.stdin:
            check(rev.strip())
    except (ValueError, struct.error, subprocess.CalledProcessError) as exc:
        sys.exit(f"pre-commit: {exc}")
