"""Open layout fixtures only. The catalogue and published fonts are public inputs."""

import contextlib
import io
import hashlib
import html
import re
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import widths as w


def example(scale=1):
    return dict(upm=1000*scale, widths={"32": 250*scale, "65": 500*scale},
                hhea=[800*scale, -200*scale, 0], typo=[800*scale, -200*scale, 20*scale],
                win=[800*scale, 200*scale], fsSel=128)


class Widths(unittest.TestCase):
    def test_units(self):
        face, reference = example(2), example()
        self.assertEqual(w.compare(face, reference), (2, 0, "0", "========="))
        face["widths"]["65"] += 1
        face["widths"]["70"] = 333
        self.assertEqual(w.compare(face, reference), (1, 1, "1/2000", "========="))
        reference["widths"] = {"77": 987654}
        with self.assertRaises(ValueError):
            w.compare(face, reference)

    def test_partial_change_with_same_counts_and_maximum(self):
        face = example()
        face["widths"].update({"65": 550, "32": 255})
        before = w.compare(face, example())
        digest = w.fingerprint({"Sample": face})
        face["widths"]["32"] += 1
        self.assertEqual(before, w.compare(face, example()))
        self.assertNotEqual(digest, w.fingerprint({"Sample": face}))

    def test_shared_membership(self):
        family = dict(slug="sample", name="Sample", version="1.000", measured_from={"Sample": {}},
                      layout_sha256="", width_claim="exact", widths="")
        def display(code):
            reference = example()
            reference["widths"].pop(code)
            with patch.object(w.measure, "REFERENCE_FAMILIES", {"sample": {}}), \
                    patch.object(w, "catalogue", return_value={"sample": family}), \
                    patch.object(w, "layouts", return_value={"Sample": example()}):
                return w.report(ROOT, {"Sample": reference}, "2026-12-16")[0]
        left, right = display("32"), display("65")
        self.assertEqual(left.split("## Sample")[1], right.split("## Sample")[1])
        self.assertNotEqual(left, right)

    def test_stale_version(self):
        family = w.catalogue(ROOT)["germanium"]
        with self.assertRaisesRegex(ValueError, "version"):
            w.check_public(ROOT / "families/germanium/fonts", dict(family, version="9.999"))

    def test_conflicting_localized_version(self):
        for kind in ("ttf", "woff2"):
            with self.subTest(kind=kind), TTFont(ROOT / "system/Argon-Regular.ttf" if kind == "ttf" else
                    ROOT / "families/argon/fonts/woff2/Argon-Regular.woff2") as font:
                font["name"].setName("Version 9.999", 5, 3, 1, 0x407)
                with self.assertRaisesRegex(ValueError, "version"):
                    w.check_version(font, "1.102", "Argon-Regular")

    def test_script_counts(self):
        face = example()
        face["widths"].update({"1040": 617, "1041": 486})
        reference = example(2)
        reference["widths"].update({"1040": 1234, "1041": 972})
        self.assertEqual(w.letter_counts(face, reference, "Cyrl"), (2, 2))
        reference["widths"]["1040"] += 1
        self.assertEqual(w.letter_counts(face, reference, "Cyrl"), (1, 2))
        del reference["widths"]["1041"]
        with self.assertRaisesRegex(ValueError, "incomplete"):
            w.letter_counts(face, reference, "Cyrl")

    def test_version_fields_independently(self):
        for kind in ("ttf", "woff2"):
            path = ROOT / "families/argon/fonts" / kind / ("Argon-Regular." + kind)
            with TTFont(path) as font:
                w.check_version(font, "1.102", "Argon-Regular")
                font["head"].fontRevision = 9.999
                with self.assertRaisesRegex(ValueError, "version"):
                    w.check_version(font, "1.102", "Argon-Regular")
                font["head"].fontRevision = 1.102
                for record in font["name"].names:
                    if record.nameID == 5:
                        record.string = "Version 1.1029".encode(record.getEncoding())
                with self.assertRaisesRegex(ValueError, "version"):
                    w.check_version(font, "1.102", "Argon-Regular")

    def test_lines(self):
        for pos, (field, index) in enumerate([(k, i) for k in ("hhea", "typo", "win")
                                              for i in range(len(example()[k]))] + [("fsSel", None)]):
            face = example()
            if index is None:
                face[field] ^= 128
            else:
                face[field][index] += 1
            self.assertEqual(w.compare(face, example())[3], "=" * pos + "!" + "=" * (8-pos))

    def test_symbol(self):
        path = next((ROOT / "families/sulfur-symbol/fonts/ttf").glob("*.ttf"))
        with TTFont(path) as font:
            table = font["cmap"].getcmap(3, 0)
            self.assertEqual(w.layout(font, {32})["widths"], {"32": font["hmtx"][table.cmap[0xF020]][0]})
            del table.cmap[0xF020]
            with self.assertRaises(ValueError):
                w.layout(font, {32})

    def test_private_font_diagnostics(self):
        import logging
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.ttf"
            with TTFont(ROOT / "system/Argon-Regular.ttf") as font:
                font["hmtx"][".notdef"] = (40001, 0)
                font.save(path)
            stream = io.StringIO()
            logger = logging.getLogger("fontTools")
            handler = logging.StreamHandler(stream)
            logger.addHandler(handler)
            try:
                with contextlib.redirect_stderr(stream):
                    w.measure.read(path)
            finally:
                logger.removeHandler(handler)
            self.assertNotIn("40001", stream.getvalue())

    def test_mapping_swap(self):
        folder = ROOT / "families/cobalt-mono/fonts"
        with TTFont(folder / "woff2/CobaltMono-Regular.woff2") as font:
            before = w.layout(font)
            cmap = font.getBestCmap()
            cmap[65], cmap[66] = cmap[66], cmap[65]
            after = w.layout(font)
            self.assertEqual(before["widths"], after["widths"])
            self.assertNotEqual(w.fingerprint(before), w.fingerprint(after))

    def test_private_error(self):
        output = io.StringIO()
        with patch.object(w.measure, "selected", side_effect=ValueError("private-marker-987654")), \
                contextlib.redirect_stderr(output), contextlib.redirect_stdout(output):
            self.assertEqual(w.main([]), 1)
        self.assertNotIn("987654", output.getvalue())


