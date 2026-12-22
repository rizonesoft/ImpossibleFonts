"""Coverage, cell, layout and preservation checks for Nickel Mono against its release 1.001."""
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import unicodedata
import unittest

import numpy as np
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from test_calcium import CYRILLIC, shape, shaper

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / "families/nickel-mono"
HOME = FAMILY / "fonts"
OLD = ROOT / "tests/fixtures/nickel-mono"
sys.path.insert(0, str(ROOT / "tools"))
from molybdenum import read

CELL = 1126
WEIGHTS = range(200, 901, 100)
LANGUAGES = "ru", "uk", "be", "bg", "sr", "mk"
# Where each letter's drawing must come from, stated apart from the recipe: a Latin letter of the base with an optional
# accent borrowed from another Latin letter, or the donor's own letter for every one not listed.
LATIN = {**dict(zip("АВЕКМНОРСТХЅІЈЁЇаеорсухѕіјёї", "ABEKMHOPCTXSIJËÏaeopcyxsijëï", strict=True)), "Ќ": "K", "ў": "y"}
ACCENT = {"Ќ": ("Ń", "N"), "ў": ("ŭ", "u")}
INK = 15000  # Rounded points leave up to 11,202 square units. A swapped or bent letter leaves far more.
MASTERS = {200: 200, 400: 400, 900: 800}
DONOR = FAMILY / "source/base/SourceCodePro[wght].ttf"
RELEASED = {
    "NickelMono-Italic.ttf": "c15d2ea2b70e0cc90203e7ed021b79b623c17a78bb280cba16bc0abcabbbeced",
    "NickelMono-Regular.ttf": "fb1afd13cb6f02c94fe697e055aa6e11c9d20ff74880633a8a654595704c5ff1",
    "NickelMono[wght].ttf": "15c6a50de70b28f139dba5f61eb36081f0ee27186307a529835b64ecb14340c8",
}
PRIOR, PUBLISHED = "8551e2c9def1c0af20b71482cb2640a878339730", "45028dfbe943438c0cc61972036fa4ba9cac28b6"
LATIN_FEATURES = (("0", "ss02"), ("*~^", "ss01"), ("'\"", "ss03"), ("0", "zero"), ("=> != ===", "dlig"),
                  ("1/2 13/47", "frac"), ("Ḱá",))
REVIEW = "No native reader has reviewed the Cyrillic letters."


def font_at(path):
    return TTFont(io.BytesIO(read(ROOT, path.relative_to(ROOT).as_posix(), limit=8 * 1024**2)))


def outline(glyphs, name):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return pen.value


