"""Build the specimen site from family sources or check it without writing."""
import argparse
import fcntl
import hashlib
import html
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import re
import runpy
import stat
import sys
import tempfile
from urllib.parse import quote, unquote, urlsplit

import html5lib
import tinycss2
from playwright.sync_api import Error as BrowserError, sync_playwright
from fontTools import subset
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facts
import showcase

ROOT = Path(__file__).resolve().parents[1]
NAV = ('\n<div role="navigation" aria-label="Collection" style="font:14px/1.4 SiteUI,system-ui,sans-serif;background:#16171a;color:#eceae4;padding:9px 20px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px 24px">'
       '<a href="../" style="color:inherit;text-decoration:none">&larr; All Impossible OS fonts</a>'
       '<span><a style="color:inherit;text-decoration:underline" '
       'href="https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/{slug}.zip">'
       'Download {name} (ZIP)</a> from the latest release. The preview may be newer.</span></div>')
REGULAR = {"bismuth": "Bismuth8x12-Regular", "francium": "Francium-Book", "silicon": "SiliconText-Regular"}
# The bar and the family view are set in Selenium UI. A shadow root takes its fonts from the page around it.
FACES = ("<style>@font-face{font-family:SiteUI;src:url(../assets/fonts/SeleniumUI-Regular.woff2) format('woff2');font-display:swap}\n"
         "@font-face{font-family:SiteUI;src:url(../assets/fonts/SeleniumUI-Semibold.woff2) format('woff2');font-weight:600;font-display:swap}</style>\n")
EXTRA = {"indium": ["Indium-SemiBold", "IndiumDisplay-SemiBold"], "selenium-ui": ["SeleniumUI-Semibold"],
         "tungsten-dings": ["TungstenDings2-Regular", "TungstenDings3-Regular"]}
LICENCES = {"OFL.txt", "LICENSE", "LICENSE.txt", "License.txt", "COPYING", "GUST-FONT-LICENSE.txt", "lppl.txt"}


def require(ok, path, reason):
    if not ok:
        raise ValueError(f"{path}: {reason}")


def plain(path, directory=False, optional=False):
    """Check each component. The checkout has no concurrent path swaps."""
    current = ROOT
    for part in path.relative_to(ROOT).parts:
        require(part != ".." and "\\" not in part, path, "unsafe path")
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            if optional:
                return False
            raise
        if directory or current != path:
            require(stat.S_ISDIR(info.st_mode), current, "expected directory")
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, current, "expected plain file")
    return True


def files(folder, directories=None):
    if plain(folder, directory=True, optional=True):
        for item in sorted(folder.iterdir()):
            if stat.S_ISDIR(item.lstat().st_mode):
                if directories is not None:
                    directories.add(item)
                yield from files(item, directories)
            else:
                plain(item)
                yield item


def read(path):
    plain(path)
    return path.read_bytes()


def load(path):
    def unique(items):
        require(len(dict(items)) == len(items), path, "duplicate key")
        return dict(items)
    try:
        return json.loads(read(path).decode(), object_pairs_hook=unique)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def decode(path, data):
    try:
        return data.decode()
    except UnicodeError as exc:
        raise ValueError(f"{path}: invalid UTF-8") from exc


