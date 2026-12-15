"""Reject Windows reference fonts and private measurements in changed Git blobs."""
import json
import re
import struct
import subprocess
import sys

FAMILIES = re.compile(
    r"^(Arial|Times New Roman|Courier New|Calibri|Cambria|Georgia|Verdana|Segoe|Consolas|"
    r"Palatino Linotype|Garamond|Century Gothic|Comic Sans MS|Wingdings|Webdings|Symbol|"
    r"Tahoma|Trebuchet MS|Lucida Console|Impact|Franklin Gothic|Bahnschrift|Bookman Old Style|"
    r"Century Schoolbook|Sitka|Marlett|Terminal|Microsoft (?:YaHei|JhengHei)|DengXian|"
    r"Meiryo|Yu Gothic|Malgun Gothic|MS Gothic|NSimSun|MingLiU|GulimChe)(?:[ _-]|$)", re.I)


def measurements(obj):
    if isinstance(obj, dict):
        if ("private_metrics" in obj or "widths" in obj and ("upm" in obj or "vert" in obj)
                or "slots" in obj and "upm" in obj and "ascent" in obj):
            return True
        return any(map(measurements, obj.values()))
    return isinstance(obj, list) and any(map(measurements, obj))


def reference(data):
    """Read just the SFNT family labels, including every collection face."""
    def u32(pos):
        return struct.unpack_from(">I", data, pos)[0]

    def u16(pos):
        return struct.unpack_from(">H", data, pos)[0]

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
    if data.lstrip()[:1] in (b"{", b"[") or data.startswith((b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")):
        try:
            return measurements(json.loads(data))
        except (ValueError, UnicodeError):
            return False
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
