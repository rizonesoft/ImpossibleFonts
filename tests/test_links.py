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
PAGES = [(repo, "README.md") for repo in (OS, SDK, BRAND)] + [
    (OS, "gh-pages/index.html"),
    (SDK, "site/home.html"),
    (BRAND, "site/icons.html"),
]


class Links(unittest.TestCase):
    def setUp(self):
        self.sources = dict.fromkeys(PAGES, GOOD)
        self.sources[OS, "gh-pages/index.html"] = GOOD.replace(URL, "{{fonts_url}}/")
        self.sources[OS, "project.json"] = json.dumps({"fonts_url": URL.rstrip("/")})
        self.sources[BRAND, "site/index.html"] = (
            '<meta http-equiv="refresh" content="0;url=icons.html">'
        )
        self.calls = []
        self.silent = set()

    def read(self, url, accept):
        if ".impossibleos.co/" in url or url == "https://impossibleos.co/":
            self.assertEqual(accept, "text/html")
            if url in self.silent:
                raise OSError("no answer")
            return "<p>page</p>"
        self.calls.append((url, accept))
        repo = url.split("/rizonesoft/")[1].split("/")[0]
        if url.endswith("/commits/main"):
            return json.dumps({"sha": SHA})
        self.assertIn(SHA, url)
        if "/readme?" in url:
            self.assertEqual(accept, "application/vnd.github.html+json")
            path = "README.md"
        else:
            self.assertEqual(accept, "application/vnd.github.raw+json")
            path = url.split("/contents/")[1].split("?ref=")[0]
        source = self.sources[repo, path]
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
        self.assertEqual(sum(url.endswith("/commits/main") for url, _ in self.calls), 3)
        for key in PAGES:
            with self.subTest(key=key), patch.dict(self.sources, {key: "<p>Fonts</p>"}):
                self.assertIn("/".join(key) + ": missing", self.check(1))
        self.sources.update(dict.fromkeys(PAGES, URL))
        report = self.check(1)
        for key in PAGES:
            self.assertIn("/".join(key) + ": missing", report)

    def test_silent_member(self):
        linked = [one for one in links.facts.members(links.CHECKOUT) if one["linked"]]
        self.assertGreaterEqual(len(linked), 4)
        for one in linked:
            with self.subTest(name=one["name"]):
                self.silent = {one["address"]}
                self.assertIn(f"{one['name']}: no page at {one['address']}", self.check(2))
        self.silent = set()
        with patch.object(links.facts, "document", return_value=[dict(linked[0], address="https://example.org/")]):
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

    def test_sources(self):
        for content in ["", '<meta http-equiv="refresh" content="0;url=wrong.html">']:
            with patch.dict(self.sources, {(BRAND, "site/index.html"): content}):
                self.assertIn("ImpossibleBrand/site/index.html: missing", self.check(1))
        self.sources[OS, "project.json"] = '{"fonts_url":"https://other.example"}'
        self.assertIn("impossible-os/gh-pages/index.html: missing", self.check(1))

    def test_mixed_and_retry(self):
        with patch.dict(
            self.sources,
            {
                (SDK, "README.md"): TimeoutError("deadline"),
                (SDK, "site/home.html"): "no link",
            },
        ):
            report = self.check(2)
            self.assertIn("ImpossibleSDK/README.md: unreadable", report)
            self.assertIn("ImpossibleSDK/site/home.html: missing", report)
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
            links.read("https://raw.githubusercontent.com/x", "text/html")
        with (
            patch.object(links, "DEADLINE", 0.05),
            patch.object(links.web, "opener", side_effect=lambda *_a, **_k: time.sleep(1)),
            self.assertRaises(TimeoutError),
        ):
            links.read(URL, "text/html")
