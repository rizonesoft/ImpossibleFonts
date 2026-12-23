"""Exercise site publication on real files, with changes confined to a scratch checkout."""
import contextlib
import fcntl
import importlib.util
import io
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = json.loads((ROOT / "pack/families.json").read_text())["families"]
CHECKER = ".codex/skills/font-family-builder/scripts/check_site.py"


class Publication(unittest.TestCase):
    def test_mobile_specimen_links_fit(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as api:
            browser = api.chromium.launch()
            try:
                page = browser.new_page(viewport={"width": 360, "height": 800}, java_script_enabled=False,
                                        offline=True, service_workers="block")
                page.route("**/*", lambda route: route.abort())
                for f in FAMILIES:
                    slug = f["slug"]
                    with self.subTest(slug=slug):
                        page.set_content((ROOT / "families" / slug / "specimen/index.html").read_text())
                        self.assertEqual(page.locator("nav a").evaluate_all("""links => links.filter(
                            a => a.scrollWidth > a.offsetWidth + 1).map(a => a.innerText)"""), [])
                        if slug == "argon-rounded":
                            self.assertLessEqual(page.locator(".glyphs").evaluate("e => e.scrollWidth - e.clientWidth"), 1)
            finally:
                browser.close()

    def test_navigation_and_version_labels(self):
        index = (ROOT / "site/index.html").read_text()
        for f in FAMILIES:
            slug = f["slug"]
            with self.subTest(slug=slug):
                page = (ROOT / "site" / slug / "index.html").read_text()
                self.assertEqual(page.count("All Impossible OS fonts"), 1)
                self.assertIn('href="../"', page.split("<body>")[1].split("</div>")[0])
                card = index.split(f'id="{slug}"')[1].split("</article>")[0]
                self.assertIn(f'Version {f["version"]}</span>', card)
        self.assertNotIn(".zip", index)

    def test_publication_checks_precede_upload_and_tests(self):
        for name, step in (("pages", "actions/upload-pages-artifact"), ("pack", "python3 tools/pack.py check")):
            workflow = (ROOT / f".github/workflows/{name}.yml").read_text()
            job = "publish" if name == "pages" else "check"
            steps = yaml.safe_load(workflow)["jobs"][job]["steps"]
            command = {"run": "python3 tools/site.py check"}
            self.assertIn(command, steps)
            index = steps.index(command)
            actions = [s.get("uses", "").split("@")[0] or s.get("run") for s in steps]
            self.assertLess(actions.index("actions/checkout"), index)
            install = {"run": "npm ci --prefix tools/site --ignore-scripts --no-audit --no-fund"}
            audit = {"run": "node tools/site/audit.mjs site"}
            self.assertLess(actions.index("actions/setup-node"), steps.index(install))
            self.assertLess(steps.index(install), steps.index(audit))
            self.assertLess(index, steps.index(audit))
            self.assertLess(steps.index(audit), actions.index(step))

    def test_metadata_and_roadmap(self):
        import html5lib
        base = "https://fonts.impossibleos.co/"
        self.assertTrue((ROOT / "site/assets/social-preview.png").is_file())
        for slug in [""] + [f["slug"] for f in FAMILIES]:
            text = (ROOT / "site" / slug / "index.html").read_text()
            head = html5lib.parse(text, namespaceHTMLElements=False).find("head")
            with self.subTest(slug=slug):
                self.assertEqual(len(head.findall("title")), 1)
                self.assertTrue(head.findtext("title").strip())
                desc = head.findall("meta[@name='description']")
                self.assertEqual(len(desc), 1)
                self.assertTrue(desc[0].get("content", "").strip())
                self.assertEqual([e.get("href") for e in head.findall("link[@rel='canonical']")],
                                 [base + (slug + "/" if slug else "")])
                self.assertEqual([e.get("content") for e in head.findall("meta[@property='og:image']")],
                                 [base + "assets/social-preview.png"])
        index = (ROOT / "site/index.html").read_text()
        self.assertNotRegex(index.lower(), 'open points|#open|id="open"|waiting on a decision')
        self.assertIn('href="https://github.com/rizonesoft/ImpossibleFonts/blob/main/todo/implementation-plan.md"', index)

    def test_offline_canonical_only(self):
        import runpy
        checker = runpy.run_path(str(ROOT / CHECKER))
        tool = runpy.run_path(str(ROOT / "tools/site.py"))
        page = ROOT / "site/argon/index.html"
        tag = '<link rel="canonical" href="https://fonts.impossibleos.co/argon/">'
        tool["check_links"](page, tag.encode(), {page}, checker)
        for bad in (tag.replace("canonical", "stylesheet canonical"), tag.replace("argon", "cerium"),
                    tag.replace("link", "link rel='preload'"), tag.replace("link", "img").replace("href", "src")):
            with self.assertRaises(ValueError):
                tool["check_links"](page, bad.encode(), {page}, checker)

    def test_code_example_is_not_a_resource(self):
        spec = importlib.util.spec_from_file_location("publish_site", ROOT / "tools/site.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        page = ROOT / "site/rhodium-web/index.html"
        tool.check_links(page, page.read_bytes(), set((ROOT / "site").rglob("*")),
                         tool.runpy.run_path(str(ROOT / CHECKER)))

    def test_symbol_only_woff2(self):
        spec = importlib.util.spec_from_file_location("publish_site", ROOT / "tools/site.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        path = ROOT / "families/molybdenum/fonts/woff2/Molybdenum-Regular.woff2"
        self.assertEqual(tool.webfont(path, path.read_bytes()), path.read_bytes())

    def test_asset_inventory(self):
        assets = ROOT / "site/assets/fonts"
        names = {f["name"].replace(" ", "") + "-Regular.woff2" for f in FAMILIES}
        names.update(["SeleniumUI-Semibold.woff2", "Indium-SemiBold.woff2", "IndiumDisplay-SemiBold.woff2",
                      "TungstenDings2-Regular.woff2", "TungstenDings3-Regular.woff2"])
        self.assertEqual(names, {p.name for p in assets.glob("*.woff2")})
        # Independent of the site recipe. The inventory in docs/site.md names the exceptions.
        exceptions = {
            "argon-narrow": ["COPYING", "License.txt"],
            "iodine": ["LICENSE.txt"],
            **{slug: ["LICENSE"] for slug in ("vanadium", "thallium", "lutetium-mono")},
            **{slug: ["GUST-FONT-LICENSE.txt", "lppl.txt"] for slug in ("boron", "cerium", "cesium", "platinum")},
        }
        licences = {}
        for f in FAMILIES:
            slug = f["slug"]
            for filename in exceptions.get(slug, ["OFL.txt"]):
                source = (ROOT / "families" / slug / filename).read_bytes()
                self.assertEqual((ROOT / "site" / slug / filename).read_bytes(), source)
                licences[f["name"].replace(" ", "") + "-" + filename] = source
        self.assertEqual(len(licences), 40)
        self.assertEqual({p.name: p.read_bytes() for p in (assets / "licences").iterdir()}, licences)
        for name, source in {
            "Bismuth": "bismuth/fonts/woff2/Bismuth8x12-Regular.woff2",
            "Francium": "francium/fonts/woff2/Francium-Book.woff2",
            "Silicon": "silicon/fonts/woff2/SiliconText-Regular.woff2",
            "Neodymium": "neodymium/specimen/f/NeodymiumSC.woff2",
        }.items():
            self.assertEqual((assets / (name+"-Regular.woff2")).read_bytes(),
                             (ROOT / "families" / source).read_bytes())
        with TTFont(assets / "Neon-Regular.woff2") as font:
            self.assertEqual(set(font.getBestCmap()), set(map(ord, " \u200d❤🌍🍕🎉🐱👍😀🚀")))
            self.assertIn("COLR", font)
            self.assertLess((assets / "Neon-Regular.woff2").stat().st_size, 20000)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def fixture(self):
        spec = importlib.util.spec_from_file_location("publish_site", ROOT / "tools/site.py")
        self.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.tool)
        self.tool.ROOT = self.root
        self.family = self.root / "families/argon"
        self.web = self.root / "site/argon"
        self.font = self.web / "f/Argon-VF.woff2"
        self.local = self.family / "specimen/f/Argon-VF.woff2"
        self.assets = self.root / "site/assets/fonts"
        self.index = self.root / "site/index.html"
        for path in (CHECKER, "tools/site.py", "tools/facts.py", "tools/rebuild.py", "tools/web.py", "tools/showcase.py",
                     "tools/site/showcase.js", "tools/site/showcase.css", "site/family.json",
                     "families/argon/fonts/ttf/Argon-Regular.ttf"):
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.root / path)
        # The only family of this small site stands for Selenium UI, in which the bar is set, in this process and in a child.
        child = self.root / "tools/site.py"
        for face in ("Regular", "Semibold"):
            name = f"assets/fonts/SeleniumUI-{face}.woff2"
            self.assertIn(name, self.tool.FACES)
            self.tool.FACES = self.tool.FACES.replace(name, "assets/fonts/Argon-Regular.woff2")
            child.write_text(child.read_text().replace(name, "assets/fonts/Argon-Regular.woff2"))
        (self.root / "pack").mkdir()
        self.catalogue = self.root / "pack/families.json"
        self.catalogue.write_text(json.dumps({"families": [FAMILIES[0]]}))
        (self.root / "pack/site.json").write_text(json.dumps({"argon": ["f/Argon-VF.woff2", "f/Argon-Italic-VF.woff2"]}))
        shutil.copytree(ROOT / "families/argon/specimen", self.family / "specimen")
        shutil.copytree(ROOT / "families/argon/fonts/woff2", self.family / "fonts/woff2")
        shutil.copyfile(ROOT / "families/argon/OFL.txt", self.family / "OFL.txt")
        (self.root / "system").mkdir()
        (self.root / "system/manifest.json").write_text('{"fonts": [{"slug": "argon"}, {"slug": "argon"}], "substitutes": {"Arial": "Argon"}}')
        table = json.loads((ROOT / "site/elements.json").read_text())
        (self.root / "site/elements.json").write_text(json.dumps(dict(table, families={"argon": table["families"]["argon"]})))
        part = "<!-- facts:{} --><!-- /facts -->".format
        (self.root / "README.md").write_text(" ".join(map(part, ("families", "files", "matches", "family-markdown"))))
        version = FAMILIES[0]["version"]
        self.index.write_text("""<style>@font-face{font-family:'Argon';src:url(assets/fonts/Argon-Regular.woff2)}</style>
<h3 class="group">Sans</h3><article class="card sans" id="argon"><!-- facts:card argon --><!-- /facts --><a href="argon/">Argon</a> <span class="file">Version 1.100</span></article>
&lt;!-- Argon (1.100): sample --&gt;""".replace("1.100", version) + " ".join(map(part, (
            "families-in-words", "matches", "family-html", "family-footer", "iodine-link", "table",
            "glyphs families/argon/fonts/ttf/Argon-Regular.ttf"))))
        self.run_site("build")

    def run_site(self, action, error=None):
        log = io.StringIO()
        with contextlib.redirect_stderr(log), contextlib.redirect_stdout(log):
            code = self.tool.main([action])
        self.assertEqual(code, int(error is not None), log.getvalue())
        if error:
            self.assertIn(str(error), log.getvalue())

    def test_propagation_and_repeat(self):
        self.fixture()
        before = self.index.read_bytes()
        face = self.family / "fonts/woff2"
        static = face / "Argon-Regular.woff2"
        variable = face / "Argon[wght].woff2"
        shutil.copyfile(face / "Argon-Italic.woff2", static)
        self.run_site("check", "Argon-Regular.woff2")
        self.run_site("build")
        self.assertEqual(static.read_bytes(), (self.assets / static.name).read_bytes())
        shutil.copyfile(face / "Argon-Italic[wght].woff2", variable)
        self.run_site("check", "Argon-VF.woff2")
        self.run_site("build")
        for p in [self.local, self.font]:
            self.assertEqual(p.read_bytes(), variable.read_bytes())
            p.write_bytes(b"stale")
            self.run_site("check", str(p.relative_to(self.root)))
            self.assertEqual(p.read_bytes(), b"stale")
            self.run_site("build")
        (self.family / "OFL.txt").write_bytes(b"updated")
        self.font.unlink()
        self.run_site("check", "Argon-VF.woff2")
        self.run_site("build")
        for p in [self.web / "OFL.txt", self.assets / "licences/Argon-OFL.txt"]:
            self.assertEqual(p.read_bytes(), b"updated")
        self.assertEqual(self.index.read_bytes(), before)
        def times():
            return {p: p.stat().st_mtime_ns for p in self.root.rglob("*")}
        previous = times()
        self.run_site("build")
        self.run_site("check")
        self.assertEqual(previous, times())

    def test_cli_stale_site_only(self):
        self.fixture()
        self.font.write_bytes(b"bad")
        for action, code in [("check", 1), ("build", 0), ("check", 0)]:
            result = subprocess.run([sys.executable, "tools/site.py", action], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn("site/argon/f/Argon-VF.woff2", result.stderr)

    def test_retry(self):
        self.fixture()
        old = self.font.read_bytes()
        shutil.copyfile(self.family / "fonts/woff2/Argon-Italic[wght].woff2", self.family / "fonts/woff2/Argon[wght].woff2")
        orphan = self.font.parent / ".site-orphan.tmp"
        orphan.write_bytes(b"interrupted")
        self.run_site("check", ".site-orphan.tmp")
        real = os.replace
        def fail(src, dest):
            if Path(dest) == self.font:
                self.assertEqual(Path(src).parent, self.font.parent)  # Beside its place, so the move cannot be a copy.
                raise OSError("out of space")
            real(src, dest)
        with patch.object(os, "replace", fail):
            self.run_site("build", "site/argon/f/Argon-VF.woff2")
        self.assertEqual(self.font.read_bytes(), old)
        self.assertEqual(list(self.root.rglob(".site-*")), [])
        real_read = Path.read_bytes
        with patch.object(Path, "read_bytes", lambda path: real_read(path)[:-1] if path.name.startswith(".site-") else real_read(path)):
            self.run_site("build", "does not read back")
        self.assertEqual(self.font.read_bytes(), old)
        self.assertEqual(list(self.root.rglob(".site-*")), [])
        self.run_site("build")
        self.assertNotEqual(self.font.read_bytes(), old)
        self.run_site("check")

    def test_every_style_has_its_place(self):
        """Each web font of the family is on the site once, and a missing, changed or extra copy is refused."""
        self.fixture()
        faces = {p.name: p.read_bytes() for p in (self.family / "fonts/woff2").iterdir()}
        copies = self.root / "site/type/argon"
        there = [p.read_bytes() for p in [*(self.web / "f").glob("*.woff2"), *copies.iterdir()]]
        self.assertEqual([there.count(data) for data in faces.values()], [1] * len(faces))
        for path in (copies / "Argon-Bold.woff2", self.root / "site/assets/tiles/argon.woff2", self.web / "index.html",
                     self.root / "site/assets/showcase.js"):
            right = path.read_bytes()
            for wrong in (right + b" ", None):
                with self.subTest(path=path.name, wrong=wrong is not None):
                    path.unlink() if wrong is None else path.write_bytes(wrong)
                    self.run_site("check", path)
                    self.run_site("build")
                    self.assertEqual(path.read_bytes(), right)
        for extra in (copies / "Argon-Fat.woff2", self.root / "site/type/old/Old.woff2", self.root / "site/assets/tiles/old.woff2"):
            extra.parent.mkdir(exist_ok=True)
            extra.write_bytes(faces["Argon-Bold.woff2"])
            self.run_site("check", "site/type/old" if extra.parent.name == "old" else extra.name)
            extra.unlink()
            if extra.parent.name == "old":
                extra.parent.rmdir()
        self.run_site("check")

    def test_a_folder_without_the_right_to_write(self):
        self.fixture()
        copies = self.root / "site/type/argon"
        (copies / "Argon-Bold.woff2").unlink()
        copies.chmod(0o555)
        self.addCleanup(copies.chmod, 0o755)
        if os.access(copies, os.W_OK):
            self.skipTest("this user may write everywhere")
        self.run_site("build", "site/type/argon/Argon-Bold.woff2")
        self.assertFalse((copies / "Argon-Bold.woff2").exists())
        copies.chmod(0o755)
        self.run_site("build")
        self.run_site("check")

    def test_refusals(self):
        self.fixture()
        old = self.font.read_bytes()
        for make in [lambda p: p.symlink_to(self.root), os.mkfifo, lambda p: p.touch()]:
            p = self.web / "unexpected"
            make(p)
            self.run_site("build", "unexpected")
            p.unlink()
        link = self.index.parent / "unmanaged"
        link.symlink_to(self.root)
        self.run_site("check", "unmanaged")
        link.unlink()
        fd = os.open(self.root, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.run_site("build", str(self.root))
        finally:
            os.close(fd)
        for families in [[dict(FAMILIES[0], slug="../argon")], [FAMILIES[0]] * 2]:
            self.catalogue.write_text(json.dumps({"families": families}))
            self.run_site("build", "families.json")
        self.assertEqual(self.font.read_bytes(), old)

    def test_index_and_resources(self):
        self.fixture()
        text = self.index.read_text()
        for invalid in [text.replace(FAMILIES[0]["version"], "1.999"),
                        text.replace("Argon (" + FAMILIES[0]["version"] + ")", "Argon (1.000)"),
                        text + "Argon-1.000.zip", text + '<img src="%2e%2e/pack/site.json">']:
            self.index.write_text(invalid)
            self.run_site("build", "site/index.html")
            self.assertEqual(self.index.read_text(), invalid)

    def test_incomplete_map(self):
        self.fixture()
        mapping = self.root / "pack/site.json"
        mapping.write_text('{"argon":["f/Argon-Italic-VF.woff2"]}')
        self.run_site("check", "Argon-VF.woff2")

    def test_invalid_markup(self):
        self.fixture()
        source = self.family / "specimen/index.html"
        before = source.read_bytes()
        previous = (self.web / "index.html").read_bytes()
        for bad in (before + b"\xff", before.replace(b"<body>", b"<!-- <body> -->"),
                    before.replace(b"<body>", b"<body><body>")):
            with self.subTest(sample=bad[-8:]):
                source.write_bytes(bad)
                self.run_site("build", "index.html")
                self.assertEqual((self.web / "index.html").read_bytes(), previous)

    def test_interrupted_publication(self):
        self.fixture()
        old = self.font.read_bytes()
        shutil.copyfile(self.family / "fonts/woff2/Argon-Italic[wght].woff2", self.family / "fonts/woff2/Argon[wght].woff2")
        local_before = self.local.read_bytes()
        # Stop after staging, before the first replacement. No process is launched by the builder.
        child = """import os, runpy
def stop(src, dest):
    os._exit(73 if str(dest).endswith("families/argon/specimen/f/Argon-VF.woff2") else 74)
os.replace = stop
runpy.run_path('tools/site.py', run_name='__main__')
"""
        result = subprocess.run([sys.executable, "-c", child, "build"], cwd=self.root)
        self.assertEqual(result.returncode, 73)
        self.assertEqual(local_before, self.local.read_bytes())
        abandoned, = self.root.rglob(".site-*")
        self.run_site("check", "a build stopped here")
        self.assertEqual(old, self.font.read_bytes())
        self.run_site("build")
        self.run_site("check")
        self.assertNotEqual(local_before, self.local.read_bytes())
        self.assertFalse(abandoned.exists())
        self.assertNotEqual(old, self.font.read_bytes())

    def test_each_generated_part_and_a_stop_between_the_pages(self):
        self.fixture()
        pages = [self.root / "README.md", self.index]
        right = [p.read_bytes() for p in pages]
        seen = set()
        for path, whole in zip(pages, right):
            text = whole.decode()
            for mark in re.finditer(r"<!-- facts:([^>]+) -->(.*?)(?=<!-- /facts -->)", text):
                if mark[1] in seen:
                    continue
                seen.add(mark[1])
                with self.subTest(page=path.name, part=mark[1]):
                    path.write_text(text[:mark.start(2)] + "stale" + text[mark.end(2):])
                    self.run_site("check", path.name)
            path.write_text(text)
        for path in pages:
            path.write_text(re.sub(r"(<!-- facts:[^>]+ -->).*?(?=<!-- /facts -->)", r"\1stale", path.read_text()))
        self.run_site("build")
        self.assertEqual([p.read_bytes() for p in pages], right)
        stale = [data.replace(b"<!-- facts:matches -->1", b"<!-- facts:matches -->99") for data in right]
        real = os.replace
        for label in ("full disk", "stop"):
            with self.subTest(label):
                for path, data in zip(pages, stale):
                    path.write_bytes(data)
                if label == "stop":
                    # The process ends after the first of the two pages.
                    child = """import os, runpy
real, done = os.replace, []
def stop(src, dest):
    if done:
        os._exit(73)
    done.append(real(src, dest))
os.replace = stop
runpy.run_path('tools/site.py', run_name='__main__')
"""
                    result = subprocess.run([sys.executable, "-c", child, "build"], cwd=self.root)
                    self.assertEqual(result.returncode, 73)
                else:
                    done = []

                    def full(src, dest):
                        if done:
                            raise OSError("No space left on device")
                        done.append(real(src, dest))

                    with patch.object(os, "replace", full):
                        self.run_site("build", "No space left")
                now = [p.read_bytes() for p in pages]
                self.assertEqual(sum(a == b for a, b in zip(now, right)), 1)
                self.assertEqual(sum(a == b for a, b in zip(now, stale)), 1)
                self.run_site("build")
                self.assertEqual([p.read_bytes() for p in pages], right)

    def test_existing_path_parameters(self):
        self.fixture()
        name = "image;v2.svg"
        (self.index.parent / name).write_text("<svg/>")
        self.index.write_text(self.index.read_text() + f'<img src="{name}?size=2#view">')
        self.run_site("build")
        self.run_site("check")

    def test_complete_visible_label(self):
        self.fixture()
        version = FAMILIES[0]["version"]
        text = self.index.read_text()
        for attr in ["hidden", "inert", 'style="display:none"', 'class="invisible"']:
            with self.subTest(attr=attr):
                value = version[:-1] + f"<b {attr}>" + version[-1] + "</b>"
                self.index.write_text('<style>.invisible{visibility:hidden}</style>' +
                                      text.replace("Version " + version, "Version " + value))
                self.run_site("check", "site/index.html")

    def test_formatted_version_labels(self):
        self.fixture()
        text = self.index.read_text()
        version = FAMILIES[0]["version"]
        for markup in ["<strong>" + version + "</strong>", version + "<!-- release -->",
                       version[:2] + "<em>" + version[2:] + "</em>",
                       version[:2] + "<b hidden>9</b>" + version[2:],
                       version[:2] + '<b style="display:none">9</b>' + version[2:],
                       version + '<b class="invisible">9</b>']:
            with self.subTest(markup=markup):
                self.index.write_text('<style>.invisible{visibility:hidden}</style>' +
                                      text.replace("Version " + version, "Version " + markup))
                self.run_site("check")

    def test_single_resource_with_commas(self):
        self.fixture()
        text = self.index.read_text()
        name = "index.html, second.svg"
        second = self.index.parent / "second.svg"
        second.write_text("<svg/>")
        for ref in [f'<style>body{{background:image-set("{name}" 1x)}}</style>',
                    f'<img src="{name}">', f'<style>body{{background:url("{name}")}}</style>']:
            with self.subTest(ref=ref):
                self.index.write_text(text + ref)
                self.run_site("check", "site/index.html")
        second.unlink()
        (self.index.parent / name).write_text("<svg/>")
        self.run_site("check")

    def test_rendered_labels(self):
        self.fixture()
        text = self.index.read_text()
        version = FAMILIES[0]["version"]
        for style in ["@media screen{.gone{display:none}}", "@media (min-width:900px){.gone{visibility:hidden}}"]:
            with self.subTest(style=style):
                label = version[:-1] + '<b class="gone">' + version[-1] + "</b>"
                self.index.write_text(f"<style>{style}</style>" + text.replace("Version " + version, "Version " + label))
                self.run_site("check", "site/index.html")
        with self.subTest(inert=True):
            self.index.write_text(text.replace("</span>", "<b inert>9</b></span>"))
            self.run_site("check", "site/index.html")
        with self.subTest(popover=True):
            self.index.write_text("<style>button:popover-open{display:block}</style>" + text)
            self.run_site("check")

    def test_responsive_unicode_path(self):
        self.fixture()
        name = "index.html\u00a0copy.svg"
        self.index.write_text(self.index.read_text() + f'<img srcset="{name} 1x, index.html 2x">')
        self.run_site("check", "site/index.html")
        (self.index.parent / name).write_text("<svg/>")
        self.run_site("check")

    def test_publication_references(self):
        self.fixture()
        text = self.index.read_text()
        for value in ['<style>body{background:image-set("../missing.png" 1x)}</style>',
                      '<style>body{background:-webkit-image-set("index.html" 1x, "missing.png" 2x)}</style>',
                      '<img src="index.html;bad">', '<img src="index.html;bad?cache=1#p">']:
            with self.subTest(value=value):
                self.index.write_text(text + value)
                self.run_site("check", "site/index.html")
        for suffix in ["<strong>9</strong>", "<b></b>9"]:
            with self.subTest(suffix=suffix):
                self.index.write_text(text.replace("</span>", suffix + "</span>"))
                self.run_site("check", "site/index.html")

    def test_browser_paths(self):
        self.fixture()
        text = self.index.read_text()
        for resource in ['<img src="index.html" srcset="../pack/site.json 2x">',
                         '<img src=%2e%2e/pack/site.json>', '<pre><img src="../pack/site.json"></pre>',
                         '<img src="../site/index.html">', '<img src="&#46;./pack/site.json">',
                         '<base href="../">', '<style>div{background:url(../site/index.html)}</style>']:
            with self.subTest(resource=resource):
                self.index.write_text(text + resource)
                self.run_site("check", "site/index.html")

    def test_wrong_context(self):
        self.fixture()
        page = self.family / "specimen/index.html"
        page.write_text('<template><body></template><p>sample')
        self.run_site("build", "index.html")
        page.write_bytes((ROOT / "families/argon/specimen/index.html").read_bytes())
        text = self.index.read_text()
        label = text.split('<span class="file">')[1].split('</span>')[0]
        self.index.write_text(text.replace(f'<span class="file">{label}</span>',
                                          f'<!--<span class="file">{label}</span>-->'
                                          '<span class="file current">Version 1.099</span>'))
        self.run_site("check", "site/index.html")

    def test_damaged_table(self):
        self.fixture()
        source = self.family / "specimen/f/Arimo-VF.woff2"
        from fontTools.ttLib.tables.DefaultTable import DefaultTable
        with TTFont(source) as font:
            raw = font.getTableData("OS/2")
            font["OS/2"] = DefaultTable("OS/2")
            font["OS/2"].data = raw[:10]
            font.save(source)
        shutil.copyfile(source, self.web / "f" / source.name)
        self.run_site("check", source.name)

    def test_directories_and_catalogue(self):
        self.fixture()
        extra = self.web / "unexpected"
        extra.mkdir()
        for action in ("check", "build"):
            with self.subTest(action=action):
                self.run_site(action, "unexpected")
        extra.rmdir()
        for f in [{}, {"slug": None}, {"slug": "argon"}]:
            with self.subTest(record=f):
                self.catalogue.write_text(json.dumps({"families": [f]}))
                self.run_site("check", "pack/families.json")

    def test_release_fixture(self):
        with patch.dict(FAMILIES[0], version="1.901"):
            self.fixture()
        self.assertIn("Version 1.901", self.index.read_text())

    def test_matching_broken_inputs(self):
        self.fixture()
        for name in ["Arimo-VF.woff2", "Argon-VF.woff2"]:
            paths = [self.family / "specimen/f" / name, self.web / "f" / name]
            if name.startswith("Argon"):
                paths.append(self.family / "fonts/woff2/Argon[wght].woff2")
            data = paths[0].read_bytes()
            for p in paths:
                p.write_bytes(data[:-32])
            for action in ("check", "build"):
                self.run_site(action, ".woff2")
            for p in paths:
                self.assertEqual(p.read_bytes(), data[:-32])
                p.write_bytes(data)
