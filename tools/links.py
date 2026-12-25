"""Check the Fonts website link on each sibling's main README and start page, and that each member we link answers."""

import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote

import facts
import siblings
import web

ROOT = "https://fonts.impossibleos.co"
CHECKOUT = Path(__file__).resolve().parents[1]
ROWS = "pack/family-rows.json"
OWNER, OURS = "rizonesoft/", "ImpossibleFonts"
READERS = 6  # siblings asked at the same time
HIDES, LINKS = "/hides", "/links"  # no name of a tag


def pages():
    """The start page of each sibling that links to this site. Which ones do is a row, and the address is that of site/family.json."""
    known = {one["repository"].removeprefix(OWNER): one["address"] for one in facts.members(CHECKOUT)}
    try:
        asked = [row["consumer"] for row in facts.document(CHECKOUT, ROWS, list)
                 if row["kind"] == "live" and row["owner"] == OURS and row["consumer"] != OURS]
        homes = {name: known[name] for name in asked}
    except (KeyError, TypeError) as error:
        raise ValueError(f"{ROWS}: a row does not fit {facts.FAMILY} ({type(error).__name__}: {error})") from None
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(f"{ROWS}: not readable ({error})") from None
    if len(homes) != len(asked):
        raise ValueError(f"{ROWS}: a sibling has two rows")
    return homes


def unasked(homes):
    """The members that we link and that no row asks for a link to us. Without their rows a full answer would be a false one."""
    return sorted(name for one in facts.members(CHECKOUT) if one["linked"]
                  and (name := one["repository"].removeprefix(OWNER)) not in {*homes, OURS})


def names(text):
    return frozenset(text.split())