class Specimen(HTMLParser):
    """Locate the real opening body, excluding comments and stylesheets."""
    def __init__(self, path, data, slug, name, view=""):
        super().__init__()
        text = decode(path, data)
        self.starts = []
        self.heads = []
        self.feed(text)
        self.close()
        require(len(self.starts) == 1 and "All Impossible OS fonts" not in text, path, "expected one body without navigation")
        line, col, tag = self.starts[0]
        offset = sum(len(part) + 1 for part in text.split("\n")[:line-1]) + col + len(tag)
        require(len(self.heads) == 1, path, "expected one closing head")
        line, col = self.heads[0]
        head = sum(len(part) + 1 for part in text.split("\n")[:line-1]) + col
        require(head < offset, path, "expected head before body")
        metadata = (f'<meta name="description" content="Explore the {name} type specimen for Impossible OS. '
                    f'See the lettering and try {name} in your browser.">\n'
                    f'<link rel="canonical" href="https://fonts.impossibleos.co/{slug}/">\n'
                    '<meta property="og:image" content="https://fonts.impossibleos.co/assets/social-preview.png">\n' + FACES)
        result = text[:head] + metadata + text[head:offset] + NAV.format(slug=slug, name=name)
        end = text.rfind("</body>")
        end = len(text) if end < offset else end
        result += (view + '\n<script src="../assets/showcase.js" defer></script>\n<!-- specimen -->' + text[offset:end] + "<!-- /specimen -->" + text[end:])
        body = document(result).find("body")
        require(body is not None and len(body) and body[0].find("a[@href='../']") is not None
                and not any(k in body.attrib for k in ("hidden", "inert")),
                path, "navigation must start the document body")
        self.published = result.encode()

    def handle_endtag(self, tag):
        if tag == "head":
            self.heads.append(self.getpos())

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.starts.append((*self.getpos(), self.get_starttag_text()))


def source_name(slug, filename):
    if slug in {"argon", "germanium", "gold"}:
        return filename.replace("-VF.", "[wght].")
    return filename


READ = set()  # The digests of the web fonts that were read. The site holds most of them two or three times.


def webfont(path, data, sample=None):
    digest = hashlib.sha256(data).digest()
    if sample is None and digest in READ:
        return data
    try:
        require(data[:4] == b"wOF2" and int.from_bytes(data[8:12], "big") == len(data), path, "bad WOFF2 header")
        with TTFont(io.BytesIO(data), recalcTimestamp=False) as font:
            require(any(t.cmap for t in font["cmap"].tables) and font["maxp"].numGlyphs, path, "empty font")
            font.ensureDecompiled()
            if sample is not None:
                chars = set(map(ord, sample + "\u200d"))
                require(chars <= font.getBestCmap().keys() and "COLR" in font, path, "missing colour sample")
                sub = subset.Subsetter()
                sub.populate(unicodes=chars)
                sub.subset(font)
                out = io.BytesIO()
                font.save(out)
                return out.getvalue()
    except Exception as exc:
        raise ValueError(f"{path}: cannot decode font: {exc}") from exc
    READ.add(digest)
    return data


def document(text):
    return html5lib.parse(text, namespaceHTMLElements=False)


def rendered_cards(index, text):
    """Read the static index as rendered. No page scripts, network or local file origin."""
    try:
        with sync_playwright() as api:
            browser = api.chromium.launch()
            try:
                page = browser.new_page(java_script_enabled=False, offline=True, service_workers="block")
                page.route("**/*", lambda route: route.abort())
                page.set_content(text, wait_until="domcontentloaded")
                cards = []
                for width in (360, 1280):
                    page.set_viewport_size({"width": width, "height": 800})
                    cards.append(page.locator("article[id]").evaluate_all("""articles => articles.map(article => [
                        article.id,
                        Array.from(article.querySelectorAll(".file"), label => {
                            if (!label.checkVisibility({opacityProperty: true, visibilityProperty: true})
                                || label.closest("[inert]") || label.querySelector("[inert]")) return null;
                            return label.innerText;
                        })
                    ])"""))
                return cards
            finally:
                browser.close()
    except BrowserError as exc:
        raise ValueError(f"{index}: Chromium label check failed: {exc}") from exc


def validate_card(index, text, views, slug, name, version):
    for cards in views:
        labels = [values for key, values in cards if key == slug]
        require(labels == [[f"Version {version}"]], index, f"expected {slug} version {version}")
    if slug != "tellurium-mono":
        label = name if slug != "tungsten-dings" else "Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3"
        versions = re.findall(r"&lt;!-- " + re.escape(label) + r" \(([^)]+)\)", text)
        require(versions == [version], index, f"expected {slug} fontconfig version {version}")


