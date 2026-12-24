"""Check the Fonts website link on each sibling's main README and start page, and that each member we link answers."""

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

import facts
import siblings
import web

ROOT = "https://fonts.impossibleos.co"
CHECKOUT = Path(__file__).resolve().parents[1]
OWNER, OURS = "rizonesoft/", "ImpossibleFonts"
READERS = 6  # siblings asked at the same time
SEEN, STYLED, HIDDEN, INERT = range(4)  # how the inside of an element is seen; the stronger one wins


def pages():
    """The start page of each sibling that links to this site. Which ones do is a row, and the address is that of site/family.json."""
    known = {one["repository"].removeprefix(OWNER): one["address"] for one in facts.members(CHECKOUT)}
    try:
        return {row["consumer"]: known[row["consumer"]] for row in facts.document(CHECKOUT, "pack/family-rows.json", list)
                if row["kind"] == "live" and row["owner"] == OURS and row["consumer"] != OURS}
    except (KeyError, TypeError) as error:
        raise ValueError(f"pack/family-rows.json: a row does not fit {facts.FAMILY} ({type(error).__name__}: {error})") from None


class Page(HTMLParser):
    void = frozenset(
        [
            "area",
            "base",
            "br",
            "col",
            "embed",
            "hr",
            "img",
            "input",
            "link",
            "meta",
            "param",
            "source",
            "track",
            "wbr",
        ]
    )
    inert = frozenset(
        ["script", "style", "template", "textarea", "title", "noscript", "iframe"]
    )

    # A start tag of these ends an open element of the same kind, whose own end tag may be left out.
    ends_itself = frozenset(["p", "li", "option", "dt", "dd", "tr", "td", "th"])

    def __init__(self, source):
        super().__init__()
        self.open = []  # (tag, how what it holds is seen, whether it is a link to our site)
        self.found = self.styled = False
        self.redirects = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        fields = dict(reversed(attrs))  # As in a browser, the first of two equal attributes counts.
        around = self.open[-1][1] if self.open else SEEN
        if around != INERT and tag == "meta" and (fields.get("http-equiv") or "").strip().lower() == "refresh":
            self.redirects.append(fields.get("content") or "")  # It works in a hidden place too.
        if self.open and self.open[-1][0] == tag and tag in self.ends_itself:
            self.open.pop()
            around = self.open[-1][1] if self.open else SEEN
        if tag == "a":  # No link stands in another one. The new one ends it, and what is open in it stays open.
            self.open = [(name, seen, ours and seen == INERT) for name, seen, ours in self.open]
        own = INERT if tag in self.inert else HIDDEN if "hidden" in fields or "inert" in fields or (tag == "dialog" and "open" not in fields) \
            else STYLED if (fields.get("style") or "").strip() else SEEN
        seen = max(around, own)
        ours = tag == "a" and (fields.get("href") or "").strip().lower() in (ROOT, ROOT + "/")
        if tag == "img" and fields.get("src"):
            self.content(seen)
        if tag not in self.void:
            self.open.append((tag, seen, ours))

    def handle_endtag(self, tag):
        # An end tag also ends what stands open inside its element, but it does not reach out of a template or script.
        for place in range(len(self.open) - 1, -1, -1):
            if self.open[place][0] == tag:
                del self.open[place:]
                break
            if self.open[place][0] in self.inert:
                break

    def handle_data(self, data):
        if data.strip():
            self.content(self.open[-1][1] if self.open else SEEN)

    def content(self, seen):
        """A word or a picture: with it a link to our site can be clicked, if it is seen."""
        if any(ours for _, _, ours in self.open):
            self.found |= seen == SEEN
            self.styled |= seen == STYLED


def linked(source):
    """Whether a page has a link to our site that it does not hide. A link under an inline style can be seen or not, and no
    style is worked out here, so a page that has no other link cannot be judged. Style sheets are not read."""
    page = Page(source)
    if page.styled and not page.found:
        raise ValueError(f"its link to {ROOT}/ stands under an inline style, so look at the page")
    return page.found


