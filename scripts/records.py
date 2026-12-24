"""Refuse a commit that changes a published file and leaves its record behind.

    python scripts/records.py staged

Each docs/reviews/02-fonts/<release>/publication.json names files with the digest of their published bytes. A commit that
changes one of these files brings the record along, or no later amendment can start from that commit. A record of an older
release may be behind already: only a pair that agreed in HEAD is held to it. Reads the index and HEAD, never the working tree."""
import hashlib
import json
import re
import subprocess
import sys

RECORD = re.compile(r"docs/reviews/02-fonts/[^/]+/publication\.json")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def blob(name):
    """The bytes of a file in the index (":path") or a commit ("HEAD:path"), or None where it is absent."""
    held = subprocess.run(["git", "cat-file", "blob", name], capture_output=True)
    return held.stdout if held.returncode == 0 else None


def digest(name):
    held = blob(name)
    return None if held is None else hashlib.sha256(held).hexdigest()


def published(entry):
    return entry[-1] if isinstance(entry, list) else entry


def was_behind(record, name):
    """Whether HEAD already holds a record that does not have the bytes of this file."""
    before = blob(f"HEAD:{record}")
    entries = json.loads(before) if before else {}
    return name in entries and published(entries[name]) != digest(f"HEAD:{name}")


def behind():
    """Each record and file of the index that disagree, where this commit changes one of the two."""
    staged = set(git("diff", "--cached", "--name-only", "--no-renames", "-z").decode().split("\0")) - {""}
    if not staged:
        return []
    found, seen = [], {}
    for record in filter(RECORD.fullmatch, git("ls-files", "-z", "docs/reviews/02-fonts").decode().split("\0")):
        for name, value in json.loads(git("cat-file", "blob", f":{record}")).items():
            if name in staged or record in staged:
                seen[name] = seen[name] if name in seen else digest(f":{name}")
                if seen[name] != published(value) and not was_behind(record, name):
                    found.append((record, name))
    return found


def main(argv):
    if argv != ["staged"]:
        sys.exit("usage: python scripts/records.py staged")
    found = behind()
    for record, name in found[:20]:
        print(f"records: {record} does not have the staged bytes of {name}", file=sys.stderr)
    if found:
        sys.exit("records: commit the file and its records together")


if __name__ == "__main__":
    main(sys.argv[1:])