def sources(cut=True):
    """What the site consists of. Without `cut`, None stands for each font that is cut from another one, because that takes minutes."""
    catalogue = ROOT / "pack/families.json"
    manifest = ROOT / "pack/site.json"
    config = load(catalogue)
    require(isinstance(config, dict) and isinstance(config.get("families"), list), catalogue, "expected families array")
    families = config["families"]
    for number, f in enumerate(families):
        require(isinstance(f, dict) and all(isinstance(f.get(k), str) for k in ("slug", "name", "version"))
                and isinstance(f.get("licence_files"), list) and all(isinstance(x, str) for x in f["licence_files"]),
                catalogue, f"invalid family record {number}")
    copies = load(manifest)
    require(isinstance(copies, dict) and all(isinstance(v, list) and all(isinstance(x, str) for x in v)
                                              for v in copies.values()), manifest, "expected lists of copy paths")
    site = ROOT / "site"
    assets = site / "assets/fonts"
    index = site / "index.html"
    text = decode(index, read(index))
    require(".zip" not in text.lower(), index, "unpublished archive reference")
    views = rendered_cards(index, text)
    slugs = [f["slug"] for f in families]
    require(slugs and all(re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", s) and s != "assets" for s in slugs)
            and len(set(slugs)) == len(slugs), catalogue, "invalid or duplicate slug")
    require(set(slugs) == copies.keys(), manifest, "families differ from catalogue")
    outputs = {}
    managed = [assets, site / "type", site / "assets/tiles"]
    fixed = {tag: html.unescape(sample).strip() for tag, sample in
             re.findall(r"""<p class="sample fixed" style="font-family:'T-([a-z0-9-]+)'[^"]*">([^<]+)</p>""", text)}

    def add(path, data):
        require(path not in outputs, path, "duplicate destination")
        outputs[path] = data

    for f in families:
        page = None
        slug = f["slug"]
        name = f["name"]
        prefix = name.replace(" ", "")
        require(re.fullmatch("[A-Za-z0-9]+", prefix), catalogue, "unsafe family name")
        validate_card(index, text, views, slug, name, f["version"])
        root = ROOT / "families" / slug
        spec = root / "specimen"
        fonts = root / "fonts/woff2"
        dest = site / slug
        managed.append(dest)
        for rel in copies[slug]:
            require(re.fullmatch(r"(?:f|fonts)/[A-Za-z0-9-]+(?:\[wght\])?\.woff2", rel), manifest, f"invalid path {rel}")
            filename = source_name(slug, Path(rel).name)
            add(spec / rel, read(fonts / filename))
            add(dest / rel, outputs[spec / rel])
        for path in files(spec):
            if path not in outputs:
                data = read(path)
                if path == spec / "index.html":
                    page = data
                    continue
                if path.suffix == ".woff2":
                    canonical = fonts / source_name(slug, path.name)
                    require(not plain(canonical, optional=True), manifest, f"unmapped copy {path}")
                add(dest / path.relative_to(spec), data)
        require(page, spec / "index.html", "missing specimen")
        # The view uses a font that the specimen already has, and the others stand in site/type.
        there = {hashlib.sha256(data).digest(): path for path, data in outputs.items() if data is not None and path.is_relative_to(dest) and path.suffix == ".woff2"}
        faces = {}
        for path in files(fonts):
            require(path.suffix == ".woff2", path, "expected a web font")
            data = webfont(path, read(path)) if cut else read(path)  # A broken font is named here, before the view reads it.
            place = there.get(hashlib.sha256(data).digest())
            if place is None:
                place = site / "type" / slug / path.name
                add(place, data)
            faces[path.name] = (quote(os.path.relpath(place, dest)), data)
        if slug == "neodymium":
            for part in ("SC", *(f"UI{region}" for region in showcase.REGIONS)):
                faces[f"sample Neodymium{part}.woff2"] = (f"f/Neodymium{part}.woff2", read(spec / f"f/Neodymium{part}.woff2"))
            made = showcase.mono_samples(ROOT) if cut else {path.stem.removesuffix("-Sample"): read(path) for path in sorted((site / "type" / slug).glob("*-Sample.woff2"))}
            for part, data in made.items():
                add(site / "type" / slug / f"{part}-Sample.woff2", data if cut else None)
                faces[f"sample {part}.woff2"] = (f"../type/{slug}/{part}-Sample.woff2", data)
        add(dest / "index.html", Specimen(spec / "index.html", page, slug, name, showcase.view(ROOT, slug, faces, fixed.get(slug))).published)
        licences = f["licence_files"]
        require(any(x in LICENCES for x in licences), catalogue, f"no licence for {slug}")
        for filename in licences:
            if filename == "AUTHORS" or re.fullmatch(r"CHANGES-[A-Za-z-]+\.txt", filename):
                continue
            require(filename in LICENCES, catalogue, f"unknown licence {filename}")
            data = read(root / filename)
            require(data.strip(), root / filename, "empty licence")
            add(dest / filename, data)
            add(assets / "licences" / (prefix + "-" + filename), data)
        regular = prefix + "-Regular"
        path = fonts / (REGULAR.get(slug, regular) + ".woff2")
        if slug == "neodymium":
            path = spec / "f/NeodymiumSC.woff2"
        data = read(path)
        if slug == "neon":
            sample = re.findall(r"""<p class="sample fixed" style="font-family:'T-neon','Neon'">([^<]+)</p>""", text)
            require(len(sample) == 1 and sample[0].strip(), index, "missing Neon sample")
            data = webfont(path, data, sample[0]) if cut else None
        add(assets / (regular + ".woff2"), data)
        for face in EXTRA.get(slug, []):
            add(assets / (face + ".woff2"), read(fonts / (face + ".woff2")))
    for path, data in (showcase.tiles(ROOT, fixed) if cut else dict.fromkeys(f"site/assets/tiles/{slug}.woff2" for slug in showcase.elements(ROOT)["families"])).items():
        add(ROOT / path, data)
    add(site / "assets/none.woff2", showcase.nothing() if cut else None)
    for asset in ("showcase.js", "showcase.css"):
        add(site / "assets" / asset, read(ROOT / "tools/site" / asset))
    return outputs, managed


def drift():
    """(files of the site that are not what their sources make, how many cut fonts were not made again). It takes seconds, not minutes."""
    outputs, managed = sources(cut=False)
    outputs.update(facts.pages(ROOT))
    faults = [path for path, data in outputs.items() if not plain(path, optional=True) or data is not None and read(path) != data]
    faults += [path for path in files(ROOT / "site") if path not in outputs and any(path.is_relative_to(folder) for folder in managed)]
    return sorted(path.relative_to(ROOT).as_posix() for path in faults), sum(data is None for data in outputs.values())


def css_urls(tokens):
    for token in tokens:
        if token.type == "url":
            yield token.value
        elif token.type == "function" and token.lower_name == "url":
            yield tinycss2.serialize(token.arguments).strip().strip("'\"")
        elif token.type == "function" and token.lower_name in ("image-set", "-webkit-image-set", "image"):
            for arg in token.arguments:
                if arg.type == "string":
                    yield arg.value
        elif token.type == "at-rule" and token.lower_at_keyword == "import":
            for arg in token.prelude:
                if arg.type == "string":
                    yield arg.value
        for attr in ("content", "arguments", "prelude"):
            yield from css_urls(getattr(token, attr, None) or [])


def resources(page, text, candidates, address):
    if page.suffix == ".css":
        yield from css_urls(tinycss2.parse_stylesheet(text))
        return
    for el in document(text).iter():
        if not isinstance(el.tag, str):
            continue
        require(el.tag != "base" and "srcdoc" not in el.attrib, page, "unsupported embedded base or document")
        if el.tag == "style":
            yield from css_urls(tinycss2.parse_stylesheet(el.text or ""))
        for key, value in el.items():
            key = key.split("}")[-1]
            if key == "style":
                yield from css_urls(tinycss2.parse_component_value_list(value))
            elif key in ("srcset", "imagesrcset"):
                yield from candidates(value)
            elif key in ("src", "href", "poster") or (el.tag == "object" and key == "data"):
                if el.tag == "link" and el.attrib == {"rel": "canonical", "href": address}:
                    continue
                if el.tag == "a" and urlsplit(value).scheme in ("https", "http", "mailto"):
                    continue
                yield value


def check_links(page, data, paths, checker):
    """Preflight the offline checker's references without probing targets."""
    text = decode(page, data)
    address = checker["canonical"](page.relative_to(ROOT / "site").as_posix())
    refs = list(checker["references"](text, address))
    refs.extend(resources(page, text, checker["candidates"], address))
    for part in refs:
        if part.startswith(("#", "data:")):
            continue
        url = urlsplit(part)
        path = unquote(url.path)
        require(not url.scheme and not url.netloc and "\\" not in path and not path.startswith("/"),
                page, f"unsafe reference {part}")
        target = page.parent
        for component in Path(path).parts:
            if component == "..":
                require(target != ROOT / "site", page, f"reference leaves site {part}")
                target = target.parent
            else:
                target /= component
        if path.endswith("/"):
            target /= "index.html"
        require(target in paths, page, f"invalid local reference {part}")


def leftovers():
    """What a build that was stopped left beside its places."""
    places = [*ROOT.glob(".site-*.tmp"), *(ROOT / "site").rglob(".site-*.tmp"), *ROOT.glob("families/*/specimen/**/.site-*.tmp")]
    return [path for path in places if plain(path)]


def publish(path, data):
    """Write beside the place, read it back, and only then move it there."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stage = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".site-", suffix=".tmp", delete=False) as tmp:
            stage = Path(tmp.name)
            tmp.write(data)
            os.fchmod(tmp.fileno(), 0o644)
        if stage.read_bytes() != data:
            raise OSError("what was written does not read back")
        os.replace(stage, path)
    except OSError as exc:
        raise OSError(f"{path}: {exc}") from exc
    finally:
        if stage:
            stage.unlink(missing_ok=True)


def run(build):
    site = ROOT / "site"
    left = leftovers()
    require(build or not left, left[:1], "a build stopped here, and the next one removes this file")
    for path in left:
        path.unlink()
    directories = set()
    existing = set(files(site, directories))
    outputs, managed = sources()
    parents = {d for p in outputs for d in p.parents}
    extras = sorted(p for p in (existing - outputs.keys()) | (directories - parents)
                    if any(p.is_relative_to(d) for d in managed))
    require(not extras, extras[:1], "unexpected output")
    strays = facts.strays(ROOT)
    require(not strays, ROOT, "\n".join(strays))
    outputs.update(facts.pages(ROOT))  # README.md and site/index.html with today's numbers and links.
    paths = existing | {p for p in outputs if p.is_relative_to(site)}
    checker_path = ROOT / ".codex/skills/font-family-builder/scripts/check_site.py"
    plain(checker_path)
    checker = runpy.run_path(str(checker_path))
    for path in sorted(paths):
        if path.suffix in (".html", ".css", ".woff2"):
            data = outputs[path] if path in outputs else read(path)
            if path.suffix == ".woff2":
                webfont(path, data)
            else:
                check_links(path, data, paths, checker)
    changes = [p for p, data in outputs.items() if not plain(p, optional=True) or p.read_bytes() != data]
    for path in changes:
        require(build, path, "stale or missing output")
        publish(path, outputs[path])
    if build:
        for path, data in outputs.items():
            require(read(path) == data, path, "publication did not persist")
    count, refs, errors = checker["check"](str(site))
    require(not errors, site, "\n".join(errors))
    print(f"{len(managed)-3} specimens current, {count} pages and stylesheets, {refs} references")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "check"])
    args = parser.parse_args(argv)
    try:
        fd = os.open(ROOT, os.O_DIRECTORY)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ValueError(f"{ROOT}: site command busy") from exc
            run(args.action == "build")
        finally:
            os.close(fd)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"site: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
