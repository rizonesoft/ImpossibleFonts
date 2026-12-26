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
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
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
GOOD = {"in step", "current"}
WRONG = {"behind", "changed", "missing", "drift"}
ADDRESS = re.compile(r"https://(?:[a-z0-9]+\.)?impossibleos\.co/|https://github\.com/rizonesoft/[A-Za-z0-9-]+")
DAY = 24 * 3600
REPORTS = ("docs/widths.md", "docs/quality")
PACK = ("impossible-os", "todo/imports.json", ("sources", "impossible-fonts", "commit"))  # Where Impossible OS notes the pack that it took.


def git(root, *arguments):
    done = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise OSError(f"git {arguments[0]}: {done.stderr.strip()[-200:]}")
    return done.stdout


def names(root):
    """The repositories of the family by their short GitHub name. site/family.json is the one list of them."""
    return {OURS} | {one["repository"].removeprefix(OWNER) for one in facts.members(root)}


def homes(root):
    """The public addresses of each repository. An address changes in site/family.json, and a row that has another one is refused."""
    found = {one["repository"].removeprefix(OWNER): [one["address"]] for one in facts.members(root)}
    found[OURS] = [facts.document(root, "pack/about.json", dict)["homepage"]]
    return {name: [*some, f"https://github.com/{OWNER}{name}"] for name, some in found.items()}


def rows(root, data=None):
    found, known, seen, at = facts.document(root, ROWS, list, data), names(root), set(), homes(root)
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
        if kind == "live" and row["to"] not in at[row["consumer"]]:
            raise ValueError(f"{where}: {row['to']!r} is not where {facts.FAMILY} has {row['consumer']}")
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


def with_members(root):
    """The table with a row of kind live for each linked member that has none: a site that we link is one that links us."""
    lines, have = guides.plain(root, ROWS).decode("utf-8").splitlines(), facts.document(root, ROWS, list)
    there = {row["consumer"] for row in have if row["kind"] == "live"}
    after = max(at for at, row in enumerate(have, 1) if row["kind"] == "live" and row["consumer"] != OURS)
    if len(lines) != len(have) + 2:
        raise ValueError(f"{ROWS} has one row on each line")
    lines[after + 1:after + 1] = [f' {json.dumps(dict(kind="live", owner=OURS, consumer=one["repository"].removeprefix(OWNER), to=one["address"]))},'
                                  for one in facts.members(root) if one["linked"] and one["repository"].removeprefix(OWNER) not in there]
    return ("\n".join(lines) + "\n").encode()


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
    """(kind, consumer, place, key) of each thing that comes from a sibling, goes to one, or is made, public or a guide."""
    root, found = Path(root), []
    tracked = git(root, "ls-files", "-z").split("\0")[:-1]
    short = {one["short"].lower() for one in facts.members(root)}
    for name in tracked:
        if name.startswith(("docs/", "todo/", "tests/", "scripts/", "system/licences/", ".")) or name == ROWS:
            continue
        if name.endswith(".json") and (root / name).lstat().st_size < 2**21:
            found += [("pin", name, key) for key in commits(json.loads(guides.plain(root, name)), short)]
        if name.rsplit("/", 1)[-1] == "inputs.json":
            found.append(("made", name.rpartition("/")[0], None))
        parts = name.split("/")[2 if name.startswith(("families/", "site/")) else 0:-1]  # We have a family Iodine of our own.
        if any(part in short for part in parts):
            found.append(("copy", name, None))
    found += [("made", page, None) for page in (*facts.PARTS, *REPORTS)] + [("copy", facts.FAMILY, None)]
    at = homes(root)
    found += [("live", address, None) for address in at[OURS]] + [("docs", name, None) for name in guides.found(root)]
    # What we give stands in the repositories of others, so nothing here shows it, and it is named.
    given = [("pin", *PACK)] + [("live", one["repository"].removeprefix(OWNER), one["address"], ()) for one in facts.members(root) if one["linked"]]
    return sorted({(kind, OURS, place, tuple(key or ())) for kind, place, key in found} | set(given))


