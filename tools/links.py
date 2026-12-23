"""Check the Fonts website link on each sibling's main README and start page, and that each member we link answers."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import facts
import siblings
import web

ROOT = "https://fonts.impossibleos.co"
CHECKOUT = Path(__file__).resolve().parents[1]
OWNER, OURS = "rizonesoft/", "ImpossibleFonts"


def pages():
    """The start page of each sibling that links to this site. Which ones do is a row, and the address is that of site/family.json."""
    known = {one["repository"].removeprefix(OWNER): one["address"] for one in facts.members(CHECKOUT)}
    return {row["consumer"]: known[row["consumer"]] for row in facts.document(CHECKOUT, "pack/family-rows.json", list)
            if row["kind"] == "live" and row["owner"] == OURS and row["consumer"] != OURS}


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

    def __init__(self, source, project=None):
        super().__init__()
        self.project = project or {}
        self.hidden = []
        self.anchor = False
        self.found = False
        self.redirects = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if self.hidden or tag in self.inert or "hidden" in fields or "inert" in fields:
            if tag not in self.void:
                self.hidden.append(tag)
            return
        if tag == "meta" and (fields.get("http-equiv") or "").lower() == "refresh":
            self.redirects.append(fields.get("content") or "")
        if tag == "a":
            href = (fields.get("href") or "").strip()
            if href in ("{{fonts_url}}", "{{fonts_url}}/"):
                href = self.project.get("fonts_url", "") + href[len("{{fonts_url}}") :]
            self.anchor = href.lower() in (ROOT, ROOT + "/")
        if tag == "img" and self.anchor and fields.get("src"):
            self.found = True

    def handle_endtag(self, tag):
        if self.hidden:
            if self.hidden[-1] == tag:
                self.hidden.pop()
        elif tag == "a":
            self.anchor = False

    def handle_data(self, data):
        if self.anchor and not self.hidden and data.strip():
            self.found = True


def linked(source, project=None):
    return Page(source, project).found


def members(family):
    """Ask each address that the README and the site link for its page."""
    result = 0
    try:
        found = facts.members(CHECKOUT)
    except (OSError, ValueError) as e:
        print(f"{facts.FAMILY}: refused ({e})")
        return 2
    for one in found:
        if not one["linked"]:
            print(f"{one['name']}: not linked yet")
            continue
        try:
            family.read(one["address"], "text/html").decode("utf-8")
            print(f"{one['name']}: answers at {one['address']}")
        except (siblings.Unreachable, siblings.Missing, ValueError) as e:
            print(f"{one['name']}: no page at {one['address']} ({e})")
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
    family = family or siblings.Siblings()
    result = members(family)
    try:
        homes = pages()
    except (OSError, ValueError):
        return 2  # members has said why.
    for repo, home in homes.items():
        wrong, silent = inspect(repo, home, family)
        print("\n".join([*wrong, *silent]) or f"{repo}: linked from its README and {home}")
        result = max(result, 2 if silent else int(bool(wrong)))
    return result


if __name__ == "__main__":
    sys.exit(main())
