"""Check sibling snapshots without reading the network."""

import io
import json
import sys
import time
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
HOMES = {OS: "https://impossibleos.co/", SDK: "https://sdk.impossibleos.co/", BRAND: "https://brand.impossibleos.co/",
         IODINE: "https://iodine.impossibleos.co/"}
READMES = [f"{repo}/README.md" for repo in HOMES]
PAGES = READMES + list(HOMES.values())


class Links(unittest.TestCase):
    def setUp(self):
        self.sources = dict.fromkeys(PAGES, GOOD)
        self.calls = []
        self.silent = set()

    def read(self, url, accept):
        if not url.startswith("https://api.github.com/"):
            self.assertEqual(accept, "text/html")
            if url in self.silent:
                raise OSError("no answer")
            source = self.sources[url]
        else:
            self.calls.append((url, accept))
            repo = url.split("/rizonesoft/")[1].split("/")[0]
            if url.endswith("/commits/main"):
                return json.dumps({"sha": SHA})
            self.assertTrue(url.endswith("/readme?ref=" + SHA), url)
            self.assertEqual(accept, "application/vnd.github.html+json")
            source = self.sources[f"{repo}/README.md"]
        if isinstance(source, Exception):
            raise source
        return source

    def check(self, status):
        output = io.StringIO()
        with patch.object(links, "read", self.read), redirect_stdout(output):
            self.assertEqual(links.main(), status, output.getvalue())
        return output.getvalue()

    def test_each_page(self):
        self.check(0)
        self.assertEqual(sum(url.endswith("/commits/main") for url, _ in self.calls), 4)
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

    def test_the_pages_come_from_the_rows(self):
        rows = json.loads((links.CHECKOUT / "pack/family-rows.json").read_text())
        self.assertEqual(links.pages(), HOMES)
        for row in rows:
            if row["to"] == HOMES[SDK]:
                row["to"] = "https://other.impossibleos.co/"
        document = links.facts.document
        with patch.object(links.facts, "document", side_effect=lambda root, name, kind, data=None: rows if name.startswith("pack/family-rows")
                          else document(root, name, kind, data)):
            self.assertEqual(links.pages()[SDK], "https://other.impossibleos.co/")

    def test_mixed_and_retry(self):
        with patch.dict(self.sources, {READMES[1]: TimeoutError("deadline"), HOMES[SDK]: "no link"}):
            report = self.check(2)
            self.assertIn("ImpossibleSDK/README.md: unreadable", report)
            self.assertIn(HOMES[SDK] + ": missing", report)
        self.check(0)

    def test_bounds(self):
        self.assertGreaterEqual(links.LIMIT, 4902447)
        for size, length in [(100, 100), (3, 4)]:
            stream = io.BytesIO(b"a" * size)
            stream.headers, stream.status = {"Content-Length": str(length)}, 200
            with (
                patch.object(links, "LIMIT", 10),
                patch.object(links.web, "opener", return_value=stream),
                self.assertRaises(ValueError),
            ):
                links.read(URL, "text/html")
        with self.assertRaisesRegex(ValueError, "not allowed"):
            links.read("https://example.org/x", "text/html")
        with (
            patch.object(links, "DEADLINE", 0.05),
            patch.object(links.web, "opener", side_effect=lambda *_a, **_k: time.sleep(1)),
            self.assertRaises(TimeoutError),
        ):
            links.read(URL, "text/html")
