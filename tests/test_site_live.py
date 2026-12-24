"""The comparison of the live site and its repair, against a local remote, a local web server and a stand-in for GitHub."""
import contextlib
import hashlib
import io
import json
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import facts  # noqa: E402
import site_live as live  # noqa: E402
import web  # noqa: E402

ALLOWED = web.ALLOWED

PROOF = "docs/reviews/02-fonts/one/publication.json"
OTHER = "docs/reviews/02-fonts/two/publication.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


STAND_IN = """import pathlib, sys
sys.path.insert(0, {tools!r})
import facts
root = pathlib.Path().resolve()
page = (root / "families/argon/specimen/index.html").read_text()
if page == "wrong version":
    sys.exit("site: families/argon/specimen/index.html: expected argon version 9")
try:
    want = dict(facts.pages(root))
except ValueError as error:
    sys.exit(f"site: {{error}}")
want[root / "site/argon/index.html"] = page.encode()
want[root / "site/type/argon/Argon-Bold.woff2"] = b"bold"
want[root / "site/assets/tiles/argon.woff2"] = b"tile"
want[root / "site/argon/f/Argon-Regular.woff2"] = (root / "families/argon/fonts/woff2/Argon-Regular.woff2").read_bytes()
for path, data in want.items():
    if not path.is_file() or path.read_bytes() != data:
        if sys.argv[1] == "check":
            sys.exit(f"site: {{path}}: stale or missing output")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
if page == "damaged" and sys.argv[1] == "check":
    sys.exit("site: damaged")
"""
PICTURE = """import pathlib, sys
path = pathlib.Path("identity/impossible-fonts/banner-light.png")
if sys.argv[1] == "banner":
    if pathlib.Path("no-network").exists():
        sys.exit("identity: no answer")
    path.write_text("banner")
sys.exit(path.read_text() != "banner")
"""


class GitHub:
    """What GitHub answers and what gh changes there. A publication copies the remote's main to the web server."""

    def __init__(self, case):
        self.case, self.runs, self.issues, self.calls = case, [], {}, []
        self.about = dict(json.loads((ROOT / "pack/about.json").read_text()))
        self.works = self.writes = True
        self.private = {"rizonesoft/Iodine": {"private": False}}
        self.title, self.end, self.meanwhile = "Site, repair {}", "success", lambda: None

    def __call__(self, *args):
        self.calls.append(args)
        if args[:2] == ("workflow", "run"):
            self.case.assertEqual(args[2], "pages.yml")
            self.meanwhile()
            head = self.case.git("rev-parse", "main", cwd=self.case.remote)
            mark = args[args.index("-f") + 1].removeprefix("mark=")
            self.runs = [*self.runs, {"id": len(self.runs) + 1, "status": "completed", "conclusion": self.end,
                                      "display_title": self.title.format(mark), "head_sha": head}]
            if self.works:
                self.case.serve()
            return ""
        if args[0] == "issue":
            if not self.writes:
                raise OSError("gh issue: refused")
            if args[1] == "create":
                number = str(len(self.issues) + 1)
                self.issues[number] = {"title": args[5], "body": args[7], "author": live.AUTHOR, "open": True}
            elif args[1] == "edit":
                self.issues[args[2]]["body"] = args[6]
            else:
                self.issues[args[2]]["open"] = False
            return ""
        self.case.assertEqual(args[:2], ("api", "-X"))
        if not self.writes:
            raise OSError("gh api: refused")
        fields = [args[i + 1].split("=", 1) for i, a in enumerate(args) if a == "-f"]
        if args[2] == "PUT":
            self.about["topics"] = [value for _, value in fields]
        else:
            self.about.update(fields)
        return ""

    def answer(self, path):
        """The API, as far as it is read. None: not found."""
        path, _, query = path.partition("?")
        if path == f"repos/{live.REPO}":
            return self.about
        if path.endswith("/workflows/pages.yml/runs"):
            return {"workflow_runs": self.runs}
        if path == f"repos/{live.REPO}/issues":
            ask = dict(urllib.parse.parse_qsl(query))
            self.case.assertEqual((ask["state"], ask["direction"], ask["per_page"]), ("open", "asc", "100"))
            rows = [{"number": int(n), "title": i["title"], "user": {"login": i["author"]}, **i.get("more", {})}
                    for n, i in self.issues.items() if i["open"] and i["author"] == ask["creator"]]
            return rows[100 * (int(ask["page"]) - 1):][:100]
        return self.private.get(path.removeprefix("repos/"))


