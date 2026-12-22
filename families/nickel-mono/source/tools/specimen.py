"""specimen.py nickel OUTDIR -- writes the Nickel Mono specimen page (index.html).
(Adapted from Cobalt Mono's specimen script; the page layout is shared across the collection.)"""
import sys, json, html
from pathlib import Path
from fontTools.ttLib import TTFont

fam, outdir = sys.argv[1], sys.argv[2]


def cps(path):
    return sorted(TTFont(path).getBestCmap())


def pad(lines):
    w = max(len(l) for l in lines)
    return [l + " " * (w - len(l)) for l in lines]


def box(rows, w):
    """rows of plain strings inside a rounded frame of inner width w"""
    return ["│ " + r + " " * (w - len(r)) + " │" for r in rows]


DASH = ["╭─ top " + "─" * 28 + "╮"]
inner = len(DASH[0]) - 4
DASH += box(["cpu  ▁▂▃▅▆▇█▇▅▃▂▁▂▃▅▇   42%",
             "mem  ████████████▋░░░░  7.9G",
             "net  ⣀⣠⣤⣴⣶⣾⣿⣷⣦⣄⣀⣠⣴⣾⣿  1.2M"], inner)
DASH += ["├─────────┬──────────┬" + "─" * (inner - 19) + "┤"]
cols = [("4021", "node", "▓▓▓▒▒░  31%"), ("1187", "postgres", "▓▓▒░░░  18%"), ("2210", "nginx", "▓░░░░░   4%")]
for a, b, c in cols:
    DASH.append("│ " + a.ljust(7) + " │ " + b.ljust(8) + " │ " + c.ljust(inner - 21) + " │")
DASH += ["╞═════════╧══════════╧" + "═" * (inner - 19) + "╡"]
DASH += box(["┏━━┓ ┌┄┄┐ ╔══╗ ╲╱ ✔ ok  ✘ 2", "┗━━┛ └┄┄┘ ╚══╝ ╱╲ ⚡ fast ⎇ main"], inner)
DASH += ["╰" + "─" * (inner + 2) + "╯"]

# prompt: list of lines, each a list of [text, class]
PROMPT = [
    [["\ue0b6", "s1t"], [" \ue0a2 ~/src/impossible ", "s1"], ["\ue0b0", "a12"], [" \ue0a0 main ✔ ", "s2"], ["\ue0b0", "a2"], [" ", ""]],
    [["❯ ", "acc"], ["git status", ""]],
    [["On branch main  ⎇ origin/main", ""]],
    [["  modified:  fonts/cobalt.ttf  ✘", ""]],
    [["  new file:  docs/README.md    ✚", ""]],
    [["\ue0b2", "a0"], [" ⚡ 0.8s ", "s3"], ["\ue0b1", "s3"], [" \ue0a1 12 ", "s3"], ["\ue0b4", "s3t"], [" \ue0bc\ue0be ", ""]],
    [["➜ ", "acc"], ["make check && echo ", ""], ["✓", "acc"]],
]
CODE = [
    "fn main() -> Result<(), Error> {",
    "    let ok = a != b && c >= 0x10;",
    "    let xs = v.iter().map(|i| i * 2);",
    "    if n <= 0 || n === 1 { return; }",
    "    // 0O 1lI| {}[]() => :: |> <!--",
    "}",
]
CYRILLIC = [
    "Съешь же ещё этих мягких французских булок.",
    "Щастям б’єш жук їх глицю в фон й ґедзь пріч.",
    "Ў рудога вераб’я ў сховішчы пад фатэлем ляжаць нейкія гаючыя зёлкі.",
    "Жълтата дюля беше щастлива.",
    "Љубазни фењерџија чађавог лица хоће да ми покаже штос.",
    "Ѕидарски пејзаж: шугав билмез со чудење џвака ќофте.",
    'if (привет == "мир") { return 0; }  // ок',
]
CHARTS = [
    "▁▂▃▄▅▆▇█  ▏▎▍▌▋▊▉█  ▀▄▌▐▖▗▘▝",
    "🬞🬭🬰🬹🬸🬴 🬀🬁🬂🬃🬄🬅🬆  sextants",
    "░░▒▒▓▓██  🮌🮍🮎🮏 🮐🮑🮒🮔  shades",
    "🮜🮝🮞🮟 🮘🮙  🮠🮡🮢🮣🮤🮥🮦🮧🮨🮩🮪🮫🮬🮭🮮🮯",
    "⡀⡄⡆⡇⣇⣧⣷⣿⣾⣶⣦⣤⣠⣀  braille graph",
]

