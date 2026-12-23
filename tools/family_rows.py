#!/usr/bin/env python3
"""What this repository takes from the others of the family and gives to them. The rows stand in pack/family-rows.json.

    python3 tools/family_rows.py check       the rows themselves, and what has no row; needs no network
    python3 tools/family_rows.py status      each row: in step, behind, changed or unreachable
    python3 tools/family_rows.py daily       the scheduled look at rows and guides, with one issue of its own on GitHub
    python3 tools/family_rows.py tell        send each sibling one message about what is behind or changed there

Exit 0: all in step. 1: something is behind or changed. 2: something could not be read, and nothing is known to be wrong.
Nothing is repaired here, and no sibling is ever changed."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError

import facts
import guides
import siblings
from siblings import SHA, Missing, Unreachable, safe

ROOT = Path(__file__).resolve().parents[1]
ROWS, OURS, OWNER = "pack/family-rows.json", "ImpossibleFonts", "rizonesoft/"
NEED = {"copy": {"from"}, "pin": {"from", "key"}, "made": {"from"}, "live": set(), "docs": set()}
MAY = {"copy": {"part", "review"}, "pin": {"review"}, "made": {"args"}}  # review: it moves only after a judgement.
WRONG = {"behind", "changed", "missing", "drift"}
ADDRESS = re.compile(r"https://(?:[a-z0-9]+\.)?impossibleos\.co/|https://github\.com/rizonesoft/[A-Za-z0-9-]+")
DAY = 24 * 3600


def git(root, *arguments):
    done = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise OSError(f"git {arguments[0]}: {done.stderr.strip()[-200:]}")
    return done.stdout


def names(root):
    """The repositories of the family by their short GitHub name. site/family.json is the one list of them."""
    return {OURS} | {one["repository"].removeprefix(OWNER) for one in facts.members(root)}


def rows(root, data=None):
    found, known, seen = facts.document(root, ROWS, list, data), names(root), set()
    for number, row in enumerate(found):
        where, kind = f"{ROWS}: row {number}", row.get("kind") if isinstance(row, dict) else None
        if kind not in NEED:
            raise ValueError(f"{where} has no kind of {', '.join(NEED)}")
        want = {"kind", "owner", "consumer", "to"} | NEED[kind]
        if want - row.keys() or row.keys() - want - MAY.get(kind, set()):
            raise ValueError(f"{where}: a row of kind {kind} has {', '.join(sorted(want))}")
        for field in ("owner", "consumer"):
            if row[field] not in known:
                raise ValueError(f"{where}: {row[field]!r} is not in {facts.FAMILY}")
        if OURS not in (row["owner"], row["consumer"]):
            raise ValueError(f"{where} is not about this repository")
        for field in ("from", "to"):
            public = kind == "live" and field == "to" and isinstance(row["to"], str) and ADDRESS.fullmatch(row["to"])
            if field in row and not public and not safe(row[field]):
                raise ValueError(f"{where}: {row[field]!r} is no path inside a repository")
        for field in ("key", "args"):
            if field in row and not (isinstance(row[field], list) and row[field] and all(isinstance(one, str) and one for one in row[field])):
                raise ValueError(f"{where}: {field} is a list of words")
        for field in ("part", "review"):
            if row.get(field, True) is not True:
                raise ValueError(f"{where}: {field} is true or absent")
        place = row["kind"], row["consumer"], row["to"]
        if place in seen:
            raise ValueError(f"{where}: {row['consumer']} {row['to']} has a row already")
        seen.add(place)
    return found


def value(document, key):
    for part in key:
        document = document[part]
    return document


def label(row):
    return f"{row['kind']} {row['consumer']} {row['to']}"


# What must have a row, found without looking at the rows

def commits(document, short, key=(), said=()):
    """Each place in a JSON file that holds the commit of a sibling: under its name, or beside its repository."""
    if isinstance(document, dict):
        beside = any(isinstance(one, str) and one.startswith(OWNER) for one in document.values())
        for name, one in document.items():
            yield from commits(one, short, (*key, name), (name, beside))
    elif isinstance(document, str) and SHA.fullmatch(document) and said and (said[0].lower() in short or said[1]):
        yield list(key)


def things(root):
    """(kind, place, key) of each thing here that comes from a sibling or is made, public or a guide."""
    root, found = Path(root), []
    tracked = git(root, "ls-files", "-z").split("\0")[:-1]
    short = {one["short"].lower() for one in facts.members(root)}
    for name in tracked:
        if name.startswith(("docs/", "todo/", "tests/", "scripts/", "system/licences/", ".")) or name == ROWS:
            continue
        if name.endswith(".json") and (root / name).stat().st_size < 2**21:
            found += [("pin", name, key) for key in commits(json.loads((root / name).read_text(encoding="utf-8")), short)]
        if name.rsplit("/", 1)[-1] == "inputs.json":
            found.append(("made", name.rpartition("/")[0], None))
        parts = name.split("/")[2 if name.startswith(("families/", "site/")) else 0:-1]  # We have a family Iodine of our own.
        if any(part in short for part in parts):
            found.append(("copy", name, None))
    found += [("made", page, None) for page in facts.PARTS]
    about = facts.document(root, "pack/about.json", dict)
    found += [("live", about["homepage"], None), ("live", f"https://github.com/{OWNER}{OURS}", None)]
    found += [("docs", name, None) for name in guides.found(root)]
    return sorted(set((kind, place, tuple(key or ())) for kind, place, key in found))


def without(root, listed):
    """What has no row, and each row about this repository whose thing is not there."""
    faults = []
    for kind, place, key in things(root):
        if not any(row["kind"] == kind and row["consumer"] == OURS and (place == row["to"] or place.startswith(row["to"].rstrip("/") + "/"))
                   and (kind != "pin" or tuple(row["key"]) == key) for row in listed):
            faults.append(f"{kind} {place}{' ' + '.'.join(key) if key else ''}: no row in {ROWS}")
    there = things(root)
    for row in listed:
        if row["consumer"] == OURS and not row["to"].startswith("https://") and not (Path(root) / row["to"]).exists():
            faults.append(f"{label(row)}: a row without its file")
        elif row["consumer"] == OURS and row["kind"] in ("live", "pin", "docs") and not any(
                kind == row["kind"] and (place == row["to"] or place.startswith(row["to"].rstrip("/") + "/"))
                and (kind != "pin" or key == tuple(row["key"])) for kind, place, key in there):
            faults.append(f"{label(row)}: a row without its thing")
        if row["owner"] == OURS and "from" in row and not (Path(root) / row["from"]).exists():
            faults.append(f"{label(row)}: {row['from']} is not in this repository")
    return faults


def equal_files(root, listed, family):
    """Files here that a sibling has with the same bytes. A file that a kit installed belongs to the kit."""
    kits = set(json.loads((Path(root) / ".conclave/kits.json").read_text(encoding="utf-8"))["files"]) if (Path(root) / ".conclave/kits.json").is_file() else set()
    ours = {}
    for line in git(root, "ls-files", "-s", "-z").split("\0")[:-1]:
        head, _, name = line.partition("\t")
        if name not in kits and not name.startswith((".", "tests/", "scripts/")) and (Path(root) / name).stat().st_size > 200:  # A tiny file can be equal by chance, and a sample of a test stays as it was.
            ours.setdefault(head.split()[1], []).append(name)
    faults = []
    for one in facts.members(root):
        if not one["linked"]:
            continue
        theirs = {}
        for path, blob in family.tree(one["repository"]).items():
            theirs.setdefault(blob, path)
        for blob in ours.keys() & theirs.keys():
            for name in ours[blob]:
                path, short = theirs[blob], one["repository"].removeprefix(OWNER)
                if re.search(r"(?:^|/)(?:LICENSE|OFL|CODE_OF_CONDUCT)[^/]*$", name) or path.rsplit("/", 1)[-1] in ("CODE_OF_CONDUCT.md", "LICENSE"):
                    continue
                if not any(row["kind"] == "copy" and (name + "/").startswith((row["to"] if row["consumer"] == OURS else row["from"]).rstrip("/") + "/")
                           for row in listed):
                    faults.append(f"{name}: the same file as {path} of {short}, and no row in {ROWS}")
    return sorted(faults)


# One comparison for each kind: (state, what a person needs to know)

class Look:
    def __init__(self, root, listed, family):
        self.root, self.rows, self.family = Path(root), listed, family

    def one(self, row):
        try:
            return getattr(self, row["kind"])(row)
        except Unreachable as error:
            return "unreachable", str(error)
        except Missing as error:
            return "changed", f"not there: {error}"
        except (OSError, ValueError, KeyError, TypeError) as error:
            return "changed", f"{type(error).__name__}: {error}"

    def pin(self, row):
        if row["owner"] == OURS:
            import os_sync
            return os_sync.look(self.root, self.family)
        repository = OWNER + row["owner"]
        pin = value(facts.document(self.root, row["to"], dict), row["key"])
        if not isinstance(pin, str) or not SHA.fullmatch(pin):
            return "changed", f"{row['to']} names no commit"
        after = self.family.after(repository, pin)
        if after is None:
            return "changed", f"{pin[:12]} is not on the main of {row['owner']}"
        old, new = self.family.tree(repository, pin).get(row["from"]), self.family.tree(repository).get(row["from"])
        if old is None or new is None:
            return "changed", f"{row['owner']} has no {row['from']} at {pin[:12] if old is None else 'its main'}"
        return ("in step", "") if old == new else ("behind", f"{row['from']} changed in the {after} commits after {pin[:12]}")

    def copy(self, row):
        if row["to"] == facts.FAMILY:
            return self.map(row)
        repository, commit = OWNER + row["owner"], None
        pin = next((one for one in self.rows if one["kind"] == "pin" and one["owner"] == row["owner"] and one["consumer"] == OURS), None)
        if pin:
            commit = value(facts.document(self.root, pin["to"], dict), pin["key"])
        theirs, faults, count = self.family.tree(repository, commit), [], 0
        for line in git(self.root, "ls-files", "-z", "--", row["to"]).split("\0")[:-1]:
            data = (self.root / line).read_bytes()
            blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
            count += 1
            if theirs.get(row["from"] + line.removeprefix(row["to"])) != blob:
                faults.append(line)
        if not count:
            return "changed", f"{row['to']} holds no file"
        return ("changed", f"{len(faults)} files are not those of {row['owner']}: {', '.join(faults[:3])}") if faults else ("in step", "")

    def map(self, row):
        """Our list of the family, field by field against the map of Impossible SDK. Nothing is taken over by itself."""
        try:
            data = json.loads(self.family.file(OWNER + row["owner"], row["from"]))
        except Missing:
            return "in step", f"{row['owner']} has no map yet"
        theirs = {}
        for one in data["members"]:
            if one["repository"]:
                theirs[one["repository"].removeprefix("https://github.com/")] = one
        ours, faults = {one["repository"]: one for one in facts.members(self.root)}, []
        for name in sorted((theirs.keys() | ours.keys()) - {OWNER + OURS}):
            if name not in ours or name not in theirs:
                faults.append(f"{name}: only in {'their' if name in theirs else 'our'} list")
                continue
            a, b = ours[name], theirs[name]
            faults += [f"{name}: {field} is {a[x]!r} here and {b.get(y)!r} there" for field, x, y in (("name", "name", "name"),)
                       if a[x] != b.get(y)]
            if a["linked"] != bool(b.get("site")):
                faults.append(f"{name}: linked is {a['linked']} here, and their address is {b.get('site')!r}")
            elif a["linked"] and a["address"] != b["site"]:
                faults.append(f"{name}: address is {a['address']!r} here and {b['site']!r} there")
        # Their rows about us say the same as ours. How a page is built or read is each side's own.
        fields = ("kind", "owner", "from", "key", "consumer", "to", "part", "review")
        mine = {(row["kind"], row["consumer"], row["to"]): row for row in self.rows}
        for other in data.get("rows", []):
            if OURS not in (other["owner"], other["consumer"]):
                continue
            row = mine.get((other["kind"], other["consumer"], other["to"]))
            if row is None:
                faults.append(f"{label(other)}: a row in their list and none in ours")
            else:
                faults += [f"{label(other)}: {field} is {row.get(field)!r} here and {other.get(field)!r} there"
                           for field in fields if (field != "from" or row["kind"] != "live") and row.get(field) != other.get(field)]
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", "")

    def made(self, row):
        if row["from"] == "tools/identity.py":
            import identity
            faults = identity.stale()
        elif row["to"].startswith("docs/"):
            return self.report(row)
        else:  # The slow parts, copies and fonts, are the work of tools/site.py check in Pack.
            faults = [path.relative_to(self.root).as_posix() for path, data in facts.pages(self.root).items()
                      if path.read_bytes() != data and (path.relative_to(self.root).as_posix() + "/").startswith(row["to"] + "/")]
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", "")

    def report(self, row):
        """The reports about the fonts. Making them again needs the checkers or a licensed Windows, so here only the versions are compared."""
        faults = []
        for family in facts.document(self.root, "pack/families.json", dict)["families"]:
            page = self.root / row["to"] / f"{family['slug']}.md" if row["to"] == "docs/quality" else self.root / row["to"]
            text = page.read_text(encoding="utf-8") if page.is_file() else ""
            said = re.search(rf"^#+ {re.escape(family['name'])} (\d+\.\d+)(?: \([a-z]+\))?$", text, re.M)
            if (said or row["to"] == "docs/quality") and (not said or said[1] != family["version"]):
                faults.append(f"{family['name']} is version {family['version']}, and {row['to']} says {said[1] if said else 'nothing'}")
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", f"compared by version; {row['from']} checks the rest")

    def live(self, row):
        import links
        import site_live
        if row["consumer"] != OURS:
            return links.look(row, self.family)
        ask = site_live.about if row["to"].startswith("https://github.com/") else partial(site_live.listed, site_live.listing(self.root / "site"))
        try:
            faults = ask()
        except (OSError, HTTPException) as error:
            if isinstance(error, HTTPError) and error.code in (404, 410):
                raise
            raise Unreachable(f"{type(error).__name__}: {error}") from None
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", "")

    def docs(self, row):
        faults = guides.stale(self.root, row["to"])
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", "")


def status(root=ROOT, family=None):
    """(row, state, sentence) of each row, and what a sibling has too without a row."""
    listed = rows(root)
    family = family or siblings.Siblings()
    look = Look(root, listed, family)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda name: _quiet(family, name), sorted({OWNER + one for row in listed for one in (row["owner"], row["consumer"])} - {OWNER + OURS})))
        found = [(row, *answer) for row, answer in zip(listed, pool.map(look.one, listed))]
    try:
        extra = without(root, listed) + equal_files(root, listed, family)
    except (Unreachable, Missing) as error:
        extra = without(root, listed)
        found.append(({"kind": "copy", "owner": "?", "consumer": OURS, "to": "files without a row"}, "unreachable", str(error)))
    return found, extra


def _quiet(family, repository):
    """Ask for each main at the same time. The comparison itself says what went wrong."""
    try:
        family.head(repository)
    except (Unreachable, Missing):
        pass


def verdict(states):
    return 1 if WRONG & set(states) else 2 if "unreachable" in states else 0


def tell(found, send, folder):
    """One message for each row and state to the side that has to act. Returns what could not be sent."""
    folder.mkdir(parents=True, exist_ok=True)
    book, failed = folder / "family-told.json", []
    said = json.loads(book.read_text(encoding="utf-8")) if book.is_file() else {}
    for row, state, sentence in found:
        other = row["owner"] if row["consumer"] == OURS else row["consumer"]
        name, mark = label(row), hashlib.sha256(f"{state} {sentence}".encode()).hexdigest()[:16]
        if state not in WRONG or other == OURS or row["consumer"] == OURS:
            said.pop(name, None) if state == "in step" else None
            continue  # What we have to put right ourselves is our own next task, and no message.
        if said.get(name) == mark:
            continue
        if send(other, f"{state}: {row['to']}", sentence, f"fonts-row {name} {mark}"):
            said[name] = mark
        else:
            failed.append(name)
    draft = book.with_suffix(".tmp")
    draft.write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8")
    os.replace(draft, book)
    return failed


LANES = {"impossible-os": "impossible/main", "ImpossibleSDK": "impossible/apps", "ImpossibleBrand": "impossible/brand", "Iodine": "impossible/iodine"}


def helio(other, subject, text, key):
    if other not in LANES:
        return False
    done = subprocess.run(["helio", "tell", LANES[other], subject[:120], "--key", key], input=text, capture_output=True, text=True, timeout=60)
    return done.returncode == 0


def outage(found, path, now=None):
    """Rows that nobody could read for a day or longer. The first failure of each is kept in a small file."""
    now, path = time.time() if now is None else now, Path(path)
    try:
        since = {name: float(when) for name, when in json.loads(path.read_text(encoding="utf-8")).items()}
    except (OSError, ValueError, AttributeError, TypeError):
        since = {}
    silent = {label(row): sentence for row, state, sentence in found if state == "unreachable"}
    since = {name: min(since.get(name, now), now) for name in silent}
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_suffix(".tmp")
    draft.write_text(json.dumps(since, indent=1) + "\n", encoding="utf-8")
    os.replace(draft, path)
    return [f"{name}: unreachable since {time.strftime('%Y-%m-%d', time.gmtime(since[name]))} ({silent[name]})"
            for name in sorted(since) if now - since[name] >= DAY * 0.9]  # The daily job does not start at the same minute.


TITLE = "The scheduled check of the family rows and guides found a fault"


def daily(state, root=ROOT, family=None, get=None):
    """What is wrong with rows and guides, in the issue of this check. A row that nobody could read counts after a day."""
    import site_live
    found, extra = status(root, family)
    faults = [f"{word}: {label(row)}: {sentence}" for row, word, sentence in found if word in WRONG]
    faults += extra + outage(found, state)
    dead, silent = guides.outward(root, get or guides.ask)
    faults += guides.check(root) + dead
    for one in silent:
        print(f"not reached: {one}")
    site_live.end = time.monotonic() + site_live.TELLING
    site_live.tell(faults, TITLE, "family_rows.py daily")
    return faults


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("check", "status", "daily", "tell"))
    parser.add_argument("--state", type=Path, default=ROOT / "build/family-state.json", help="where daily keeps the first failure of each row")
    args = parser.parse_args(argv)
    try:
        if args.action == "check":
            faults = without(ROOT, rows(ROOT))
            print("\n".join(faults) or "each thing has its row")
            return int(bool(faults))
        if args.action == "daily":
            faults = daily(args.state)
            print("\n".join(faults) or "all rows and guides are in step")
            return int(bool(faults))
        found, extra = status()
        for row, state, sentence in found:
            print(f"{state}: {label(row)}{': ' + sentence if sentence else ''}")
        print("\n".join(f"changed: {one}" for one in extra), end="\n" if extra else "")
        if args.action == "tell":
            failed = tell(found, helio, ROOT / "build")
            print("\n".join(f"not sent, the next run tries again: {name}" for name in failed), end="\n" if failed else "")
            return 2 if failed else 0
        return verdict([state for _, state, _ in found] + ["changed"] * bool(extra))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"family_rows: {type(error).__name__}: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