class Once:
    """A look at the family that keeps each page it was given, so the start page that answers is the one that is read."""

    def __init__(self, family):
        self.family, self.head, self.kept = family, family.head, {}

    def read(self, url, accept="*/*"):
        if url not in self.kept:
            try:
                self.kept[url] = self.family.read(url, accept)
            except (siblings.Unreachable, siblings.Missing) as error:
                self.kept[url] = error
        if isinstance(self.kept[url], Exception):
            raise self.kept[url]
        return self.kept[url]


def members(family, readers):
    """Ask each address that the README and the site link for its page."""
    result = 0
    try:
        found = facts.members(CHECKOUT)
    except (OSError, ValueError) as e:
        print(f"{facts.FAMILY}: refused ({e})")
        return 2

    def ask(one):
        try:
            family.read(one["address"], "text/html").decode("utf-8")
        except (siblings.Unreachable, siblings.Missing, ValueError) as error:
            return error

    asked = readers.map(ask, [one for one in found if one["linked"]])
    for one in found:
        if not one["linked"]:
            print(f"{one['name']}: not linked yet")
            continue
        error = next(asked)
        if error is None:
            print(f"{one['name']}: answers at {one['address']}")
        else:
            print(f"{one['name']}: no page at {one['address']} ({error})")
            result = 2
    return result


def start(address, get):
    """What is missing on a published start page, or None. One that sends the reader on to a page beside it is followed once."""
    source = get(address)
    onward = Page(source).redirects
    if onward:
        beside = re.fullmatch(r"0\s*;\s*(?i:url)=([a-z0-9-]+\.html)", onward[0])
        if len(onward) != 1 or not beside:
            return "sends the reader to another place"
        source = get(address + beside[1])
        if Page(source).redirects:
            return "sends the reader on twice"
    return None if linked(source) else f"missing {ROOT}/"


def inspect(repo, home, family):
    """(what is wrong, what could not be read) of the README and the start page of one sibling. Each is asked for by itself."""
    name, wrong, silent = OWNER + repo, [], []

    def readme():
        text = family.read(f"{web.API}repos/{name}/readme?ref={family.head(name)}", "application/vnd.github.html+json").decode("utf-8")
        return None if linked(text) else f"missing {ROOT}/"

    for place, ask in ((f"{repo}/README.md", readme), (home, lambda: start(home, lambda address: family.read(address, "text/html").decode("utf-8")))):
        try:
            fault = ask()
            wrong += [f"{place}: {fault}"] if fault else []
        except siblings.Missing:
            wrong.append(f"{place}: not there")
        except (siblings.Unreachable, ValueError, RecursionError) as e:
            silent.append(f"{place}: unreadable ({e})")
    return wrong, silent


def look(row, family):
    """(state, sentence) for tools/family_rows.py. What is known to be wrong stays known when the rest is silent."""
    wrong, silent = inspect(row["consumer"], pages()[row["consumer"]], family)
    return "changed" if wrong else "unreachable" if silent else "in step", "; ".join(wrong + silent)


def main(family=None):
    family = Once(family or siblings.Siblings())
    with ThreadPoolExecutor(READERS) as readers:
        result = members(family, readers)
        try:
            homes = pages()
        except (OSError, ValueError) as e:
            print(f"pages: refused ({e})")
            return 2
        for (repo, home), (wrong, silent) in zip(homes.items(), readers.map(lambda one: inspect(*one, family), homes.items())):
            print("\n".join([*wrong, *silent]) or f"{repo}: linked from its README and {home}")
            result = max(result, 2 if silent else int(bool(wrong)))
    return result


def login():
    """GH_TOKEN, or the login that `gh` has on this PC. Without one GitHub answers 60 times an hour, which is six checks."""
    if os.environ.get("GH_TOKEN"):
        return os.environ["GH_TOKEN"]
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=5, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


if __name__ == "__main__":
    sys.exit(main(siblings.Siblings(token=login())))