class Retirement(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.data = {"private_metrics": 1, "families": {"demo": {"Sample": example()}}}
        m = w.measure
        self.snapshot = m.publish(self.folder, m.encode(self.data))
        self.other = m.publish(self.folder, m.encode({"unrelated": 1}))
        self.other_bytes = self.other.read_bytes()
        for context in (patch.object(m, "collect", return_value=self.data),
                        patch.object(m, "directory", return_value=self.folder),
                        patch.dict(m.os.environ, IMPOSSIBLE_METRICS=self.snapshot.stem)):
            context.start()
            self.addCleanup(context.stop)

    def retire(self, build=lambda: None, audit=lambda records: None):
        return w.measure.retire_after(build, audit)

    def tearDown(self):
        self.assertEqual(self.other.read_bytes(), self.other_bytes)

    def test_retirement_order(self):
        events = []
        def audit(data):
            self.assertEqual(data, self.data["families"]["demo"])
            self.assertTrue(self.snapshot.exists())
            events.append("audit")
        self.assertTrue(self.retire(lambda: events.append("build"), audit))
        self.assertEqual(events, ["build", "audit"])
        self.assertFalse(self.snapshot.exists())
        self.assertFalse(self.retire(self.fail, self.fail))

    def test_failed_checks(self):
        def fail(*args):
            raise ValueError("check failed")
        for step in ("build", "audit"):
            with self.assertRaises(ValueError):
                self.retire(**{step: fail})
            self.assertTrue(self.snapshot.exists())
        with patch.object(w.measure.os, "unlink", side_effect=OSError(28, "disk full")), self.assertRaises(ValueError):
            self.retire()
        self.assertTrue(self.snapshot.exists())
        with w.measure.locked(self.folder), self.assertRaisesRegex(ValueError, "busy"):
            self.retire(self.fail)
        self.assertTrue(self.snapshot.exists())
        self.assertTrue(self.retire())

    def test_stale_break_report_preserves_selection(self):
        import calcium
        import germanium
        import windows_fonts
        original = calcium.read
        spoil = refresh = False

        def read(root, name):
            data = original(root, name)
            if spoil and name == w.GERMANIUM_PAGE:
                return data.replace(b"1, 1, 1", b"1, 2, 2")
            if spoil and refresh and name == germanium.PROOF:
                proof = json.loads(data)
                proof[w.GERMANIUM_PAGE][1] = hashlib.sha256(read(root, w.GERMANIUM_PAGE)).hexdigest()
                return json.dumps(proof).encode()
            return data

        def audit(records):
            w.audit_breaks(ROOT, dict.fromkeys(w.GERMANIUM_STYLES))

        rows = [[style, word, ["122", "111", "222", "122"] if word in w.GERMANIUM_SEPARATE else ["122"] * 4]
                for style in w.GERMANIUM_STYLES for word in w.GERMANIUM_WORDS]
        with patch.object(calcium, "read", side_effect=read), patch.object(windows_fonts, "support", return_value="helper"), \
                patch.object(w, "bound_reference", return_value="digest"), \
                patch.object(windows_fonts, "invoke", return_value=rows), patch.dict(w.os.environ, IMPOSSIBLE_WINDOWS_PYTHON="fixture"):
            # A wrong table is refused with a stale proof, and also when its digest was refreshed.
            spoil = True
            with self.assertRaisesRegex(w.Discrepancy, "publication changed"):
                self.retire(audit=audit)
            refresh = True
            with self.assertRaisesRegex(w.Discrepancy, "published Germanium line breaks differ"):
                self.retire(audit=audit)
            self.assertTrue(self.snapshot.exists())
            spoil = False
            self.assertTrue(self.retire(audit=audit))

    def test_uncertain_sync(self):
        with patch.object(w.measure.os, "fsync", side_effect=OSError(5, "storage")), self.assertRaisesRegex(ValueError, "sync"):
            self.retire()
        self.assertFalse(self.snapshot.exists())
        with patch.object(w.measure.os, "fsync") as sync:
            self.assertFalse(self.retire(self.fail))
            sync.assert_called_once()

    def test_interrupt(self):
        def interrupt(*args):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.retire(interrupt)
        self.assertTrue(self.snapshot.exists())
        with patch.object(w.measure.os, "fsync", interrupt), self.assertRaises(KeyboardInterrupt):
            self.retire()
        self.assertFalse(self.retire(self.fail))

    def test_wrong_snapshot(self):
        with patch.dict(w.measure.os.environ, IMPOSSIBLE_METRICS=self.other.stem), self.assertRaises(ValueError):
            self.retire(self.fail)
        self.snapshot.chmod(0o644)
        with self.assertRaises(ValueError):
            self.retire(self.fail)
        self.snapshot.chmod(0o600)
        self.snapshot.write_bytes(b"damaged")
        with self.assertRaises(ValueError):
            self.retire(self.fail)
        self.assertTrue(self.snapshot.exists())


class PublicLayout(unittest.TestCase):
    def test_missing_desktop_in_both_trees(self):
        import rebuild
        import shutil
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for sub in ("tools", "pack"):
                shutil.copytree(ROOT / sub, root / sub)
            home = root / "families/argon"
            staged = root / "build/rebuild/argon"
            web = next((ROOT / "families/argon/fonts/woff2").glob("*.woff2"))
            for target in (home, staged):
                (target / "fonts").mkdir(parents=True)
                shutil.copyfile(web, target / "fonts" / web.name)
            with self.assertRaisesRegex(ValueError, "style inventory"):
                rebuild.compare_family(home, staged, "argon")

    def test_same_mutation_in_both_trees(self):
        import rebuild
        import shutil
        for slug in ("argon", "carbon"):
            family = w.catalogue(ROOT)[slug]
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                home = root / "families" / slug
                staged = root / "build/rebuild" / slug
                shutil.copytree(ROOT / "families" / slug / "fonts", home / "fonts")
                shutil.copytree(ROOT / "tools", root / "tools", ignore=shutil.ignore_patterns("node_modules"))
                shutil.copytree(ROOT / "pack", root / "pack")
                shutil.copytree(home, staged)
                rebuild.compare_family(home, staged, slug)
                style = next(iter(family["measured_from"]))
                for kind in ("woff2", "ttf"):
                    path = home / "fonts" / kind / (style + "." + kind)
                    with TTFont(path) as font:
                        key = font.getBestCmap()[65]
                        advance, left = font["hmtx"][key]
                        font["hmtx"][key] = advance + 1, left
                        font.save(path)
                    shutil.copyfile(path, staged / path.relative_to(home))
                    message = "desktop and web" if kind == "woff2" else "public layout changed"
                    with self.subTest(slug=slug, kind=kind), self.assertRaisesRegex(ValueError, message):
                        rebuild.compare_family(home, staged, slug)


# The ledger checks the meaning of the claims. This separate inventory
# detects changes outside the sentences those checks already know about.
NUMBERS = re.compile(
    r"\d+(?:[.,/]\d+)*(?:\s*%)?|[¼½¾⅐-⅞]|"
    r"\b(?:no|none|all|every|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|"
    r"seventy|eighty|ninety|hundred|thousand|million|half|quarter|third|double|twice)\b", re.I)


def publication_paths():
    yield from (ROOT / name for name in (
        "README.md", "site/index.html", "substitution/45-impossible-os-fonts.conf",
        "substitution/impossible-os-font-substitutes.reg", "system/impossible-os-font-substitutes.reg"))
    for slug in w.measure.REFERENCE_FAMILIES:
        home = ROOT / "families" / slug
        yield home / "docs/README.md"
        yield home / "specimen/index.html"
        yield ROOT / "site" / slug / "index.html"
        for pattern in ("config/*.conf", "substitution/*.conf"):
            yield from home.glob(pattern)
    # Shared generators can also live under an unmeasured sibling.
    for pattern in ("**/*spec*.py", "**/*.html", "**/gen.py"):
        yield from (ROOT / "families").glob("*/source/" + pattern)


def publication_digest(text):
    # Bind units, denominators, direction and qualifiers to their numbers.
    # Do not assume that two passages with identical numbers mean the same thing.
    # The parts that tools/facts.py computes are checked there, against the fonts.
    text = re.sub(r"<!-- facts:([^>]+) -->.*?<!-- /facts -->", r"{\1}", text)
    paragraphs = re.split(r"\n\s*\n", html.unescape(text))
    statements = [" ".join(block.split()) for block in paragraphs if NUMBERS.search(block)]
    return hashlib.sha256(w.measure.encode(statements)).hexdigest()


def publication_inventory():
    result = {}
    for path in sorted(set(publication_paths())):
        # Read complete sources, including templates, JS data and metadata.
        # The line about the sources of a guide has digests and a date, and tools/guides.py checks it.
        text = re.sub(r"\A<!-- guide: .*? -->\n", "", path.read_text(encoding="utf-8"))
        result[path.relative_to(ROOT).as_posix()] = publication_digest(text)
    return result


class Claims(unittest.TestCase):
    def check_occurrences(self, prose, phrase, expected=1):
        import re
        pattern = re.compile(r"(?<![\w,.])" + re.escape(phrase) + r"(?!\w)")
        matches = list(pattern.finditer(prose))
        self.assertEqual(len(matches), expected, phrase)
        numbers = re.compile(r"\d[\d,]*|\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|fifteen)\b", re.I)
        for match in matches:
            for token in numbers.finditer(match.group()):
                start = match.start() + token.start()
                changed = prose[:start] + "9" + prose[start:]
                self.assertEqual(len(pattern.findall(changed)), expected - 1, phrase)

    def check_difference_counts(self, text, differences):
        """Check separate exception statements even when the summary is unchanged."""
        import re
        names = "zero one two three four five six seven eight nine ten eleven twelve".split()
        number = r"\d[\d,]*|" + "|".join(names)
        noun = r"(?:exceptions?|differences?)"
        pattern = re.compile(rf"\b({number})\s+(?:(?:width|advance)\s+)?{noun}\b", re.I)
        for paragraph in re.split(r"\n(?:\s*\n|(?=[|*-]))", text):
            if not re.search(r"\b(?:widths?|advances?|spacing|shared characters?)\b", paragraph, re.I):
                continue
            for match in pattern.finditer(paragraph):
                value = match[1].lower().rstrip(",")
                count = names.index(value) if value in names else int(value.replace(",", ""))
                self.assertIn(count, differences, match.group())

    def test_difference_counts(self):
        for phrase in ("two exceptions", "2 exceptions", "two advance differences", "2 width differences"):
            with self.subTest(phrase=phrase), self.assertRaises(AssertionError):
                self.check_difference_counts("Shared advances agree. There are " + phrase + ".", {1})
        self.check_difference_counts("One exception in the widths.\n\nGPL with two exceptions.", {1})

    def check_guide(self, slug, guide, rows, summary):
        prose = " ".join(guide.split())
        self.check_occurrences(prose, summary)
        direct = {style: (int(eq), int(diff)) for style, kind, eq, diff, *_ in rows if kind == "direct"}
        self.check_difference_counts(guide, {diff for _, diff in direct.values()})
        low, high = min(n for n, _ in direct.values()), max(n for n, _ in direct.values())
        total = max(n + d for n, d in direct.values())
        words = "zero one two three four five six seven eight nine".split()
        if slug in ("boron", "cerium", "cesium", "copper"):
            for style, (equal, different) in direct.items():
                suffix = style.split("-")[-1].replace("BoldItalic", "Bold Italic")
                pct = f" ({100 * equal / (equal + different):.1f} %)"
                if slug == "copper":
                    comparison = "Comic Sans MS" + ("" if suffix == "Regular" else " " + suffix)
                    cell = f"| {suffix} | {comparison} | {equal}{pct} |"
                else:
                    cell = f"| {suffix} | {equal} of {equal+different}" + (pct if slug == "cesium" else "") + " |"
                self.check_occurrences(prose, cell)
            if slug == "copper":
                self.check_occurrences(prose, f"Same width (of {total} shared characters)")
                self.check_occurrences(prose, f"{total-high} to {total-low} shared characters per directly compared style")
            else:
                self.check_occurrences(prose, f"{low} to {high} of the {total} shared characters")
                self.check_occurrences(prose, f"Of the {total} characters")
        if slug == "vanadium":
            borrowed, = [(int(a), int(b)) for _, kind, a, b, *_ in rows if kind == "borrowed"]
            equal, different = borrowed
            count = words[total-low].title()
            self.check_occurrences(prose, f"{count} of the {total} shared characters differ")
            self.check_occurrences(prose, f"{count} shared advances differ")
            self.check_occurrences(prose, f"{equal} of {equal+different} shared advances match Regular")
        if slug in ("tungsten-dings", "rhodium-web"):
            for equal, different in direct.values():
                self.check_occurrences(prose, f"{equal} of {equal+different} in Tungsten Dings" if slug == "tungsten-dings"
                                       else f"advance width** ({equal} of {equal+different})")
        if slug == "germanium":
            self.check_occurrences(prose, f"{words[total-low]} differences among {total} shared characters")
        phrases = {
            "argon": [f"All {total:,} characters Argon shares"],
            "argon-rounded": [f"exception among {total} shared characters", f"The {words[total-low]} exception,"] if slug == "argon-rounded" else [],
            "argon-narrow": [f"{total} in each style", f"All {total} shared characters match", f"{total-low} differences"],
            "barium": [f"All {total} characters that Barium"],
            "calcium": [f"{low} shared characters each"],
            "iridium": [f"All {total} characters Iridium", f"All {total} characters that Iridium"],
            "lutetium-mono": [f"Regular matches {low} of {total} shared advances"],
            "platinum": [f"all {total} shared characters", f"All {total} characters that Platinum",
                         f"{low} of {total} in every style", f"{low} of {total} widths match"],
            "sulfur-symbol": [f"all {total} shared slots.", f"All {total} shared slots match", f"all {total} shared slots:"],
        }
        for phrase in phrases.get(slug, []):
            self.check_occurrences(prose, phrase)


    def test_publication_inventory(self):
        approved = json.loads((ROOT / "tests/publication_numbers.json").read_text())
        current = publication_inventory()
        self.assertEqual(current.keys(), approved.keys())
        for path, digest in current.items():
            self.assertEqual(digest, approved[path], f"{path}: review changed numbers against docs/widths.md")

    def test_publication_context(self):
        read = Path.read_text
        self.assertNotEqual(publication_digest("a quarter narrower"),
                            publication_digest("a quarter of a percent narrower"))
        for before, after in (("The one exception", "The one percentage point exception"),
                              ("241 shared characters", "241 percent of shared characters"),
                              ("240 of 241", "240 plus 241")):
            def change(source, *args, **kwargs):
                text = read(source, *args, **kwargs)
                if source == ROOT / "families/argon-rounded/docs/README.md":
                    return text.replace(before, after, 1)
                return text
            with self.subTest(before=before), patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
                self.test_publication_inventory()

    def test_publication_changes_outside_known_phrases(self):
        read = Path.read_text
        for path, addition in (("families/boron/source/specimen_config.py", "Two glyphs"),
                               ("families/cesium/docs/README.md", "94 letters"),
                               ("families/selenium-ui/specimen/index.html", "84.1%"),
                               ("site/argon/index.html", "1,234")):
            def change(source, *args, **kwargs):
                text = read(source, *args, **kwargs)
                return text + addition if source == ROOT / path else text
            with self.subTest(path=path), patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
                self.test_publication_inventory()

    def test_public_ledger(self):
        ledger = (ROOT / "docs/widths.md").read_text()
        families = w.catalogue(ROOT)
        index = (ROOT / "site/index.html").read_text()
        conf = (ROOT / "substitution/45-impossible-os-fonts.conf").read_text()
        registry = (ROOT / "substitution/impossible-os-font-substitutes.reg").read_text()
        import html
        for name, text in (("conf", conf), ("reg", registry)):
            self.assertEqual(html.unescape(index.split(f'<pre id="{name}" tabindex="0">')[1].split("</pre>")[0]), text)
        self.assertEqual(registry, (ROOT / "system/impossible-os-font-substitutes.reg").read_text())
        count = 0
        import rebuild
        inventory = w.measure.inventory()
        self.assertEqual(rebuild.WIDTH_FAMILIES, inventory.keys())
        for slug, family in families.items():
            if slug not in inventory:
                self.assertEqual(family["width_claim"], "none")
                continue
            with self.subTest(slug=slug):
                home = ROOT / "families" / slug
                w.check_public(home / "fonts", family)
                section = ledger.split(f"## {family['name']} {family['version']} ({family['width_claim']})\n")
                self.assertEqual(len(section), 2)
                body = section[1].split("\n## ")[0]
                self.assertIn(family["layout_sha256"], body)
                if slug == "selenium-ui":
                    statics = [p.stem for p in (home / "fonts/ttf").glob("*.ttf")]
                    self.assertEqual(len(statics), 10)
                    self.assertCountEqual([s for s in body.splitlines() if "Cyrillic letters." in s],
                                          [f"{style} matches all 96 Cyrillic letters." for style in statics])
                if slug in ("platinum", "boron", "cerium"):
                    counted = "all 96" if slug == "platinum" else "all 94 shared"
                    self.assertEqual(len(inventory[slug]), 4)
                    self.assertCountEqual([s for s in body.splitlines() if "Cyrillic letters." in s],
                                          [f"{style} matches {counted} Cyrillic letters." for style in inventory[slug]])
                if slug in ("barium", "copper", "iridium", "francium"):
                    kind = "Greek" if slug == "francium" else "Greek and Cyrillic"
                    total = 69 if slug == "francium" else 165
                    self.assertCountEqual([s for s in body.splitlines() if s.endswith(" letters.")],
                                          [f"{style} matches {total - sum(c != chr(0x2BC) for c in w.DISPLAY[style][1])} of "
                                           f"{total} {kind} letters." for style, ref in inventory[slug].items() if ref])
                if slug == "nickel-mono":
                    paired = [style for style, ref in inventory[slug].items() if ref]
                    self.assertEqual(len(paired), 4)
                    self.assertCountEqual([s for s in body.splitlines() if "Cyrillic letters." in s],
                                          [f"{style} matches all 96 Cyrillic letters." for style in paired])
                if slug == "cesium":
                    for style in inventory[slug]:
                        with TTFont(home / "fonts/ttf" / (style + ".ttf")) as font:
                            face = w.layout(font)
                        _, total = w.letter_counts(face, face, "Cyrl")
                        self.assertIn(f"{style} matches {total} of {total} shared Cyrillic letters.", body)
                        self.check_occurrences((home / "docs/README.md").read_text(), f"All {total} Cyrillic letters")
                lines = [line.strip("| ").split(" | ") for line in body.splitlines() if line.startswith("| ")]
                self.assertEqual([l[0] for l in lines[2:]], list(inventory[slug]))
                direct = []
                for style, source, equal, different, maximum, line in lines[2:]:
                    ref = inventory[slug][style]
                    if not ref:
                        self.assertEqual((source, equal, different, maximum, line), ("unpaired",) + ("null",)*4)
                        continue
                    self.assertRegex(line, r"^[=!]{9}$")
                    self.assertEqual(source, "borrowed" if ref.get("borrowed_from") else "direct")
                    if source == "direct":
                        direct.append((int(equal), int(different), maximum, line))
                exact = all(row[1] == 0 for row in direct)
                count += exact
                self.assertEqual(family["width_claim"], "exact" if exact else "partial")
                text = w.summary(slug, direct)
                self.assertEqual(family["widths"], text)
                self.check_guide(slug, (home / "docs/README.md").read_text(), lines[2:], text)
                self.assertIn(text, conf)
                card = index.split(f'id="{slug}"')[1].split("</article>")[0]
                badge = '<span class="b ok">Width match</span>' if exact else '<span class="b pt">Partial</span>'
                self.assertIn(badge + " " + text, card)
                name = family["name"] if slug != "tungsten-dings" else "Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3"
                self.assertIn(f">{name}</td><td>{badge}</td>", index)
        for text in (index, registry, ledger, (ROOT / "README.md").read_text()):
            seen = re.sub(r"<!-- /?facts[^>]*-->", "", text)  # The page as a reader sees it, without its markers.
            self.assertIn(f"{count} families match every shared advance across directly compared styles", seen)

    def test_serif_cyrillic(self):
        import copy
        for slug, grave in (("platinum", False), ("boron", True), ("cerium", True)):
            for style in ("Regular", "Italic", "Bold", "BoldItalic"):
                path = ROOT / f"families/{slug}/fonts/ttf/{slug.title()}-{style}.ttf"
                with self.subTest(slug=slug, style=style), TTFont(path) as font:
                    face = w.layout(font)
                    original = copy.deepcopy(face)
                    if grave:
                        for letter in "Ѝѝ":
                            del original["widths"][str(ord(letter))]
                    self.assertEqual(w.cyrillic_count(face, original, grave_from_base=grave), 94 if grave else 96)
                    for letter in "Ґя":
                        moved = copy.deepcopy(original)
                        moved["widths"][str(ord(letter))] += 1
                        with self.assertRaisesRegex(ValueError, "incomplete Cyrillic match"):
                            w.cyrillic_count(face, moved, grave_from_base=grave)
                        del moved["widths"][str(ord(letter))]
                        with self.assertRaisesRegex(ValueError, "incomplete Cyrillic inventory"):
                            w.cyrillic_count(face, moved, grave_from_base=grave)
                    if grave:
                        moved = copy.deepcopy(face)
                        moved["widths"][str(ord("ѝ"))] += 1
                        with self.assertRaisesRegex(ValueError, "incorrect Cyrillic I with grave"):
                            w.cyrillic_count(moved, original, grave_from_base=grave)

    def test_display_letters(self):
        import copy
        for style, (_, lacking) in w.DISPLAY.items():
            slug = style.split("-")[0].lower()
            total = 69 if slug == "francium" else 165
            letters = w.DISPLAY_LETTERS[:69]
            with self.subTest(style=style), TTFont(ROOT / f"families/{slug}/fonts/ttf/{style}.ttf") as font:
                face = w.layout(font)
                original = copy.deepcopy(face)
                for c in lacking:
                    del original["widths"][str(ord(c))]
                shared = total - sum(c != "\u02bc" for c in lacking)
                self.assertEqual(w.display_count(style, face, original), (shared, total))
                for c in (letters[0], letters[-1], "\u0387", *(() if slug == "francium" else "Ґя")):
                    key = str(ord(c))
                    moved = copy.deepcopy(original)
                    moved["widths"][key] += 1
                    with self.assertRaisesRegex(ValueError, "changed display letters"):
                        w.display_count(style, face, moved)
                    del moved["widths"][key]
                    with self.assertRaisesRegex(ValueError, "changed letters without a counterpart"):
                        w.display_count(style, face, moved)
                    absent = copy.deepcopy(face)
                    del absent["widths"][key]
                    with self.assertRaisesRegex(ValueError, "incomplete display inventory"):
                        w.display_count(style, absent, original)
                for c in lacking:
                    with self.assertRaisesRegex(ValueError, "changed letters without a counterpart"):
                        w.display_count(style, face, dict(original, widths={**original["widths"], str(ord(c)): 1}))
                    if lacking[c] == c:
                        continue
                    moved = copy.deepcopy(face)
                    moved["widths"][str(ord(c))] += 1
                    with self.assertRaisesRegex(ValueError, "incorrect advance of a letter"):
                        w.display_count(style, moved, original)

    def test_reviewed_difference(self):
        """A letter listed as different must differ, and may not be missing."""
        import copy
        from unittest.mock import patch
        style = "Barium-Regular"
        with TTFont(ROOT / f"families/barium/fonts/ttf/{style}.ttf") as font:
            face = w.layout(font)
        original = copy.deepcopy(face)
        with patch.dict(w.DISPLAY, {style: ("Ж", {})}):
            with self.assertRaisesRegex(ValueError, "changed display letters"):
                w.display_count(style, face, original)
            original["widths"][str(ord("Ж"))] += 1
            self.assertEqual(w.display_count(style, face, original), (164, 165))
            del original["widths"][str(ord("Ж"))]
            with self.assertRaisesRegex(ValueError, "changed letters without a counterpart"):
                w.display_count(style, face, original)

    def test_nickel_cyrillic(self):
        import copy
        for style in ("Regular", "Bold", "Italic", "BoldItalic"):
            with self.subTest(style=style), TTFont(ROOT / f"families/nickel-mono/fonts/ttf/NickelMono-{style}.ttf") as font:
                face = w.layout(font)
                self.assertEqual(w.cyrillic_count(face, copy.deepcopy(face)), 96)
                for letter in ("Ґ", "ѝ"):
                    moved = copy.deepcopy(face)
                    moved["widths"][str(ord(letter))] += 1
                    with self.assertRaisesRegex(ValueError, "incomplete Cyrillic match"):
                        w.cyrillic_count(face, moved)
                    del moved["widths"][str(ord(letter))]
                    with self.assertRaisesRegex(ValueError, "incomplete Cyrillic inventory"):
                        w.cyrillic_count(face, moved)

    def test_specimen_counts(self):
        import re
        ledger = (ROOT / "docs/widths.md").read_text()
        # Numeric comparisons in prose and fact panels. A missing generator
        # means the specimen itself owns that passage.
        sources = {
            "argon": "specimen.html", "titanium": "make_specimen.py", "carbon": "gen.py",
            "cobalt-mono": "tools/specimen.py", "calcium": "gen.py",
            "germanium": "template.html", "vanadium": "specimen.html",
            "selenium-ui": None, "argon-narrow": "tools/specimen_gen.py",
            "platinum": "make_specimen.py", "cesium": "specimen_cesium.py",
            "copper": "specimen_copper.py", "sulfur-symbol": "gen_specimen.py",
            "thallium": None, "terbium": None, "lutetium-mono": None,
            "iridium": "make_specimen.py", "argon-rounded": "make_specimen.py",
            "boron": "specimen_config.py", "cerium": "specimen_config.py",
        }
        families = w.catalogue(ROOT)
        for slug, source in sources.items():
            home = ROOT / "families" / slug
            family = families[slug]
            body = ledger.split(f"## {family['name']} {family['version']} (")[1].split("\n## ")[0]
            pairs = [(int(a), int(b)) for a, b in re.findall(r"\| direct \| (\d+) \| (\d+) ", body)]
            low, high = min(a for a, b in pairs), max(a for a, b in pairs)
            totals = {a + b for a, b in pairs}
            lo, hi = f"{low:,}", f"{high:,}"
            total = f"{next(iter(totals)):,}" if len(totals) == 1 else None
            words = "zero one two three four five six seven eight nine".split()
            differences = [n for _, n in pairs]
            # Check the context of each occurrence, including repeated figures.
            claims = {
                "argon": [f"{lo} shared advances and", f"{lo} shared advances matched"],
                "titanium": [f"{lo} and {hi} of {total} shared advances"],
                "cobalt-mono": [f"{lo} of {total} advances"],
                "carbon": [f"Between {words[min(differences)]} and {words[max(differences)]} shared advances per style differ"]
                          if slug == "carbon" else [],
                "calcium": [f"{hi} in Regular, {lo} in each"],
                "germanium": [f"{lo} of {total} {suffix}" for suffix in
                              ("shared advances matching", "advances match Georgia", "shared advances matched")],
                "vanadium": [f"{lo} of {total} shared advances {suffix}" for suffix in
                             ("in each", "match Verdana", "each")] + [f"{lo} characters at Verdana"],
                "selenium-ui": [f"{lo} to {hi} shared advances"],
                "argon-narrow": [f"{lo} characters checked: 0 width differences"],
                "platinum": [f"{lo} characters with Palatino"],
                "cesium": [f"{lo} to {hi} of {total} shared advances"],
                "copper": [f"{lo} to {hi} of {total} shared advances",
                           f"{int(total)-high} to {int(total)-low} of the {total} shared advances"] if slug == "copper" else [],
                "sulfur-symbol": [f"{lo} shared advances", f"{lo} shared slots"],
                "thallium": [f"{lo} matching advances in Regular and {hi} in Bold",
                             f"{lo} characters at Tahoma", f"{hi} in Bold",
                             f"{total} shared advances, {lo} match in Regular and {hi} in Bold"],
                "terbium": [f"{lo} shared advances per", f"{lo} Trebuchet MS characters",
                            f"{lo} shared advances.", f"{lo} characters per style"],
                "lutetium-mono": [f"{lo} of {total} shared advances.", f"{lo} of {total} shared advances with"],
                "iridium": [f"{lo} characters the two fonts share"],
                "argon-rounded": [f"{lo} of {total} shared advances", f"{lo} of {total} shared characters"],
                "boron": [f"{lo} to {hi} of {total} shared advances", f"{hi} of {total} shared characters",
                          f"{lo} to {hi} per style"],
                "cerium": [f"{lo} to {hi} of {total} shared advances", f"{hi} of {total} shared characters",
                           f"{lo} to {hi} per style"],
            }[slug]
            if slug == "vanadium":
                self.assertEqual(len(set(differences)), 1)
                claims.append(f"{words[differences[0]].title()} shared advances differ per style")
            if slug == "cesium":
                claims.append(f"{100 * low / int(total):.1f} to {100 * high / int(total):.1f} %")
            if slug == "copper":
                equal, different = re.search(r"Copper-Regular \| direct \| (\d+) \| (\d+)", body).groups()
                claims.append(f"{100 * int(equal) / (int(equal) + int(different)):.1f} %")
            paths = [home / "specimen/index.html", ROOT / "site" / slug / "index.html"]
            if source:
                paths.append(home / "source" / source)

            shared_sources = {
                "cobalt-mono": ["nickel-mono", "tellurium-mono"],
                "platinum": ["gold"],
                "iridium": ["argon-rounded", "francium", "barium"],
                "argon-rounded": ["iridium", "francium", "barium"],
            }
            for other in shared_sources.get(slug, []):
                paths.append(ROOT / "families" / other / "source" / source)
            if slug in ("boron", "cerium"):
                paths.extend(ROOT / "families" / other / "source/specimen_config.py"
                             for other in ("boron", "cerium", "silicon") if other != slug)
                if slug == "boron":
                    claims.append(f"up to {words[max(differences)]} letters")
                if slug == "cerium":
                    claims.append(f"up to {max(differences)} in Bold Italic")
            for path in paths:
                with self.subTest(path=path.relative_to(ROOT)):
                    prose = " ".join(re.sub(r"</?b>|<span>|['\"] *, *['\"]", " ", path.read_text()).split())
                    for phrase in claims:
                        expected = 3 if slug == "thallium" and phrase == f"{hi} in Bold" else 1
                        self.check_occurrences(prose, phrase, expected)

    def test_wrong_visible_count_despite_correct_metadata(self):
        read = Path.read_text
        def change(path, *args, **kwargs):
            text = read(path, *args, **kwargs)
            if "germanium" in path.parts and path.suffix == ".html":
                return text.replace("593 of 601 advances match Georgia", "601 of 601 advances match Georgia")
            return text
        with patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
            Claims("test_specimen_counts").test_specimen_counts()

    def test_individual_counts(self):
        read = Path.read_text
        for slug, original, wrong in [
            ("boron", "up to six letters", "up to two letters"),
            ("cerium", "up to 16 in Bold Italic", "up to 10 in Bold Italic"),
            ("carbon", "six and eight", "sixty and eighty"),
            ("vanadium", "Seven shared advances", "Zero shared advances"),
            ("germanium", "593 of 601", "1593 of 601"),
        ]:
            def change(path, *args, **kwargs):
                text = read(path, *args, **kwargs)
                return text.replace(original, wrong) if slug in path.parts else text
            with self.subTest(slug=slug), patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
                Claims("test_specimen_counts").test_specimen_counts()

    def test_subgroup_mutation(self):
        read = Path.read_text
        def change(path, *args, **kwargs):
            text = read(path, *args, **kwargs)
            if path == ROOT / "families/cesium/docs/README.md":
                return text.replace("All 94 Cyrillic letters", "All 95 Cyrillic letters")
            return text
        with patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
            Claims("test_public_ledger").test_public_ledger()

    def test_missing_cyrillic_claim(self):
        read = Path.read_text
        for style in ("SeleniumUI-Light", "NickelMono-Italic"):
            claim = f"{style} matches all 96 Cyrillic letters."
            self.assertIn(claim, read(ROOT / "docs/widths.md", encoding="utf-8"))

            def change(path, *args, **kwargs):
                text = read(path, *args, **kwargs)
                return text.replace(claim, "") if path == ROOT / "docs/widths.md" else text

            with self.subTest(style=style), patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
                Claims("test_public_ledger").test_public_ledger()

    def test_written_exception_mutation(self):
        read = Path.read_text
        def change(path, *args, **kwargs):
            text = read(path, *args, **kwargs)
            if path == ROOT / "families/argon-rounded/docs/README.md":
                return text.replace("The one exception", "The two exceptions")
            return text
        with patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
            Claims("test_public_ledger").test_public_ledger()

    def test_guide_table_mutation(self):
        read = Path.read_text
        def change(path, *args, **kwargs):
            text = read(path, *args, **kwargs)
            if path == ROOT / "families/boron/docs/README.md":
                return text.replace("| Regular | 649 of 652 |", "| Regular | 652 of 652 |")
            return text
        with patch.object(Path, "read_text", change), self.assertRaises(AssertionError):
            Claims("test_public_ledger").test_public_ledger()

    def test_symbol_specimen_generators_agree(self):
        files = [ROOT / "families" / slug / "source/gen_specimen.py" for slug in ("sulfur-symbol", "molybdenum")]
        self.assertEqual(files[0].read_bytes(), files[1].read_bytes())

    def test_sulfur_guidance(self):
        home = ROOT / "families/sulfur-symbol"
        version = w.catalogue(ROOT)["sulfur-symbol"]["version"]
        for path in (home / "source/gen_specimen.py", ROOT / "families/molybdenum/source/gen_specimen.py",
                     home / "specimen/index.html", ROOT / "site/sulfur-symbol/index.html"):
            with self.subTest(path=path):
                self.assertIn(f"No outlines from Symbol. Version {version},", path.read_text())
        guide = (home / "docs/README.md").read_text()
        self.assertNotIn("full for widths and line spacing", guide)
        self.assertNotIn("same slots and widths", guide)
        self.assertNotIn("exactly as long", guide)
        self.assertIn("188 shared slots", guide)

    def test_visible_claims(self):
        import html
        import re
        stale = re.compile(
            r"spaced to (?:Georgia|Verdana|Tahoma|Trebuchet MS).s (?:exact )?widths|set to Lucida Console.s cell width|"
            r"without reflowing|it uses Comic Sans MS Regular.s widths|"
            r"20 (?:families |keep the )|(?:keep|keeps|preserve|preserves) (?:their |its |the )?"
            r"(?:line (?:and page )?breaks|document layout)|(?:break|breaks) in the same places|"
            r"every character is exactly as wide as in Times New Roman|same widths as (?:Courier New|Calibri|Segoe UI)|"
            r"same widths and line spacing as (?:Georgia|Times New Roman|Courier New|Calibri)|"
            r"width matches \(the same line breaks\)|all 445 shared characters|"
            r"every character it shares with Georgia takes Georgia.s exact width", re.I)
        paths = set(publication_paths())

        def check(text):
            self.assertIsNone(stale.search(" ".join(html.unescape(text).split())))

        for path in paths:
            with self.subTest(path=path.relative_to(ROOT)):
                check(path.read_text())
        for path in ("README.md", "families/argon/docs/README.md", "families/argon/source/specimen.html",
                     "families/argon/specimen/index.html", "site/argon/index.html", "site/index.html",
                     "substitution/45-impossible-os-fonts.conf", "substitution/impossible-os-font-substitutes.reg"):
            text = (ROOT / path).read_text()
            with self.subTest(path=path), self.assertRaises(AssertionError):
                check(text + "\nDocuments keep their line breaks.")


class RetirementCommand(unittest.TestCase):
    def test_batch_lock_and_failure(self):
        import rebuild
        from types import SimpleNamespace
        import fcntl

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "tests/fixtures").mkdir(parents=True)
            (root / "tests/fixtures/speed.json").write_text('{"builds": {"demo": 1000000}}')
            recipes = rebuild.Recipes()
            recipes["demo"] = [["python3", "-I", "build.py"]]
            recipes.after["demo"] = []
            events = []

            def retire_after(build, audit):
                with (root / "build/rebuild.lock").open("a") as lock, self.assertRaises(BlockingIOError):
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                # Readers may verify the pack throughout retirement. Publishers may not replace it.
                with contextlib.ExitStack() as cleanup:
                    import os
                    fd = os.open(root, os.O_DIRECTORY)
                    cleanup.callback(os.close, fd)
                    fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
                    fcntl.flock(fd, fcntl.LOCK_UN)
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                build()
                audit({})
                events.append("retired")

            reader = SimpleNamespace(REFERENCE_FAMILIES={"demo": "open"}, EXCLUDED=set(), RetirementError=w.measure.RetirementError,
                                     retire_after=retire_after)
            module = {"measure": reader, "audit": lambda *args: events.append("audit")}
            with patch.object(rebuild, "catalogue", return_value=(recipes, {"demo": []})), \
                    patch.object(rebuild.runpy, "run_path", return_value=module), \
                    patch.object(rebuild, "rebuild") as build:
                build.side_effect = ValueError("failed")
                with self.assertRaises(ValueError):
                    rebuild.run(root, ["--all", "--retire"])
                self.assertEqual(events, [])
                build.side_effect = lambda *args: events.append("build")
                rebuild.run(root, ["--all"])
                self.assertEqual(events, ["build"])
                rebuild.run(root, ["--all", "--retire"])
                self.assertEqual(events, ["build", "build", "audit", "retired"])
                reader.retire_after = unittest.mock.Mock(side_effect=w.measure.RetirementError("sync uncertain"))
                with self.assertRaisesRegex(ValueError, "sync uncertain"):
                    rebuild.run(root, ["--all", "--retire"])
