#!/usr/bin/env python3
"""Render this repository's own identity: python3 tools/identity.py (see docs/identity.md for what it needs)

    python3 tools/identity.py          everything
    python3 tools/identity.py banner   the two banners alone, from the inputs in identity/impossible-fonts/inputs.json
    python3 tools/identity.py check    names each input or picture that changed since the banners were drawn

It writes into identity/impossible-fonts/:
  icon/icon.svg, icon/icon-small.svg    above 64 pixels, and the bolder drawing for 64 and below
  png/icon-<size>.png, icon.ico         every Windows size, each from the drawing its size takes
  banner-light.png, banner-dark.png     the README banners, 2560 x 720
  social-preview.png                    GitHub's social preview, 1280 x 640
  inputs.json                           the digest of everything that the banners show

The letters are outlines of this pack's own fonts, and every tile is set in the family it names. The wallpaper is
Impossible Wallpapers' Silk, and the wordmark is set in Plus Jakarta Sans (OFL). Both are read from GitHub at the commit
that inputs.json names, and refused when their digest differs.
"""
import argparse
import base64
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

import facts
import web

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "identity/impossible-fonts"
INPUTS = HERE / "inputs.json"
BANNERS = ("banner-light.png", "banner-dark.png")
SIZES = (16, 20, 24, 32, 48, 64, 128, 256)
SMALL_UP_TO = 64
BOLD = "SeleniumUI-Bold.ttf"
# symbol, family, atomic number, the file it is set in
TILES = (("Ar", "Argon", 18, "Argon-Regular.ttf"), ("Ti", "Titanium", 22, "Titanium-Regular.ttf"), ("Se", "Selenium UI", 34, "SeleniumUI-Regular.ttf"),
         ("Te", "Tellurium Mono", 52, "TelluriumMono-Regular.ttf"), ("Au", "Gold", 79, "Gold-Regular.ttf"), ("Cu", "Copper", 29, "Copper-Regular.ttf"),
         ("Ge", "Germanium", 32, "Germanium-Regular.ttf"), ("Ir", "Iridium", 77, "Iridium-Regular.ttf"), ("Cs", "Cesium", 55, "Cesium-Regular.ttf"),
         ("Ni", "Nickel Mono", 28, "NickelMono-Regular.ttf"), ("Pt", "Platinum", 78, "Platinum-Regular.ttf"), ("C", "Carbon", 6, "Carbon-Regular.ttf"),
         ("Si", "Silicon", 14, "SiliconText-Regular.ttf"), ("Ba", "Barium", 56, "Barium-Regular.ttf"), ("In", "Indium", 49, "Indium-Regular.ttf"))


def letter(character, x, bottom, height):
    """The glyph as a path, its ink `height` tall, centred on x and standing on `bottom`."""
    font = TTFont(ROOT / "system" / BOLD)
    glyphs = font.getGlyphSet()
    glyph = glyphs[font.getBestCmap()[ord(character)]]
    bounds = BoundsPen(glyphs)
    glyph.draw(bounds)
    left, low, right, high = bounds.bounds
    scale = height / (high - low)
    pen = SVGPathPen(glyphs, ntos=lambda value: f"{value:.2f}".rstrip("0").rstrip("."))
    glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x - scale * (left + right) / 2, bottom + scale * low)))
    return pen.getCommands()


def icon(small):
    def shade(name, top, bottom):
        return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    if small:
        body = (f'<rect x="3" y="4" width="42" height="41" rx="6" fill="#0D3C9C"/><rect x="3" y="3" width="42" height="40" rx="6" fill="url(#tile)"/>'
                f'<path d="{letter("A", 17.5, 36, 24)}" fill="#FFFFFF"/><path d="{letter("a", 34.3, 36.3, 18)}" fill="#6BEBF8"/>')
    else:
        body = ('<rect x="13" y="3.5" width="31.5" height="31.5" rx="4" fill="url(#back)"/><path d="M17 4.1H40.5" stroke="#FFFFFF" stroke-opacity=".7" stroke-linecap="round"/>'
                '<rect x="3.5" y="12.2" width="33.5" height="33" rx="4" fill="#0D3C9C"/><rect x="3.5" y="11" width="33.5" height="33" rx="4" fill="url(#tile)"/>'
                '<path d="M7.5 11.6H33" stroke="#FFFFFF" stroke-opacity=".7" stroke-linecap="round"/>'
                f'<path d="{letter("3", 9.2, 20.6, 5)}{letter("5", 12.8, 20.6, 5)}" fill="#FFFFFF" fill-opacity=".85"/>'
                f'<path d="{letter("A", 15.6, 39, 15.6)}" fill="#FFFFFF"/><path d="{letter("a", 27.8, 39.2, 11.6)}" fill="#6BEBF8"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48"><defs>{shade("tile", "#3AA0F5", "#1450C8")}{shade("back", "#6BEBF8", "#22B4E8")}</defs>{body}</svg>\n')


