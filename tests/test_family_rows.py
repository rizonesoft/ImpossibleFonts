"""The rows of the family map: their form, what lacks one, each state of each kind, and one message for each state."""
import copy
import io
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import facts  # noqa: E402
import family_rows as tool  # noqa: E402
import guides  # noqa: E402
import siblings  # noqa: E402
import web  # noqa: E402

ROWS = json.loads((ROOT / tool.ROWS).read_text())
OLD, NEW, TREE = "a" * 40, "b" * 40, "c" * 40


class Net:
    """The two hosts of GitHub with a few repositories."""

    def __init__(self):
        self.files, self.trees, self.after, self.heads, self.asked = {}, {}, {}, {}, []

    def __call__(self, url, limit, seconds, accept="*/*", token=None):
        self.asked.append((url, limit, seconds))
        found = self.answer(url)
        if isinstance(found, Exception):
            raise found
        if found is None:
            raise HTTPError(url, 404, "", Message(), None)
        return found if isinstance(found, bytes) else json.dumps(found).encode()

    def answer(self, url):
        if url.startswith(siblings.RAW):
            repository, commit, path = url.removeprefix(siblings.RAW).split("/", 3)[1:]
            return self.files.get((repository, commit, path))
        repository, rest = url.removeprefix(web.API + "repos/rizonesoft/").split("/", 1)
        if rest == "commits/main":
            head = self.heads.get(repository, NEW)
            return head if isinstance(head, Exception) else {"sha": head}
        if rest.startswith("git/trees/"):
            tree = self.trees.get((repository, rest.split("/")[2].split("?")[0]))
            return tree if isinstance(tree, Exception) else tree and {"truncated": False, "tree": [{"path": p, "sha": s} for p, s in tree.items()]}
        if rest.startswith("compare/"):
            return self.after.get((repository, rest.split("/")[1].split("...")[0]))
        raise AssertionError(url)