def fits(row, thing):
    kind, consumer, place, key = thing
    return (row["kind"], row["consumer"]) == (kind, consumer) and (place + "/").startswith(row["to"].rstrip("/") + "/") and (kind != "pin" or tuple(row["key"]) == key)


def without(root, listed):
    """What has no row, and each row about this repository whose thing is not there."""
    faults, there = [], things(root)
    for thing in there:
        if not any(fits(row, thing) for row in listed):
            kind, consumer, place, key = thing
            faults.append(f"{kind} {place if consumer == OURS else consumer + ' ' + place}{' ' + '.'.join(key) if key else ''}: no row in {ROWS}")
    for row in listed:
        if row["consumer"] == OURS and not row["to"].startswith("https://") and not guides.there(root, row["to"]):
            faults.append(f"{label(row)}: a row without its file")
        elif not any(fits(row, thing) for thing in there):
            faults.append(f"{label(row)}: a row without its thing")
        if row["owner"] == OURS and "from" in row and not guides.there(root, row["from"]):
            faults.append(f"{label(row)}: {row['from']} is not in this repository")
    return faults


def equal_files(root, listed, family):
    """Files here that a sibling has with the same bytes. A file that a kit installed belongs to the kit."""
    kits = set(json.loads(guides.plain(root, guides.KITS))["files"]) if guides.there(root, guides.KITS) else set()
    ours = {}
    for line in git(root, "ls-files", "-s", "-z").split("\0")[:-1]:
        head, _, name = line.partition("\t")
        if name not in kits and not name.startswith((".", "tests/", "scripts/")) and (Path(root) / name).lstat().st_size > 200:  # A tiny file can be equal by chance, and a sample of a test stays as it was.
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
                if re.search(r"(?:^|/|-)(?:LICENSE|OFL|CODE_OF_CONDUCT)[^/]*$", name) or path.rsplit("/", 1)[-1] in ("CODE_OF_CONDUCT.md", "LICENSE"):
                    continue
                if not any(row["kind"] == "copy" and (name + "/").startswith((row["to"] if row["consumer"] == OURS else row["from"]).rstrip("/") + "/")
                           for row in listed):
                    faults.append(f"{name}: the same file as {path} of {short}, and no row in {ROWS}")
    return sorted(faults)


def foreign(data):
    """(rows, members by repository) of the map of a sibling, when each has the form that is used here."""
    if not isinstance(data, dict):
        raise ValueError("their map is no object")
    members, listed = data.get("members"), data.get("rows")
    for what, some, need in (("members", members, ("name",)), ("rows", listed, ("kind", "owner", "consumer", "to"))):
        if not isinstance(some, list) or not all(isinstance(one, dict) and all(isinstance(one.get(field), str) for field in need) for one in some):
            raise ValueError(f"their {what} have another form")
    if not all(isinstance(one.get(field), (str, type(None))) for one in members for field in ("repository", "site")):
        raise ValueError("their members have another form")
    return listed, {one["repository"].removeprefix("https://github.com/"): one for one in members if one["repository"]}


