"""Guides name their sources, a changed source makes its guide stale, and commands and links that lead nowhere are found."""
import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import guides  # noqa: E402

GUIDE = "docs/use.md"
TEXT = '''# Use

Run `python3 tools/do.py build --fast` for all.

```sh
python3 tools/do.py check \\
  --slow
uv run --no-project --with-requirements tools/needs.txt python tools/do.py build
```

See [the other](other.md#second-part) and [the site](https://example.org/page).
'''


class Repository(unittest.TestCase):
    def test_every_guide_of_this_repository(self):
        """The list is made here from Git, so a new guide without sources fails."""
        names = subprocess.run(["git", "ls-files", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
        kits = json.loads((ROOT / ".conclave/kits.json").read_text())["files"]
        wanted = {name for name in names if name and name not in kits and (
            name in ("README.md", "CONTRIBUTING.md", "SECURITY.md") or re.fullmatch(r"docs/[^/]+\.md", name) and not name.endswith("-prompt.md")
            and name != "docs/widths.md" or name.startswith("docs/collection/") or re.fullmatch(r"families/[^/]+/(docs|source|specimen)/[^/]+\.md", name))}
        self.assertGreater(len(wanted), 90)
        self.assertEqual(set(guides.found(ROOT)), wanted)
        for name in wanted:
            with self.subTest(name=name):
                fields = guides.head((ROOT / name).read_text())
                self.assertEqual(set(fields), {"sources", "digest", "reviewed"})
                self.assertEqual(guides.state(ROOT, name), [])
        self.assertEqual(guides.check(ROOT), [])

    def test_the_commands_of_the_long_guides_are_all_read(self):
        for name in ("docs/rebuild.md", "docs/site.md"):
            text = (ROOT / name).read_text()
            commands = list(guides.blocks(text))
            self.assertGreater(len(commands), 10)
            self.assertEqual([fault for fault in guides.broken(ROOT, name, text)], [])
            self.assertIn("not a known form", guides.broken(ROOT, name, text + "\n```sh\nfrobnicate --all\n```\n")[0])


class Guides(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("tools/do.py", 'parser.add_argument("action", choices=("build", "check"))\nparser.add_argument("--fast")\nparser.add_argument("--slow")\n')
        self.write("tools/needs.txt", "")
        self.write("set.json", '{"a": {"b": 1}, "list": [{"slug": "x", "version": "1"}, {"slug": "y", "version": "1"}]}')
        self.write("docs/other.md", "# Other\n\n## Second part\n\n<!-- facts:n -->1<!-- /facts -->\n")
        self.write(GUIDE, '<!-- guide: sources="tools/do.py set.json#a.b set.json#list.x docs/other.md" digest=0 reviewed=2026-12-23 -->\n' + TEXT)
        self.git("init", "-q", "-b", "main")
        self.save()
        self.review()

    def write(self, name, text):
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_text(text)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args], cwd=self.root, check=True, capture_output=True)

    def save(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x", "--allow-empty")

    def digest(self):
        return guides.digests(self.root, guides.head((self.root / GUIDE).read_text())["sources"].split())

    def review(self, digest=None):
        guides.reviewed(self.root, GUIDE, digest or self.digest())
        self.save()

    def faults(self):
        return guides.state(self.root, GUIDE)

    def test_a_changed_source_is_named(self):
        self.assertEqual(self.faults(), [])
        for name, old, new, source in (("tools/do.py", "--fast", "--faster", "tools/do.py"), ("set.json", '"b": 1', '"b": 2', "set.json#a.b"),
                                       ("set.json", '"x", "version": "1"', '"x", "version": "2"', "set.json#list.x"),
                                       ("docs/other.md", "Second", "Third", "docs/other.md")):
            with self.subTest(source=source):
                before = (self.root / name).read_text()
                self.write(name, before.replace(old, new))
                fault, = self.faults()
                self.assertIn(f"{GUIDE}: changed after its review: {source}. ", fault)
                self.write(name, before)
        self.write("set.json", (self.root / "set.json").read_text().replace('"y", "version": "1"', '"y", "version": "2"'))
        self.write("docs/other.md", (self.root / "docs/other.md").read_text().replace("-->1<", "-->2<"))
        self.assertEqual(self.faults(), [])
        (self.root / "tools/do.py").unlink()
        self.assertIn("its source tools/do.py: no such file", self.faults()[0])

    def test_the_first_line(self):
        good = (self.root / GUIDE).read_text()
        for old, new, words in ((good.split("\n")[0], "", "names no sources"), ("tools/do.py set", "tools/do.py tools/do.py set", "stands twice"),
                                ("tools/do.py set", "../x set", "no path inside"), ("set.json#a.b", "set.json#a.c", "has no a.c"),
                                ("reviewed=2", "reviewed=3", "in the future"), ("reviewed=", "seen=", "does not say when")):
            with self.subTest(words=words):
                self.write(GUIDE, good.replace(old, new, 1))
                self.assertTrue(any(words in fault for fault in self.faults()), self.faults())
        self.write(GUIDE, good)
        (self.root / "tools/do.py").rename(self.root / "real.py")
        (self.root / "tools/do.py").symlink_to(self.root / "real.py")
        self.assertIn("a link", self.faults()[0])

    def test_reviewed_changes_one_line(self):
        self.write("set.json", (self.root / "set.json").read_text().replace('"b": 1', '"b": 2'))
        self.save()
        before = (self.root / GUIDE).read_text().split("\n")
        shown = re.search(r"reviewed docs/use\.md (\w+)$", self.faults()[0])[1]
        with self.assertRaisesRegex(ValueError, "a source changed"):
            guides.reviewed(self.root, GUIDE, "0" * 32)
        self.write("tools/do.py", "# new\n")
        with self.assertRaisesRegex(ValueError, "a source changed"):
            guides.reviewed(self.root, GUIDE, shown)
        self.git("checkout", "-q", "tools/do.py")
        self.write(GUIDE, "\n".join([*before, "more"]))
        with self.assertRaisesRegex(ValueError, "other changes"):
            guides.reviewed(self.root, GUIDE, shown)
        self.git("checkout", "-q", GUIDE)
        with patch.object(os, "replace", side_effect=OSError("disk full")), self.assertRaises(OSError):
            guides.reviewed(self.root, GUIDE, shown)
        self.assertEqual((self.root / GUIDE).read_text().split("\n"), before)
        self.assertEqual([p.name for p in (self.root / "docs").iterdir() if p.name.startswith(".")], [])
        guides.reviewed(self.root, GUIDE, shown)
        after = (self.root / GUIDE).read_text().split("\n")
        self.assertEqual(after[1:], before[1:])
        self.assertIn(f"digest={shown} reviewed={datetime.date.today().isoformat()}", after[0])
        self.assertEqual(self.faults(), [])
        (self.root / "set.json").unlink()
        with self.assertRaisesRegex(ValueError, "no such file"):
            guides.reviewed(self.root, GUIDE, shown)
        with self.assertRaisesRegex(ValueError, "no guide"):
            guides.reviewed(self.root, "tools/do.py", shown)

    def test_broken_twins(self):
        self.assertEqual(guides.broken(self.root, GUIDE, TEXT), [])
        for old, new, words in (("build --fast", "build --fastest", ":3: tools/do.py has no --fastest"), ("`python3 tools/do.py build", "`python3 tools/gone.py build", ":3: no such file: tools/gone.py"),
                                ("do.py build --fast", "do.py bake --fast", ":3: tools/do.py has no action bake"),
                                ("  --slow", "  --slower", ":6: tools/do.py has no --slower"), ("needs.txt", "gone.txt", ":8: no such file: tools/gone.txt"),
                                ("other.md#second", "other.md#third", ":11: no such heading: other.md#third-part"),
                                ("(other.md", "(gone.md", ":11: leads nowhere: gone.md#second-part"),
                                ("(other.md", "(../../other.md", ":11: leads nowhere")):
            with self.subTest(words=words):
                self.assertIn(GUIDE + words, "\n".join(guides.broken(self.root, GUIDE, TEXT.replace(old, new, 1))))

    def test_forms(self):
        (self.root / "families/x/source").mkdir(parents=True)
        self.write("families/x/source/make.py", '"--all"')
        self.write("tools/page.mjs", "'--wide'")
        self.write("tools/run.sh", "")
        for good in ("python -I tools/do.py build", "command -p python3 -I tools/do.py check", "X=1 python3 tools/do.py check | head -n 3",
                     "cd a && python3 tools/do.py check", "node --test tools/page.mjs", "bash tools/run.sh", "uv run -q python tools/do.py build --fast=1",
                     "$HOME/.local/bin/uv run python tools/do.py check", 'python3 "$scratch/copy/tools/do.py" check', "python3 -m http.server",
                     "git push", "bosun run -- python tools/do.py check", "python3 families/<slug>/source/make.py --all", "python3 tools/do.py check > out.txt 2>&1", "Get-Content a.txt"):
            with self.subTest(good=good):
                self.assertEqual(guides.judge(self.root, GUIDE, good), [])
        self.assertEqual(guides.judge(self.root, "families/x/source/README.md", "python3 source/make.py --all"), [])
        for bad in ("bosun run -- python tools/gone.py", "bosun frob", "node tools/gone.mjs", "node tools/page.mjs --narrow", "bash tools/gone.sh", "uv frob", "frob it", "python3 tools/do.py 'a",
                    "cd a && python3 tools/gone.py", "python3 -m unittest tests.test_gone", "python3 families/<slug>/source/gone.py",
                    "uv run --with-requirements tools/gone.txt python tools/do.py check"):
            with self.subTest(bad=bad):
                self.assertEqual(len(guides.judge(self.root, GUIDE, bad)), 1)
        whole = "```sh\nrun() {\n  python3 tools/do.py \"$@\"\n}\nrun check --slow\nrun check --slower\n```\n"
        self.assertEqual(guides.broken(self.root, GUIDE, whole), [f"{GUIDE}:6: tools/do.py has no --slower"])

    def test_nothing_is_run(self):
        self.write("tools/do.py", "raise SystemExit(open('ran', 'w').write('x'))")
        guides.broken(self.root, GUIDE, TEXT + "\n```sh\npython3 tools/do.py check; $(touch ran)\n```\n")
        self.assertFalse((self.root / "ran").exists())

    def test_links_to_other_sites(self):
        self.assertEqual(guides.outward(self.root, lambda _: None), ([], []))
        self.assertEqual(guides.outward(self.root, lambda _: (True, "status 404")), ([f"{GUIDE}:12: https://example.org/page: status 404"], []))
        for answer, code in ((None, 0), ((True, "status 410"), 1), ((False, "timeout"), 2)):
            with patch.object(guides, "ROOT", self.root), patch.object(guides, "check", return_value=[]), patch.object(guides, "ask", return_value=answer), redirect_stdout(io.StringIO()), \
                    redirect_stderr(io.StringIO()):
                self.assertEqual(guides.main(["links"]), code)

    def test_asking(self):
        for address in ("http://example.org/", "https://127.0.0.1/", "https://10.0.0.1/", "https://[::1]/", "https://169.254.169.254/", "https://u:p@example.org/",
                        "https://1.1.1.1:8443/", "file:///etc/passwd"):
            with self.subTest(address=address):
                self.assertTrue(guides.ask(address)[0])
        with self.assertRaisesRegex(ValueError, "private"):
            guides.Same().redirect_request(None, None, 302, "", {}, "https://127.0.0.1/")
        for code, dead in ((404, True), (410, True), (403, False), (500, False)):
            with patch.object(guides, "public"), patch.object(guides, "build_opener") as opener:
                opener.return_value.open.side_effect = HTTPError("x", code, "", {}, None)
                self.assertEqual(guides.ask("https://example.org/"), (dead, f"status {code}"))
        with patch.object(guides, "public"), patch.object(guides, "build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError()
            self.assertEqual(guides.ask("https://example.org/"), (False, "TimeoutError"))

    def test_which_files_are_guides(self):
        for name in ("docs/reviews/a.md", "docs/phase-runs/a.md", "docs/a-prompt.md", "AGENTS.md", "CHANGELOG.md", "families/x/source/base/README.md", "docs/kit.md"):
            self.write(name, "# A\n")
        self.write(".conclave/kits.json", '{"files": {"docs/kit.md": {}}}')
        self.write("families/x/source/README.md", "# A\n")
        self.save()
        self.assertEqual(guides.found(self.root), [GUIDE.replace("use", "other"), GUIDE, "families/x/source/README.md"])
        self.assertIn("names no sources", guides.stale(self.root, "families")[0])


if __name__ == "__main__":
    unittest.main()