class Page(HTMLParser):
    """The links and the refreshes of a page, nested as the HTML standard nests them (13.2, "Parsing HTML documents")."""
    whole = names("html head body")
    void = names("area base br col embed hr img input link meta param source track wbr")
    # What stands in these is text to a browser that runs scripts. HTMLParser knows it of script and style alone.
    raw = names("script style textarea title noscript iframe noembed noframes xmp")
    # The end of another element does not end these. A browser opens them again behind it.
    formatting = names("a b big code em font i nobr s small strike strong tt u")
    # The start of these ends an open paragraph, whose own end tag may be left out.
    ends_paragraph = names("address article aside blockquote center dd details dialog dir div dl dt fieldset figcaption figure footer form h1 h2 h3 "
                           "h4 h5 h6 header hgroup hr li listing main menu nav ol p plaintext pre search section summary table ul xmp")
    scope = names("template table caption td th marquee object applet")  # What an end tag does not reach out of.
    # An end tag of an element that is not among these does not reach out of one that is.
    special = ends_paragraph | void | raw | scope | names("button select li tbody td tfoot th thead tr body head html")
    items = special - names("address div p")
    # The start of one of these ends the one before it, unless one of the second has begun in between.
    ends_before = {"li": (names("li"), items), "dt": (names("dt dd"), items), "dd": (names("dt dd"), items),
                   "option": (names("option"), special), "tr": (names("tr"), names("table")),
                   "td": (names("td th"), names("table tr")), "th": (names("td th"), names("table tr"))}
    headings = names("h1 h2 h3 h4 h5 h6")
    deepest = 512 - len(names("html body"))  # Browsers nest no deeper either. Those two are around everything.
    most = 100000  # Tags in a page. It takes about two seconds to read as many.

    def __init__(self, source):
        super().__init__()
        self.tags = 0
        self.open = []  # (tag, whether it hides what it holds, whether it is a link to our site)
        self.count = Counter()  # of the open tags, of those that hide and of our links, so that no tag costs a walk
        self.found = self.based = self.veiled = False
        self.redirects = []
        self.feed(source)
        self.close()
        self.found &= not self.veiled

    def drop(self, place):
        self.tally(*self.open.pop(place), -1)

    def tally(self, tag, hides, ours, by):
        self.count[tag] += by
        self.count[HIDES] += by * hides
        self.count[LINKS] += by * ours

    def end(self, ended, bounds):
        """End the last open element of these, with what stands open in it. It is not looked for beyond a bound."""
        for tag in ended:
            if self.count[tag]:
                break
        else:
            return
        for place in range(len(self.open) - 1, -1, -1):
            if self.open[place][0] in ended:
                if ended <= self.formatting and any(name in self.special for name, _, _ in self.open[place + 1:]):
                    return self.drop(place)  # `</b>` ends no block that began in the bold text.
                for inner in range(len(self.open) - 1, place, -1):
                    if self.open[inner][0] not in self.formatting or "template" in ended:
                        self.drop(inner)
                return self.drop(place)
            if self.open[place][0] in bounds or self.open[place][0] == "template":
                return

    def another(self):
        self.tags += 1
        if self.tags > self.most:
            raise ValueError(f"more than {self.most} tags")

    def handle_starttag(self, tag, attrs):
        self.another()
        fields = dict(reversed(attrs))  # As in a browser, the first of two equal attributes counts.
        if not self.count["template"]:
            if tag == "meta" and (fields.get("http-equiv") or "").strip().lower() == "refresh":
                self.redirects.append(fields.get("content") or "")  # It works in a hidden place too.
            self.based |= tag == "base" and "href" in fields
        if tag in self.whole:
            # There is one of each. A later tag adds its attributes to it, and no end tag shuts out what follows.
            self.veiled |= tag != "head" and not self.count["template"] and ("hidden" in fields or "inert" in fields)
            return
        if tag in ("tr", "td", "th") and not self.count["table"]:
            return  # A browser drops a cell that stands in no table.
        if tag in self.ends_paragraph:
            self.end({"p"}, self.scope | {"button"})
        if tag in self.headings and self.open and self.open[-1][0] in self.headings:
            self.drop(-1)
        if tag == "button":
            self.end({"button"}, self.scope)
        if tag in self.ends_before:
            self.end(*self.ends_before[tag])
        if tag == "a":  # No link stands in another one. The new one ends it, and what is open in it stays open.
            for place in range(len(self.open) - 1, -1, -1):
                if self.open[place][0] == "template" or not self.count["a"]:
                    break
                if self.open[place][0] == "a":
                    self.drop(place)
                    break
        if len(self.open) == self.deepest:
            raise ValueError("more than 512 elements stand in each other")
        hides = tag in self.raw or tag == "template" or "hidden" in fields or "inert" in fields or (tag == "dialog" and "open" not in fields)
        if tag in self.void or tag == "svg":
            if not hides and (tag == "svg" or tag == "img" and (fields.get("src") or fields.get("srcset"))):
                self.content()
        if tag not in self.void:
            ours = tag == "a" and (fields.get("href") or "").strip().lower() in (ROOT, ROOT + "/")
            self.open.append((tag, hides, ours))
            self.tally(tag, hides, ours, 1)
        if tag in self.raw:
            self.set_cdata_mode(tag)

    def handle_startendtag(self, tag, attrs):
        """A slash ends no element of HTML. In a drawing it does."""
        self.handle_starttag(tag, attrs)
        if self.count["svg"] or self.count["math"]:
            self.tags -= 1  # It is one tag.
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        self.another()
        if tag == "template" or tag in self.formatting:
            self.end({tag}, names("") if tag == "template" else self.scope)
        elif tag in self.headings:
            self.end(self.headings, self.scope)
        elif tag in self.special:
            self.end({tag}, self.scope - {tag} | {"li": {"ol", "ul"}, "p": {"button"}}.get(tag, set()))
        else:
            self.end({tag}, self.special)

    def handle_data(self, data):
        if self.count[LINKS] and data.strip():
            self.content()

    def content(self):
        """A word or a picture: with it a link to our site can be clicked, if its page does not hide it."""
        self.found |= bool(self.count[LINKS]) and not self.count[HIDES]


def linked(source):
    """Whether a page has a link to our site that its HTML does not hide: by `hidden`, `inert`, a closed dialog, a template or
    a place whose content is text. No style is read and no script is run, so what these alone hide is not found out."""
    return Page(source).found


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

    asked = {}
    for one in found:
        if one["linked"]:
            asked[readers.submit(ask, one)] = one
        else:
            print(f"{one['name']}: not linked yet")
    for answer in as_completed(asked):  # Each is told as soon as it is known.
        one, error = asked[answer], answer.result()
        if error is None:
            print(f"{one['name']}: answers at {one['address']}", flush=True)
        else:
            print(f"{one['name']}: no page at {one['address']} ({error})", flush=True)
            result = 2
    return result