class Live(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top = Path(tmp.name)
        self.root, self.remote = self.top / "work", self.top / "remote.git"
        self.pages, self.status, self.slow, self.asked, self.sent = {}, {}, set(), [], []
        case = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                name = self.path.split("?")[0]
                case.asked.append(name)
                if name.startswith("/api.github.com/"):
                    found = case.gh.answer(self.path.removeprefix("/api.github.com/"))
                    data = None if found is None else json.dumps(found).encode()
                else:
                    data = case.pages.get(name)
                code = case.status.get(name, 200 if data is not None else 404)
                self.send_response(code)
                if code == 301:
                    self.send_header("Location", "/")
                self.end_headers()
                try:
                    for part in ([data or b""] if name not in case.slow else [b"x"] * 200):
                        self.wfile.write(part)
                        self.wfile.flush()
                        case.sent.append(name)
                        time.sleep(0.05 if name in case.slow else 0)
                except OSError:
                    case.sent.append("cut")

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}/"
        self.gh = GitHub(self)
        real = live.read

        def reach(url):
            # The members and the API of GitHub are folders of the local server.
            self.assertRegex(url, ALLOWED if not url.startswith(self.base) else ".")
            host, _, path = url.removeprefix("https://").partition("/")
            return real(url if url.startswith(self.base) else f"{self.base}{host}/{path}")

        # Once for the whole test, because several threads read at the same time.
        patcher = patch.object(web, "ALLOWED", re.compile(".*"))
        patcher.start()
        self.addCleanup(patcher.stop)

        for name, value in {"ROOT": self.root, "SITE": self.base + "live/", "PAUSE": 0, "gh": self.gh, "read": reach}.items():
            patcher = patch.object(live, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch.dict(live.os.environ, {
            "GITHUB_ACTIONS": "true", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
            **{f"GIT_{who}_{what}": "fixture@example.invalid" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.fixture()

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.root, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode())

    def fixture(self):
        self.root.mkdir()
        font = "families/argon/fonts/ttf/Argon-Regular.ttf"
        self.write(font, (ROOT / font).read_bytes())
        family = next(f for f in json.loads((ROOT / "pack/families.json").read_text())["families"] if f["slug"] == "argon")
        self.write("pack/families.json", json.dumps({"families": [family]}))
        self.write("system/manifest.json", '{"fonts": [{"slug": "argon"}, {"slug": "argon"}], "substitutes": {"Arial": "Argon"}}')
        table = json.loads((ROOT / "site/elements.json").read_text())
        self.write("site/elements.json", json.dumps(dict(table, families={"argon": table["families"]["argon"]})))
        shutil.copyfile(ROOT / "pack/about.json", self.root / "pack/about.json")
        self.members = [dict(name=n, short=n, repository="rizonesoft/" + n, address=f"https://{n.lower()}.impossibleos.co/",
                             linked=n == "Iodine", header=n == "Iodine") for n in ("Iodine", "Sudoku")]
        self.write(facts.FAMILY, json.dumps(self.members, indent=1) + "\n")
        self.write("pack/family-rows.json", '[\n {"kind": "live", "owner": "ImpossibleFonts", "consumer": "Iodine", "to": "https://iodine.impossibleos.co/"},\n'
                   ' {"kind": "docs", "owner": "ImpossibleFonts", "consumer": "ImpossibleFonts", "to": "README.md"}\n]\n')
        part = "<!-- facts:{} --><!-- /facts -->".format
        self.write(facts.README, "# Fonts\n" + "\n".join(map(part, sorted(facts.PARTS[facts.README]))) + "\n")
        self.write(facts.INDEX, '<h1>Fonts</h1>\n<a class="commit" href="https://github.com/rizonesoft/ImpossibleFonts/commits/main">commit main</a>\n<h3 class="group">Sans</h3><article class="card sans" id="argon">' + part("card argon")
                   + "</article>\n" + "\n".join(map(part, [*sorted(facts.PARTS[facts.INDEX]), "glyphs " + font])))
        self.write("site/argon/index.html", "specimen")
        self.write("site/a b.txt", "a name with a space")
        self.write("site/.nojekyll", "")
        self.write(".github/workflows/pages.yml", "name: Site\n")
        self.write("families/argon/specimen/index.html", "specimen")
        web_font = "families/argon/fonts/woff2/Argon-Regular.woff2"
        self.write(web_font, (ROOT / web_font).read_bytes())
        self.write("site/argon/f/Argon-Regular.woff2", (ROOT / web_font).read_bytes())
        self.write("site/type/argon/Argon-Bold.woff2", "bold")
        self.write("site/assets/tiles/argon.woff2", "tile")
        # Stand in for the whole site builder and the banners, which test_site and test_identity cover.
        self.write("tools/site.py", STAND_IN.format(tools=str(ROOT / "tools")))
        self.write("tools/identity.py", PICTURE)
        self.write("identity/impossible-fonts/inputs.json", json.dumps({"files": {"system/Argon-Regular.ttf": "0"}}))
        self.write("identity/impossible-fonts/banner-light.png", "banner")
        for path, data in facts.pages(self.root).items():
            path.write_bytes(data)
        first = {name: [None, sha((self.root / name).read_bytes())] for name in (facts.README, facts.INDEX, "pack/families.json")}
        self.write(PROOF, json.dumps(first, indent=2) + "\n")
        self.write(OTHER, json.dumps({facts.INDEX: first[facts.INDEX][1], PROOF: sha((self.root / PROOF).read_bytes())}, indent=2) + "\n")
        self.git("init", "-q", "-b", "main")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.git("clone", "-q", "--bare", str(self.root), str(self.remote))
        self.git("remote", "add", "origin", str(self.remote))
        self.pages = {"/iodine.impossibleos.co/": b"page"}
        self.serve()

    def serve(self):
        """Publish what the remote's main holds, as pages.yml does."""
        clone = self.top / "clone"
        shutil.rmtree(clone, ignore_errors=True)
        self.git("clone", "-q", str(self.remote), str(clone))
        with patch.object(live, "ROOT", clone):
            self.assertEqual(live.main(["files", str(clone / "site")]), 0)
        self.pages = {k: v for k, v in self.pages.items() if not k.startswith("/live/")}
        for path in (clone / "site").rglob("*"):
            if path.is_file() and not path.name.startswith("."):  # The upload action leaves hidden files out.
                self.pages["/live/" + live.quote(path.relative_to(clone / "site").as_posix())] = path.read_bytes()

    def main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = live.main(list(args))
        return code, out.getvalue()

    def commit(self, name, data, push=True):
        self.write(name, data)
        self.git("add", ".")
        self.git("commit", "-qm", "change")
        if push:
            self.git("push", "-q", "origin", "HEAD:main")

    def spoil(self):
        """A stale number and link in both pages, on main and live."""
        for name in (facts.README, facts.INDEX):
            text = (self.root / name).read_text()
            self.commit(name, re.sub(r"(facts:matches -->)\d+", r"\g<1>99", text))
        for name in (PROOF, OTHER):
            data = json.loads((self.root / name).read_text())
            for key in data.keys() & {facts.README, facts.INDEX, PROOF}:
                digest = sha((self.root / key).read_bytes())
                data[key] = [None, digest] if isinstance(data[key], list) else digest
            self.commit(name, json.dumps(data, indent=2) + "\n")
        self.serve()

    def recovers(self):
        """The next scheduled run starts from a new checkout of main, and ends with the site right and no open issue."""
        self.git("fetch", "-q", "origin")
        self.git("reset", "-q", "--hard", "origin/main")
        self.git("clean", "-qfd")
        self.gh.meanwhile = lambda: None
        code, out = self.main("repair")
        self.assertEqual(code, 0, out)
        self.assertIn(f"VERIFIED: the live site was compared with {self.git('rev-parse', 'HEAD')}, 0 differences.", out)
        self.assertEqual(self.pages["/live/index.html"], live.stamped((self.root / facts.INDEX).read_bytes(), json.loads(self.pages["/live/site.json"])["commit"]))
        self.assertEqual([i for i in self.gh.issues.values() if i["open"] and i["author"] == live.AUTHOR], [])
        self.assertEqual({path: data for path, data in facts.pages(self.root).items() if path.read_bytes() != data}, {})

    def published(self):
        return sum(call[:2] == ("workflow", "run") for call in self.gh.calls)

    def test_compare(self):
        self.assertEqual(self.main(), (0, "no differences\n"))
        whole = dict(self.pages)
        listing = json.loads(whole["/live/site.json"])
        for label, change, words in (
                ("changed", {"/live/argon/index.html": b"other"}, "live file argon/index.html: other content"),
                ("missing", {"/live/a%20b.txt": None}, "live file a b.txt: missing"),
                ("unlisted", {"/live/site.json": None}, "live file site.json: missing"),
                ("obsolete", {"/live/site.json": json.dumps(dict(listing, files=dict(listing["files"], old="0"))).encode()},
                 "site.json: old: the repository no longer has it"),
                ("null", {"/live/site.json": json.dumps(dict(listing, files=dict(listing["files"], old=None))).encode()},
                 "site.json: old: the repository no longer has it"),
                ("strange", {"/live/site.json": json.dumps(dict(listing, files={**listing["files"], "a](http://x) @b": "0"})).encode()},
                 "site.json: with an unusual name: the repository"),
                ("not listed", {"/live/site.json": json.dumps(dict(listing, files={
                    k: v for k, v in listing["files"].items() if k != "a b.txt"})).encode()}, "site.json: a b.txt: not listed"),
                ("wrong digest", {"/live/site.json": json.dumps(dict(listing, files={**listing["files"], "a b.txt": "0" * 64})).encode()},
                 "site.json: a b.txt: listed with another digest"),
                ("older", {"/live/site.json": json.dumps(dict(listing, commit="0" * 40)).encode()}, "not the publication of")):
            with self.subTest(label):
                self.pages = {k: v for k, v in {**whole, **change}.items() if v is not None}
                code, out = self.main()
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)
        self.pages = whole
        for data in (b"<html>", b"[]", b'{"files": []}', b"[" * 100000 + b"]" * 100000, b"\xff"):
            with self.subTest(data=data):
                self.pages = dict(whole, **{"/live/site.json": data})
                self.assertEqual(self.main()[0], 2)
        self.pages = whole
        for code in (301, 500, 403):
            with self.subTest(code=code):
                self.status = {"/live/argon/index.html": code}
                self.assertEqual(self.main()[0], 2)

    def test_an_edit_elsewhere_needs_no_publication(self):
        self.commit("notes.txt", "not part of the site")
        self.assertEqual(self.main(), (0, "no differences\n"))

    def test_addresses(self):
        for url in ("http://impossibleos.co/", "https://impossibleos.co.example.org/", "https://example.org/", "file:///etc/passwd",
                    "https://user@impossibleos.co/", "https://impossibleos.co:8443/", "https://fonts.impossibleos.co/a\n"):
            with self.subTest(url=url):
                self.assertIsNone(ALLOWED.fullmatch(url))
        with patch.object(live, "LIMIT", 2), self.assertRaisesRegex(ValueError, "too large"):
            live.read(self.base + "live/argon/index.html")
        self.slow = {"/live/argon/index.html"}
        begin = time.monotonic()
        with patch.object(live, "DEADLINE", 0.3), self.assertRaises(TimeoutError):  # Each byte alone comes in time.
            live.read(self.base + "live/argon/index.html")
        self.assertLess(time.monotonic() - begin, 1.5)
        self.assertEqual([t for t in threading.enumerate() if t.name == "web.read"], [])  # Nothing reads on.
        for _ in range(100):
            if self.sent[-1] == "cut":
                break
            time.sleep(0.05)
        self.assertEqual(self.sent[-1], "cut")

    def test_a_silent_server_is_cut_in_each_phase(self):
        """TLS that never answers, and headers that come one letter at a time."""
        with socket.create_server(("127.0.0.1", 0)) as server:
            def drip():
                while True:
                    try:
                        line, _ = server.accept()
                    except OSError:
                        return
                    with line:
                        try:
                            for _ in range(400):
                                line.sendall(b"x")
                                time.sleep(0.05)
                        except OSError:
                            pass

            threading.Thread(target=drip, daemon=True).start()
            for scheme in ("http", "https"):
                with self.subTest(scheme=scheme):
                    begin = time.monotonic()
                    with self.assertRaises((OSError, web.HTTPException)):
                        web.read(f"{scheme}://127.0.0.1:{server.getsockname()[1]}/", 100, 0.5)
                    self.assertLess(time.monotonic() - begin, 5)
                    self.assertEqual([t for t in threading.enumerate() if t.name == "web.read"], [])

    def test_the_token_goes_to_github_alone(self):
        for url, sent in ((web.API + "repos/x", "Bearer secret"), ("https://iodine.impossibleos.co/", None),
                          ("https://api.impossibleos.co/", None)):
            with self.subTest(url=url), patch.object(web, "opener", side_effect=OSError("no network")) as opener:
                with self.assertRaisesRegex(OSError, "no network"):
                    web.read(url, 10, 5, token="secret")
                self.assertEqual(opener.call_args[0][0].get_header("Authorization"), sent)

    def test_the_whole_work_has_one_limit(self):
        """A live site that answers each request late cannot use up the time in which the issue is written."""
        self.slow = {name for name in self.pages if name.startswith("/live/") and name != "/live/site.json"}
        begin = time.monotonic()
        with patch.object(live, "JOB", 10):  # The local steps before it take a second or two, and more on a busy computer.
            code, out = self.main("repair")
        self.assertLess(time.monotonic() - begin, 30)
        self.assertEqual(code, 2, out)
        self.assertIn("stopped at the comparison with the live site (TimeoutError)", self.gh.issues["1"]["body"])
        flow = yaml.safe_load((ROOT / ".github/workflows/site-live.yml").read_text())
        self.assertGreaterEqual(flow["jobs"]["repair"]["timeout-minutes"] * 60, live.JOB + live.TELLING + 600)

    def test_an_obsolete_publication_is_not_fetched(self):
        self.commit("site/argon/new.txt", "new")
        self.asked.clear()
        self.assertEqual(self.main()[0], 1)
        self.assertEqual(self.asked, ["/live/site.json"])
        # After a publication a file that was right is not asked for again.
        self.serve()
        self.status = {"/live/argon/new.txt": 404}
        self.asked.clear()
        with patch.object(live, "ROOT", self.root):
            self.assertEqual(live.faults_of_site(4), ["live file argon/new.txt: missing"])
        self.assertEqual({name: self.asked.count(name) for name in self.asked if name != "/live/site.json"},
                         {name: 4 if name.endswith("new.txt") else 1 for name in self.pages
                          if name.startswith("/live/") and name != "/live/site.json"})

    def test_commands_are_bounded(self):
        with patch.object(live, "OUTPUT", 1000), self.assertRaisesRegex(OSError, "too much output"):
            live.run("yes")
        with patch.object(live, "OUTPUT", 1000), self.assertRaisesRegex(OSError, "too much output"):
            live.run("sh", "-c", "yes >&2")
        begin = time.monotonic()
        with patch.object(live, "PATIENCE", 0.3), self.assertRaises(TimeoutError):
            live.run("sh", "-c", "sleep 30 & wait")
        self.assertLess(time.monotonic() - begin, 5)
        with self.assertRaisesRegex(OSError, "why"):
            live.run("sh", "-c", "echo why >&2; exit 3")
        self.assertEqual(live.run("sh", "-c", "echo noise >&2; echo answer"), "answer\n")

    def test_about(self):
        self.assertEqual(self.main("about")[0], 0)
        right = dict(self.gh.about)
        for name, value in (("description", "old"), ("homepage", "https://example.org/"), ("topics", ["one"])):
            with self.subTest(name=name):
                self.gh.about = dict(right, **{name: value})
                self.assertEqual(self.main("about"), (1, f"About box: the {name} differs\n"))
                self.assertEqual(self.main("about", "--repair")[0], 0)
                self.assertEqual(self.gh.about, right)
        self.gh.about, self.gh.writes = dict(right, description="old"), False
        code, out = self.main("about", "--repair")
        self.assertEqual(code, 2)
        self.assertIn("refused", out)

    def test_clean_run(self):
        head = self.git("rev-parse", "HEAD")
        code, out = self.main("repair")
        self.assertEqual(code, 0, out)
        self.assertIn(f"VERIFIED: the live site was compared with {head}, 0 differences.", out)
        self.assertEqual((self.published(), self.git("rev-parse", "main", cwd=self.remote), self.gh.issues), (0, head, {}))

    def test_stale_number(self):
        right = {name: (self.root / name).read_bytes() for name in (facts.README, facts.INDEX)}
        self.spoil()
        code, out = self.main("repair")
        self.assertEqual(code, 0, out)
        self.assertEqual({name: (self.root / name).read_bytes() for name in right}, right)
        self.assertEqual(self.git("rev-parse", "main", cwd=self.remote), self.git("rev-parse", "HEAD"))
        self.assertEqual(self.pages["/live/index.html"], live.stamped(right[facts.INDEX], self.git("rev-parse", "origin/main")))
        self.assertEqual(self.published(), 1)
        for name in (PROOF, OTHER):
            for key, digest in json.loads((self.root / name).read_text()).items():
                self.assertEqual(digest[1] if isinstance(digest, list) else digest, sha((self.root / key).read_bytes()), (name, key))
        changed = set(self.git("diff", "--name-only", "HEAD^", "HEAD").splitlines())
        self.assertEqual(changed, {*right, PROOF, OTHER})
        code, out = self.main("repair")
        self.assertEqual((code, self.published()), (0, 1), out)
        self.assertIn("VERIFIED", out)

    def test_refused_push(self):
        self.spoil()
        hook = self.remote / "hooks/pre-receive"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        code, out = self.main("repair")
        self.assertEqual((code, self.published()), (2, 0), out)
        self.assertIn("stopped at the push (OSError)", self.gh.issues["1"]["body"])
        self.assertTrue(self.gh.issues["1"]["open"])
        hook.unlink()
        self.git("reset", "-q", "--hard", "origin/main")  # The next run starts from a new checkout.
        self.assertEqual(self.main("repair")[0], 0)
        self.assertEqual(self.published(), 1)
        self.assertFalse(self.gh.issues["1"]["open"])

    def test_somebody_pushes_during_the_repair(self):
        """The check of the site takes half an hour, and a push in that time is no fault. The next run does the work."""
        self.spoil()
        real = live.run

        def run(*args):
            work = self.top / "other"
            if args[1:] == ("tools/site.py", "check"):  # After the look at main, and before the push.
                self.git("clone", "-q", str(self.remote), str(work))
                (work / "notes.txt").write_text("new")
                self.git("add", ".", cwd=work)
                self.git("commit", "-qm", "newer", cwd=work)
                self.git("push", "-q", "origin", "HEAD:main", cwd=work)
            return real(*args)

        with patch.object(live, "run", run):
            code, out = self.main("repair")
        self.assertEqual((code, self.published(), self.gh.issues), (0, 0, {}), out)
        self.assertIn("DEFERRED", out)
        self.assertNotIn("VERIFIED", out)
        self.git("reset", "-q", "--hard", "HEAD^")  # The next run starts from a new checkout.
        self.git("pull", "-q", "origin", "main")
        self.recovers()

    def test_a_member_that_is_linked_gets_its_row(self):
        self.pages["/sudoku.impossibleos.co/"] = b"page"
        self.gh.private["rizonesoft/Sudoku"] = {"private": False}
        before = (self.root / "pack/family-rows.json").read_text().splitlines()
        code, out = self.main("repair")
        self.assertEqual((code, self.published()), (0, 1), out)
        self.assertEqual(self.git("show", "main:pack/family-rows.json", cwd=self.remote).splitlines(), [
            *before[:2], ' {"kind": "live", "owner": "ImpossibleFonts", "consumer": "Sudoku", "to": "https://sudoku.impossibleos.co/"},', *before[2:]])
        self.assertEqual(self.main("repair")[0], 0)
        self.assertEqual(self.published(), 1)

    def test_each_stop_is_told(self):
        listing = self.pages["/live/site.json"]
        family = (self.root / facts.FAMILY).read_text()
        for place, spoil, mend in (
                ("the comparison with the live site", lambda: self.pages.update({"/live/site.json": b"<html>"}),
                 lambda: self.pages.update({"/live/site.json": listing})),
                ("the family list", lambda: self.commit(facts.FAMILY, "[{}]"), lambda: (self.commit(facts.FAMILY, family), self.serve())),
                ("the checkout", lambda: self.write("notes.txt", "x"), lambda: (self.root / "notes.txt").unlink())):
            with self.subTest(place=place):
                spoil()
                self.assertEqual(self.main("repair")[0], 2)
                number = max(self.gh.issues)
                self.assertTrue(self.gh.issues[number]["open"])
                self.assertIn(f"the job stopped at {place} (", self.gh.issues[number]["body"])
                mend()
                code, out = self.main("repair")
                self.assertEqual(code, 0, out)
                self.assertFalse(self.gh.issues[number]["open"])

    def test_only_its_own_publication_counts(self):
        for label, change, words in (
                ("another run", {"title": "Site"}, "did not end in time"),
                ("a failure", {"end": "failure"}, "ended with failure"),
                ("cancelled", {"end": "cancelled"}, "ended with cancelled")):
            with self.subTest(label):
                with patch.multiple(self.gh, works=False, **change), patch.object(live, "POLLS", 3):
                    self.commit("site/argon/new.txt", label)
                    code, out = self.main("repair")
                self.assertEqual(code, 2, out)
                self.assertIn(words, out)
                self.assertIn("stopped at the publication", self.gh.issues[max(self.gh.issues)]["body"])
                self.recovers()
                self.assertEqual(self.pages["/live/argon/new.txt"], label.encode())

    def test_main_moves_on_during_the_publication(self):
        self.spoil()

        def push():
            work = self.top / "other"
            self.git("clone", "-q", str(self.remote), str(work))
            (work / "site/argon/new.txt").write_text("new")
            self.git("add", ".", cwd=work)
            self.git("commit", "-qm", "newer", cwd=work)
            self.git("push", "-q", "origin", "HEAD:main", cwd=work)

        self.gh.meanwhile = push
        code, out = self.main("repair")
        self.assertEqual(code, 0, out)
        self.assertIn("DEFERRED", out)
        self.assertNotIn("VERIFIED", out)
        self.recovers()
        self.assertEqual(self.pages["/live/argon/new.txt"], b"new")

    def test_failed_check(self):
        self.commit("families/argon/specimen/index.html", "damaged")
        self.spoil()
        head = self.git("rev-parse", "main", cwd=self.remote)
        self.assertEqual(self.main("repair")[0], 2)
        self.assertEqual((self.git("rev-parse", "main", cwd=self.remote), self.published()), (head, 0))
        self.git("reset", "-q", "--hard", "origin/main")
        self.commit("families/argon/specimen/index.html", "specimen")
        self.recovers()

    def test_each_generated_copy_is_repaired(self):
        """A wrong subset, a missing page, a wrong and an extra copy, an old picture and an old live file."""
        right = {name: (self.root / name).read_bytes() for name in (
            "site/assets/tiles/argon.woff2", "site/argon/index.html", "site/type/argon/Argon-Bold.woff2",
            "identity/impossible-fonts/banner-light.png")}
        for name, data in right.items():
            for wrong in (b"old", None):
                if wrong is None and name.endswith(".png"):
                    continue
                with self.subTest(name=name, wrong=wrong):
                    if wrong is None:
                        (self.root / name).unlink()
                        self.git("commit", "-qam", "lost")
                        self.git("push", "-q", "origin", "HEAD:main")
                    else:
                        self.commit(name, wrong)
                    self.serve()
                    code, out = self.main("repair")
                    self.assertEqual(code, 0, out)
                    self.assertIn("repaired and pushed: " + name, out)
                    self.assertEqual((self.root / name).read_bytes(), data)
                    self.assertEqual(self.git("rev-parse", "main", cwd=self.remote), self.git("rev-parse", "HEAD"))
                    if name.startswith("site/"):
                        self.assertEqual(self.pages["/live/" + name.removeprefix("site/")], data)
        self.pages["/live/type/argon/Argon-Bold.woff2"] = b"old"
        before = self.published()
        self.assertIn("live file type/argon/Argon-Bold.woff2 (argon, Argon-Bold): other content", self.main()[1])
        self.recovers()
        self.assertEqual(self.published(), before + 1)

    def test_what_a_person_must_repair(self):
        """A wrong font, a wrong version and a picture without its inputs are told by name, and nothing is committed."""
        font = "families/argon/fonts/woff2/Argon-Regular.woff2"
        for name, data, words in (
                (font, (ROOT / "families/argon/fonts/woff2/Argon-Bold.woff2").read_bytes(),
                 ("argon Argon-Regular: the web font differs from families/argon/fonts/ttf/Argon-Regular.ttf, and the README picture shows this style",
                  "nothing was generated or published, because a font is wrong")),
                ("families/argon/fonts/ttf/Argon-Regular.ttf", (ROOT / "families/argon/fonts/ttf/Argon-Bold.ttf").read_bytes(),
                 ("argon Argon-Regular: the web font differs from families/argon/fonts/ttf/Argon-Regular.ttf",)),
                (font, b"no font", ("argon Argon-Regular: a font cannot be read",)),
                ("families/argon/fonts/woff2/Argon-Bold.woff2", b"", ("argon Argon-Bold: a web font without a desktop font, and the README picture does not show this style",)),
                ("families/argon/specimen/index.html", b"wrong version", ("generated files: ", "expected argon version 9")),
                ("identity/impossible-fonts/banner-light.png", b"old", ("README picture: ", "no answer"))):
            with self.subTest(name=name, data=data[:20]):
                old = (self.root / name).read_bytes() if (self.root / name).exists() else None
                if "picture" in words[0] and name.endswith("png"):
                    self.write("no-network", "")
                self.commit(name, data)
                self.serve()
                head = self.git("rev-parse", "main", cwd=self.remote)
                code, out = self.main("repair")
                self.assertEqual(code, 1, out)
                for word in words:
                    self.assertIn(word, self.gh.issues[max(self.gh.issues)]["body"])
                self.assertEqual(self.git("rev-parse", "main", cwd=self.remote), head)
                self.assertEqual(self.git("status", "--porcelain"), "")
                (self.root / "no-network").unlink(missing_ok=True)
                if old is None:
                    (self.root / name).unlink()
                    self.git("commit", "-qam", "mended")
                    self.git("push", "-q", "origin", "HEAD:main")
                else:
                    self.commit(name, old)
                self.serve()
                self.recovers()

    def test_a_wrong_font_never_reaches_a_copy(self):
        """A valid font of another style lies in the place of a style that the site copies. Nothing is made from it, and nothing goes out."""
        name = "families/argon/fonts/woff2/Argon-Regular.woff2"
        self.commit(name, (ROOT / "families/argon/fonts/woff2/Argon-Italic.woff2").read_bytes())
        self.spoil()  # The site is behind too, which the job would otherwise repair.
        made, sent = [], self.published()
        with patch.object(live, "generated", lambda *args: made.append(args) or ([], [])):
            code, out = self.main("repair")
        self.assertEqual((code, made, self.published()), (1, [], sent), out)
        self.assertIn("nothing was generated or published", self.gh.issues[max(self.gh.issues)]["body"])

    def test_a_picture_that_fails_leaves_the_site_repaired(self):
        self.write("no-network", "")
        self.commit("identity/impossible-fonts/banner-light.png", "old")
        self.spoil()
        code, out = self.main("repair")
        self.assertEqual(code, 1, out)
        self.assertIn("repaired and pushed", out)
        self.assertEqual(self.pages["/live/index.html"], live.stamped((self.root / facts.INDEX).read_bytes(), json.loads(self.pages["/live/site.json"])["commit"]))

    def test_main_moved_on(self):
        self.spoil()
        self.commit("notes.txt", "newer")
        self.git("reset", "-q", "--hard", "HEAD^")
        code, out = self.main("repair")
        self.assertEqual((code, self.published()), (0, 0))
        self.assertIn("DEFERRED", out)
        self.assertNotIn("VERIFIED", out)
        self.assertEqual(self.gh.issues, {})
        self.recovers()

    def test_publication_under_way(self):
        self.spoil()
        self.gh.runs = [{"id": 1, "status": "in_progress", "display_title": "Site"}]
        self.gh.issues = {"1": {"title": live.TITLE, "body": "open", "author": live.AUTHOR, "open": True}}
        code, out = self.main("repair")
        self.assertEqual((code, self.published()), (0, 0))
        self.assertTrue(self.gh.issues["1"]["open"])  # Nothing was checked, so nothing is closed.
        self.assertIn("DEFERRED", out)
        self.gh.runs[0]["status"] = "completed"
        self.recovers()

    def test_failed_publication_and_the_issue(self):
        self.gh.issues = {"1": {"title": live.TITLE, "body": "theirs", "author": "someone", "open": True}}
        self.commit("site/argon/new.txt", "new")
        self.gh.works = False
        for _ in range(2):  # Two runs with one fault leave one issue.
            code, out = self.main("repair")
            self.assertEqual(code, 1, out)
            self.assertIn("site.json: argon/new.txt: not listed", out)
            self.assertEqual({n: i["open"] for n, i in self.gh.issues.items()}, {"1": True, "2": True})
            self.assertIn("argon/new.txt", self.gh.issues["2"]["body"])
        self.gh.works = True
        self.assertEqual(self.main("repair")[0], 0)
        self.assertEqual({n: i["open"] for n, i in self.gh.issues.items()}, {"1": True, "2": False})
        self.assertEqual(self.gh.issues["1"]["body"], "theirs")

    def test_the_site_and_the_family_keep_an_issue_each(self):
        """The two steps of the daily job, day after day. The family's drift is planted, and the site breaks beside it."""
        import family_rows as family
        steps = yaml.safe_load((ROOT / ".github/workflows/site-live.yml").read_text())["jobs"]
        steps = [step for job in steps.values() for step in job["steps"] if "run" in step]
        repair, daily = ([i for i, step in enumerate(steps) if part in step["run"]] for part in ("site_live.py repair", "family_rows.py daily"))
        self.assertEqual((len(repair), len(daily)), (1, 1))
        self.assertLess(repair[0], daily[0])
        self.assertIn("always()", steps[daily[0]]["if"])  # A red site does not hide a sibling.
        row, state = {"kind": "copy", "ours": "tools/one", "id": "one"}, self.top / "state.json"

        def day(drift, works=True):
            self.gh.works = works
            code, out = self.main("repair")
            self.assertEqual(code, int(not works), out)
            found = [(row, "behind" if drift else "in step", drift)]
            with patch.object(family, "status", return_value=(found, [])), patch.object(family, "label", return_value="one"), \
                    patch.object(family.guides, "outward", return_value=([], [])), \
                    patch.object(family.guides, "check", return_value=[]), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(family.main(["daily", "--state", str(state)]), int(bool(drift)))
            return {i["title"]: i["body"] for i in self.gh.issues.values() if i["open"]}

        self.commit("site/argon/new.txt", "new")
        both = day("the first drift", works=False)
        self.assertEqual(set(both), {live.TITLE, family.TITLE})
        self.assertIn("argon/new.txt", both[live.TITLE])
        self.assertNotIn("the first drift", both[live.TITLE])
        self.assertIn("the first drift", both[family.TITLE])
        both = day("the second drift", works=False)
        self.assertEqual((len(self.gh.issues), set(both)), (2, {live.TITLE, family.TITLE}))
        self.assertIn("the second drift", both[family.TITLE])
        self.assertNotIn("the first drift", both[family.TITLE])
        alone = day("the second drift")  # The site is right again. The sibling is not.
        self.assertEqual(set(alone), {family.TITLE})
        self.assertEqual(day(""), {})
        self.assertEqual(len(self.gh.issues), 2)
        self.assertEqual(set(day("a new drift")), {family.TITLE})
        self.assertEqual(len(self.gh.issues), 3)

    def test_the_issue_is_found_behind_a_hundred_others(self):
        other = {"title": "Another", "body": "", "author": live.AUTHOR, "open": True}
        self.gh.issues = {str(n): dict(other) for n in range(1, 251)}
        self.gh.issues["7"] = dict(other, title=live.TITLE, more={"pull_request": {}})  # A pull request is no issue.
        self.gh.issues["230"] = dict(other, title=live.TITLE)
        self.commit("site/argon/new.txt", "new")
        self.gh.works = False
        self.assertEqual(self.main("repair")[0], 1)
        self.assertEqual(len(self.gh.issues), 250)
        self.assertIn("argon/new.txt", self.gh.issues["230"]["body"])
        self.gh.works = True
        self.assertEqual(self.main("repair")[0], 0)
        self.assertEqual([n for n, i in self.gh.issues.items() if not i["open"]], ["230"])

    def test_refused_issue(self):
        self.gh.about["description"] = "old"
        self.gh.writes = False
        self.assertEqual(self.main("repair")[0], 2)
        self.gh.writes = True
        self.assertEqual(self.main("repair")[0], 1)
        self.assertIn("the description differs", self.gh.issues["1"]["body"])
        self.gh.about["description"] = json.loads((ROOT / "pack/about.json").read_text())["description"]
        self.recovers()

    def test_broken_marker_is_told_and_not_repaired(self):
        text = (self.root / facts.README).read_text()
        self.commit(facts.README, text.replace("<!-- /facts -->", "", 1))
        head = self.git("rev-parse", "main", cwd=self.remote)
        code, out = self.main("repair")
        self.assertEqual(code, 1, out)
        self.assertIn("generated files: ", out)
        self.assertIn("README.md", out)
        self.assertEqual(self.git("rev-parse", "main", cwd=self.remote), head)
        self.commit(facts.README, text)
        self.recovers()

    def test_the_first_page_names_its_commit(self):
        made = json.loads(self.pages["/live/site.json"])
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(made["commit"], head)
        page = self.pages["/live/index.html"]
        self.assertIn(f'href="https://github.com/rizonesoft/ImpossibleFonts/commit/{head}">commit {head[:7]}</a>'.encode(), page)
        self.assertEqual(sha(page), made["files"]["index.html"])
        self.assertNotIn("site.json", made["files"])
        for wrong in (page, b"<h1>Fonts</h1>", (ROOT / facts.INDEX).read_bytes() * 2):  # Stamped already, none, or two.
            with self.assertRaisesRegex(ValueError, "one link to its commit"):
                live.stamped(wrong, head)

    def test_members(self):
        # Sudoku answers, but its repository is not public.
        self.pages["/sudoku.impossibleos.co/"] = b"page"
        for hidden in (None, {"private": True}):
            self.gh.private["rizonesoft/Sudoku"] = hidden
            code, out = self.main("repair")
            self.assertEqual(code, 0, out)
            self.assertIn("member Sudoku: not linked yet, its repository is not public", out)
        self.assertEqual(json.loads((self.root / facts.FAMILY).read_text()), self.members)
        self.gh.private["rizonesoft/Sudoku"] = {"private": False}
        self.assertEqual(self.main("repair")[0], 0)
        self.assertTrue(json.loads((self.root / facts.FAMILY).read_text())[1]["linked"])
        self.assertIn(b"https://sudoku.impossibleos.co/", (self.root / facts.README).read_bytes())
        self.assertIn(b"https://sudoku.impossibleos.co/", self.pages["/live/index.html"])
        # A linked member that is silent or sends its readers elsewhere is told, and its link stays.
        before = (self.root / facts.README).read_bytes()
        page, asked = "/sudoku.impossibleos.co/", []
        real = live.read
        for code, tries, words in ((503, 3, "does not answer (status 503)"), (404, 3, "does not answer (status 404)"),
                                   (301, 1, "has moved")):
            with self.subTest(code=code), patch.object(live, "read", lambda url: asked.append(url) or real(url)):
                self.status = {page: code}
                asked.clear()
                result, out = self.main("repair")
                self.assertEqual(result, 1, out)
                self.assertIn("member Sudoku: its page " + words, out)
                self.assertEqual(sum("//sudoku" in url for url in asked), tries)
                self.assertIn(words, self.gh.issues["1"]["body"])
                self.assertEqual((self.root / facts.README).read_bytes(), before)

        self.status, self.gh.private["rizonesoft/Sudoku"] = {}, {"private": True}
        self.assertIn("member Sudoku: its repository is not public", self.main("repair")[1])
        self.assertEqual((self.root / facts.README).read_bytes(), before)

    def test_refused_starts(self):
        with patch.dict(live.os.environ, {"GITHUB_ACTIONS": ""}):
            self.assertEqual(self.main("repair")[0], 2)
        self.write("notes.txt", "not committed")
        self.assertEqual(self.main("repair")[0], 2)
        for args in (("files",), ("compare", "site"), ("repair", "--repair")):
            with self.subTest(args=args):
                self.assertEqual(self.main(*args)[0], 2)

    def test_put_keeps_the_old_file(self):
        path = self.root / facts.README
        before = path.read_bytes()
        with patch.object(live.os, "replace", side_effect=OSError("disk full")), self.assertRaises(OSError):
            live.put(path, b"new")
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.startswith(".site-live-")], [])