SUBST = {
    "cobalt": """<alias binding="same">
  <family>Courier New</family>
  <accept><family>Cobalt Mono</family></accept>
</alias>""",
    "nickel": """<alias binding="same">
  <family>Consolas</family>
  <accept><family>Nickel Mono</family></accept>
</alias>""",
    "tellurium": """<alias binding="same">
  <family>Terminal</family>
  <accept><family>Tellurium Mono</family></accept>
</alias>
<alias binding="same">
  <family>monospace</family>
  <prefer><family>Tellurium Mono</family></prefer>
</alias>""",
}
LIC = {
    "nickel": "Copyright 2006 The Inconsolata Project Authors (https://github.com/cyrealtype/Inconsolata). Copyright 2010, 2012 Adobe Systems Incorporated (http://www.adobe.com/), with Reserved Font Name 'Source'. Modifications (c) 2026 Rizonetech / Impossible OS.",
    "cobalt": "Copyright 2026 The Cousine Project Authors. Modifications (c) 2026 Rizonetech / Impossible OS.",
    "tellurium": "Copyright (c) 2019 - Present, Microsoft Corporation, with Reserved Font Name Cascadia Code. Modifications (c) 2026 Rizonetech / Impossible OS.",
}

F = {
 "nickel": dict(
    title="Nickel Mono specimen", name="Nickel Mono", base="Inconsolata", lh="normal",
    replaces="Consolas", built="Inconsolata, with Cyrillic from Source Code Pro",
    search=("A type specimen for Nickel Mono, the Impossible OS monospaced font for text set in Consolas, built on "
            "Inconsolata. Two terminal panes compare it with Inconsolata on the same text, with a weight slider, italic "
            "and feature switches, then a glyph map, weights, sizes and install notes. Font specimen, type tester."),
    lede="Nickel Mono follows the Consolas grid for spacing characters. The 25 combining accents take no extra cell. Eight weights include obliques, Cyrillic, box drawing, blocks, Braille and Powerline. No native reader has reviewed the Cyrillic letters.",
    newfiles=[("NickelMono-Variable", "200 900", "normal"), ("NickelMono-VariableItalic", "200 900", "italic")],
    basefiles=[("Inconsolata-VF", "200 900", "normal")],
    newcmap=Path(__file__).resolve().parents[2] / "fonts/variable/NickelMono[wght].ttf",
    basecmap=Path(__file__).resolve().parents[1] / "base/Inconsolata[wdth,wght].ttf",
    weights=[(200, "ExtraLight"), (300, "Light"), (400, "Regular"), (500, "Medium"), (600, "SemiBold"),
             (700, "Bold"), (800, "ExtraBold"), (900, "Black")], variable=True,
    features=[("ss02", "Plain zero (ss02)"), ("ss01", "Raised * ~ ^ (ss01)"), ("ss03", "Slanted quotes (ss03)")],
    stats=[("509", "characters added"), ("1", "cell per spacing glyph"), ("1,391", "characters per style"), ("16", "styles plus 2 variable fonts")],
    improve=[
        ("Consolas spacing comparison", "The shared spacing characters follow the terminal grid. Check combining accents separately when moving text between editors."),
        ("Box drawing on the Consolas cell", "All 128 box characters and 32 blocks redrawn to fill the full line, so frames and bars join between rows."),
        ("Braille and legacy symbols", "All 256 Braille patterns for terminal graphs, plus 118 sextants, fills and diagonals that Inconsolata lacked."),
        ("Powerline and prompts", "All 20 Powerline pieces and the prompt symbols shell themes use, at every weight."),
        ("Cyrillic", "96 letters for Russian, Ukrainian, Belarusian, Bulgarian, Serbian and Macedonian, with the Serbian and Macedonian form of б. There are no Bulgarian forms. No native reader has reviewed the Cyrillic letters."),
        ("Italics", "Nickel Mono adds an oblique style while keeping box and block characters upright."),
    ],
    colors=dict(bg="light-dark(#f4f5f3,#121514)", ink="light-dark(#151a18,#e6ebe8)", band="light-dark(#4b5752,#2b3430)",
                bandink="#f3f6f4", soft="light-dark(#ffffff,#1a201d)", acc="light-dark(#0f7d63,#4fd1ad)", line="light-dark(#c8cfcb,#2f3a35)"),
 ),
 "cobalt": dict(
    title="Cobalt Mono specimen", name="Cobalt Mono", base="Cousine", lh=2320 / 2048,
    replaces="Courier New", built="Cousine",
    search=("A type specimen for Cobalt Mono, the Impossible OS monospaced font that replaces Courier New. "
            "Two terminal panes compare it with Cousine, its base, on the same text, with controls for size, "
            "style and features, then a glyph map, styles, sizes and install notes. Font specimen, type tester."),
    lede="The Impossible OS monospaced font. It shares 2,054 of 2,256 advances with Courier New and adds complete box drawing, "
         "blocks, Braille, Powerline and prompt symbols.",
    newfiles=[("CobaltMono-Regular", 400, "normal"), ("CobaltMono-Italic", 400, "italic"),
              ("CobaltMono-Bold", 700, "normal"), ("CobaltMono-BoldItalic", 700, "italic")],
    basefiles=[("Cousine-Regular", 400, "normal"), ("Cousine-Italic", 400, "italic"),
               ("Cousine-Bold", 700, "normal"), ("Cousine-BoldItalic", 700, "italic")],
    newcmap="work/cobalt/CobaltMono-Regular.ttf", basecmap="base/cousine/Cousine-Regular.ttf",
    weights=[(400, "Regular"), (700, "Bold")], variable=False,
    features=[("zero", "Slashed zero"), ("ss01", "Plain zero (Courier New look)")],
    stats=[("537", "characters added"), ("0", "widths changed"), ("2,819", "characters per style"), ("4", "styles")],
    improve=[
        ("Box drawing that joins", "All 128 box characters, on the true centre of the cell. Cousine had 40, sitting low, so frames broke between rows."),
        ("Every block and shade", "All 32 block elements. Shades redrawn so stacked rows tile with no seam."),
        ("Braille and legacy symbols", "256 Braille patterns for terminal graphs, plus 118 sextants, fills and diagonals."),
        ("Powerline and prompts", "All 20 Powerline pieces and 31 prompt symbols, drawn at the font's own weight."),
        ("Three zeros", "Dotted by default, slashed with zero, plain Courier New style with ss01."),
    ],
    colors=dict(bg="light-dark(#ffffff,#071233)", ink="light-dark(#0b1330,#e8edff)", band="light-dark(#1740d0,#0f2a86)",
                bandink="#ffffff", soft="light-dark(#eef2ff,#0c1a4a)", acc="light-dark(#e0461f,#ff7a54)", line="light-dark(#cdd6f5,#203a8f)"),
 ),
 "tellurium": dict(
    title="Tellurium Mono specimen", name="Tellurium Mono", base="Cascadia Code", lh=2380 / 2048,
    replaces="Terminal and the console", built="Cascadia Code",
    search=("A type specimen for Tellurium Mono, the Impossible OS terminal and console font built on Cascadia Code. "
            "Two terminal panes compare it with Cascadia Code on the same text, with a weight slider, italic and "
            "ligature switches, then a glyph map, weights, sizes and install notes. Font specimen, type tester."),
    lede="The Impossible OS terminal and console font. Ligatures only when you ask, block characters that fit "
         "the line, Powerline and prompt symbols built in.",
    newfiles=[("TelluriumMono-Variable", "200 700", "normal"), ("TelluriumMono-VariableItalic", "200 700", "italic")],
    basefiles=[("CascadiaCode-VF", "200 700", "normal"), ("CascadiaCode-Italic-VF", "200 700", "italic")],
    newcmap="work/tellurium/TelluriumMono[wght].ttf", basecmap="base/cascadia/CascadiaCode[wght].ttf",
    weights=[(200, "ExtraLight"), (300, "Light"), (400, "Regular"), (600, "SemiBold"), (700, "Bold")], variable=True,
    features=[("dlig", "Ligatures (dlig)"), ("zero", "Slashed zero"), ("ss01", "Cursive italic (ss01)"), ("ss20", "Alternate control pictures (ss20)")],
    stats=[("111", "ligature lookups moved to dlig"), ("595", "block glyphs fitted to the line"), ("67", "characters added"), ("0", "widths changed")],
    improve=[
        ("Ligatures off by default", "Code and commands show exactly as typed. Turn on dlig and you get Cascadia Code's ligatures back."),
        ("Blocks that fit the line", "Block and legacy pieces were drawn for a taller cell than modern renderers use. They now split the real line in half."),
        ("Powerline built in", "All 20 Powerline pieces, following the weight axis. Solid pieces overlap by 60 units so segments never show a hairline."),
        ("Missing legacy pieces", "31 shades, fills and diagonal lines that Cascadia Code lacked."),
        ("Prompt symbols", "16 symbols shell themes use: ➜ ✔ ✘ ✗ ⚡ ⎇ ⇒ ⌘ ⌥ ⇧ ⎋ ⌫ ★ ☆ ⚙ ✚"),
    ],
    colors=dict(bg="light-dark(#eceef1,#111317)", ink="light-dark(#15171b,#e6e8ec)", band="light-dark(#1c1f25,#23272f)",
                bandink="#eef0f3", soft="light-dark(#ffffff,#1a1d23)", acc="light-dark(#c2361f,#ff6e4f)", line="light-dark(#c9cdd4,#2e333c)"),
 ),
}[fam]

