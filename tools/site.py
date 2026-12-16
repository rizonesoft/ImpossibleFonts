"""Build the specimen site from family sources or check it without writing."""
import argparse
import fcntl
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
from urllib.parse import unquote, urlparse

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
NAV = ('\n<div style="font:14px/1.4 system-ui,sans-serif;background:#16171a;color:#eceae4;padding:9px 20px">'
       '<a href="../" style="color:inherit;text-decoration:none">&larr; All Impossible OS fonts</a></div>')
REGULAR = {"bismuth": "Bismuth8x12-Regular", "francium": "Francium-Medium", "silicon": "SiliconText-Regular"}
EXTRA = {"indium": ["Indium-SemiBold", "IndiumDisplay-SemiBold"],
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


def files(folder):
    if plain(folder, directory=True, optional=True):
        for item in sorted(folder.iterdir()):
            if stat.S_ISDIR(item.lstat().st_mode):
                yield from files(item)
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
    def __init__(self, path, data):
        super().__init__()
        text = decode(path, data)
        self.starts = []
        self.feed(text)
        self.close()
        require(len(self.starts) == 1 and "All Impossible OS fonts" not in text, path, "expected one body without navigation")
        line, col, tag = self.starts[0]
        offset = sum(len(part) + 1 for part in text.split("\n")[:line-1]) + col + len(tag)
        self.published = (text[:offset] + NAV + text[offset:]).encode()

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.starts.append((*self.getpos(), self.get_starttag_text()))


def source_name(slug, filename):
    if slug in {"argon", "germanium", "gold"}:
        return filename.replace("-VF.", "[wght].")
    return filename


def webfont(path, data, sample=None):
    try:
        require(data[:4] == b"wOF2" and int.from_bytes(data[8:12], "big") == len(data), path, "bad WOFF2 header")
        with TTFont(io.BytesIO(data), recalcTimestamp=False) as font:
            require(any(t.cmap for t in font["cmap"].tables) and font["maxp"].numGlyphs, path, "empty font")
            if sample is not None:
                chars = set(map(ord, sample + "\u200d"))
                require(chars <= font.getBestCmap().keys() and "COLR" in font, path, "missing colour sample")
                sub = subset.Subsetter()
                sub.populate(unicodes=chars)
                sub.subset(font)
                out = io.BytesIO()
                font.save(out)
                return out.getvalue()
            for tag in font.reader.keys():
                font.getTableData(tag)
    except Exception as exc:
        raise ValueError(f"{path}: cannot decode font: {exc}") from exc
    return data


def validate_card(index, text, slug, name, version):
    cards = text.split(f'id="{slug}"')
    require(len(cards) == 2, index, f"missing or duplicate card for {slug}")
    card = cards[1].split("</article>")[0]
    require(re.findall(r'<span class="file">([^<]*)</span>', card) == [f"Version {version}"],
            index, f"expected {slug} version {version}")
    if slug != "tellurium-mono":
        label = name if slug != "tungsten-dings" else "Tungsten Dings, Tungsten Dings 2, Tungsten Dings 3"
        versions = re.findall(r"&lt;!-- " + re.escape(label) + r" \(([^)]+)\)", text)
        require(versions == [version], index, f"expected {slug} fontconfig version {version}")


def sources():
    catalogue = ROOT / "pack/families.json"
    manifest = ROOT / "pack/site.json"
    families = load(catalogue)["families"]
    copies = load(manifest)
    site = ROOT / "site"
    assets = site / "assets/fonts"
    index = site / "index.html"
    text = decode(index, read(index))
    require(".zip" not in text.lower(), index, "unpublished archive reference")
    slugs = [f["slug"] for f in families]
    require(slugs and all(re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", s) and s != "assets" for s in slugs)
            and len(set(slugs)) == len(slugs), catalogue, "invalid or duplicate slug")
    require(set(slugs) == copies.keys(), manifest, "families differ from catalogue")
    outputs = {}
    managed = [assets]

    def add(path, data):
        require(path not in outputs, path, "duplicate destination")
        outputs[path] = data

    for f in families:
        slug = f["slug"]
        name = f["name"]
        prefix = name.replace(" ", "")
        require(re.fullmatch("[A-Za-z0-9]+", prefix), catalogue, "unsafe family name")
        validate_card(index, text, slug, name, f["version"])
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
                    data = Specimen(path, data).published
                if path.suffix == ".woff2":
                    canonical = fonts / source_name(slug, path.name)
                    require(not plain(canonical, optional=True), manifest, f"unmapped copy {path}")
                add(dest / path.relative_to(spec), data)
        require(dest / "index.html" in outputs, spec / "index.html", "missing specimen")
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
            sample = re.findall(r"""<p class="sample fixed" style="font-family:'Neon'">([^<]+)</p>""", text)
            require(len(sample) == 1 and sample[0].strip(), index, "missing Neon sample")
            data = webfont(path, data, sample[0])
        add(assets / (regular + ".woff2"), data)
        for face in EXTRA.get(slug, []):
            add(assets / (face + ".woff2"), read(fonts / (face + ".woff2")))
    return outputs, managed


def check_links(page, data, paths, checker):
    """Preflight the offline checker's references without probing targets."""
    text = re.sub(r'<(pre|code)\b.*?</\1>', '', decode(page, data), flags=re.S | re.I)
    refs = [m.group(3) for m in checker["ATTR"].finditer(text)]
    refs += checker["URL"].findall(text) + checker["IMPORT"].findall(text)
    refs += [h for h in checker["A"].findall(text) if not urlparse(h).scheme and not h.startswith("//")]
    for ref in refs:
        parts = [s.strip().split(" ")[0] for s in ref.split(",")] if "," in ref and " " in ref else [ref]
        for part in parts:
            if part.startswith(("#", "data:")):
                continue
            url = urlparse(part)
            path = unquote(url.path)
            require(not url.scheme and not url.netloc and "\\" not in path and not path.startswith("/"),
                    page, f"unsafe reference {part}")
            target = Path(os.path.normpath(page.parent / path))
            if path.endswith("/"):
                target /= "index.html"
            require(target in paths, page, f"invalid local reference {part}")


def publish(path, data):
    staging = ROOT / "build"
    plain(staging, directory=True, optional=True)
    staging.mkdir(exist_ok=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    stage = None
    try:
        with tempfile.NamedTemporaryFile(dir=staging, prefix="site-", delete=False) as tmp:
            stage = Path(tmp.name)
            tmp.write(data)
            os.fchmod(tmp.fileno(), 0o644)
        os.replace(stage, path)
    except OSError as exc:
        raise OSError(f"{path}: {exc}") from exc
    finally:
        if stage:
            stage.unlink(missing_ok=True)


def run(build):
    site = ROOT / "site"
    existing = set(files(site))
    outputs, managed = sources()
    extras = sorted(p for p in existing - outputs.keys() if any(p.is_relative_to(d) for d in managed))
    require(not extras, extras[:1], "unexpected output")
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
    print(f"{len(managed)-1} specimens current, {count} pages and stylesheets, {refs} references")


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
