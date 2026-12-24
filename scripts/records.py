"""Refuse a commit that changes a published file and leaves its record behind.

    python scripts/records.py staged

Each docs/reviews/02-fonts/<release>/publication.json names files with the digest of their published bytes. A commit that
changes one of these files brings the record along, or no later amendment can start from that commit. A record of an older
release may be behind already: only a pair that agreed in HEAD is held to it. An entry that HEAD has may not be dropped while
its file changes. Reads the index and HEAD, never the working tree. An object that git cannot read is an error."""
import hashlib
import json
import re
import subprocess
import sys

RECORD = re.compile(r"docs/reviews/02-fonts/[^/]+/publication\.json")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


class Tree:
    """The files of the index (spec "") or of HEAD (spec "HEAD")."""

    def __init__(self, spec):
        self.spec, self.digests = spec, {}
        if not spec:
            listed = git("ls-files", "-z")
        elif subprocess.run(["git", "rev-parse", "-q", "--verify", spec], capture_output=True).returncode == 1:
            listed = b""  # no commit yet
        else:
            listed = git("ls-tree", "-r", "-z", "--name-only", spec)
        self.names = {*listed.decode().split("\0")} - {""}

    def read(self, name):
        return git("cat-file", "blob", f"{self.spec}:{name}")

    def digest(self, name):
        """The digest of a file, or None where the tree does not have it."""
        if name not in self.digests:
            self.digests[name] = hashlib.sha256(self.read(name)).hexdigest() if name in self.names else None
        return self.digests[name]

    def record(self, name):
        """The published digest of each file of a record. A record that is absent names none."""
        entries = json.loads(self.read(name)) if name in self.names else {}
        return {file: entry[-1] if isinstance(entry, list) else entry for file, entry in entries.items()}


def behind():
    """Each record and file of the index that disagree, where this commit changes one of the two."""
    staged = set(git("diff", "--cached", "--name-only", "--no-renames", "-z").decode().split("\0")) - {""}
    if not staged:
        return []
    index, head, found = Tree(""), Tree("HEAD"), []
    for record in sorted(filter(RECORD.fullmatch, index.names | head.names)):
        now, before = index.record(record), head.record(record)
        dropped = {name for name in before.keys() - now.keys() if name in staged}
        wrong = {name for name in now if (name in staged or record in staged) and index.digest(name) != now[name]}
        found += [(record, name) for name in sorted(dropped | wrong) if name not in before or before[name] == head.digest(name)]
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