new = cps(F["newcmap"]); base = set(cps(F["basecmap"]))
import unicodedata as ud
glyphs = [[c, 0 if c in base else 1] for c in new
          if c > 0x20 and ud.category(chr(c)) not in ('Cc', 'Cf', 'Zs', 'Zl', 'Zp', 'Mn', 'Me', 'Mc')]


def face(name, files):
    out = []
    for fn, w, st in files:
        out.append(f'@font-face{{font-family:"{name}";src:url(fonts/{fn}.woff2) format("woff2");font-weight:{w};font-style:{st};font-display:block}}')
    return "\n".join(out)


C = F["colors"]
data = dict(dash=DASH, prompt=PROMPT, code=CODE, charts=CHARTS, **(dict(cyrillic=CYRILLIC) if fam == "nickel" else {}), base=sorted(base), glyphs=glyphs,
            weights=F["weights"], variable=F["variable"], features=F["features"], name=F["name"], basename=F["base"])

feat_html = "".join(f'<label class="chk"><input type="checkbox" data-f="{t}"> {html.escape(l)}</label>' for t, l in F["features"])
stats_html = "".join(f'<div class="stat"><b>{n}</b><span>{html.escape(l)}</span></div>' for n, l in F["stats"])
imp_html = "".join(f'<li><h3>{html.escape(a)}</h3><p>{html.escape(b)}</p></li>' for a, b in F["improve"])
cyr_html = '<button data-s="cyrillic" aria-pressed="false">Cyrillic</button>' if fam == "nickel" else ""
weight_ctl = (f'<label class="ctl">Weight <input id="wt" type="range" min="200" max="{900 if fam == 'nickel' else 700}" step="10" value="400"><output id="wto">400</output></label>'
              if F["variable"] else
              '<label class="ctl">Weight <select id="wt"><option value="400">Regular</option><option value="700">Bold</option></select></label>')

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{F['title']}</title>
<meta name="claude:search" content="{html.escape(F['search'])}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
{face(F['name'], F['newfiles'])}
{face(F['base'] + ' base', F['basefiles'])}
:root{{color-scheme:light dark;--bg:{C['bg']};--ink:{C['ink']};--band:{C['band']};--bandink:{C['bandink']};--soft:{C['soft']};--acc:{C['acc']};--line:{C['line']};--term:#0d1017;--tink:#e9edf5;--lh:{F['lh']}}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
.mono{{font-family:"{F['name']}",ui-monospace,monospace}}
.wrap{{max-width:1240px;margin:0 auto;padding:0 20px}}
header{{background:var(--band);color:var(--bandink);padding:28px 0 30px}}
h1{{font:700 clamp(34px,6vw,52px)/1.05 "{F['name']}",monospace;margin:0 0 10px}}
header p{{margin:0;max-width:62ch;font-size:17px;opacity:.92}}
.meta{{margin-top:8px;font-size:14px;opacity:.8}}
section{{padding:34px 0;border-top:1px solid var(--line)}}
h2{{font:700 28px/1.1 "{F['name']}",monospace;margin:0 0 16px}}
h3{{font-size:17px;margin:0 0 4px}}
.panes{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;margin-top:-6px}}
@media(max-width:760px){{.panes{{grid-template-columns:minmax(0,1fr)}}}}
.pane{{background:var(--term);color:var(--tink);border-radius:10px;overflow:hidden;border:1px solid #2a3142}}
.bar{{display:flex;justify-content:space-between;gap:8px;padding:8px 12px;background:#1a1f2b;font-size:13px;color:#aab3c5}}
.bar b{{color:#fff;font-weight:600}}
.scr{{overflow-x:auto;padding:12px 14px}}
.scr pre{{margin:0;white-space:pre;line-height:var(--lh);font-size:var(--sz,15px)}}
.miss{{display:inline-block;width:1ch;outline:1px dashed #ff8a6a;outline-offset:-2px;color:transparent}}
.s1{{background:#3a6df0;color:#fff}}.s2{{background:#e8b130;color:#111}}.s3{{background:#2f9e6e;color:#fff}}
.a12{{color:#3a6df0;background:#e8b130}}.s1t{{color:#3a6df0}}.a2{{color:#e8b130}}.a0{{color:#2f9e6e}}.a3{{color:#2f9e6e}}.s3t{{color:#2f9e6e}}.acc{{color:#ff7a54}}
.controls{{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin:16px 0 4px}}
.tabs{{display:flex;flex-wrap:wrap;gap:6px}}
button{{font:inherit;font-size:15px;min-height:44px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:var(--soft);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--band);color:var(--bandink);border-color:var(--band)}}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.ctl,.chk{{display:flex;align-items:center;gap:8px;font-size:15px;min-height:44px}}
.chk input{{width:20px;height:20px;accent-color:var(--acc)}}
input[type=range]{{width:150px;accent-color:var(--acc)}}
select{{font:inherit;font-size:16px;min-height:44px;border-radius:8px;border:1px solid var(--line);background:var(--soft);color:var(--ink);padding:0 8px}}
textarea{{width:100%;min-height:110px;font:16px/1.4 "{F['name']}",monospace;border-radius:8px;border:1px solid var(--line);background:var(--soft);color:var(--ink);padding:10px;margin-top:8px}}
.note{{font-size:14px;opacity:.75;margin:8px 0 0}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-bottom:22px}}
.stat b{{display:block;font:700 44px/1 "{F['name']}",monospace;color:var(--acc)}}
.stat span{{font-size:15px}}
ul.imp{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px 26px}}
ul.imp p{{margin:0}}
.wf div{{display:flex;gap:16px;align-items:baseline;padding:8px 0;border-bottom:1px solid var(--line)}}
.wf span{{flex:none;width:7.5em;font-size:13px;opacity:.7}}
.wf p{{margin:0;overflow-wrap:anywhere}}
.gtools{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(46px,1fr));gap:4px}}
.grid i{{font-style:normal;display:flex;align-items:center;justify-content:center;height:54px;border:1px solid var(--line);border-radius:6px;font-size:24px;position:relative;background:var(--soft)}}
.grid i.n{{border-color:var(--acc)}}
.grid i.n::after{{content:"";position:absolute;top:3px;right:3px;width:6px;height:6px;border-radius:50%;background:var(--acc)}}
#gi{{font-size:14px;min-height:22px;margin-top:10px}}
pre.code{{background:var(--term);color:var(--tink);padding:14px;border-radius:8px;overflow-x:auto;font:14px/1.45 "{F['name']}",monospace}}
footer{{padding:26px 0 40px;border-top:1px solid var(--line);font-size:14px}}
a{{color:var(--acc)}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
:focus-visible{{outline:3px solid currentColor;outline-offset:2px}}html{{scroll-padding-block:6rem 1rem}}
</style></head><body>
<header><div class="wrap">
<h1>{html.escape(F['name'])}</h1>
<p>{html.escape(F['lede'])}</p>
<p class="meta">Replaces {html.escape(F['replaces'])}. Built on {html.escape(F['built'])}. Version 1.002, SIL Open Font License 1.1.</p>
</div></header>
<main>
<section style="border-top:0;padding-top:22px"><div class="wrap">
<div class="controls">
<div class="tabs" role="group" aria-label="Sample">
<button data-s="dash" aria-pressed="true">Dashboard</button><button data-s="prompt" aria-pressed="false">Prompt</button>
<button data-s="code" aria-pressed="false">Code</button><button data-s="charts" aria-pressed="false">Blocks</button>{cyr_html}<button data-s="own" aria-pressed="false">Your text</button>
</div>
<label class="ctl">Size <input id="sz" type="range" min="10" max="28" value="15"><output id="szo">15 px</output></label>
{weight_ctl}
<label class="chk"><input type="checkbox" id="it"> Italic</label>
</div>
<div class="controls">{feat_html}</div>
<textarea id="own" hidden spellcheck="false" aria-label="Your text"></textarea>
<div class="panes" style="margin-top:12px">
<div class="pane"><div class="bar"><b>{html.escape(F['base'])}</b><span>base, unmodified</span></div><div class="scr" tabindex="0"><pre id="pb" style="font-family:'{F['base']} base',monospace"></pre></div></div>
<div class="pane"><div class="bar"><b>{html.escape(F['name'])}</b><span>1.002</span></div><div class="scr" tabindex="0"><pre id="pn" class="mono"></pre></div></div>
</div>
<p class="note">Both panes use the font's own line height, as a terminal does. Characters a font lacks show as a dashed box instead of falling back to another font. Feature switches apply to {html.escape(F['name'])} only.</p>
</div></section>

<section><div class="wrap">
<h2>What changed</h2>
<div class="stats">{stats_html}</div>
<ul class="imp">{imp_html}</ul>
</div></section>

<section><div class="wrap">
<h2>{'Weights' if F['variable'] else 'Styles'}</h2>
<div class="wf" id="wf"></div>
</div></section>

<section><div class="wrap">
<h2>Sizes</h2>
<div class="wf" id="sizes"></div>
</div></section>

<section><div class="wrap">
<h2>Glyph map</h2>
<div class="gtools"><div class="tabs" role="group" aria-label="Glyph filter">
<button data-g="new" aria-pressed="true">Added ({sum(1 for g in glyphs if g[1])})</button><button data-g="all" aria-pressed="false">All ({len(glyphs)})</button></div>
<span class="note" style="margin:0">Dotted tiles are new in {html.escape(F['name'])}. Tap a tile for its code point.</span></div>
<div class="grid mono" id="grid"></div>
<p id="gi" aria-live="polite"></p>
</div></section>

<section><div class="wrap">
<h2>Use it</h2>
<p>Desktop files, web files, full documentation and the build scripts come in the {html.escape(F['name'])} package. Substitution on Impossible OS and Linux uses fontconfig:</p>
<pre class="code" tabindex="0">{html.escape(SUBST[fam])}</pre>
</div></section>
</main>
<footer><div class="wrap">{html.escape(F['name'])} is a Modified Version of {html.escape(F['base'])} under the SIL Open Font License 1.1. {html.escape(LIC[fam])} The {html.escape(F['base'])} panes load the original font, unmodified, for comparison.</div></footer>
<script id="d" type="application/json">{json.dumps(data, ensure_ascii=False)}</script>
<script>
{{
const D=JSON.parse(document.getElementById('d').textContent);
const BASE=new Set(D.base);
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const esc=t=>t.replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
let sample='dash', feats=new Set(), wt=400, it=false, sz=15;
const runs=()=>{{
  if(sample==='prompt') return D.prompt;
  const lines=sample==='own'?$('#own').value.split('\\n'):D[sample];
  return lines.map(l=>[[l,'']]);
}};
const markBase=t=>{{let o='';for(const ch of t){{const c=ch.codePointAt(0);o+=(c<32||BASE.has(c)||ch===' ')?esc(ch):'<span class="miss" title="Not in {F['base']}: U+'+c.toString(16).toUpperCase()+'">'+esc(ch)+'</span>'}}return o}};
const draw=()=>{{
  const rs=runs();
  $('#pn').innerHTML=rs.map(l=>l.map(([t,c])=>c?`<span class="${{c}}">${{esc(t)}}</span>`:esc(t)).join('')).join('\\n');
  $('#pb').innerHTML=rs.map(l=>l.map(([t,c])=>c?`<span class="${{c}}">${{markBase(t)}}</span>`:markBase(t)).join('')).join('\\n');
  const fs=[...feats].map(f=>`"${{f}}" 1`).join(',')||'normal';
  for(const p of [$('#pn'),$('#pb')]){{p.style.fontWeight=wt;p.style.fontStyle=it?'italic':'normal';p.style.setProperty('--sz',sz+'px')}}
  $('#pn').style.fontFeatureSettings=fs;
}};
$$('[data-s]').forEach(b=>b.addEventListener('click',()=>{{
  sample=b.dataset.s;$$('[data-s]').forEach(x=>x.setAttribute('aria-pressed',x===b));
  $('#own').hidden=sample!=='own';
  if(sample==='own'&&!$('#own').value)$('#own').value='$ ls -la ~/src  # 0O 1lI\\n'+D.dash.slice(0,3).join('\\n');
  draw();
}}));
$('#own').addEventListener('input',draw);
$('#sz').addEventListener('input',e=>{{sz=+e.target.value;$('#szo').textContent=sz+' px';draw()}});
$('#wt').addEventListener('input',e=>{{wt=+e.target.value;const o=$('#wto');if(o)o.textContent=wt;draw()}});
$('#it').addEventListener('change',e=>{{it=e.target.checked;draw();wf()}});
$$('[data-f]').forEach(c=>c.addEventListener('change',()=>{{c.checked?feats.add(c.dataset.f):feats.delete(c.dataset.f);draw()}}));
const LINE='\\ue0a0 main \\ue0b0 ❯ git push ⎇ ✔  ▁▂▃▅▇█  0O1lI {{}}';
const wf=()=>{{
  $('#wf').innerHTML=D.weights.map(([w,n])=>`<div><span>${{n}}${{it?' Italic':''}} ${{w}}</span><p class="mono" style="font-weight:${{w}};font-style:${{it?'italic':'normal'}};font-size:26px">${{esc(LINE)}}</p></div>`).join('');
}};
wf();
$('#sizes').innerHTML=[9,10,11,12,13,14,16,20,28,40].map(s=>`<div><span>${{s}} px</span><p class="mono" style="font-size:${{s}}px">The quick brown fox jumps over the lazy dog. $ ls \\ue0b0 ┃ ▅▇█ ⣿ ✔</p></div>`).join('');
let gmode='new';
const grid=()=>{{
  const list=D.glyphs.filter(g=>gmode==='all'||g[1]);
  $('#grid').innerHTML=list.map(([c,n])=>`<i tabindex="0" class="${{n?'n':''}}" data-c="${{c}}">${{esc(String.fromCodePoint(c))}}</i>`).join('');
}};
grid();
$$('[data-g]').forEach(b=>b.addEventListener('click',()=>{{gmode=b.dataset.g;$$('[data-g]').forEach(x=>x.setAttribute('aria-pressed',x===b));grid()}}));
const info=e=>{{const t=e.target.closest('i');if(!t)return;const c=+t.dataset.c;$('#gi').textContent='U+'+c.toString(16).toUpperCase().padStart(4,'0')+'  '+String.fromCodePoint(c)+(t.classList.contains('n')?'  new in {F['name']}':'  also in {F['base']}')}};
$('#grid').addEventListener('click',info);$('#grid').addEventListener('focusin',info);
draw();
}}
</script>
</body></html>
"""
open(f"{outdir}/index.html", "w").write(page)
print(outdir, len(page) // 1024, "KB")
