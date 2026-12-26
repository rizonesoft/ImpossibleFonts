"""The rows of the family map: their form, what lacks one, each state of each kind, and one message for each state."""
import copy
import importlib.util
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


def load(name):
    """A second copy of a tool, made with the rows of the moment."""
    spec = importlib.util.spec_from_file_location("second_" + name, ROOT / f"tools/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
        cut = io.BytesIO(b"<a href")  # The connection ends before the length that was promised.
        cut.status, cut.headers = 200, {"Content-Length": "900"}
        with patch.object(web, "opener", return_value=cut), self.assertRaisesRegex(siblings.Unreachable, "incomplete answer"):
            siblings.Siblings(token="").read("https://sdk.impossibleos.co/")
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

    def test_no_row_can_go_unseen(self):
        """Every row, whatever its kind and side, is found again without looking at it."""
        for number, row in enumerate(ROWS):
            with self.subTest(row=tool.label(row)):
                self.assertNotEqual(tool.without(self.root, ROWS[:number] + ROWS[number + 1:]), [])

    def test_an_address_has_one_home(self):
        page = next(row for row in ROWS if row["to"] == "https://sdk.impossibleos.co/")
        self.write([{**page, "to": "https://other.impossibleos.co/"}])
        with self.assertRaisesRegex(ValueError, "site/family.json"):
            tool.rows(self.root)
        text = (self.root / facts.FAMILY).read_text()
        (self.root / facts.FAMILY).write_text(text.replace("https://sdk.", "https://other."))
        self.assertEqual(len(tool.rows(self.root)), 1)

    def test_a_thing_without_a_row_and_a_row_without_its_thing(self):
        self.assertEqual(tool.without(self.root, ROWS), [])
        with patch.object(tool, "things", wraps=tool.things) as counted:
            tool.without(self.root, ROWS)
        self.assertEqual(counted.call_count, 1)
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
        (self.root / "site/Indium-OFL.txt").parent.mkdir(exist_ok=True)
        (self.root / "site/Indium-OFL.txt").write_text("licence " * 50)
        self.save()
        blob = self.git("rev-parse", "HEAD:pack/taken.svg").strip()
        # The text of a licence is the same wherever the work goes, so it needs no row.
        net.trees["ImpossibleBrand", NEW] = {"icons/a.svg": blob, "fonts/OFL.txt": self.git("rev-parse", "HEAD:site/Indium-OFL.txt").strip()}
        family = siblings.Siblings(get=net, token="")
        self.assertEqual(tool.equal_files(self.root, ROWS, family),
                         ["pack/taken.svg: the same file as icons/a.svg of ImpossibleBrand, and no row in pack/family-rows.json"])


class States(Rows):
    """Each kind in each state, with the siblings planted."""
    test_form = test_no_row_can_go_unseen = test_an_address_has_one_home = test_a_thing_without_a_row_and_a_row_without_its_thing = test_equal_file_of_a_sibling = None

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
        # Of this folder we hold a part. A drawing beside that part is no news, and a changed file of it is.
        held = [name.removeprefix("families/iodine/source/sdk/") for name in tool.git(self.root, "ls-files", "families/iodine/source/sdk/icons").split()]
        self.assertIn("icons/manifest.json", held)
        for commit, folder in ((pin, OLD), (NEW, TREE)):
            net.trees["ImpossibleSDK", commit] = {"icons": folder, "icons/more/New.svg": folder, **dict.fromkeys(held, OLD)}
        self.assertEqual(self.look(row, net), ("in step", ""))
        net.trees["ImpossibleSDK", NEW]["icons/manifest.json"] = TREE
        self.assertEqual(self.look(row, net)[0], "behind")
        del net.trees["ImpossibleSDK", NEW]["icons/manifest.json"]
        self.assertEqual(self.look(row, net)[0], "behind")
        net.after.clear()
        self.assertEqual(self.look(row, net)[0], "changed")
        net.heads["ImpossibleSDK"] = OSError("silence")
        self.assertEqual(self.look(row, net)[0], "unreachable")

    def test_a_pin_that_names_its_files(self):
        """Two of the wallpapers stand in our banner. On 26 December 2026 the daily look was red because Wallpapers had new ones."""
        row, net = self.row("pin", "identity/impossible-fonts/inputs.json"), Net()
        inputs = json.loads((self.root / row["to"]).read_text())["wallpapers"]
        pin, held = inputs["commit"], dict.fromkeys(inputs["files"], OLD)
        net.after[row["owner"], pin] = {"status": "ahead", "ahead_by": 7}
        net.trees[row["owner"], pin] = {"wallpapers": OLD, **held}
        net.trees[row["owner"], NEW] = {"wallpapers": TREE, "wallpapers/new.jpg": TREE, **held}
        self.assertEqual(self.look(row, net), ("in step", ""))
        net.trees[row["owner"], NEW]["wallpapers/silk-dark.jpg"] = TREE
        self.assertEqual(self.look(row, net)[0], "behind")
        del net.trees[row["owner"], NEW]["wallpapers/silk-dark.jpg"]
        self.assertEqual(self.look(row, net)[0], "behind")

    def test_the_copy_in_the_system(self):
        import os_sync
        row = self.row("pin", "todo/imports.json")
        with patch.object(os_sync, "compare", return_value=("not-registered", "x")):
            self.assertEqual(self.look(row, Net()), ("not-registered", "x"))
        net = Net()
        net.heads["impossible-os"] = OSError("no route")
        self.assertEqual(self.look(row, net)[0], "unreachable")
        net = Net()
        self.assertEqual(self.look(row, net)[0], "changed")  # The file with the pins is gone.
        net.files["impossible-os", NEW, "todo/imports.json"] = b'{"sources": {}}'
        net.trees["impossible-os", NEW] = {"a": TREE}
        self.assertEqual(self.look(row, net)[0], "not-registered")
        self.assertTrue(all(limit == siblings.LIMIT and seconds <= siblings.REQUEST for _, limit, seconds in net.asked))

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

    def test_a_copy_outside_the_pinned_path_follows_main(self):
        """The licence of the owner may change while the pinned drawings stand still."""
        row, net = self.row("copy", "families/iodine/source/sdk/LICENSE"), Net()
        pin = json.loads((self.root / ROWS[0]["to"]).read_text())["sdk"]
        blob = self.git("rev-parse", "HEAD:" + row["to"]).strip()
        net.trees.update({("ImpossibleSDK", pin): {"LICENSE": blob, "icons": OLD}, ("ImpossibleSDK", NEW): {"LICENSE": blob, "icons": OLD}})
        self.assertEqual(self.look(row, net), ("in step", ""))
        net.trees["ImpossibleSDK", NEW] = {"LICENSE": TREE, "icons": OLD}
        self.assertEqual(self.look(row, net)[0], "changed")

    def test_a_link_in_the_place_of_a_copy(self):
        row, net = self.row("copy", "families/iodine/source/sdk/LICENSE"), Net()
        place = self.root / row["to"]
        net.trees["ImpossibleSDK", NEW] = {"LICENSE": self.git("rev-parse", "HEAD:" + row["to"]).strip()}
        (self.root / "outside").write_bytes(place.read_bytes())
        place.unlink()
        place.symlink_to(self.root / "outside")
        self.assertEqual(self.look(row, net)[0], "changed")
        self.assertIn("a row without its file", "\n".join(tool.without(self.root, ROWS)))

    def test_a_damaged_map_stops_no_other_row(self):
        row, net = self.row("copy", "site/family.json"), Net()
        good = {"name": "A", "repository": None, "site": None}
        for damaged in ([], {}, {"members": [{"repository": 123}], "rows": []}, {"members": [{**good, "site": []}], "rows": []}, {"members": [good], "rows": [1]},
                        {"members": [good], "rows": [{"kind": ["pin"], "owner": "ImpossibleFonts", "consumer": "x", "to": "y"}]}, {"members": {}, "rows": {}}, {"members": [good]}):
            with self.subTest(damaged=damaged):
                net.files["ImpossibleSDK", NEW, "site/family.json"] = json.dumps(damaged).encode()
                self.assertEqual(self.look(row, net)[0], "changed")
        with patch.object(tool.Look, "map", side_effect=AttributeError("odd")):
            self.assertEqual(self.look(row, net), ("changed", "AttributeError: odd"))

    def test_the_map(self):
        row, net = self.row("copy", "site/family.json"), Net()
        self.assertEqual(self.look(row, net)[0], "in step")  # There is no map yet.
        members = [{"name": one["name"], "repository": "https://github.com/" + one["repository"], "site": one["address"] if one["linked"] else None, "header": one["header"]}
                   for one in facts.members(self.root)]
        theirs = []

        def said():
            net.files["ImpossibleSDK", NEW, "site/family.json"] = json.dumps({"members": members, "rows": theirs}).encode()
            return self.look(row, net)
        # They know nothing of us. What we copy or pin is missing. Links, made files and guides are our own affair,
        # and the pin of Impossible OS counts once it stands there.
        shared = [one for one in ROWS if one["kind"] in ("copy", "pin")]
        self.assertEqual({one["kind"] for one in ROWS} - {one["kind"] for one in shared}, {"live", "made", "docs"})
        net.files["impossible-os", NEW, "todo/imports.json"] = b'{"sources": {}}'
        net.trees["impossible-os", NEW] = {"a": TREE}
        state, sentence = said()
        self.assertEqual(state, "changed")
        self.assertIn(f"{len(shared) - 1} differences", sentence)
        with patch.object(tool.Look, "pin", return_value=("drift", "x")):
            self.assertIn(f"{len(shared)} differences", said()[1])
        with patch.object(tool.Look, "pin", side_effect=siblings.Unreachable("silence")):
            self.assertIn(f"{len(shared) - 1} differences", said()[1])
        theirs += copy.deepcopy(shared)
        self.assertEqual(said(), ("in step", ""))
        gone = theirs.pop(0)
        self.assertIn(f"{tool.label(gone)}: a row in our list and none in theirs", said()[1])
        theirs.insert(0, gone)
        right = copy.deepcopy(members)
        for field, value, words in (("site", "https://new.impossibleos.co/", "address is"), ("site", None, "linked is"), ("name", "Other", "name is"), ("header", None, "header is"), ("header", 1, "header is"),
                                    ("repository", "https://github.com/rizonesoft/Other", "only in our list")):
            with self.subTest(field=field, value=value):
                members[0][field] = value
                state, sentence = said()
                self.assertEqual(state, "changed")
                self.assertIn(words, sentence)
                members[:] = copy.deepcopy(right)
        # They may hold a page of ours too, with their own way to read it.
        theirs.append({**next(row for row in ROWS if row["kind"] == "live"), "from": "tools/site.py", "args": ["{out}"]})
        theirs.append({**ROWS[0], "consumer": "Iodine", "to": "elsewhere"})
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
        page.write_text("")  # Half a report is no report.
        state, sentence = self.look(row, Net())
        self.assertEqual(state, "changed")
        self.assertIn("docs/widths.md says nothing", sentence)
        for faults, state in (([], "in step"), (["site/argon/index.html"], "changed")):
            with patch.object(tool, "site_tool") as site:
                site.return_value.drift.return_value = (faults, 41)
                self.assertEqual(self.look(self.row("made", "site"), Net())[0], state)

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
                patch.object(os_sync, "git", side_effect=AssertionError("the OS is read through the siblings alone")):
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
        tool.tell([(theirs, "changed", "another sentence")], send, folder)
        self.assertEqual(len(sent), 1)  # The same state in other words is no news.
        works[0] = False
        self.assertEqual(tool.tell([(theirs, "drift", "x")], send, folder), [tool.label(theirs)])
        works[0] = True
        self.assertEqual(tool.tell([(theirs, "drift", "x")], send, folder), [])
        self.assertEqual(len(sent), 3)
        tool.tell([(theirs, "unreachable", "silence")], send, folder)
        tool.tell([(theirs, "drift", "x")], send, folder)
        self.assertEqual(len(sent), 3)  # Silence in between is no new state.
        tool.tell([(theirs, "in step", "")], send, folder)
        tool.tell([(theirs, "drift", "x")], send, folder)
        self.assertEqual(len(sent), 4)
        self.assertEqual(len({message[3] for message in sent}), 3)  # The message that failed keeps its key, and each new one has its own.
        family = next(row for row in ROWS if row["to"] == "site/family.json")
        tool.tell([(family, "changed", "1 differences: Impossible Notes: only in their list")], send, folder)
        self.assertEqual(len(sent), 4)  # We take their new member ourselves.
        for _ in range(2):  # A row that their map lacks is theirs to add, although the copy is ours.
            tool.tell([(family, "changed", f"1 differences: pin one: {tool.LACKS}")], send, folder)
        self.assertEqual((len(sent), sent[-1][0]), (5, "ImpossibleSDK"))
        self.assertEqual([tool.lane(name) for name in ("impossible-os", "ImpossibleSDK", "ImpossibleBrand", "Calculator")],
                         ["impossible/main", "impossible/apps", "impossible/brand", "impossible/calculator"])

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
        self.assertEqual(siblings.row(self.root, kind="pin", to="families/iodine/source/symbols.json")["owner"], "Iodine")
        self.assertEqual(siblings.row(self.root, kind="pin", owner="ImpossibleFonts")["consumer"], "Iodine")
        with self.assertRaises(ValueError):
            siblings.row(self.root, kind="pin", to="gone")
        moved = [{**row, "from": "drawings"} if row["to"].endswith("symbols.json") else {**row, "to": "other/pins.json"} if row["to"] == "todo/imports.json" else row for row in ROWS]
        with patch.object(siblings, "row", side_effect=lambda **want: next(row for row in moved if all(row.get(k) == v for k, v in want.items()))):
            self.assertEqual((load("sdk_history").ICONS, load("os_sync").IMPORTS), ("drawings", "other/pins.json"))
        for name in ("os_sync", "sdk_history", "symbols", "links"):
            text = (ROOT / f"tools/{name}.py").read_text()
            self.assertNotIn("todo/imports.json\")", text, name)
            self.assertNotRegex(text, r"rizonesoft/(?:ImpossibleSDK|impossible-os|ImpossibleBrand)", name)


class Time(unittest.TestCase):
    """The slow paths themselves: a server that says a letter now and then, and a net that never answers."""

    def drip(self, first=b""):
        server = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(server.close)

        def serve():
            while True:
                try:
                    line, _ = server.accept()
                except OSError:
                    return
                threading.Thread(target=talk, args=(line,), daemon=True).start()

        def talk(line):
            with line:
                try:
                    line.sendall(first)
                    for _ in range(200):
                        line.sendall(b"x")
                        time.sleep(0.05)
                except OSError:
                    pass
        threading.Thread(target=serve, daemon=True).start()
        return server.getsockname()[1]

    def test_the_number_that_was_checked_is_the_one_that_is_called(self):
        """A name that means another number a moment later leads nowhere else."""
        numbers, called = iter(("1.1.1.1", "127.0.0.1", "127.0.0.1")), []

        def resolve(host, *_, **__):
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (next(numbers), 443))]

        def connect(place, *_, **__):
            called.append(place)
            raise ConnectionRefusedError("planted")
        with patch.object(web.socket, "getaddrinfo", resolve), patch.object(web.socket, "create_connection", connect), self.assertRaises(ConnectionRefusedError):
            web.visit("https://example.org/", 5)
        self.assertEqual(called, [("1.1.1.1", 443)])
        self.assertEqual(next(numbers), "127.0.0.1")

    def plain(self, port):
        class Known(web.Plain):
            def __init__(self, host, numbers, line, timeout):
                super().__init__("127.0.0.1", port, timeout=timeout)
                self.owner = line
        return patch.object(web, "Known", Known)

    def test_a_redirect_is_checked_and_its_body_is_not_read(self):
        port = self.drip(b"HTTP/1.1 302 Found\r\nLocation: https://127.0.0.1/\r\nContent-Length: 1000000\r\n\r\n")
        begin = time.monotonic()
        with self.plain(port), self.assertRaisesRegex(ValueError, "private"):
            web.visit("https://1.1.1.1/", 5)
        port = self.drip(b"HTTP/1.1 302 Found\r\nLocation: https://1.1.1.1/on\r\nContent-Length: 1000000\r\n\r\n")
        with self.plain(port), self.assertRaisesRegex(OSError, "too many"):
            web.visit("https://1.1.1.1/", 5)
        self.assertLess(time.monotonic() - begin, 4)

    def test_a_visit_ends_in_time(self):
        for what, port, more in (("headers", self.drip(b"HTTP/1.1 200 OK\r\nX: "), self.plain), ("handshake", self.drip(), None)):
            with self.subTest(what=what):
                begin, real = time.monotonic(), socket.create_connection
                held = more(port) if more else patch.object(web.socket, "create_connection", lambda _place, *rest, **named: real(("127.0.0.1", port), *rest, **named))
                with held, self.assertRaises((OSError, web.HTTPException)):
                    web.visit("https://1.1.1.1/", 0.5)
                self.assertLess(time.monotonic() - begin, 2.5)

    def test_a_stalled_net_ends_the_whole_look(self):
        """Every reader below status shares its time: siblings, links, the system and the live site."""
        import site_live
        asked, clock = [], time.monotonic

        def stall(url, limit, seconds, *_, **__):
            asked.append(seconds)
            time.sleep(min(seconds, 0.2))
            raise TimeoutError("stall")
        family = siblings.Siblings(get=stall, token="")
        family.end = clock() + 1
        begin, before = clock(), site_live.end
        with patch.object(web, "read", stall), patch.object(site_live, "PAUSE", 0), patch.object(tool.Look, "made", return_value=("in step", "")), \
                patch.object(tool.Look, "docs", return_value=("in step", "")):
            found, _ = tool.status(ROOT, family)
        self.assertLess(clock() - begin, 15)
        self.assertLessEqual(max(asked), 1)
        self.assertEqual(site_live.end, before)
        self.assertEqual([(tool.label(row), sentence) for row, state, sentence in found if row["kind"] in ("pin", "copy", "live") and state != "unreachable"], [])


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

    def test_each_step_that_asks_a_sibling_has_the_token(self):
        """Without it GitHub counts the job with everyone else on the same machine and answers 403."""
        import yaml
        asked = []
        for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
            flow = yaml.safe_load(path.read_text())
            for job in flow["jobs"].values():
                for step in job.get("steps", []):
                    for command in re.findall(r"tools/(?:symbols|os_sync|family_rows|links|site_live)\.py (?:status|daily|repair)", step.get("run", "")):
                        asked.append(command)
                        self.assertEqual({**flow.get("env", {}), **job.get("env", {}), **step.get("env", {})}.get("GH_TOKEN"),
                                         "${{ github.token }}", (path.name, command))
        self.assertEqual(sorted(asked), ["tools/family_rows.py daily", "tools/os_sync.py status", "tools/site_live.py repair",
                                         "tools/symbols.py status"])


if __name__ == "__main__":
    unittest.main()