class Workflows(unittest.TestCase):
    def test_scheduled_job(self):
        flow = yaml.safe_load((ROOT / ".github/workflows/site-live.yml").read_text())
        self.assertEqual(flow[True], {"schedule": [{"cron": "23 4 * * *"}], "workflow_dispatch": None})
        self.assertEqual(flow["permissions"], {"actions": "write", "contents": "write", "issues": "write"})
        self.assertEqual(flow["concurrency"], {"group": "site-live", "cancel-in-progress": False})
        job = flow["jobs"]["repair"]
        self.assertEqual(job["if"], "github.ref == 'refs/heads/main'")
        self.assertIn({"run": "python3 tools/site_live.py repair"}, job["steps"])
        self.assertEqual(job["steps"][0]["with"], {"ref": "main", "fetch-depth": 0})

    def test_publication_names_its_files(self):
        flow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_text())
        self.assertIn("format('Site, repair {0}', inputs.mark)", flow["run-name"])
        self.assertEqual(list(flow[True]["workflow_dispatch"]["inputs"]), ["mark"])
        steps = flow["jobs"]["publish"]["steps"]
        self.assertEqual(steps[0]["with"]["fetch-depth"], 0)
        names = [step.get("run") or step["uses"].split("@")[0] for step in steps]
        self.assertLess(names.index("node tools/site/audit.mjs site"), names.index("python3 tools/site_live.py files site"))
        self.assertLess(names.index("python3 tools/site_live.py files site"), names.index("actions/upload-pages-artifact"))


if __name__ == "__main__":
    unittest.main()
