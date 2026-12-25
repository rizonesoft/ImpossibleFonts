"""Check sibling snapshots without reading the network."""

import io
import json
import sys
import threading
import time
import unittest
from contextlib import redirect_stdout
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import links

URL = "https://fonts.impossibleos.co/"
GOOD = f'<a href="{URL}">Fonts</a>'
SHA = "f" * 40
BRAND = "ImpossibleBrand"
OS = "impossible-os"
SDK = "ImpossibleSDK"
IODINE = "Iodine"
# The members that were linked when this was written. A newer one is linked by the daily job, and is read from the list.
HOMES = {OS: "https://impossibleos.co/", SDK: "https://sdk.impossibleos.co/", BRAND: "https://brand.impossibleos.co/",
         IODINE: "https://iodine.impossibleos.co/", "Screensavers": "https://screensavers.impossibleos.co/",
         **{one["repository"].split("/")[1]: one["address"] for one in links.facts.members(links.CHECKOUT)
            if one["linked"] and one["repository"] != "rizonesoft/ImpossibleFonts"},
         **{f"Impossible{name}": f"https://{name.lower()}.impossibleos.co/" for name in ("Icons", "Cursors", "Wallpapers", "Sounds")}}
READMES = [f"{repo}/README.md" for repo in HOMES]
PAGES = READMES + list(HOMES.values())


