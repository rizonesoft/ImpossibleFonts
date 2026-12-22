"""Check the Fonts website link on each sibling's main README and start page, and that each member we link answers."""

import json
import re
import signal
import sys
from pathlib import Path
from html.parser import HTMLParser
from http.client import HTTPException
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = "https://fonts.impossibleos.co"
FAMILY = Path(__file__).resolve().parents[1] / "site/family.json"
LIMIT = 8 * 1024 * 1024
DEADLINE = 15
PAGES = {
    "impossible-os": "gh-pages/index.html",
    "ImpossibleSDK": "site/home.html",
    "ImpossibleBrand": "site/icons.html",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


opener = build_opener(NoRedirect()).open


def read(url, accept):
    def expired(*_):
        raise TimeoutError("response deadline exceeded")

    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, DEADLINE)
    try:
        request = Request(
            url, headers={"Accept": accept, "User-Agent": "ImpossibleFonts-links"}
        )
        with opener(request, timeout=DEADLINE) as response:
            data = response.read(LIMIT + 1)
            if len(data) > LIMIT:
                raise ValueError("response too large")
            if int(response.headers.get("Content-Length", len(data))) != len(data):
                raise ValueError("incomplete response")
            return data.decode("utf-8")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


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
    for one in json.loads(FAMILY.read_text(encoding="utf-8")):
        if not one["linked"]:
            continue
        try:
            read(one["address"], "text/html")
            print(f"{one['name']}: answers at {one['address']}")
        except (OSError, HTTPException, ValueError) as e:
            print(f"{one['name']}: no page at {one['address']} ({e})")
            result = 2
    return result


def main():
    result = members()
    for repo, home in PAGES.items():
        api = f"https://api.github.com/repos/rizonesoft/{repo}"
        path = "main"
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
        raw = f"https://raw.githubusercontent.com/rizonesoft/{repo}/{commit}/"
        for path in ("README.md", home):
            try:
                project = None
                if path == "README.md":
                    source = read(
                        f"{api}/readme?ref={commit}", "application/vnd.github.html+json"
                    )
                else:
                    if repo == "ImpossibleBrand":
                        path = "site/index.html"
                        redirects = Page(read(raw + path, "text/html")).redirects
                        if len(redirects) != 1 or not re.fullmatch(
                            r"0\s*;\s*(?i:url)=icons\.html", redirects[0]
                        ):
                            print(f"{repo}/{path}: missing redirect to icons.html")
                            result = max(result, 1)
                            continue
                    if repo == "impossible-os":
                        path = "project.json"
                        project = json.loads(read(raw + path, "application/json"))
                        if not isinstance(project, dict) or not isinstance(
                            project.get("fonts_url", ""), str
                        ):
                            raise ValueError("invalid project metadata")
                    path = home
                    source = read(raw + path, "text/html")
                if linked(source, project):
                    print(f"{repo}/{path}: linked")
                else:
                    print(f"{repo}/{path}: missing {ROOT}/")
                    result = max(result, 1)
            except (OSError, HTTPException, ValueError, RecursionError) as e:
                print(f"{repo}/{path}: unreadable ({e})")
                result = 2
    return result


if __name__ == "__main__":
    sys.exit(main())