def bounds(glyphs, name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds


def points(record):
    return [p for _, args in record for p in args if p]


def drawing(record):
    return [(op, [p and (round(p[0], 2), round(p[1], 2)) for p in args]) for op, args in record]


def released(font):
    """One digest per weight over the outline and advance of every character of release 1.001."""
    cmap, result = font.getBestCmap(), {}
    for w in WEIGHTS if "fvar" in font else (font["OS/2"].usWeightClass,):
        glyphs = font.getGlyphSet(location={"wght": w} if "fvar" in font else None)
        digest = hashlib.sha256()
        for cp in sorted(cmap):
            if chr(cp) not in CYRILLIC:
                digest.update(repr((cp, round(glyphs[cmap[cp]].width, 2), drawing(outline(glyphs, cmap[cp])))).encode())
        result[str(w)] = digest.hexdigest()
    return result


def edges(record):
    """Straight pieces of a drawing, as arrays of start and end points."""
    pieces = []
    for contour in contours(record):
        pieces.append(np.stack([contour, np.roll(contour, -1, axis=0)], axis=1))
    return np.concatenate(pieces)


def contours(record, steps=8):
    """Points along each closed contour of a TrueType drawing."""
    result, t = [], np.arange(1, steps + 1)[:, None] / steps
    for op, args in record:
        if op == "moveTo":
            result.append([np.array(args, float)])
        elif op == "lineTo":
            result[-1].append(np.array(args, float))
        elif op == "qCurveTo":
            controls = [np.array(p, float) for p in args[:-1]]
            ends = [(a + b) / 2 for a, b in zip(controls, controls[1:])] + [np.array(args[-1], float)]
            for control, end in zip(controls, ends, strict=True):
                begin = result[-1][-1][-1]
                result[-1].append((1 - t) ** 2 * begin + 2 * t * (1 - t) * control + t ** 2 * end)
        elif op != "closePath":
            raise ValueError(f"unexpected {op}")
    return [np.concatenate(contour) for contour in result]


def spans(pieces, height):
    """Left and right ends of the ink along one horizontal line, overlaps joined."""
    (x0, y0), (x1, y1) = pieces[:, 0].T, pieces[:, 1].T
    cut = (y0 > height) != (y1 > height)
    x = x0[cut] + (height - y0[cut]) * (x1[cut] - x0[cut]) / (y1[cut] - y0[cut])
    order = np.argsort(x, kind="stable")
    ends = np.flatnonzero(np.cumsum(np.sign(y1 - y0)[cut][order]) == 0)
    return np.concatenate([x[order][ends], x[order][np.concatenate([[0], ends[:-1] + 1])]]) if len(ends) else x[:0]


def differing(a, b, step=10):
    """Area that only one of two drawings inks, summed over horizontal lines."""
    a, b = edges(a), edges(b)
    low, high = (f([f(p[..., 1]) for p in (a, b)]) for f in (np.min, np.max))
    total = 0
    for height in np.arange(low + 0.37, high, step):
        both = np.sort(np.concatenate([spans(a, height), spans(b, height)]))
        total += (both[1::2] - both[::2]).sum() * step
    return total


def straying(a, b):
    """The farthest that the outline of one drawing runs from the outline of another."""
    lines = edges(b)
    start, along = lines[:, 0], lines[:, 1] - lines[:, 0]
    keep = (along ** 2).sum(1) > 0
    start, along = start[keep], along[keep]
    spots = edges(a).mean(1), edges(a)[:, 0]
    farthest = 0
    for x in np.concatenate(spots):
        t = np.clip(((x - start) * along).sum(1) / (along ** 2).sum(1), 0, 1)
        farthest = max(farthest, np.hypot(*(start + t[:, None] * along - x).T).min())
    return farthest


def drawn(tt):
    """Glyph name of each letter, and of the б that Serbian and Macedonian text really gets."""
    font, cmap = shaper(tt), tt.getBestCmap()
    names = {c: cmap[ord(c)] for c in CYRILLIC}
    for lang in ("sr", "mk"):
        (glyph, *_), = shape(font, "б", lang)
        names["б " + lang] = tt.getGlyphName(glyph)
    return names


class Nickel(unittest.TestCase):
    def coverage(self, font):
        """Every letter has ink on exactly one cell, inside the line box. Upright donor letters stay inside the cell."""
        cmap = font.getBestCmap()
        self.assertEqual([c for c in CYRILLIC if ord(c) not in cmap], [], "missing Cyrillic")
        os2, italic = font["OS/2"], font["post"].italicAngle != 0
        places, names = [{"wght": w} for w in WEIGHTS] if "fvar" in font else [{}], drawn(font)
        self.assertEqual(names["б sr"], names["б mk"], "regional form")
        self.assertNotEqual(names["б sr"], names["б"], "regional form")
        for place in places:
            glyphs = font.getGlyphSet(location=place)
            for c, name in names.items():
                self.assertEqual(glyphs[name].width, CELL, (c, place))
                box = bounds(glyphs, name)
                self.assertIsNotNone(box, (c, place))
                left, bottom, right, top = box
                self.assertGreaterEqual(bottom, -os2.usWinDescent, (c, place))
                self.assertLessEqual(top, os2.usWinAscent, (c, place))
                if not italic and c not in LATIN:
                    self.assertGreaterEqual(left, 20, (c, place))
                    self.assertLessEqual(right, CELL - 20, (c, place))

    def layout(self, tt):
        """Accents, the one regional form and no kerning, through HarfBuzz."""
        font = shaper(tt)
        self.assertNotIn("kern", tt)
        if "GPOS" in tt:
            self.assertNotIn("kern", {r.FeatureTag for r in tt["GPOS"].table.FeatureList.FeatureRecord})
        plain = {c: shape(font, c, "ru", locl=False) for c in CYRILLIC}
        for lang in LANGUAGES:
            changed = ""
            for c in CYRILLIC:
                run = shape(font, c, lang)
                self.assertEqual([a for _, a, *_ in run], [CELL], (c, lang))
                self.assertEqual(run, shape(font, unicodedata.normalize("NFD", c), lang), (c, lang, "NFD"))
                changed += c if run != plain[c] else ""
            self.assertEqual(changed, "б" if lang in ("sr", "mk") else "", (lang, "regional form"))
            text = "АУТГАКТодуЖфюЩ" + CYRILLIC
            self.assertEqual({a for _, a, *_ in shape(font, text, lang)}, {CELL}, (lang, "spacing"))

    def sources(self, tt, donor):
        """Each letter carries the drawing of its own source at the three masters."""
        cmap, letters = tt.getBestCmap(), donor.getBestCmap()
        for target, source in MASTERS.items():
            own, given = (f.getGlyphSet(location={"wght": w}) for f, w in ((tt, target), (donor, source)))
            for c in CYRILLIC:
                found = drawing(outline(own, cmap[ord(c)]))
                if c in LATIN:
                    expected = drawing(outline(own, cmap[ord(LATIN[c])]))
                    self.assertEqual(found[:len(expected)], expected, (c, target, "source"))
                    self.assertEqual(len(found) > len(expected), c in ACCENT, (c, "accent"))
                    if c in ACCENT:
                        whole, bare = (drawing(outline(own, cmap[ord(x)])) for x in ACCENT[c])
                        self.assertEqual(found[len(expected):], whole[len(bare):], (c, "accent"))
                else:
                    self.fitted(points(found), points(outline(given, letters[ord(c)])), c)

    def fitted(self, own, base, label):
        """The same drawing, scaled on each axis and moved."""
        self.assertEqual(len(own), len(base), (label, "source"))
        for axis in (0, 1):
            a, b = [p[axis] for p in own], [p[axis] for p in base]
            scale = (max(a) - min(a)) / (max(b) - min(b))
            for x, y in zip(a, b):
                self.assertAlmostEqual(x - min(a), (y - min(b)) * scale, delta=2.5, msg=(label, "source"))

    @staticmethod
    def features(tt):
        """The glyphs that each Latin feature of the release gives."""
        font = shaper(tt)
        return [[tt.getGlyphName(g) for g, *_ in shape(font, text, "en", **{tag: True for tag in tags})]
                for text, *tags in LATIN_FEATURES]

    @staticmethod
    def metrics(tt):
        h, o = tt["hhea"], tt["OS/2"]
        return [h.ascent, h.descent, h.lineGap, o.usWinAscent, o.usWinDescent, o.sTypoAscender, o.sTypoDescender,
                o.sTypoLineGap, o.xAvgCharWidth, o.sxHeight, o.sCapHeight]

    @staticmethod
    def masks(tt):
        return [sorted(tt["OS/2"].getUnicodeRanges()), sorted(tt["OS/2"].getCodePageRanges())]

    def kept(self, tt, release):
        """One file keeps the features, line box and masks of its release. Cyrillic adds one bit to each mask."""
        self.assertEqual(self.features(tt), release["features"], "features")
        self.assertEqual(self.metrics(tt), release["metrics"], "metrics")
        ranges, pages = release["masks"]
        self.assertEqual(self.masks(tt), [sorted([*ranges, 9]), sorted([*pages, 2])], "OS/2 coverage")

    def names(self, tt):
        name = tt["name"]
        for key in (0, 8, 9, 10):
            self.assertIn("Source Code Pro", name.getDebugName(key))
        for holder in ("Inconsolata Project Authors", "Adobe Systems Incorporated"):
            self.assertIn(holder, name.getDebugName(0))
        self.assertIn("Adobe", name.getDebugName(8))
        for key in (1, 4, 6, 16, 25):
            self.assertNotIn("Source", name.getDebugName(key) or "")
        self.assertEqual(name.getDebugName(5), "Version 1.002")

    def test_all(self):
        files = sorted(p for p in HOME.glob("*/*") if p.suffix in (".ttf", ".woff2"))
        baseline = json.loads(read(ROOT, "tests/fixtures/nickel-mono/released.json"))
        self.assertEqual({p.relative_to(HOME).as_posix() for p in files}, set(baseline))
        self.assertEqual(len(files), 36)
        for path in files:
            with self.subTest(path=path.name), font_at(path) as tt:
                self.coverage(tt)
                self.layout(tt)
                key = path.relative_to(HOME).as_posix()
                self.assertEqual(released(tt), baseline[key]["digests"], "released characters")
                self.kept(tt, baseline[key])
                self.assertEqual(len(tt.getBestCmap()), 1391)
                self.names(tt)

    def test_released_control(self):
        self.assertEqual({p.name for p in OLD.iterdir()}, {*RELEASED, "OFL.txt", "released.json"})
        for name, digest in RELEASED.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((OLD / name).read_bytes()).hexdigest(), digest)
                with font_at(OLD / name) as old:
                    self.assertEqual(old["name"].getDebugName(5), "Version 1.001")
                    with self.assertRaisesRegex(AssertionError, "missing Cyrillic"):
                        self.coverage(old)

    def test_sources(self):
        with font_at(HOME / "variable/NickelMono[wght].ttf") as roman, font_at(DONOR) as donor, \
                font_at(HOME / "variable/NickelMono-Italic[wght].ttf") as italic:
            self.sources(roman, donor)
            self.regional(roman, donor)
            self.slanted(roman, italic)

    def test_statics(self):
        labels = dict(zip(WEIGHTS, "ExtraLight Light Regular Medium SemiBold Bold ExtraBold Black".split()))
        for slope in ("", "Italic"):
            with font_at(HOME / f"variable/NickelMono{'-' * bool(slope)}{slope}[wght].ttf") as tt:
                for w, label in labels.items():
                    style = slope if slope and w == 400 else label + slope
                    with self.subTest(style=style), font_at(HOME / f"ttf/NickelMono-{style}.ttf") as fixed:
                        self.same_ink(tt, w, fixed)

    def test_web(self):
        pairs = {p.stem: p for p in (HOME / "ttf").glob("*.ttf")}
        pairs["NickelMono-Variable"] = HOME / "variable/NickelMono[wght].ttf"
        pairs["NickelMono-VariableItalic"] = HOME / "variable/NickelMono-Italic[wght].ttf"
        self.assertEqual({p.stem for p in (HOME / "woff2").iterdir()}, set(pairs))
        self.assertEqual(len(pairs), 18)
        for stem, path in pairs.items():
            with self.subTest(stem=stem), font_at(path) as tt, font_at(HOME / f"woff2/{stem}.woff2") as web:
                self.same_file(tt, web)

    def regional(self, tt, donor):
        """The regional letter of both languages is the donor's Serbian form."""
        given = drawn(donor)["б sr"]
        for lang in ("sr", "mk"):
            own = drawn(tt)["б " + lang]
            for target, source in MASTERS.items():
                self.fitted(points(outline(tt.getGlyphSet(location={"wght": target}), own)),
                            points(outline(donor.getGlyphSet(location={"wght": source}), given)), "regional б")

    def slanted(self, roman, italic):
        """Each italic letter is the upright one, sheared about half the x-height."""
        slope, pivot = math.tan(math.radians(-italic["post"].italicAngle)), 468
        upright, leaning = drawn(roman), drawn(italic)
        for w in MASTERS:
            a, b = (f.getGlyphSet(location={"wght": w}) for f in (roman, italic))
            for c in upright:
                expected, found = points(outline(a, upright[c])), points(outline(b, leaning[c]))
                self.assertEqual(len(expected), len(found), (c, w, "slant"))
                for (x, y), (u, v) in zip(expected, found):
                    self.assertAlmostEqual(y, v, delta=0.6, msg=(c, w, "slant"))
                    self.assertAlmostEqual(x + slope * (y - pivot), u, delta=1.6, msg=(c, w, "slant"))

    def same_ink(self, tt, w, fixed, letters=None):
        """Every static letter inks the area of the variable font's letter at its weight, along the same outline."""
        whole, flat, a, b = tt.getGlyphSet(location={"wght": w}), fixed.getGlyphSet(), drawn(tt), drawn(fixed)
        for c in letters or a:
            x, y = outline(whole, a[c]), outline(flat, b[c])
            self.assertLess(differing(x, y), INK, (c, "static"))
            self.assertLess(straying(y, x), 2, (c, "static"))

    def same_file(self, tt, web):
        """A web font draws every letter exactly as its desktop file."""
        a, b = drawn(tt), drawn(web)
        self.assertEqual(a, b, "web")
        for place in [{"wght": w} for w in WEIGHTS] if "fvar" in tt else [{}]:
            left, right = (f.getGlyphSet(location=place) for f in (tt, web))
            for c in a:
                self.assertEqual(drawing(outline(left, a[c])), drawing(outline(right, b[c])), (c, place, "web"))

    def test_planted_faults(self):
        path = HOME / "ttf/NickelMono-Regular.ttf"
        with font_at(path) as tt:
            cmap = tt.getBestCmap()
            tt["hmtx"][cmap[ord("ж")]] = CELL + 1, 0
            with self.assertRaises(AssertionError):
                self.coverage(tt)
        with font_at(path) as tt:
            name = tt.getBestCmap()[ord("щ")]
            tt["glyf"][name].coordinates.translate((60, 0))
            tt["hmtx"][name] = CELL, tt["hmtx"][name][1] + 60
            with self.assertRaises(AssertionError):
                self.coverage(tt)
        variable = HOME / "variable/NickelMono[wght].ttf"
        with font_at(variable) as tt, font_at(DONOR) as donor:
            names = {ord("ш"): "uni0449", ord("щ"): "uni0448"}
            for table in tt["cmap"].tables:
                table.cmap.update({cp: name for cp, name in names.items() if cp in table.cmap})
            with self.assertRaisesRegex(AssertionError, "source"):
                self.sources(tt, donor)
            with font_at(path) as fixed, self.assertRaisesRegex(AssertionError, "static"):
                self.same_ink(tt, 400, fixed)
        with font_at(path) as tt:
            from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
            addOpenTypeFeaturesFromString(tt, "languagesystem cyrl dflt; feature kern { pos uni0413 uni0410 -50; } kern;",
                                          tables=["GPOS"])
            with self.assertRaises(AssertionError):
                self.layout(tt)
        with font_at(path) as tt:
            before = released(tt)
            tt["glyf"]["A"].coordinates[0] = tuple(v + 1 for v in tt["glyf"]["A"].coordinates[0])
            self.assertNotEqual(released(tt), before)

    def test_planted_drawings(self):
        """A fault in one italic, static or web font fails, although it keeps its cell, box and advance."""
        def bent(tt):
            """Move one inner point of ж."""
            glyph = tt["glyf"]["uni0436"]
            xs, ys = zip(*glyph.coordinates)
            inner = [i for i, (x, y) in enumerate(glyph.coordinates) if min(xs) < x < max(xs) and min(ys) < y < max(ys)]
            x, y = glyph.coordinates[inner[0]]
            glyph.coordinates[inner[0]] = x + 150, y
        roman, italic = (HOME / f"variable/NickelMono{x}[wght].ttf" for x in ("", "-Italic"))
        with font_at(roman) as a, font_at(italic) as b:
            bent(b)
            with self.assertRaisesRegex(AssertionError, "slant"):
                self.slanted(a, b)
        for style in ("Black", "BoldItalic"):
            source, w = (italic, 700) if "Italic" in style else (roman, 900)
            with font_at(source) as tt, font_at(HOME / f"ttf/NickelMono-{style}.ttf") as fixed:
                bent(fixed)
                with self.assertRaisesRegex(AssertionError, "static"):
                    self.same_ink(tt, w, fixed)
        # Every point counts, also in the thinnest strokes, where a bend covers little ink.
        with font_at(roman) as tt, font_at(HOME / "ttf/NickelMono-ExtraLight.ttf") as fixed:
            glyph = fixed["glyf"]["uni0436"]
            self.assertGreater(len(glyph.coordinates), 40)
            for i, (x, y) in enumerate(list(glyph.coordinates)):
                glyph.coordinates[i] = x, y + 20
                with self.assertRaisesRegex(AssertionError, "static"):
                    self.same_ink(tt, 200, fixed, "ж")
                glyph.coordinates[i] = x, y
            self.same_ink(tt, 200, fixed, "ж")
        for stem in ("ttf/NickelMono-BoldItalic", "variable/NickelMono-Italic[wght]"):
            web = "NickelMono-VariableItalic" if "variable" in stem else Path(stem).name
            with font_at(HOME / f"{stem}.ttf") as tt, font_at(HOME / f"woff2/{web}.woff2") as copy:
                bent(copy)
                with self.assertRaisesRegex(AssertionError, "web"):
                    self.same_file(tt, copy)

    def test_planted_layout(self):
        """One language with a wrong б, one lost feature and one lost mask bit each fail."""
        baseline = json.loads(read(ROOT, "tests/fixtures/nickel-mono/released.json"))
        with font_at(HOME / "ttf/NickelMono-BoldItalic.ttf") as tt:
            table = tt["GSUB"].table
            cyrillic = next(r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == "cyrl")
            kept = cyrillic.LangSysRecord
            for tag in ("MKD ", "SRB "):
                cyrillic.LangSysRecord = [r for r in kept if r.LangSysTag != tag]
                self.assertEqual(len(cyrillic.LangSysRecord), len(kept) - 1)
                with self.assertRaisesRegex(AssertionError, "regional"):
                    self.coverage(tt)
        with font_at(HOME / "variable/NickelMono[wght].ttf") as tt, font_at(DONOR) as donor:
            for lookup in tt["GSUB"].table.LookupList.Lookup:
                for sub in lookup.SubTable:
                    mapping = getattr(sub, "mapping", {})
                    if "uni0431" in mapping:
                        mapping["uni0431"] = "uni0432"
            with self.assertRaisesRegex(AssertionError, "regional"):
                self.regional(tt, donor)
        for key in ("ttf/NickelMono-BoldItalic.ttf", "woff2/NickelMono-Light.woff2"):
            for tag in ("ss01", "ss02", "ss03", "zero", "dlig", "frac"):
                with self.subTest(key=key, tag=tag), font_at(HOME / key) as tt:
                    for record in tt["GSUB"].table.FeatureList.FeatureRecord:
                        if record.FeatureTag == tag:
                            record.Feature.LookupListIndex, record.Feature.LookupCount = [], 0
                    with self.assertRaisesRegex(AssertionError, "features"):
                        self.kept(tt, baseline[key])
            for field, bit in (("ulUnicodeRange1", 9), ("ulCodePageRange1", 2), ("ulCodePageRange1", 3)):
                with self.subTest(key=key, bit=bit), font_at(HOME / key) as tt:
                    setattr(tt["OS/2"], field, getattr(tt["OS/2"], field) ^ 1 << bit)
                    with self.assertRaisesRegex(AssertionError, "coverage"):
                        self.kept(tt, baseline[key])

    def test_publication_from_release(self):
        """The reviewed inventory replays from the 1.001 release and gives exactly the committed 1.002 files."""
        import subprocess
        import tempfile
        import nickel
        reviewed = subprocess.check_output(["git", "cat-file", "blob", f"{PUBLISHED}:{nickel.PROOF}"], cwd=ROOT)
        proof = json.loads(reviewed)
        self.assertEqual(proof.keys(), nickel.OUTPUTS)
        self.assertEqual(json.loads(read(ROOT, nickel.PROOF)).keys(), nickel.OUTPUTS)

        def commit(folder, revision):
            for key, digests in proof.items():
                (folder / key).parent.mkdir(parents=True, exist_ok=True)
                if revision == PRIOR and digests[0] is None:
                    continue
                (folder / key).write_bytes(subprocess.check_output(["git", "cat-file", "blob", f"{revision}:{key}"], cwd=ROOT))
        with tempfile.TemporaryDirectory() as tmp:
            live, prior, stage = (Path(tmp) / name for name in ("live", "prior", "stage"))
            for folder, revision in ((live, PRIOR), (prior, PRIOR), (stage, PUBLISHED)):
                commit(folder, revision)
            (live / nickel.PROOF).parent.mkdir(parents=True)
            (live / nickel.PROOF).write_bytes(reviewed)
            nickel.run(live, prior, stage)
            for key, (_, digest) in proof.items():
                self.assertEqual(hashlib.sha256((live / key).read_bytes()).hexdigest(), digest, key)

    def test_words(self):
        for path in (FAMILY / "docs/README.md", FAMILY / "specimen/index.html", ROOT / "site/nickel-mono/index.html"):
            with self.subTest(path=path.parent.name):
                text = path.read_text(encoding="utf-8")
                self.assertIn(REVIEW, text)
                self.assertIn("1,391", text)
                self.assertIn("Source Code Pro", text)
        notice = (FAMILY / "OFL.txt").read_text(encoding="utf-8")
        for line in ("Copyright 2006 The Inconsolata Project Authors (https://github.com/cyrealtype/Inconsolata)",
                     "Copyright 2010, 2012 Adobe Systems Incorporated (http://www.adobe.com/), with Reserved Font Name 'Source'."):
            self.assertIn(line, notice.splitlines()[:2])
        for copy in ("site/nickel-mono/OFL.txt", "system/licences/nickel-mono/OFL.txt"):
            self.assertEqual((ROOT / copy).read_text(encoding="utf-8"), notice, copy)
        guide = (ROOT / "docs/collection/README.md").read_text(encoding="utf-8")
        self.assertIn("Inconsolata + Source Code Pro", guide)
        self.assertNotRegex(guide, r"no Cyrillic in [^;.]*Nickel Mono")


if __name__ == "__main__":
    unittest.main()