def site_tool():
    """tools/site.py has the name of a module of Python, so it is loaded by its place."""
    spec = importlib.util.spec_from_file_location("publish_site", ROOT / "tools/site.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
        except ImportError as error:
            return "unreachable", f"{error}. Run it with tools/requirements.txt"
        except (OSError, ValueError, LookupError, TypeError, AttributeError, RecursionError, subprocess.SubprocessError, RuntimeError) as error:
            return "changed", f"{type(error).__name__}: {error}"  # One bad record is a finding of its own row and stops no other.

    def pin(self, row):
        if row["owner"] == OURS:
            import os_sync
            return os_sync.compare(self.root, "HEAD", self.family)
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
        held = self.taken(row, self.family.tree(repository, pin))
        if held and None not in held.values() and held == self.taken(row, self.family.tree(repository)):
            return "in step", ""  # What changed there is nothing that we hold.
        return ("in step", "") if old == new else ("behind", f"{row['from']} changed in the {after} commits after {pin[:12]}")

    def taken(self, pin, tree):
        """The files under a pin that we hold, with what stands there in that tree: those named beside the commit in its document, and
        the part that a row of copies says."""
        beside = value(facts.document(self.root, pin["to"], dict), pin["key"][:-1]).get("files") if len(pin["key"]) > 1 else None
        named = {name: tree.get(name) for name in beside or () if name.startswith(pin["from"] + "/")}
        return named | {row["from"] + name.removeprefix(row["to"]): tree.get(row["from"] + name.removeprefix(row["to"])) for row in self.rows
                if row["kind"] == "copy" and row.get("part") and (row["owner"], row["consumer"]) == (pin["owner"], OURS)
                and (row["from"] + "/").startswith(pin["from"] + "/")
                for name in git(self.root, "ls-files", "-z", "--", row["to"]).split("\0")[:-1]}

    def copy(self, row):
        if row["to"] == facts.FAMILY:
            return self.map(row)
        repository, commit = OWNER + row["owner"], None
        # A pin counts for its own path. Any other copy is compared with the main of its owner.
        pin = next((one for one in self.rows if one["kind"] == "pin" and one["owner"] == row["owner"] and one["consumer"] == OURS
                    and (row["from"] + "/").startswith(one["from"] + "/")), None)
        if pin:
            commit = value(facts.document(self.root, pin["to"], dict), pin["key"])
        theirs, faults, count = self.family.tree(repository, commit), [], 0
        for line in git(self.root, "ls-files", "-z", "--", row["to"]).split("\0")[:-1]:
            data = guides.plain(self.root, line)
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
        listed, theirs = foreign(data)
        ours, faults = {one["repository"]: one for one in facts.members(self.root)}, []
        for name in sorted((theirs.keys() | ours.keys()) - {OWNER + OURS}):
            if name not in ours or name not in theirs:
                faults.append(f"{name}: only in {'their' if name in theirs else 'our'} list")
                continue
            a, b = ours[name], theirs[name]
            faults += [f"{name}: {field} is {a[x]!r} here and {b.get(y)!r} there" for field, x, y in (("name", "name", "name"), ("header", "header", "header"))
                       if (type(a[x]), a[x]) != (type(b.get(y)), b.get(y))]  # 1 is not true here.
            if a["linked"] != bool(b.get("site")):
                faults.append(f"{name}: linked is {a['linked']} here, and their address is {b.get('site')!r}")
            elif a["linked"] and a["address"] != b["site"]:
                faults.append(f"{name}: address is {a['address']!r} here and {b['site']!r} there")
        # Their rows about us say the same as ours. How a page is built or read is each side's own.
        fields = ("kind", "owner", "from", "key", "consumer", "to", "part", "review")
        mine = {(row["kind"], row["consumer"], row["to"]): row for row in self.rows}
        about = [other for other in listed if OURS in (other["owner"], other["consumer"])]
        said = {(other["kind"], other["consumer"], other["to"]) for other in about}
        faults += [f"{label(mine[place])}: {LACKS}" for place in mine if place not in said and self.shared(mine[place])]
        for other in about:
            row = mine.get((other["kind"], other["consumer"], other["to"]))
            if row is None:
                faults.append(f"{label(other)}: a row in their list and none in ours")
            else:
                faults += [f"{label(other)}: {field} is {row.get(field)!r} here and {other.get(field)!r} there"
                           for field in fields if (field != "from" or row["kind"] != "live") and row.get(field) != other.get(field)]
        return ("changed", f"{len(faults)} differences: " + "; ".join(faults)[:400]) if faults else ("in step", "")

    def shared(self, row):
        """Their map holds what one repository copies or pins from another. The rest is looked after by its owner alone.
        A pin on us comes into it once the other side has registered it. When nobody can read that, its own row says so."""
        if row["kind"] not in ("copy", "pin") or row["owner"] == row["consumer"]:
            return False
        try:
            return row["owner"] != OURS or self.pin(row)[0] != "not-registered"
        except (Unreachable, Missing):
            return False

    def made(self, row):
        if row["from"] == "tools/identity.py":
            import identity
            faults = identity.stale()
        elif row["to"].startswith("docs/"):
            return self.report(row)
        elif row["to"] == "site":
            faults, cut = site_tool().drift()
            return ("changed", "; ".join(faults)[:400]) if faults else ("in step", f"without the outlines of {cut} fonts that are cut from others; tools/site.py check makes them again in Pack")
        else:
            faults = [path.relative_to(self.root).as_posix() for path, data in facts.pages(self.root).items()
                      if guides.plain(self.root, path.relative_to(self.root).as_posix()) != data and (path.relative_to(self.root).as_posix() + "/").startswith(row["to"] + "/")]
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", "")

    def report(self, row):
        """The reports about the fonts. Making them again needs the checkers or a licensed Windows, so here only the versions are compared."""
        import measure  # It knows which families have a font of Windows beside them.
        faults = []
        for family in facts.document(self.root, "pack/families.json", dict)["families"]:
            page = f"{row['to']}/{family['slug']}.md" if row["to"] == "docs/quality" else row["to"]
            text = guides.plain(self.root, page).decode("utf-8") if guides.there(self.root, page) else ""
            said = re.search(rf"^#+ {re.escape(family['name'])} (\d+\.\d+)(?: \([a-z]+\))?$", text, re.M)
            if (said or row["to"] == "docs/quality" or family["slug"] in measure.REFERENCE_FAMILIES) and (not said or said[1] != family["version"]):
                faults.append(f"{family['name']} is version {family['version']}, and {row['to']} says {said[1] if said else 'nothing'}")
        return ("changed", "; ".join(faults)[:400]) if faults else ("in step", f"compared by version; {row['from']} checks the rest")

    def live(self, row):
        import links
        import site_live
        if row["consumer"] != OURS:
            return links.look(row, self.family)
        ask = site_live.about if row["to"].startswith("https://github.com/") else (lambda: site_live.listed(site_live.listing(self.root / "site")))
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
    import site_live
    listed = rows(root)
    family = family or siblings.Siblings()
    look, before = Look(root, listed, family), site_live.end
    site_live.end = min(before, time.monotonic() + family.end - family.clock())  # The live site is read in the same time as the siblings.
    try:
        return _status(root, listed, family, look)
    finally:
        site_live.end = before


def _status(root, listed, family, look):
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


LACKS = "a row in our list and none in theirs"  # The one fault of a copy that its owner has to mend.


def tell(found, send, folder):
    """One message for each row and state to the side that has to act. Returns what could not be sent."""
    folder.mkdir(parents=True, exist_ok=True)
    book, failed = folder / "family-told.json", []
    said = json.loads(book.read_text(encoding="utf-8")) if book.is_file() else {}
    for row, state, sentence in found:
        other, name = row["owner"] if row["consumer"] == OURS else row["consumer"], label(row)
        own = row["consumer"] == OURS and state not in GOOD and LACKS not in sentence
        if other == OURS or own or state not in WRONG | GOOD:
            continue  # What we have to put right ourselves is our own next task, and silence is no state.
        last, number = said.get(name, ["", 0])
        if state in GOOD:
            said[name] = ["", number]
        elif last != state:  # The sentence may change while the state stands, and that is no news.
            if send(other, f"{state}: {row['to']}", sentence, f"fonts-row {name} {number + 1}"):
                said[name] = [state, number + 1]
            else:
                failed.append(name)
    draft = book.with_suffix(".tmp")
    draft.write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8")
    os.replace(draft, book)
    return failed


LANES = {"impossible-os": "impossible/main", "ImpossibleSDK": "impossible/apps"}


def lane(other):
    """The lane of a sibling: the name of its repository, except for the two that have another."""
    return LANES.get(other) or "impossible/" + other.removeprefix("Impossible").lower()


def helio(other, subject, text, key):
    done = subprocess.run(["helio", "tell", lane(other), subject[:120], "--key", key], input=text, capture_output=True, text=True, timeout=60)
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