def uri(source, kind):
    data = source if isinstance(source, bytes) else source.read_bytes()
    return f"data:{kind};base64,{base64.b64encode(data).decode()}"


def sentence():
    return f"{facts.words(len(facts.agreed(ROOT)[0])).capitalize()} system font families for Impossible OS, built from open fonts."


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fetched(known):
    """The wallpaper and the wordmark font, by the last part of their name. A wrong digest stops everything."""
    found = {}
    for source in ("wallpapers", "wordmark"):
        one = known[source]
        for name, right in one["files"].items():
            data = web.read(f"{web.API}repos/{one['repository']}/contents/{quote(name)}?ref={one['commit']}", 8 * 1024 * 1024, 120,
                            "application/vnd.github.raw+json", os.environ.get("GH_TOKEN"))
            if digest(data) != right:
                raise ValueError(f"{one['repository']}/{name}: not the file that inputs.json names")
            found[Path(name).name] = data
    return found


def shown():
    """What the banners show of this repository: fonts, icon and text."""
    fonts = sorted({f"system/{file}" for *_, file in TILES} | {"system/SeleniumUI-Regular.ttf"})
    icons = ["identity/impossible-fonts/icon/icon.svg"]
    return {"files": {name: digest((ROOT / name).read_bytes()) for name in fonts + icons}, "text": sentence()}


def stale():
    """Each input that changed since the banners were drawn, and each banner that is not the drawn one."""
    known = json.loads(INPUTS.read_text(encoding="utf-8"))
    now = shown()
    found = [f"{name}: changed since the banners were drawn" for name in sorted(now["files"].keys() | known["files"].keys())
             if now["files"].get(name) != known["files"].get(name)]
    if now["text"] != known["text"]:
        found.append("the text of the banners is no longer true")
    for name in BANNERS:
        path = HERE / name
        if not path.is_file() or digest(path.read_bytes()) != known["pictures"].get(name):
            found.append(f"{path.relative_to(ROOT).as_posix()}: not the banner that was drawn")
    return found


def page(light, social, parts):
    ink, tag, on = ("#1B1B1B", "linear-gradient(#0067C0,#005FB8)", "#FFFFFF") if light else ("#F5F8FF", "linear-gradient(#66D0FF,#60CDFF)", "#000000")
    veil = "rgba(243,246,252,.92),rgba(243,246,252,.45) 60%,rgba(243,246,252,.2)" if light else "rgba(4,10,30,.85),rgba(4,10,30,.5) 60%,rgba(4,10,30,.3)"
    card, edge = ("rgba(255,255,255,.78)", "rgba(20,60,120,.16)") if light else ("rgba(18,30,62,.72)", "rgba(150,190,255,.2)")
    wall = uri(parts[f"silk-{'light' if light else 'dark'}.jpg"], "image/jpeg")
    tiles = TILES[:12] if social else TILES
    # one ascent for every family, so the symbols of a row stand on one line
    faces = "".join(f"@font-face{{font-family:T{i};src:url({uri(ROOT / 'system' / tile[3], 'font/ttf')});ascent-override:95%;descent-override:28%;line-gap-override:0%}}"
                    for i, tile in enumerate(tiles))
    grid = "".join(f'<div class="t{" hot" if name == "Selenium UI" else ""}"><i>{number}</i><b style="font-family:T{i}">{symbol}</b><u>{name}</u></div>'
                   for i, (symbol, name, number, _) in enumerate(tiles))
    width, height = (1280, 640) if social else (1280, 360)
    columns, cell, tall, big, label = (3, 132, 122, 56, 14) if social else (5, 104, 92, 40, 12)
    return f"""<!doctype html><meta charset="utf-8">
<style>{faces}@font-face{{font-family:'Plus Jakarta Sans';font-weight:200 800;src:url({uri(parts['PlusJakartaSans[wght].ttf'], 'font/ttf')})}}@font-face{{font-family:UI;src:url({uri(ROOT / 'system/SeleniumUI-Regular.ttf', 'font/ttf')})}}
*{{box-sizing:border-box}}body{{margin:0;width:{width}px;height:{height}px;overflow:hidden;background:linear-gradient(90deg,{veil}),url({wall}) 100% 45%/cover;
color:{ink};font-family:UI;display:flex;align-items:center;justify-content:space-between;padding:0 70px}}
.l{{flex:none;width:560px}}.r{{display:flex;gap:22px;align-items:center}}.r img{{width:76px}}
.w{{font-family:'Plus Jakarta Sans';font-weight:700;font-size:48px;letter-spacing:-.012em;line-height:1;display:flex;align-items:center;gap:15px;white-space:nowrap}}
.w span{{font-size:.74em;font-weight:800;letter-spacing:.01em;background:{tag};color:{on};padding:.2em .36em;border-radius:.17em;
box-shadow:inset 0 -2px 0 rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.22)}}p{{font-size:22px;line-height:1.4;margin:22px 0 0;opacity:.88;max-width:500px}}
{'.r{flex-direction:column;align-items:flex-start;gap:26px}.r img{width:150px}.w{font-size:60px}p{font-size:25px}' if social else ''}
.g{{display:grid;grid-template-columns:repeat({columns},{cell}px);gap:10px}}.t{{position:relative;height:{tall}px;border-radius:9px;background:{card};border:1px solid {edge};padding:8px 10px;box-shadow:0 4px 14px rgba(0,20,60,.12)}}
.t i{{font:normal 12px UI;opacity:.75;position:absolute;right:10px;top:8px}}.t b{{font-weight:400;font-size:{big}px;line-height:1.2;display:block}}
.t u{{text-decoration:none;font-size:{label}px;opacity:.85;position:absolute;left:10px;bottom:7px;white-space:nowrap}}.hot{{background:linear-gradient(#3AA0F5,#1450C8);color:#FFFFFF;border-color:transparent}}</style>
<div class="l"><div class="r"><img src="{uri(HERE / 'icon/icon.svg', 'image/svg+xml')}"><div class="w">Impossible<span>Fonts</span></div></div><p>{sentence()}</p></div><div class="g">{grid}</div>"""


