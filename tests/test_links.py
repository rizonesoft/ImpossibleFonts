"""Check sibling snapshots without reading the network."""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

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

    def test_a_start_page_that_sends_the_reader_on(self):
        self.sources[HOMES[BRAND]] = '<meta http-equiv="refresh" content="0;url=icons.html">'
        self.sources[HOMES[BRAND] + "icons.html"] = GOOD
        self.check(0)
        self.sources[HOMES[BRAND] + "icons.html"] = "no link"
        self.assertIn(HOMES[BRAND] + ": missing", self.check(1))
        for content in ("0;url=https://example.org/", "0;url=../x.html", "9"):
            self.sources[HOMES[BRAND]] = f'<meta http-equiv="refresh" content="{content}">'
            self.assertIn(HOMES[BRAND] + ": sends the reader to another place", self.check(1))

    def test_the_pages_come_from_the_rows_and_the_family_list(self):
        """The rows say who links to us, and site/family.json alone says where they stand."""
        self.assertEqual(links.pages(), HOMES)
        document, members = links.facts.document, links.facts.members
        rows = [row for row in document(links.CHECKOUT, "pack/family-rows.json", list) if row["to"] != HOMES[SDK]]
        with patch.object(links.facts, "members", return_value=members(links.CHECKOUT)), patch.object(links.facts, "document", return_value=rows):
            self.assertEqual(links.pages(), {name: home for name, home in HOMES.items() if name != SDK})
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
        self.check(0)

    def test_bounds(self):
        """The bounds are those of tools/siblings.py, whose tests plant each of them. The longest start page still fits."""
        self.assertGreaterEqual(links.siblings.LIMIT, 4902447)
