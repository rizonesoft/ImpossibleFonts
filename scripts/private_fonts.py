"""Reject Windows reference fonts and private measurements in changed Git blobs."""
import json
import re
import struct
import subprocess
import sys

# Only the reviewed family labels of the pack and its licensed open sources.
# A list of Windows names cannot cover additional fonts installed by applications.
OPEN_FAMILIES = frozenset((
    "Anton|Argon|Argon Medium|Argon Narrow|Argon Rounded|Argon Rounded Bold|"
    "Argon Rounded Medium|Argon Rounded SemiBold|Argon SemiBold|Barium|Barium Condensed|"
    "Barium Light|Barium Light Condensed|Barium Light SemiCondensed|Barium SemiBold|"
    "Barium SemiBold Condensed|Barium SemiBold SemiCondensed|Barium SemiCondensed|"
    "Barium SemiLight|Barium SemiLight Condensed|Barium SemiLight SemiCondensed|Barlow|"
    "Barlow Condensed|Barlow Condensed ExtraBold|Barlow Condensed Medium|"
    "Barlow Condensed SemiBold|Barlow ExtraBold|Barlow Medium|Barlow Semi Condensed|"
    "Barlow Semi Condensed ExtraBold|Barlow Semi Condensed Medium|"
    "Barlow Semi Condensed SemiBold|Barlow SemiBold|Bismuth 10x18|Bismuth 12x16|Bismuth 16x12|"
    "Bismuth 16x8|Bismuth 4x6|Bismuth 5x12|Bismuth 6x8|Bismuth 7x12|Bismuth 8x12|Bismuth 8x8|"
    "Boron|C059|Calcium|Carbon|Cerium|Cesium|Cobalt Mono|Comic Neue|Comic Neue Light|Commissioner|Commissioner Thin|Copper|"
    "Copper Light|DejaVu Sans|DejaVu Sans Condensed|DejaVu Sans Mono|EB Garamond|Fira Sans|"
    "Fira Sans Black|Fira Sans ExtraBold|Fira Sans ExtraLight|Fira Sans Light|Fira Sans Medium|"
    "Fira Sans SemiBold|Fira Sans Thin|Francium|Francium Book|Francium Demi|Francium Demi Cond|Francium Heavy|"
    "Francium Medium|Francium Medium Cond|Francium Variable|Francium Variable Thin|Germanium|"
    "Germanium Medium|Germanium SemiBold|Gold|Gold ExtraBold|Gold Medium|Gold SemiBold|"
    "Inconsolata|Indium|Indium Black|Indium Display|Indium Display Black|"
    "Indium Display ExtraBold|Indium Display ExtraLight|Indium Display Light|"
    "Indium Display Medium|Indium Display SemiBold|Indium Display Thin|Indium ExtraBold|"
    "Indium ExtraLight|Indium Light|Indium Medium|Indium SemiBold|Indium Thin|Indium Variable|"
    "Iodine|Iridium|Libre Franklin|Libre Franklin Thin|Lutetium Mono|Manganese Math|Molybdenum|"
    "Neodymium HK|Neodymium HK Light|Neodymium JP|Neodymium JP Light|Neodymium KR|"
    "Neodymium KR Light|Neodymium Mono HK|Neodymium Mono JP|Neodymium Mono KR|Neodymium Mono SC|"
    "Neodymium Mono TC|Neodymium SC|Neodymium SC Light|Neodymium TC|Neodymium TC Light|"
    "Neodymium UI HK|Neodymium UI HK Light|Neodymium UI JP|Neodymium UI JP Light|"
    "Neodymium UI KR|Neodymium UI KR Light|Neodymium UI SC|Neodymium UI SC Light|"
    "Neodymium UI TC|Neodymium UI TC Light|Neon|Nickel Mono|Nickel Mono Black|"
    "Nickel Mono ExtraBold|Nickel Mono ExtraLight|Nickel Mono Light|Nickel Mono Medium|"
    "Nickel Mono SemiBold|Nickel Mono Variable|P052|Platinum|Playpen Sans|Rhodium Web|Selawik|Selawik Semibold|Selenium UI|"
    "Selenium UI Light|Selenium UI Semibold|Selenium UI Semilight|Selenium UI Variable|Silicon|"
    "Silicon Banner|Silicon Banner Semibold|Silicon Display|Silicon Display Semibold|"
    "Silicon Heading|Silicon Heading Semibold|Silicon Small|Silicon Small Semibold|"
    "Silicon Subheading|Silicon Subheading Semibold|Silicon Text|Silicon Text Semibold|"
    "Source Code Pro|Source Code Pro ExtraLight|Source Serif 4|Sulfur Symbol|TeX Gyre Adventor|TeX Gyre Bonum|TeX Gyre Pagella|"
    "Sofia Sans|Sofia Sans Condensed|Sofia Sans Extra Condensed|Sofia Sans Semi Condensed|"
    "TeX Gyre Schola|TeXGyreSchola|Tellurium Mono|Tellurium Mono ExtraLight|"
    "Tellurium Mono Light|Tellurium Mono SemiBold|Terbium|Terbium Black|Terbium ExtraBold|"
    "Terbium ExtraLight|Terbium Light|Terbium Medium|Terbium SemiBold|Terbium Thin|Thallium|"
    "Titanium|Tungsten Dings|Tungsten Dings 2|Tungsten Dings 3|URW Bookman|Vanadium|Vanadium Condensed|"
    "Vanadium ExtraLight|"
    "Argon Variable|Germanium Variable|Gold Variable|Tellurium Mono Variable|"
    "Neodymium HK Variable|Neodymium JP Variable|Neodymium KR Variable|"
    "Neodymium SC Variable|Neodymium TC Variable|Neodymium UI HK Variable|"
    "Neodymium UI JP Variable|Neodymium UI KR Variable|Neodymium UI SC Variable|"
    "Neodymium UI TC Variable"
).split("|"))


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
        identified = False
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
                    if text.strip() not in OPEN_FAMILIES:
                        return True
                    identified = True
        if not identified:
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


def tree(revision):
    """A tag publishes inherited files too. Check each distinct tracked blob."""
    seen = set()
    for entry in git("ls-tree", "-rz", revision).split(b"\0"):
        if not entry:
            continue
        header, path = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError(f"{revision}: unsupported entry {path.decode(errors='replace')}")
        if oid not in seen and private(git("cat-file", "blob", oid.decode())):
            raise ValueError(f"{revision}: private reference or measurements in {path.decode(errors='replace')}")
        seen.add(oid)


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
        if len(sys.argv) == 3 and sys.argv[1] == "--tree":
            tree(sys.argv[2])
        else:
            for rev in sys.argv[1:] or sys.stdin:
                check(rev.strip())
    except (ValueError, struct.error, subprocess.CalledProcessError) as exc:
        sys.exit(f"pre-commit: {exc}")
