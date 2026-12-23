"""The periodic table, the family view and the sample document, compared with the fonts and driven in three browsers."""
import base64
import functools
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fontTools import unicodedata
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import facts  # noqa: E402
import showcase  # noqa: E402

FAMILIES = {f["slug"]: f for f in json.loads((ROOT / "pack/families.json").read_text())["families"]}
SUBSTITUTES = json.loads((ROOT / "system/manifest.json").read_text())["substitutes"]
BROWSERS = ("chromium", "firefox", "webkit")
# Typed from the periodic table of IUPAC, row by row. A dot is an empty place.
IUPAC = """
H . . . . . . . . . . . . . . . . He
Li Be . . . . . . . . . . B C N O F Ne
Na Mg . . . . . . . . . . Al Si P S Cl Ar
K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr
Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe
Cs Ba . Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn
Fr Ra . Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og
. . La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu .
. . Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr .
"""


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Elements(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in (showcase.ELEMENTS, "pack/families.json", "system/manifest.json"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        for slug in FAMILIES:
            (self.root / "families" / slug / "fonts").mkdir(parents=True)
            shutil.copytree(ROOT / "families" / slug / "fonts/woff2", self.root / "families" / slug / "fonts/woff2",
                            copy_function=lambda src, dest: Path(dest).touch())
        self.data = json.loads((ROOT / showcase.ELEMENTS).read_text())

    def test_each_element_stands_in_its_place(self):
        found = {(one["row"], one["column"]): one["symbol"] for one in self.data["elements"]}
        typed = {(row, column): symbol for row, line in enumerate(IUPAC.split("\n")[1:-1], 1)
                 for column, symbol in enumerate(line.split(), 1) if symbol != "."}
        self.assertEqual(len(typed), 118)
        self.assertEqual(found, typed)
        # In the order of their numbers the elements read as the rows do, with the two series in their gaps.
        rows = [[s for s in line.split() if s != "."] for line in IUPAC.split("\n")[1:-1]]
        order = sum(rows[:5], []) + rows[5][:2] + rows[7] + rows[5][2:] + rows[6][:2] + rows[8] + rows[6][2:]
        self.assertEqual([one["symbol"] for one in self.data["elements"]], order)
        # The name of a family is the name of its element, as Impossible OS spells it.
        names = {one["number"]: one["name"] for one in self.data["elements"]}
        spelled = {"Caesium": "Cesium"}
        for slug, one in self.data["families"].items():
            name = names[one["element"]]
            self.assertEqual(FAMILIES[slug]["name"].split()[0], spelled.get(name, name))

    def test_faults(self):
        showcase.elements(self.root)

        def edit(change):
            data = json.loads(json.dumps(self.data))
            change(data)
            (self.root / showcase.ELEMENTS).write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, showcase.ELEMENTS):
                showcase.elements(self.root)

        for label, change in {
            "missing element": lambda d: d["elements"].pop(17),
            "two in one place": lambda d: d["elements"][17].update(row=1, column=1),
            "outside": lambda d: d["elements"][17].update(row=1, column=9),
            "symbol twice": lambda d: d["elements"][17].update(symbol="H"),
            "markup": lambda d: d["elements"][17].update(symbol="<b>"),
            "no element": lambda d: d["families"]["argon"].update(element=119),
            "unknown group": lambda d: d["families"]["argon"].update(group="weather"),
            "no such style": lambda d: d["families"]["argon"].update(sample="Argon-Fat"),
            "missing family": lambda d: d["families"].pop("argon"),
            "extra family": lambda d: d["families"].update(newfont=d["families"]["argon"]),
        }.items():
            with self.subTest(label):
                edit(change)

    def test_each_windows_name_leads_to_a_family(self):
        text = facts.fill(ROOT, facts.INDEX, (ROOT / facts.INDEX).read_text(), facts.values(ROOT))
        self.assertEqual(text, (ROOT / facts.INDEX).read_text())
        seen = {}
        for slug in FAMILIES:
            for one in page_data(slug)["styles"]:
                for name in one.get("windows", []):
                    seen.setdefault(name, []).append((slug, one["label"]))
        for windows, ours in SUBSTITUTES.items():
            with self.subTest(windows=windows):
                self.assertTrue(any(ours == FAMILIES[slug]["name"] or ours.startswith(FAMILIES[slug]["name"] + " ") for slug in FAMILIES))
                if not ours.startswith(("Neodymium", "Bismuth")):  # A TTC and a FON have no web font of that name.
                    self.assertIn(windows, seen)


def page_text(slug):
    return (ROOT / "site" / slug / "index.html").read_text()


def page_data(slug):
    return json.loads(re.search(r'<script type="application/json">(.*?)</script>', page_text(slug))[1])


class Site(unittest.TestCase):
    def test_each_web_font_is_on_the_site(self):
        for slug in FAMILIES:
            fonts = {digest(p): p.name for p in (ROOT / "families" / slug / "fonts/woff2").iterdir()}
            page = ROOT / "site" / slug
            styles = [one for one in page_data(slug)["styles"] if "sample letters" not in one["label"]]
            with self.subTest(slug=slug):
                files = [page / one["file"].replace("%5B", "[").replace("%5D", "]") for one in styles]
                self.assertEqual(sorted(map(digest, files)), sorted(fonts))
                for one, path in zip(styles, files):
                    self.assertEqual(one["bytes"], path.stat().st_size)
                    with TTFont(path, lazy=True) as font:
                        axes = [(a.axisTag, a.minValue, a.maxValue, 400 if a.axisTag == "wght" else a.defaultValue) for a in font["fvar"].axes] if "fvar" in font else []
                    self.assertEqual([(a["tag"], a["min"], a["max"], a["value"]) for a in one.get("axes", [])], axes)

    def test_specimen_stands_unchanged_between_its_markers(self):
        for slug in FAMILIES:
            with self.subTest(slug=slug):
                text, source = page_text(slug), (ROOT / "families" / slug / "specimen/index.html").read_text()
                inside = text.split("<!-- specimen -->")[1].split("<!-- /specimen -->")[0]
                self.assertIn(inside, source)
                left = source.replace(inside, "")
                self.assertTrue(re.search(r"<body[^>]*>(</body>\s*(</html>\s*)?)?$", left), left[-200:])

    def test_scripts_have_letters_that_the_font_holds(self):
        manifest = json.loads((ROOT / "system/manifest.json").read_text())["fonts"]
        for slug in FAMILIES:
            data = page_data(slug)
            first = data["styles"][0]
            with TTFont(ROOT / "site" / slug / first["file"], lazy=True) as font:
                known = set().union(*(t.cmap.keys() for t in font["cmap"].tables))
            shown = dict(re.findall(r'data-script="(\w+)" data-sample="([^"]*)"', page_text(slug)))
            codes = {code for f in manifest if f["slug"] == slug for face in f.get("faces", []) for code in face["scripts"]}
            with self.subTest(slug=slug):
                self.assertEqual(shown.keys() - codes, set())
                self.assertEqual({ord(c) for text in shown.values() for c in text if not c.isspace()} - known, set())
                held = {unicodedata.script(chr(c)) for c in known if unicodedata.category(chr(c)) in ("Lo", "Lu", "Ll")}
                self.assertEqual({code for code in codes & held if code in showcase.WORDS and code not in shown}, set())

    def test_the_button_says_what_it_shows(self):
        for slug in FAMILIES:
            styles, text = page_data(slug)["styles"], page_text(slug)
            light = [one["bytes"] for one in styles if "heavy" not in one]
            hidden, every, count, size = re.search(r'<p( hidden)?><button[^>]*data-ifv="all">Show (all )?(\d+) styles, ([\d.]+) MB<', text).groups()
            with self.subTest(slug=slug):
                self.assertEqual((int(count), size, bool(every), bool(hidden)),
                                 (len(light), f"{sum(light) / 1e6:.1f}", len(light) == len(styles), len(light) < 2))

    def test_no_windows_font_is_shipped(self):
        for path in (ROOT / "site").rglob("*.woff2"):
            if path.name == "none.woff2":
                continue
            with TTFont(path, lazy=True) as font:
                name = str(font["name"].getDebugName(1))
                self.assertFalse(name.startswith(("Arial", "Segoe", "Times", "Calibri", "Cambria", "Consolas", "Tahoma", "Verdana")), path)


class Quiet(SimpleHTTPRequestHandler):
    delays, broken = {}, set()

    def log_message(self, *args):
        pass

    def do_GET(self):
        import time
        time.sleep(self.delays.get(self.path, 0))
        if self.path in self.broken:
            self.send_error(500)
            return
        super().do_GET()


class Browsers(unittest.TestCase):
    """Each exercise runs in each browser. A browser that is not installed fails the run."""

    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT / "site")))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        cls.base = f"http://127.0.0.1:{server.server_port}/"
        api = sync_playwright().start()
        cls.addClassCleanup(api.stop)
        cls.open = {}
        for name in BROWSERS:
            cls.open[name] = getattr(api, name).launch()
            cls.addClassCleanup(cls.open[name].close)

    def page(self, name, path, script=None, **options):
        context = self.open[name].new_context(viewport={"width": 1440, "height": 900}, **options)
        self.addCleanup(context.close)
        page = context.new_page()
        page.asked, page.faults = [], []
        page.on("request", lambda request: page.asked.append(request.url))
        page.on("pageerror", lambda error: page.faults.append(str(error)))
        if script:
            page.add_init_script(script)
        page.goto(self.base + path)
        return page

    def view(self, name, slug, script=None):
        page = self.page(name, f"{slug}/", script)
        page.part = lambda part: page.locator(f'#ifv [data-ifv="{part}"]')
        self.settled(page)
        return page

    def settled(self, page):
        page.wait_for_function("""() => /^You see /.test(document.getElementById('ifv')?.shadowRoot?.querySelector('[data-ifv=state]').textContent)""")

    # What a letter looks like when the file itself is drawn, without the page's own code.
    ALONE = """async ({url, text, axes}) => {
        const face = new FontFace('Alone', `url(${JSON.stringify(url)})`);
        await face.load();
        document.fonts.add(face);
        const draw = (family, settings) => {
            const box = document.createElement('div');
            box.style.cssText = `position:absolute;visibility:hidden;white-space:pre;font:400 64px ${family};font-synthesis:none`;
            box.style.fontVariationSettings = settings;
            box.textContent = text;
            document.body.append(box);
            const width = box.getBoundingClientRect().width;
            box.remove();
            return width;
        };
        const out = document.getElementById('ifv').shadowRoot.querySelector('[data-ifv=out]');
        const css = getComputedStyle(out), shown = draw(css.fontFamily, css.fontVariationSettings);
        const alone = draw('Alone', axes || 'normal');
        const pixels = family => {
            const canvas = Object.assign(document.createElement('canvas'), {width: 900, height: 90}), c = canvas.getContext('2d');
            c.font = `48px ${family}`;
            c.fillText(text, 4, 64);
            return canvas.toDataURL();
        };
        const same = pixels(css.fontFamily) === pixels('Alone');
        document.fonts.delete(face);
        return {shown, alone, same};
    }"""

    def test_every_style_and_axis_is_drawn_from_its_own_file(self):
        styles = axes = families = 0
        for number, slug in enumerate(FAMILIES):
            page = self.view("chromium", slug)
            data = page_data(slug)
            families += 1
            text = data["sample"][:24]
            for value, one in enumerate(data["styles"]):
                if "sample letters" in one["label"]:
                    continue
                with self.subTest(slug=slug, style=one["label"]):
                    page.part("style").select_option(str(value))
                    if one.get("heavy"):
                        self.assertIn(f"{one['bytes'] / 1e6:.1f} MB", page.part("heavy").inner_text())
                        self.assertFalse(any(one["file"].split("/")[-1] in url for url in page.asked))
                        page.part("heavy").click()
                    page.wait_for_function("label => document.getElementById('ifv').shadowRoot.querySelector('[data-ifv=state]').textContent === `You see ${label}.`",
                                           arg=one["label"])
                    found = page.evaluate(self.ALONE, {"url": one["file"], "text": text, "axes": None})
                    self.assertTrue(found["same"], found)
                    styles += "axes" not in one
                    for axis in one.get("axes", []):
                        slider = page.locator(f'#ifv [data-axis="{axis["tag"]}"]')
                        for end in ("min", "max"):
                            slider.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }", str(axis[end]))
                            others = [f'"{a["tag"]}" {a["value"] if a is not axis else axis[end]}' for a in one["axes"]]
                            found = page.evaluate(self.ALONE, {"url": one["file"], "text": text, "axes": ", ".join(others)})
                            self.assertAlmostEqual(found["shown"], found["alone"], places=1)
                            self.assertIn(f'"{axis["tag"]}" {axis[end]:g}', page.part("out").evaluate("e => getComputedStyle(e).fontVariationSettings"))
                        slider.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }", str(axis["value"]))
                        axes += 1
            self.assertEqual(page.faults, [])
            page.context.close()
        files = [p for p in (ROOT / "families").glob("*/fonts/woff2/*.woff2")]
        counted = [len(TTFont(p, lazy=True)["fvar"].axes) if "fvar" in TTFont(p, lazy=True) else 0 for p in files]
        self.assertEqual((families, styles, axes), (len(FAMILIES), counted.count(0), sum(counted)))

    def test_a_wrong_face_is_noticed(self):
        page = self.view("chromium", "argon")
        found = page.evaluate(self.ALONE, {"url": "../assets/fonts/Titanium-Regular.woff2", "text": "Handgloves", "axes": None})
        self.assertFalse(found["same"])

    def test_text_size_reset_and_missing_letters(self):
        hostile = '<img src=x onerror="window.bad=1"><b>bold</b> &amp; \u4e2d'
        for name in BROWSERS:
            with self.subTest(browser=name):
                page = self.view(name, "argon")
                before = page.locator("#ifv *").count()
                page.part("text").fill(hostile)
                self.assertEqual(page.part("out").evaluate("e => e.textContent"), hostile)
                self.assertEqual(page.locator('#ifv [data-ifv="out"] mark').all_inner_texts(), ["\u4e2d"])
                self.assertEqual(page.locator('#ifv [data-ifv="out"] :not(mark)').count(), 0)
                self.assertEqual(page.locator("#ifv *").count(), before + 1)
                self.assertIn("1 letter is not in this font", page.part("missing").inner_text())
                self.assertIsNone(page.evaluate("window.bad ?? null"))
                for size in ("9", "160"):
                    page.part("size").evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }", size)
                    self.assertEqual(page.part("out").evaluate("e => getComputedStyle(e).fontSize"), size + "px")
                page.part("text").fill("")
                self.assertEqual(page.part("out").inner_text(), page_data("argon")["sample"])
                page.part("style").select_option("3")
                page.part("reset").click()
                self.settled(page)
                self.assertEqual((page.part("size").input_value(), page.part("style").input_value()), ("32", "0"))
                self.assertEqual(page.part("out").evaluate("e => getComputedStyle(e).fontSize"), "32px")
                page.locator('#ifv [data-script="Grek"]').click()
                self.assertEqual(page.part("out").inner_text(), showcase.WORDS["Grek"])
                self.assertEqual(page.part("missing").inner_text(), "")
                self.assertEqual(page.faults, [])
                self.assertFalse([url for url in page.asked if not url.startswith((self.base, "blob:", "data:"))])

    def test_the_field_shows_signs_for_private_use(self):
        """Chromium draws such a sign in the first font alone, and an empty box when that font lacks it."""
        for name in BROWSERS:
            for slug in ("iodine", "molybdenum"):
                with self.subTest(browser=name, slug=slug):
                    page = self.view(name, slug)
                    sign = page_data(slug)["sample"][0]
                    field, ours, letters, plain = page.part("text").evaluate("""(e, sign) => {
                        const context = document.createElement('canvas').getContext('2d');
                        const wide = (family, text) => { context.font = `100px ${family}`; return context.measureText(text).width; };
                        const family = getComputedStyle(e).fontFamily;
                        return [wide(family, sign), wide("'IFV-0'", sign), wide(family, 'Settings'), wide('system-ui', 'Settings')];
                    }""", sign)
                    self.assertAlmostEqual(field, ours, places=2)
                    self.assertAlmostEqual(letters, plain, places=2)

    def test_failed_and_late_fonts(self):
        data = page_data("argon")
        paths = {n: "/" + str(Path("argon", one["file"])).replace("argon/../", "") for n, one in enumerate(data["styles"])}
        for name in BROWSERS:
            with self.subTest(browser=name):
                page = self.view(name, "argon")
                Quiet.broken.add(paths[3])
                try:
                    page.part("style").select_option("3")
                    page.part("retry").wait_for(state="visible")
                    self.assertIn("could not be loaded", page.part("state").inner_text())
                finally:
                    Quiet.broken.clear()
                page.part("retry").click()
                self.settled(page)
                self.assertIn(data["styles"][3]["label"], page.part("state").inner_text())
                Quiet.delays[paths[1]] = 1.5
                try:
                    page.part("style").select_option("1")  # This one comes late.
                    page.part("style").select_option("2")
                    self.settled(page)
                    page.wait_for_timeout(2000)
                finally:
                    Quiet.delays.clear()
                self.assertIn(data["styles"][2]["label"], page.part("state").inner_text())
                self.assertIn("IFV-2", page.part("out").evaluate("e => getComputedStyle(e).fontFamily"))

    @staticmethod
    def computer(answers):
        """A computer that has these fonts: local() gives the file, and every other name is missing."""
        return """(() => {
            const answers = %s, Real = window.FontFace;
            window.FontFace = function (family, source, more) {
                const asked = /^local\\("(.*)"\\)$/.exec(source);
                if (!asked) return new Real(family, source, more);
                const data = answers[asked[1]] ?? answers['*'];
                return new Real(family, data ? `url(data:font/woff2;base64,${data})` : 'local("Impossible Nobody of the test")', more);
            };
        })();""" % json.dumps({name: base64.b64encode(data).decode() for name, data in answers.items()})

    def test_the_font_of_this_computer(self):
        fonts = ROOT / "families"
        wide = (fonts / "vanadium/fonts/woff2/Vanadium-Regular.woff2").read_bytes()
        same = (fonts / "argon/fonts/woff2/Argon-Regular.woff2").read_bytes()
        tile = (ROOT / "site/assets/tiles/vanadium.woff2").read_bytes()
        text = "Impossible width"

        def width(data):
            with TTFont(io.BytesIO(data)) as font:
                cmap, advance = font.getBestCmap(), font["hmtx"]
                return sum(advance[cmap[ord(c)]][0] for c in text) / font["head"].unitsPerEm

        for name in BROWSERS:
            for label, answers, typed, words in (
                    ("missing", {}, text, "This computer has no font with the name Arial"),
                    ("equal", {"Arial": same}, text, "Both are equally wide"),
                    ("another", {"Arial": wide}, text, "narrower here, kerning included"),
                    ("lacks a letter", {"Arial": tile}, "Ж", "lacks a letter of this text"),
                    ("answers everything", {"*": wide}, text, "answers every font name")):
                with self.subTest(browser=name, case=label):
                    page = self.view(name, "argon", self.computer(answers))
                    page.part("text").fill(typed)
                    page.part("lay").click()
                    page.wait_for_function("() => document.getElementById('ifv').shadowRoot.querySelector('[data-ifv=difference]').textContent")
                    said = page.part("difference").inner_text()
                    self.assertIn(words, said)
                    laid = label in ("equal", "another", "lacks a letter")
                    self.assertEqual(page.part("over").is_visible(), laid)
                    self.assertEqual(page.part("lay").get_attribute("aria-pressed"), str(laid).lower())
                    if label == "another":
                        # Kerning moves the measured text a little against the plain sum of the widths.
                        shown = float(re.search(r"([\d.]+) percent", said)[1])
                        self.assertAlmostEqual(shown, (1 - width(same) / width(wide)) * 100, delta=1.5)
                        page.part("lay").click()
                        self.assertFalse(page.part("over").is_visible())
                    if label != "missing":
                        self.assertNotIn("Arial is", said)
        page = self.view("chromium", "argon", self.computer({"Arial": same}))
        page.part("style").select_option("3")  # Bold, which this computer lacks.
        self.settled(page)
        page.part("lay").click()
        page.wait_for_function("() => document.getElementById('ifv').shadowRoot.querySelector('[data-ifv=difference]').textContent")
        self.assertIn("no font with the name Arial Bold", page.part("difference").inner_text())

    def test_table_menu_and_search(self):
        for name in BROWSERS:
            with self.subTest(browser=name):
                page = self.page(name, "")
                table = page.locator(".ptable")
                self.assertEqual(table.locator(".t").count(), 33)
                self.assertEqual(table.locator(".e").count(), 118 - 33)
                self.assertEqual({a.get_attribute("href").strip("/") for a in table.locator("a").all()}, FAMILIES.keys())
                for tile in table.locator(".t").all():
                    slug = tile.get_attribute("data-family")
                    self.assertIn(f"T-{slug}", tile.locator(".s").evaluate("e => getComputedStyle(e).fontFamily"))
                page.evaluate("document.fonts.ready")
                self.assertTrue(page.evaluate("""() => ['argon', 'iodine', 'neon', 'gold'].every(s => document.fonts.check(`20px T-${s}`))"""))
                # Each tile stands in the column of its element.
                left = page.evaluate("""() => Object.fromEntries([...document.querySelectorAll('.ptable .t')].map(t =>
                    [t.dataset.family, [getComputedStyle(t).gridColumnStart, getComputedStyle(t).gridRowStart]]))""")
                places = json.loads((ROOT / showcase.ELEMENTS).read_text())
                for slug, (column, row) in left.items():
                    one = places["elements"][places["families"][slug]["element"] - 1]
                    self.assertEqual((column, row), (str(one["column"]), str(one["row"])))
                menu = table.locator("details")
                summary = menu.locator("summary")
                focused = "e => e === document.activeElement"
                summary.focus()
                page.keyboard.press("Enter")
                self.assertEqual(menu.locator("a:visible").all_inner_texts(), ["Argon", "Argon Narrow", "Argon Rounded"])
                page.keyboard.press("Escape")
                self.assertEqual(menu.locator("a:visible").count(), 0)
                self.assertTrue(summary.evaluate(focused))
                summary.click()
                page.mouse.click(5, 5)
                self.assertEqual(menu.locator("a:visible").count(), 0)
                find, clear, hits = page.locator("#find"), page.locator("#clear"), page.locator("#hits")
                for typed, slugs in (("calibri", {"carbon"}), ("SEGOE UI EMOJI", {"neon"}), ("mono", None), ("zzz <b>", set())):
                    find.fill(typed)
                    shown = {card.get_attribute("id") for card in page.locator("article.card:visible").all()}
                    if slugs is not None:
                        self.assertEqual(shown, slugs)
                    self.assertIn(str(len(shown)) if shown else "No family", hits.inner_text())
                    self.assertTrue(clear.is_visible())
                    self.assertTrue(find.evaluate(focused))
                self.assertEqual(page.locator(".group:visible").count(), 0)
                clear.click()
                self.assertEqual((page.locator("article.card:visible").count(), find.input_value()), (35, ""))
                self.assertTrue(find.evaluate(focused))
                self.assertEqual(page.faults, [])

    def test_addresses_of_the_last_release(self):
        for name in BROWSERS:
            with self.subTest(browser=name):
                page = self.page(name, "")
                for slug in FAMILIES:
                    page.locator("#find").fill("zzz")
                    page.evaluate("slug => { location.hash = slug; }", slug)
                    page.wait_for_function("""slug => {
                        const box = document.getElementById(slug).getBoundingClientRect();
                        return box.height > 0 && box.top < innerHeight && box.bottom > 0;
                    }""", arg=slug)
                    self.assertEqual(page.locator("#find").input_value(), "")
                page.go_back()
                before = page.locator("*").count()
                for bad in ("%", "%E0%A4%A", "%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E", "<script>", "nofont", "hits"):
                    page.evaluate("bad => { location.hash = bad; }", bad)
                    page.wait_for_timeout(50)
                    self.assertEqual(page.locator("*").count(), before)
                page.locator("#find").fill("argon")
                self.assertEqual(page.locator("article.card:visible").count(), 3)
                self.assertEqual(page.faults, [])
                plain = self.page(name, "", java_script_enabled=False)
                links = {a.get_attribute("href").strip("/") for a in plain.locator(".card a").all()}
                self.assertLessEqual(FAMILIES.keys(), links)
                self.assertEqual(plain.locator("article.card:visible").count(), 35)
                view = self.page(name, "argon/", java_script_enabled=False)
                view.locator("#ifv summary").click()
                self.assertEqual(view.locator("#ifv .files a:visible").count(), len(page_data("argon")["styles"]))

    def test_sample_document(self):
        wide = (ROOT / "families/vanadium/fonts/woff2/Vanadium-Regular.woff2").read_bytes()
        for name in BROWSERS:
            with self.subTest(browser=name):
                page = self.page(name, "", self.computer({"Calibri": wide, "Consolas": wide}))
                lines = page.locator(".doc-sample [data-windows]")
                family = "e => getComputedStyle(e).fontFamily"
                found = {}
                for line in lines.all():
                    windows = line.get_attribute("data-windows")
                    slug = re.search(r"T-([a-z0-9-]+)", line.evaluate(family))[1]
                    ours = SUBSTITUTES[windows]
                    self.assertTrue(ours == FAMILIES[slug]["name"] or ours.startswith(FAMILIES[slug]["name"] + " "), windows)
                    found[windows] = line.evaluate("e => e.getBoundingClientRect().height + ':' + e.firstChild.length")
                self.assertGreaterEqual(found.keys(), {"Segoe UI", "Calibri", "Consolas", "Cambria Math", "Segoe Fluent Icons"})
                button = page.locator("#windows")
                button.click()
                page.wait_for_function("() => document.getElementById('windows-state').textContent")
                self.assertEqual(button.get_attribute("aria-pressed"), "true")
                measure = """e => { const r = document.createRange(); r.selectNodeContents(e.firstChild); return r.getBoundingClientRect().width; }"""
                for line in lines.all():
                    label = line.locator("small").inner_text()
                    there = line.get_attribute("data-windows") in ("Calibri", "Consolas")
                    self.assertIn("from this computer" if there else "is not on this computer", label)
                code = page.locator('[data-windows="Consolas"]')
                theirs = code.evaluate(measure)
                button.click()
                self.assertEqual(button.get_attribute("aria-pressed"), "false")
                self.assertNotAlmostEqual(code.evaluate(measure), theirs, places=0)  # The letters changed, and not the label alone.
                self.assertEqual(page.faults, [])


if __name__ == "__main__":
    unittest.main()
