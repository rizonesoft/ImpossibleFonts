"""Check the Fonts website link on each sibling's main README and start page, and that each member we link answers."""

import json
import re
import sys
from html.parser import HTMLParser
from http.client import HTTPException
from pathlib import Path

import facts
import web

ROOT = "https://fonts.impossibleos.co"
CHECKOUT = Path(__file__).resolve().parents[1]
LIMIT = 8 * 1024 * 1024
DEADLINE = 15
OWNER, OURS = "rizonesoft/", "ImpossibleFonts"


def pages():
    """The published start page of each sibling that links to this site, by its repository, from pack/family-rows.json."""
    return {row["consumer"]: row["to"] for row in facts.document(CHECKOUT, "pack/family-rows.json", list)
            if row["kind"] == "live" and row["owner"] == OURS and row["consumer"] != OURS}


def read(url, accept):
    return web.read(url, LIMIT, DEADLINE, accept).decode("utf-8")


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


def members():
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
            read(one["address"], "text/html")
            print(f"{one['name']}: answers at {one['address']}")
        except (OSError, HTTPException, ValueError) as e:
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


def look(row, family):
    """(state, sentence) of the README and the published start page of one sibling, for tools/family_rows.py."""
    name = OWNER + row["consumer"]
    readme = family.read(f"{web.API}repos/{name}/readme?ref={family.head(name)}", "application/vnd.github.html+json").decode("utf-8")
    faults = [] if linked(readme) else [f"{row['consumer']}/README.md: missing {ROOT}/"]
    fault = start(row["to"], lambda address: family.read(address, "text/html").decode("utf-8"))
    faults += [f"{row['to']}: {fault}"] if fault else []
    return ("changed", "; ".join(faults)) if faults else ("in step", "")


def main():
    result = members()
    for repo, home in pages().items():
        api = f"{web.API}repos/{OWNER}{repo}"
        try:
            commit = json.loads(
                read(api + "/commits/main", "application/vnd.github+json")
            )["sha"]
            if not isinstance(commit, str) or not re.fullmatch("[0-9a-f]{40}", commit):
                raise ValueError("invalid main commit")
        except (
            OSError,
            HTTPException,
            ValueError,
            KeyError,
            TypeError,
            RecursionError,
        ) as e:
            print(f"{repo}/main: unreadable ({e})")
            result = 2
            continue
        print(f"{repo} main {commit}")

        for place, ask in ((f"{repo}/README.md", lambda: None if linked(read(f"{api}/readme?ref={commit}", "application/vnd.github.html+json"))
                            else f"missing {ROOT}/"),
                           (home, lambda: start(home, lambda address: read(address, "text/html")))):
            try:
                fault = ask()
                print(f"{place}: {fault or 'linked'}")
                result = max(result, int(bool(fault)))
            except (OSError, HTTPException, ValueError, RecursionError) as e:
                print(f"{place}: unreadable ({e})")
                result = 2
    return result


if __name__ == "__main__":
    sys.exit(main())