def beside(address, content):
    """The address of the page in the same directory that a refresh leads to, or None if it leads anywhere else.

    These are the steps of a browser: "shared declarative refresh steps" of the HTML standard, then the parser of the URL
    standard for an address on https. urllib.parse follows an older standard and finds other places."""
    found = re.fullmatch(r"\s*[\d.]+(?=[\s;,])\s*[;,]?\s*(?:url\s*=\s*)?(.+)", content, re.IGNORECASE | re.DOTALL)
    if not found:
        return None
    given = found[1]
    if given[0] in "'\"":
        given = given[1:].split(given[0])[0]
    given = re.sub("[\t\n\r]", "", given.strip("".join(map(chr, range(33)))))
    before, question, query = given.split("#")[0].partition("?")
    before = before.replace("\\", "/")
    host, path = address.removeprefix("https://").split("/", 1)
    if scheme := re.match(r"([a-z][a-z0-9+.-]*):", before, re.IGNORECASE):
        if scheme[1].lower() != "https":
            return None
        before = before[scheme.end():]
    if before.startswith("//"):
        named, _, before = before.lstrip("/").partition("/")
        login, _, named = named.rpartition("@")
        name, _, port = named.partition(":")
        # A host may be written with % and in any width or case. Its port is a number, and 443 is that of https.
        if login not in ("", ":") or unicodedata.normalize("NFKC", unquote(name)).lower() != host or not re.fullmatch("(?:0*443)?", port):
            return None
        before = "/" + before
    steps = [] if before.startswith("/") else path.split("/")[:-1]
    parts = before.removeprefix("/").split("/")
    for place, part in enumerate(parts):
        dots, last = part.lower().replace("%2e", "."), place == len(parts) - 1
        if dots == "..":
            del steps[-1:]
        if dots not in (".", ".."):
            steps.append(part)
        elif last:
            steps.append("")
    # What each part of an address may hold as it is; the rest is written with %.
    target = f"https://{host}/" + quote("/".join(steps), safe="%/:[]@!$&'()*+,;=~|") + question + quote(query, safe="%/:?[]@!$&()*+,;=~|^`{}\\")
    return target if target.startswith(address) and "/" not in target.removeprefix(address).split("?")[0] else None


def start(address, get):
    """What is missing on a published start page, or None. One that sends the reader on to a page beside it is followed once."""
    page = Page(get(address))
    if page.redirects:
        target = beside(address, page.redirects[0])
        if len(page.redirects) != 1 or page.based or not target:
            return "sends the reader to another place"
        page = Page(get(target))
        if page.redirects:
            return "sends the reader on twice"
    return None if page.found else f"missing {ROOT}/"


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
            for name in unasked(homes):
                print(f"{name}: no row in {ROWS} asks for its link")
                result = 2
            if not homes:
                raise ValueError(f"{ROWS}: no sibling is asked for a link")
        except (OSError, ValueError) as e:
            print(f"pages: refused ({e})")
            return 2
        places = {"missing": 0, "unreadable": 0}
        asked = {readers.submit(inspect, repo, home, family): (repo, home) for repo, home in homes.items()}
        limited = False
        for answer in as_completed(asked):
            (repo, home), (wrong, silent) = asked[answer], answer.result()
            print("\n".join([*wrong, *silent]) or f"{repo}: linked from its README and {home}", flush=True)
            limited |= any(line.startswith(f"{repo}/README.md:") and re.search(r"status (403|429)", line) for line in silent)
            result = max(result, 2 if silent else int(bool(wrong)))
            places["missing"] += len(wrong)
            places["unreadable"] += len(silent)
    if places["missing"]:
        print(f'{places["missing"]} missing: ask that project for <a href="{ROOT}/">Impossible Fonts</a> in the place named above.')
    if places["unreadable"]:
        print(f'{places["unreadable"]} unreadable: run this again.')
    if limited:
        print("Status 403 or 429 for a README is the hourly limit of GitHub, which `gh auth login` lifts.")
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