class Links(unittest.TestCase):
    def setUp(self):
        self.sources = dict.fromkeys(PAGES, GOOD)
        self.calls = []
        self.silent = set()

    def read(self, url, limit, seconds, accept="*/*", token=None):
        if not url.startswith("https://api.github.com/"):
            self.assertEqual(accept, "text/html")
            if url in self.silent:
                raise OSError("no answer")
            source = self.sources[url]
        else:
            self.calls.append((url, accept))
            repo = url.split("/rizonesoft/")[1].split("/")[0]
            if url.endswith("/commits/main"):
                return json.dumps({"sha": SHA}).encode()
            self.assertTrue(url.endswith("/readme?ref=" + SHA), url)
            self.assertEqual(accept, "application/vnd.github.html+json")
            source = self.sources[f"{repo}/README.md"]
        if isinstance(source, Exception):
            raise source
        return source.encode()

    def family(self):
        return links.siblings.Siblings(get=self.read, token="")

    def check(self, status):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(links.main(self.family()), status, output.getvalue())
        return output.getvalue()

    def test_each_page(self):
        self.check(0)
        self.assertEqual(sum(url.endswith("/commits/main") for url, _ in self.calls), len(HOMES))
        for key in PAGES:
            with self.subTest(key=key), patch.dict(self.sources, {key: "<p>Fonts</p>"}):
                self.assertIn(key + ": missing", self.check(1))
        self.sources.update(dict.fromkeys(PAGES, URL))
        report = self.check(1)
        for key in PAGES:
            self.assertIn(key + ": missing", report)

    def test_silent_member(self):
        linked = [one for one in links.facts.members(links.CHECKOUT) if one["linked"]]
        self.assertGreaterEqual(len(linked), 4)
        for one in linked:
            with self.subTest(name=one["name"]):
                self.silent = {one["address"]}
                self.assertIn(f"{one['name']}: no page at {one['address']}", self.check(2))
        self.silent = set()
        with patch.object(links.facts, "members", side_effect=ValueError("record 0 has an invalid address")):
            self.assertIn("site/family.json: refused", self.check(2))
        self.assertEqual(self.check(0).count("answers at"), len(linked))

    def test_destinations(self):
        self.assertTrue(
            links.linked(
                '<a href="HTTPS://FONTS.IMPOSSIBLEOS.CO"><img src="tile.png"></a>'
            )
        )
        for address in [
            "http://fonts.impossibleos.co/",
            "https://fonts.impossibleos.co.example.org/",
            URL + "docs",
            URL + "?example",
            "https://github.com/rizonesoft/ImpossibleFonts",
        ]:
            self.assertFalse(links.linked(GOOD.replace(URL, address)))
        for page in [
            URL,
            f"<!--{GOOD}-->",
            f"<template>{GOOD}</template>",
            f"<div hidden>{GOOD}</div>",
            f"<p inert>{GOOD}</p>",
            GOOD.replace(">Fonts<", "><"),
            f"<textarea>{GOOD}</textarea>",
        ]:
            self.assertFalse(links.linked(page))

    def test_what_a_browser_would_follow(self):
        """The first of two equal attributes counts, and an end tag may be left out."""
        self.assertFalse(links.linked(f'<a href="/other" href="{URL}">Fonts</a>'))
        self.assertTrue(links.linked(f'<a href="{URL}" href="/other">Fonts</a>'))
        for page in (f"<div hidden><p>old</div>{GOOD}", f"<ul hidden><li>one<li>two</ul>{GOOD}", f"<p hidden>old<p>{GOOD}"):
            self.assertTrue(links.linked(page), page)
        # No style is read, so a link under one counts, whatever a browser makes of it.
        for page in (f'<div style="display:none">{GOOD}</div>', f"<style>a{{display:none}}</style>{GOOD}", f"<details>{GOOD}</details>"):
            self.assertTrue(links.linked(page), page)
        for picture in ('<img srcset="a.png 2x">', "<svg><path d='M0 0'/></svg>"):
            self.assertTrue(links.linked(GOOD.replace("Fonts", picture)), picture)
            self.assertFalse(links.linked(GOOD.replace("Fonts", f"<b hidden>{picture}</b>")), picture)
        self.assertFalse(links.linked(GOOD.replace("Fonts", "<img alt='Fonts'>")))
        self.assertFalse(links.linked(f'<div hidden style="display:block">{GOOD}</div>'))
        self.assertFalse(links.linked(f"<noscript>{GOOD}</noscript>"))
        self.assertFalse(links.linked(f"<iframe><template></iframe><div hidden>{GOOD}</div>"))
        self.assertTrue(links.linked(f"<noscript><template></noscript>{GOOD}"))
        self.assertTrue(links.linked(f'<a href="{URL}"><template><a href="/">X</a></template>Fonts</a>'))
        self.assertFalse(links.linked(f'<a href="{URL}"><template>Fonts</template></a>'))
        self.assertFalse(links.linked(f'<a href="{URL}"><a href="/other">Fonts</a>'))
        self.assertFalse(links.linked(f'<a href="/x"><div hidden>{GOOD}</div></a>'))
        self.assertFalse(links.linked(f"<dialog>{GOOD}</dialog>"))
        self.assertTrue(links.linked(f"<dialog open>{GOOD}</dialog>"))
        for page in (f"<div hidden><p>old{GOOD}</div>", f"<div hidden><template></div>{GOOD}</template></div>", f"<div hidden></p>{GOOD}</div>"):
            self.assertFalse(links.linked(page), page)

    def test_each_page_is_asked_for_once(self):
        asked = []

        def read(url, *rest):
            asked.append(url)
            return self.read(url, *rest)

        with redirect_stdout(io.StringIO()):
            self.assertEqual(links.main(links.siblings.Siblings(get=read)), 0)
        self.assertEqual(sorted(asked), sorted({*asked}))
        self.assertEqual({*HOMES.values()} - {*asked}, set())

    def test_siblings_are_asked_side_by_side(self):
        """One after the other took 14 seconds, and the probe of the plan has 10."""
        side = 6
        together = threading.Barrier(side, timeout=5)

        def read(url, *rest):
            if url in list(HOMES.values())[:side]:
                together.wait()
            return self.read(url, *rest)

        with redirect_stdout(io.StringIO()):
            self.assertEqual(links.main(links.siblings.Siblings(get=read)), 0)

    def test_nesting_as_in_the_standard(self):
        seen = (f"<p hidden>old<div>{GOOD}</div>", f"<p hidden><span>old<ul><li>{GOOD}</ul>", f"<ul><li hidden>old<li>{GOOD}</ul>",
                f"<dl><dt hidden>old<dd>{GOOD}</dl>", f"<table><tr hidden><td>old<tr><td>{GOOD}</table>", f"<div/>{GOOD}",
                f"<body></body>{GOOD}", f"<html><head hidden></head><body>{GOOD}", f"<template><body hidden></template>{GOOD}",
                f"<svg hidden><g/></svg>{GOOD}", f'<div><a href="{URL}"></div>Fonts', f"<p hidden>old<hr>{GOOD}", f"<dl><button hidden></dl>{GOOD}", f"<h2 hidden>old</h3>{GOOD}", f"<h2><p hidden>old<h2>{GOOD}</h2>", f"<tr hidden>{GOOD}",
                f"<button hidden>x<button>{GOOD}")
        hidden = (f"<body hidden></body>{GOOD}", f"<html inert></html>{GOOD}", f"{GOOD}<body hidden>", f"<body hidden></html>{GOOD}",
                  f"<template/>{GOOD}", f"<div hidden/>{GOOD}", f"<p><b hidden>old<div>{GOOD}</div>", f"<div><i hidden>old</div>{GOOD}",
                  f"<ul><li hidden>old<ul><li>{GOOD}</ul></ul>", f"<p hidden>old<b>{GOOD}</b>", f"<table hidden><tr><td><p>old<div>{GOOD}</div></table>",
                  f"<p hidden><button><div>{GOOD}</div></button>", f"<li hidden><ul></li>{GOOD}", f"<b><p hidden>old</b>{GOOD}",
                  f"<h2><div hidden>old<h2>{GOOD}</h2></div>", f"<template><p></template><div hidden>{GOOD}</div>")
        for page in seen + hidden:
            with self.subTest(page=page):
                self.assertEqual(links.linked(page), page in seen)

    def test_no_page_takes_long(self):
        """A page of the largest size, whatever stands in it, is read or refused at once: no tag costs a walk through all others."""
        with self.assertRaisesRegex(ValueError, "stand in each other"):
            links.linked("<div>" * 1000000)
        with self.assertRaisesRegex(ValueError, "more than 100000 tags"):
            links.linked("<p>" * 1700000)
        with self.assertRaisesRegex(ValueError, "more than 100000 tags"):
            links.linked(GOOD + "</div>" * 100001)
        self.sources[HOMES[SDK]] = "<b>" * 600 + GOOD
        self.assertIn(HOMES[SDK] + ": unreadable (more than 512", self.check(2))
        for page in ("%s%s", "<html><body>%s%s"):  # With the page, its body and the link that makes 512.
            self.assertTrue(links.linked(page % ("<div>" * 509, GOOD)))
            with self.assertRaisesRegex(ValueError, "stand in each other"):
                links.linked(page % ("<div>" * 510, GOOD))
            with self.assertRaisesRegex(ValueError, "stand in each other"):
                links.linked(page % ("<div>" * 509, GOOD.replace("Fonts", "<img src=x>")))
        self.assertTrue(links.linked(f"<svg>{'<path/>' * 99990}</svg>{GOOD}"))
        walks = []

        class Counted(list):
            def __getitem__(self, place):
                walks.append(place)
                return super().__getitem__(place)

        class Page(links.Page):
            def feed(self, source):
                self.open = Counted()
                super().feed(source)

        Page("<div>" * 500 + "</p><p>x</i>" * 5000)
        self.assertLess(len(walks), 40000)  # Four for each tag. A walk through all of them for each is 2.5 million.

    def test_a_row_that_fits_no_member(self):
        rows = links.facts.document(links.CHECKOUT, "pack/family-rows.json", list)
        [one, *_] = [row for row in rows if row["kind"] == "live" and row["consumer"] == SDK]
        for bad in (dict(one, consumer="Unknown"), {"kind": "live"}, "text"):
            with self.subTest(row=bad), patch.object(links.facts, "members", return_value=links.facts.members(links.CHECKOUT)), \
                    patch.object(links.facts, "document", return_value=[bad]):
                self.assertIn("pages: refused (pack/family-rows.json: a row does not fit", self.check(2))

    def test_the_login(self):
        """The token of the environment comes first, then that of gh. Without either the check goes on as a guest."""
        with patch.dict(links.os.environ, {"GH_TOKEN": "one"}), patch.object(links.subprocess, "run", side_effect=AssertionError):
            self.assertEqual(links.login(), "one")
        with patch.dict(links.os.environ):
            links.os.environ.pop("GH_TOKEN", None)
            with patch.object(links.subprocess, "run") as run:
                run.return_value.stdout = "two\n"
                self.assertEqual(links.login(), "two")
                for error in (FileNotFoundError(), links.subprocess.TimeoutExpired("gh", 5), links.subprocess.CalledProcessError(1, "gh")):
                    run.side_effect = error
                    self.assertEqual(links.login(), "")

    def test_a_start_page_that_sends_the_reader_on(self):
        self.sources[HOMES[BRAND]] = '<meta http-equiv="refresh" content="0;url=icons.html">'
        self.sources[HOMES[BRAND] + "icons.html"] = GOOD
        self.check(0)
        self.sources[HOMES[BRAND] + "icons.html"] = "no link"
        self.assertIn(HOMES[BRAND] + ": missing", self.check(1))
        for onward in ("y.html", "https://example.org/"):
            for form in ("<noscript><template></noscript><meta %s>", "<meta %s>", '<meta style="display:none" %s>', "<div hidden><meta %s></div>", "<meta hidden %s>", '<div style="opacity:0"><meta %s/></div>'):
                self.sources[HOMES[BRAND] + "icons.html"] = form % f'http-equiv=" Refresh" content="0;url={onward}"' + GOOD
                self.assertIn(HOMES[BRAND] + ": sends the reader on twice", self.check(1))
        self.sources[HOMES[BRAND] + "icons.html"] = GOOD
        self.sources[HOMES[BRAND]] = '<base href="https://example.org/"><meta http-equiv="refresh" content="0;url=icons.html">'
        self.assertIn(HOMES[BRAND] + ": sends the reader to another place", self.check(1))
        for content in ("0; URL=./icons.html", "0;url='icons.html'", " 0 , url = " + HOMES[BRAND] + "icons.html"):
            self.sources[HOMES[BRAND]] = f'<meta http-equiv="refresh" content="{content}">'
            self.check(0)
        for content in ("0;url=https://example.org/", "0;url=b/../../a/x.html", "0;url=//example.org/icons.html", "0;url=a/icons.html", "9"):
            self.sources[HOMES[BRAND]] = f'<meta http-equiv="refresh" content="{content}">'
            self.assertIn(HOMES[BRAND] + ": sends the reader to another place", self.check(1))

    def test_a_page_beside(self):
        """The expected answers are those of `new URL(given, home)` in a browser."""
        home = "https://brand.impossibleos.co/"
        for given, page in (("icons.html", "icons.html"), ("./Index.html", "Index.html"), ("/Start_2.htm", "Start_2.htm"), ("start", "start"),
                            ("../x.html", "x.html"), ("sub/../x.html", "x.html"), ("a/b/%2E%2e/.././x.html", "x.html"), ("x.html?a=/b", "x.html?a=/b"),
                            ("x.html#a/b", "x.html"), (home + "x.html", "x.html"), ("//brand.impossibleos.co/x.html", "x.html"), ("\\\\x.html", None),
                            ("HTTPS://Brand.impossibleos.co:443/x.html", "x.html"), ("https:x.html", "x.html"), ("//brand.impossibleos.co:0443/x.html", "x.html"),
                            ("//:@br%41nd.impossibleos.co:/x.html", "x.html"), ("//brand.impossibleos.co:4430/x.html", None), ("//brand.impossibleos.co:x/y", None), ("/\\brand.impossibleos.co\\x.html", "x.html"),
                            ("x\n.html", "x.html"), ("?x", "?x"), (".", ""), ("x{a}.html?{'}", "x%7Ba%7D.html?{%27}"), ("x<\u00e9>", "x%3C%C3%A9%3E"), ("///Brand.impossibleos.co/x.html", "x.html"),
                            ("//me@brand.impossibleos.co/x.html", None), ("///x.html", None), ("////x.html", None), ("https:///x.html", None),
                            ("//example.org/x.html", None), ("a/x.html", None), ("x.html/", None), ("http://brand.impossibleos.co/x.html", None),
                            ("https://brand.impossibleos.co.example.org/x.html", None), ("https://brand.impossibleos.co@example.org/", None),
                            ("https://brand.impossibleos.co:444/x.html", None), ("javascript:x", None), ("data:text/html,x", None), ("..%5Cx/y", None)):
            self.assertEqual(links.beside(home, "0;url=" + given), None if page is None else home + page, given)
        for content in ("0;url=x.html", "0; URL = 'x.html' y", "0;url=\"x.html", " 3.5 , url=x.html", "0 x.html", "0;x.html", "0;url=  x.html "):
            self.assertEqual(links.beside(home, content), home + "x.html", content)
        for content in ("", "9", "x", "-1;url=x.html", "0url=x.html", "0;url='a/x.html'"):
            self.assertIsNone(links.beside(home, content), content)
        for long in ("1" * 1000000 + "x", " " * 1000000 + "x", "0" + " " * 1000000, "0;url=" + "../" * 1000000 + "a/x", "0;url=" + "a/" * 500000 + "../" * 500000):
            started = time.process_time()
            links.beside(home, long)
            self.assertLess(time.process_time() - started, 5)  # In step with its length it takes one second at the most.
        self.assertEqual(links.beside(home + "a/", "0;url=../a/x"), home + "a/x")
        self.assertIsNone(links.beside(home + "a/", "0;url=../x"))

    def test_the_pages_come_from_the_rows_and_the_family_list(self):
        """The rows say who links to us, and site/family.json alone says where they stand."""
        self.assertEqual(links.pages(), HOMES)
        document, members = links.facts.document, links.facts.members
        rows = [row for row in document(links.CHECKOUT, "pack/family-rows.json", list) if row["to"] != HOMES[SDK]]
        for some, unasked in ((rows, [SDK]), ([], sorted(HOMES))):
            with patch.object(links.facts, "members", return_value=members(links.CHECKOUT)), patch.object(links.facts, "document", return_value=some):
                self.assertEqual(links.pages(), {name: home for name, home in HOMES.items() if name not in unasked})
                report = self.check(2)
                for name in unasked:
                    self.assertIn(f"{name}: no row in pack/family-rows.json asks for its link", report)
        rows = document(links.CHECKOUT, "pack/family-rows.json", list)
        with patch.object(links.facts, "members", return_value=members(links.CHECKOUT)), patch.object(links.facts, "document", return_value=rows * 2):
            self.assertIn("a sibling has two rows", self.check(2))
        with patch.object(links.facts, "document", return_value=[]), patch.object(links.facts, "members", return_value=[]):
            self.assertIn("pack/family-rows.json: no sibling is asked for a link", self.check(2))
        family = members(links.CHECKOUT)
        with patch.object(links.facts.rebuild, "child") as child, patch.object(links.facts, "members", return_value=family):
            child.return_value.read_bytes.return_value = b"["
            self.assertIn("pages: refused (pack/family-rows.json: not readable (Expecting value", self.check(2))
        moved = [dict(one, address="https://other.impossibleos.co/") if one["repository"].endswith(SDK) else one for one in members(links.CHECKOUT)]
        with patch.object(links.facts, "members", return_value=moved):
            self.assertEqual(links.pages()[SDK], "https://other.impossibleos.co/")

    def test_a_known_fault_stays_when_the_other_place_is_silent(self):
        for wrong, silent in ((READMES[1], HOMES[SDK]), (HOMES[SDK], READMES[1])):
            with self.subTest(silent=silent), patch.dict(self.sources, {wrong: "no link", silent: TimeoutError("deadline")}):
                state, sentence = links.look({"consumer": SDK}, self.family())
                self.assertEqual(state, "changed")
                self.assertIn(f"{wrong}: missing", sentence)
                self.assertIn(f"{silent}: unreadable", sentence)
        with patch.dict(self.sources, {HOMES[SDK]: TimeoutError("deadline")}):
            self.assertEqual(links.look({"consumer": SDK}, self.family())[0], "unreachable")

    def test_mixed_and_retry(self):
        with patch.dict(self.sources, {READMES[1]: TimeoutError("deadline"), HOMES[SDK]: "no link"}):
            report = self.check(2)
            self.assertIn("ImpossibleSDK/README.md: unreadable", report)
            self.assertIn(HOMES[SDK] + ": missing", report)
            self.assertIn(f'1 missing: ask that project for <a href="{URL}">', report)
            self.assertIn("1 unreadable: run this again.", report)
            self.assertNotIn("gh auth login", report)
        self.assertNotIn("run this again", self.check(0))
        for place, github in ((READMES[1], True), (HOMES[SDK], False)):
            refusal = HTTPError("x", 403, "", Message(), io.BytesIO())
            self.addCleanup(refusal.close)
            with patch.dict(self.sources, {place: refusal}):
                self.assertEqual("gh auth login" in self.check(2), github, place)

    def test_an_answer_is_told_as_soon_as_it_is_known(self):
        """The first sibling answers only after the last one was told."""
        told = threading.Event()

        class Output(io.StringIO):
            def write(self, text):
                if "Calculator: linked" in text:
                    told.set()
                return super().write(text)

        def read(url, *rest):
            if url.endswith("/ImpossibleSDK/commits/main"):
                self.assertTrue(told.wait(5))
            return self.read(url, *rest)

        with redirect_stdout(Output()):
            self.assertEqual(links.main(links.siblings.Siblings(get=read)), 0)

    def test_bounds(self):
        """The bounds are those of tools/siblings.py, whose tests plant each of them. The longest start page still fits."""
        self.assertGreaterEqual(links.siblings.LIMIT, 4902447)
        bounds = set()

        def read(url, limit, seconds, *rest):
            bounds.add((limit, seconds <= links.siblings.REQUEST))
            return self.read(url, limit, seconds, *rest)

        with redirect_stdout(io.StringIO()):
            links.main(links.siblings.Siblings(get=read))
        self.assertEqual(bounds, {(links.siblings.LIMIT, True)})