def chrome():
    found = os.environ.get("CHROME") or next(iter(sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")), reverse=True)), None)
    if not found:
        raise ValueError("no Chromium: set CHROME, or run playwright install chromium-headless-shell")
    return found


def draw(names):
    """The pictures as bytes. A font that fails stops all of them."""
    from playwright.sync_api import sync_playwright
    known = json.loads(INPUTS.read_text(encoding="utf-8"))
    parts, pictures = fetched(known), {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chrome())
        for name in names:
            light, social = name == "banner-light.png", name == "social-preview.png"
            tab = browser.new_page(viewport={"width": 1280, "height": 640 if social else 360}, device_scale_factor=1 if social else 2, offline=True)
            tab.set_content(page(light, social, parts))
            if not tab.evaluate("async () => { await document.fonts.ready; const f = [...document.fonts]; return f.some(x => x.family.includes('Plus Jakarta Sans') && x.status === 'loaded') && f.every(x => x.status === 'loaded') }"):
                raise ValueError(f"{name}: a font did not load, nothing to trust in that picture")
            pictures[name] = tab.screenshot()
            tab.close()
        browser.close()
    return known, pictures


def put(path, data):
    """Replace a file as a whole."""
    draft = path.with_name(f".{path.name}.tmp")
    try:
        draft.write_bytes(data)
        os.replace(draft, path)
    except OSError as error:
        raise OSError(f"{path}: {error}") from error
    finally:
        draft.unlink(missing_ok=True)


def banner(names=BANNERS):
    """Draw the banners, and then write down what they show. A stop in between is seen by check."""
    before = shown()
    known, pictures = draw(names)
    for name, data in pictures.items():
        put(HERE / name, data)
    known.update(before, pictures={name: digest(pictures[name]) for name in BANNERS})
    put(INPUTS, (json.dumps(known, indent=1, ensure_ascii=False) + "\n").encode())


def icons():
    for folder in ("icon", "png"):
        (HERE / folder).mkdir(parents=True, exist_ok=True)
    (HERE / "icon/icon.svg").write_text(icon(False), encoding="utf-8", newline="\n")
    (HERE / "icon/icon-small.svg").write_text(icon(True), encoding="utf-8", newline="\n")
    for size in SIZES:
        source = HERE / "icon" / ("icon-small.svg" if size <= SMALL_UP_TO else "icon.svg")
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(source), "-o", str(HERE / f"png/icon-{size}.png")], check=True, timeout=60)
    with tempfile.TemporaryDirectory() as scratch:  # the frames command takes one large and one small drawing
        small = Path(scratch) / "small.png"
        subprocess.run(["rsvg-convert", "-w", "256", "-h", "256", str(HERE / "icon/icon-small.svg"), "-o", str(small)], check=True, timeout=60)
        subprocess.run([sys.executable, str(ROOT / "scripts/campaign-icon.py"), "frames", str(HERE / "png/icon-256.png"), str(small), str(HERE / "icon.ico")], check=True, timeout=60)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", nargs="?", default="all", choices=("all", "banner", "check"))
    action = parser.parse_args(argv).action
    try:
        if action == "check":
            found = stale()
            print("\n".join(found) or "the banners show the fonts of today")
            return int(bool(found))
        if action == "all":
            icons()
        banner(BANNERS if action == "banner" else (*BANNERS, "social-preview.png"))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(f"identity: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