class Siblings(unittest.TestCase):
    def setUp(self):
        self.net = Net()
        self.family = siblings.Siblings(get=self.net, token="")

    def test_one_commit_for_a_whole_run(self):
        self.net.files["Iodine", NEW, "a.json"] = b"1"
        self.assertEqual(self.family.file("rizonesoft/Iodine", "a.json"), b"1")
        self.net.heads["Iodine"] = OLD  # main moves on
        self.assertEqual(self.family.file("rizonesoft/Iodine", "a.json"), b"1")
        self.assertEqual(sum("commits/main" in url for url, *_ in self.net.asked), 1)
        handed = siblings.Siblings(heads={"rizonesoft/Iodine": NEW}, get=self.net, token="")
        self.net.asked.clear()
        handed.file("rizonesoft/Iodine", "a.json")
        self.assertEqual(len(self.net.asked), 1)

    def test_faults(self):
        with self.assertRaises(siblings.Missing):
            self.family.file("rizonesoft/Iodine", "gone")
        self.net.trees["Iodine", NEW] = OSError("cut")
        with self.assertRaises(siblings.Unreachable):
            self.family.tree("rizonesoft/Iodine")
        for path in ("../a", "/a", "a/../b", "https://x/", "", None, "a\nb"):
            with self.assertRaises(ValueError):
                self.family.file("rizonesoft/Iodine", path)
        for answer in ([], {"sha": "main"}, {"sha": None}, b"<html>"):
            family = siblings.Siblings(get=lambda *_a, answer=answer: answer if isinstance(answer, bytes) else json.dumps(answer).encode(), token="")
            with self.assertRaises(siblings.Unreachable):
                family.head("rizonesoft/Iodine")
        self.assertIsNone(self.family.after("rizonesoft/Iodine", OLD))
        self.net.after["Iodine", OLD] = {"status": "diverged", "ahead_by": 3}
        self.assertIsNone(self.family.after("rizonesoft/Iodine", OLD))

    def test_bounds(self):
        """A file that is too large, a redirect and a slow host are refused by the one reader of the net."""
        self.net.files["Iodine", NEW, "a"] = b""
        self.family.file("rizonesoft/Iodine", "a")
        self.assertTrue(all(limit == 5 * 1024 * 1024 and seconds <= 10 for _, limit, seconds in self.net.asked))
        reply = io.BytesIO(b"x" * (siblings.LIMIT + 1))
        reply.status, reply.headers = 200, {}
        with patch.object(web, "opener", return_value=reply), self.assertRaisesRegex(siblings.Unreachable, "too large"):
            siblings.Siblings(token="").head("rizonesoft/Iodine")
        with patch.object(web, "opener", side_effect=HTTPError("x", 302, "", Message(), None)), self.assertRaisesRegex(siblings.Unreachable, "302"):
            siblings.Siblings(token="").head("rizonesoft/Iodine")
        self.assertIsNone(web.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.org/"))
        with patch.object(siblings, "REQUEST", 0.05), patch.object(web, "opener", side_effect=lambda *_a, **_k: time.sleep(1)), \
                self.assertRaisesRegex(siblings.Unreachable, "Timeout"):
            siblings.Siblings(token="").head("rizonesoft/Iodine")

    def test_the_run_ends(self):
        now = [0.0]

        def slow(url, limit, seconds, *_):
            now[0] += seconds
            raise TimeoutError("stall")

        family = siblings.Siblings(get=slow, clock=lambda: now[0], token="")
        for number in range(100):
            with self.assertRaises(siblings.Unreachable):
                family.file("rizonesoft/Iodine", "a", NEW)
        self.assertLessEqual(now[0], 50)


class Rows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("site/family.json", "pack/about.json", "pack/families.json", "families/iodine/source/symbols.json",
                     "identity/impossible-fonts/inputs.json", "families/iodine/source/sdk/LICENSE", "families/iodine/source/sdk/icons/manifest.json",
                     "families/iodine/docs/README.md", "docs/site.md", "docs/widths.md", "docs/quality/argon.md", "site/index.html",
                     "README.md", "CONTRIBUTING.md", "SECURITY.md", "tools/identity.py", "tools/site.py", "tools/facts.py", "tools/widths.py",
                     "tools/quality.py", "system/manifest.json", tool.ROWS):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        self.git("init", "-q", "-b", "main")
        self.save()

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args], cwd=self.root, check=True,
                              capture_output=True, text=True).stdout

    def save(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x", "--allow-empty")

    def write(self, rows):
        (self.root / tool.ROWS).write_text(json.dumps(rows))

    def test_form(self):
        self.assertEqual(tool.rows(self.root), ROWS)
        good = ROWS[0]
        for change in ({"extra": 1}, {"from": None}, {"to": "../x"}, {"to": "/etc/x"}, {"to": "a/../../x"}, {"kind": "borrowed"}, {"owner": "Somebody"},
                       {"consumer": "impossible-os", "owner": "ImpossibleSDK"}, {"key": "sdk"}, {"key": []}, {"review": False}, {"from": "https://example.org/"}):
            with self.subTest(change=change):
                self.write([{**good, **change}])
                with self.assertRaises(ValueError):
                    tool.rows(self.root)
        for field in good.keys() - {"review"}:
            with self.subTest(missing=field):
                self.write([{name: value for name, value in good.items() if name != field}])
                with self.assertRaises(ValueError):
                    tool.rows(self.root)
        for rows in ([good, good], {}, [1]):
            self.write(rows)
            with self.assertRaises(ValueError):
                tool.rows(self.root)
        (self.root / tool.ROWS).write_text('[{"kind": "pin", "kind": "copy"}]')
        with self.assertRaises(ValueError):
            tool.rows(self.root)

    def test_a_thing_without_a_row_and_a_row_without_its_thing(self):
        self.assertEqual(tool.without(self.root, ROWS), [])
        for gone, words in ((0, "pin families/iodine/source/symbols.json sdk: no row"),
                            ([n for n, r in enumerate(ROWS) if r["to"].endswith("sdk/icons")][0], "copy families/iodine/source/sdk/icons/manifest.json: no row"),
                            ([n for n, r in enumerate(ROWS) if r["to"] == "https://fonts.impossibleos.co/"][0], "live https://fonts.impossibleos.co/: no row"),
                            ([n for n, r in enumerate(ROWS) if r["to"] == "identity/impossible-fonts"][0], "made identity/impossible-fonts: no row"),
                            ([n for n, r in enumerate(ROWS) if (r["kind"], r["to"]) == ("docs", "docs")][0], "docs docs/site.md: no row")):
            with self.subTest(words=words):
                faults = tool.without(self.root, ROWS[:gone] + ROWS[gone + 1:])
                self.assertEqual(len(faults), 1, faults)
                self.assertIn(words, faults[0])
        for name in ("families/iodine/source/sdk/LICENSE", "docs/widths.md", "tools/identity.py"):
            with self.subTest(name=name):
                data = (self.root / name).read_bytes()
                (self.root / name).unlink()
                self.save()
                self.assertTrue(any(name in fault for fault in tool.without(self.root, ROWS)))
                (self.root / name).write_bytes(data)
                self.save()
        with patch.object(tool, "ROOT", self.root):
            self.write(ROWS[1:])
            with redirect_stdout(io.StringIO()):
                self.assertEqual(tool.main(["check"]), 1)

    def test_equal_file_of_a_sibling(self):
        net = Net()
        for one in facts.members(self.root):
            net.trees[one["repository"].split("/")[1], NEW] = {"a": TREE}
        family = siblings.Siblings(get=net, token="")
        self.assertEqual(tool.equal_files(self.root, ROWS, family), [])
        (self.root / "pack/taken.svg").write_text("<svg/>" * 50)
        self.save()
        blob = self.git("rev-parse", "HEAD:pack/taken.svg").strip()
        net.trees["ImpossibleBrand", NEW] = {"icons/a.svg": blob}
        family = siblings.Siblings(get=net, token="")
        self.assertEqual(tool.equal_files(self.root, ROWS, family),
                         ["pack/taken.svg: the same file as icons/a.svg of ImpossibleBrand, and no row in pack/family-rows.json"])


class States(Rows):
    """Each kind in each state, with the siblings planted."""
    test_form = test_a_thing_without_a_row_and_a_row_without_its_thing = test_equal_file_of_a_sibling = None

    def look(self, row, net):
        return tool.Look(self.root, ROWS, siblings.Siblings(get=net, token="")).one(row)

    def row(self, kind, to):
        return next(row for row in ROWS if (row["kind"], row["to"]) == (kind, to))

    def test_pin(self):
        row, net = ROWS[0], Net()
        pin = json.loads((self.root / row["to"]).read_text())["sdk"]
        net.after["ImpossibleSDK", pin] = {"status": "ahead", "ahead_by": 7}
        net.trees.update({("ImpossibleSDK", pin): {"icons": OLD}, ("ImpossibleSDK", NEW): {"icons": OLD}})
        self.assertEqual(self.look(row, net), ("in step", ""))
        net.trees["ImpossibleSDK", NEW] = {"icons": TREE}
        state, sentence = self.look(row, net)
        self.assertEqual(state, "behind")
        self.assertIn("7 commits", sentence)
        net.after.clear()
        self.assertEqual(self.look(row, net)[0], "changed")
        net.heads["ImpossibleSDK"] = OSError("silence")
        self.assertEqual(self.look(row, net)[0], "unreachable")

    def test_the_copy_in_the_system(self):
        import os_sync
        row = self.row("pin", "todo/imports.json")
        with patch.object(os_sync, "look", return_value=("not-registered", "x")):
            self.assertEqual(self.look(row, Net()), ("not-registered", "x"))
        with patch.object(os_sync, "git", side_effect=os_sync.SyncError("no route")):
            self.assertEqual(self.look(row, Net()), ("unreachable", "no route"))

    def test_copy(self):
        row, net = self.row("copy", "families/iodine/source/sdk/icons"), Net()
        pin = json.loads((self.root / ROWS[0]["to"]).read_text())["sdk"]
        blob = self.git("rev-parse", "HEAD:families/iodine/source/sdk/icons/manifest.json").strip()
        net.trees["ImpossibleSDK", pin] = {"icons/manifest.json": blob}
        self.assertEqual(self.look(row, net), ("in step", ""))
        (self.root / row["to"] / "manifest.json").write_text("{}")
        self.assertEqual(self.look(row, net)[0], "changed")
        net.trees["ImpossibleSDK", pin] = HTTPError("x", 500, "", Message(), None)
        self.assertEqual(self.look(row, net)[0], "unreachable")

    def test_the_map(self):
        row, net = self.row("copy", "site/family.json"), Net()
        self.assertEqual(self.look(row, net)[0], "in step")  # There is no map yet.
        members = [{"name": one["name"], "repository": "https://github.com/" + one["repository"], "site": one["address"] if one["linked"] else None}
                   for one in facts.members(self.root)]
        theirs = []

        def said():
            net.files["ImpossibleSDK", NEW, "site/family.json"] = json.dumps({"members": members, "rows": theirs}).encode()
            return self.look(row, net)
        self.assertEqual(said(), ("in step", ""))
        right = copy.deepcopy(members)
        for field, value, words in (("site", "https://new.impossibleos.co/", "address is"), ("site", None, "linked is"), ("name", "Other", "name is"),
                                    ("repository", "https://github.com/rizonesoft/Other", "only in our list")):
            with self.subTest(field=field, value=value):
                members[0][field] = value
                state, sentence = said()
                self.assertEqual(state, "changed")
                self.assertIn(words, sentence)
                members[:] = copy.deepcopy(right)
        page = next(row for row in ROWS if row["kind"] == "live")
        theirs += [dict(ROWS[0]), {**page, "from": "tools/site.py", "args": ["{out}"]}, {**ROWS[0], "consumer": "Iodine", "to": "elsewhere"}]
        self.assertEqual(said(), ("in step", ""))
        for change, words in (({"key": ["other"]}, "key is ['sdk'] here"), ({"from": "icons/regular"}, "from is 'icons' here"),
                              ({"review": None}, "review is True here"), ({"to": "families/iodine/other"}, "a row in their list and none in ours")):
            with self.subTest(change=change):
                theirs[0] = {**ROWS[0], **change}
                state, sentence = said()
                self.assertEqual(state, "changed")
                self.assertIn(words, sentence)
        theirs.clear()
        before = (self.root / "site/family.json").read_bytes()
        said()
        self.assertEqual((self.root / "site/family.json").read_bytes(), before)

    def test_made(self):
        import identity
        row = self.row("made", "identity/impossible-fonts")
        with patch.object(identity, "stale", return_value=[]):
            self.assertEqual(self.look(row, Net()), ("in step", ""))
        with patch.object(identity, "stale", return_value=["system/Argon-Regular.ttf: changed"]):
            self.assertEqual(self.look(row, Net())[0], "changed")
        row = self.row("made", "README.md")
        page = self.root / "README.md"
        with patch.object(facts, "pages", return_value={page: page.read_bytes()}):
            self.assertEqual(self.look(row, Net()), ("in step", ""))
        with patch.object(facts, "pages", return_value={page: b"new"}):
            self.assertEqual(self.look(row, Net()), ("changed", "README.md"))
        row = self.row("made", "docs/widths.md")
        self.assertEqual(self.look(row, Net())[0], "in step")
        page = self.root / "docs/widths.md"
        page.write_text(page.read_text().replace("## Argon ", "## Argon 9", 1))
        self.assertIn("Argon is version", self.look(row, Net())[1])

    def test_live(self):
        import links
        import site_live
        for to, function in (("https://fonts.impossibleos.co/", "listed"), ("https://github.com/rizonesoft/ImpossibleFonts", "about")):
            row = self.row("live", to)
            with patch.object(site_live, "listing", return_value={}):
                for answer, state in (([], "in step"), (["x"], "changed")):
                    with patch.object(site_live, function, return_value=answer):
                        self.assertEqual(self.look(row, Net())[0], state)
                for error, state in ((TimeoutError("silence"), "unreachable"), (HTTPError("x", 403, "", Message(), None), "unreachable"),
                                     (HTTPError("x", 404, "", Message(), None), "changed")):
                    with patch.object(site_live, function, side_effect=error):
                        self.assertEqual(self.look(row, Net())[0], state)
        row = self.row("live", "https://impossibleos.co/")
        with patch.object(siblings.Siblings, "read", return_value=f'<a href="{links.ROOT}/">Fonts</a>'.encode()), \
                patch.object(siblings.Siblings, "head", return_value=NEW):
            self.assertEqual(self.look(row, Net()), ("in step", ""))
        with patch.object(siblings.Siblings, "read", return_value=b"nothing"), patch.object(siblings.Siblings, "head", return_value=NEW):
            self.assertEqual(self.look(row, Net())[0], "changed")

    def test_docs(self):
        row = self.row("docs", "docs")
        with patch.object(guides, "state", return_value=[]):
            self.assertEqual(self.look(row, Net()), ("in step", ""))
        with patch.object(guides, "state", return_value=["docs/site.md: changed after its review: tools/site.py"]):
            self.assertEqual(self.look(row, Net())[0], "changed")

    def test_exit_codes(self):
        for states, code in (([], 0), (["in step", "current", "not-registered"], 0), (["in step", "unreachable"], 2), (["unreachable", "behind"], 1),
                             (["changed"], 1), (["drift"], 1)):
            self.assertEqual(tool.verdict(states), code, states)
        found = [(ROWS[0], "behind", "icons changed"), (ROWS[1], "unreachable", "silence")]
        with patch.object(tool, "status", return_value=(found, [])), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tool.main(["status"]), 1)
        self.assertIn("behind: ", out.getvalue())
        self.assertIn("unreachable: ", out.getvalue())
        with patch.object(tool, "status", return_value=(found[1:], [])), redirect_stdout(io.StringIO()):
            self.assertEqual(tool.main(["status"]), 2)
        with patch.object(tool, "status", side_effect=ValueError("bad rows")), redirect_stderr(io.StringIO()):
            self.assertEqual(tool.main(["status"]), 1)

    def test_a_whole_run_without_the_net(self):
        """Everything silent: every row of a sibling says so, and the run is short."""
        family = siblings.Siblings(get=lambda *_: (_ for _ in ()).throw(TimeoutError("silence")), token="")
        import os_sync
        import site_live
        started = time.monotonic()
        with patch.object(site_live, "listing", return_value={}), patch.object(site_live, "tried", side_effect=TimeoutError("silence")), \
                patch.object(os_sync, "OS_REMOTE", "file:///nowhere"):
            found, extra = tool.status(self.root, family)
        self.assertLess(time.monotonic() - started, 60)
        self.assertEqual(len(found), len(ROWS) + 1)
        for row, state, sentence in found:
            if row["kind"] in ("pin", "copy", "live"):
                self.assertEqual(state, "unreachable", (row, sentence))

    def test_one_message_for_each_state(self):
        sent, works, theirs, ours = [], [True], self.row("live", "https://impossibleos.co/"), ROWS[0]

        def send(*message):
            sent.append(message)
            return works[0]
        folder = self.root / "build"
        self.assertEqual(tool.tell([(theirs, "changed", "no link"), (ours, "behind", "x")], send, folder), [])
        self.assertEqual([message[0] for message in sent], ["impossible-os"])
        tool.tell([(theirs, "changed", "no link")], send, folder)
        self.assertEqual(len(sent), 1)
        works[0] = False
        self.assertEqual(tool.tell([(theirs, "changed", "another")], send, folder), [tool.label(theirs)])
        works[0] = True
        self.assertEqual(tool.tell([(theirs, "changed", "another")], send, folder), [])
        self.assertEqual(len(sent), 3)
        tool.tell([(theirs, "unreachable", "silence")], send, folder)
        tool.tell([(theirs, "changed", "another")], send, folder)
        self.assertEqual(len(sent), 3)  # Silence in between is no new state.
        tool.tell([(theirs, "in step", "")], send, folder)
        tool.tell([(theirs, "changed", "another")], send, folder)
        self.assertEqual(len(sent), 4)
        self.assertEqual(set(tool.LANES), {row["consumer"] if row["owner"] == tool.OURS else row["owner"] for row in ROWS} - {tool.OURS})

    def test_an_outage_counts_after_a_day(self):
        path, row, day = self.root / "build/state.json", ROWS[0], 86400
        silent, right = [(row, "unreachable", "silence")], [(row, "in step", "")]
        self.assertEqual(tool.outage(silent, path, 0), [])
        self.assertEqual(len(tool.outage(silent, path, day)), 1)
        self.assertEqual(len(tool.outage(silent, path, 2 * day)), 1)
        self.assertEqual(tool.outage(right, path, 3 * day), [])
        self.assertEqual(tool.outage(silent, path, 4 * day), [])
        path.unlink()
        self.assertEqual(tool.outage(silent, path, 5 * day), [])
        for damaged in ("", "[]", '{"a": "b"}', "{"):
            path.write_text(damaged)
            self.assertEqual(tool.outage(silent, path, 6 * day), [])

    def test_the_daily_look_has_its_own_issue(self):
        import site_live
        told, state = [], self.root / "build/state.json"

        def tell(faults, title, name):
            told.append((title, list(faults)))
        with patch.object(site_live, "tell", tell), patch.object(guides, "check", return_value=[]), patch.object(guides, "outward", return_value=([], [])), \
                redirect_stdout(io.StringIO()):
            with patch.object(tool, "status", return_value=([(ROWS[0], "behind", "x")], [])):
                self.assertEqual(tool.main(["daily", "--state", str(state)]), 1)
            with patch.object(tool, "status", return_value=([(ROWS[0], "in step", "")], [])):
                self.assertEqual(tool.main(["daily", "--state", str(state)]), 0)
                with patch.object(guides, "check", return_value=["docs/site.md: changed after its review"]):
                    self.assertEqual(tool.main(["daily", "--state", str(state)]), 1)
        self.assertEqual([len(faults) for _, faults in told], [1, 0, 1])
        self.assertNotEqual(told[0][0], site_live.TITLE)

    def test_the_older_tools_read_the_rows(self):
        import os_sync
        sys.path.insert(0, str(ROOT / "families/iodine/source"))
        import sdk_history
        self.assertEqual((sdk_history.SDK, os_sync.OS), ("ImpossibleSDK", "impossible-os"))
        rows = copy.deepcopy(ROWS)
        rows[0]["owner"] = "Iodine"
        next(row for row in rows if row["to"] == "todo/imports.json")["consumer"] = "Iodine"
        self.write(rows)
        self.assertEqual(siblings.repository("families/iodine/source/symbols.json", self.root), "Iodine")
        self.assertEqual(siblings.repository("todo/imports.json", self.root), "Iodine")
        for name in ("os_sync", "sdk_history", "symbols", "links"):
            text = (ROOT / f"tools/{name}.py").read_text()
            self.assertNotRegex(text, r"rizonesoft/(?:ImpossibleSDK|impossible-os|ImpossibleBrand)", name)


class Workflows(unittest.TestCase):
    def test_both_run_the_checks(self):
        import yaml
        pack = yaml.safe_load((ROOT / ".github/workflows/pack.yml").read_text())["jobs"]["check"]["steps"]
        commands = [step.get("run") for step in pack]
        self.assertIn("python3 tools/family_rows.py check", commands)
        self.assertIn("python3 tools/guides.py check", commands)
        daily = yaml.safe_load((ROOT / ".github/workflows/site-live.yml").read_text())["jobs"]["repair"]["steps"]
        step = next(step for step in daily if "family_rows.py daily" in step.get("run", ""))
        self.assertEqual(step["if"], "always()")
        self.assertTrue(all(step["if"] == "always()" for step in daily if "cache" in step.get("uses", "")))


if __name__ == "__main__":
    unittest.main()
