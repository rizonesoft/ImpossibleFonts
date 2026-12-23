<!-- guide: sources="pack/families.json#families.tellurium-mono pack/bases.json#tellurium-mono families/tellurium-mono/source/tools/build_tellurium.py" digest=06bcf429a1a0067def3850dc reviewed=2026-12-23 -->
# Tellurium Mono 1.001

[Current pack checks](../../../docs/quality/tellurium-mono.md) cover all installed faces. Earlier validation records below describe the builds tested at the time.

Tellurium Mono is the outline face for the console, shell and code editors. Built on Cascadia Code, it keeps ligatures off by default, fits block characters to the line and includes Powerline and prompt symbols.

- Weights: ExtraLight 200, Light 300, Regular 400, SemiBold 600, Bold 700, each with an Italic,
  as one variable font per slant (`fonts/variable/`, weight axis 200 to 700) and as 10 static
  files (`fonts/ttf/`). Regular, Italic, Bold and Bold Italic are style-linked.
- Web files: `fonts/woff2/` (statics, plus `TelluriumMono-Variable.woff2` and `TelluriumMono-VariableItalic.woff2`).
- Licence: SIL Open Font License 1.1, see `../OFL.txt`.
- Specimen: https://claude.ai/artifact/XgRT7D2TvqdVYvYwwuXVz7 (a copy is in `../specimen/`).

![Cascadia Code and Tellurium Mono, same text](images/tellurium-before-after.png)

## Base and licence

| | |
|---|---|
| Base | Cascadia Code 2407.024 (Aaron Bell, Mohamad Dakak, Viktoriya Grabowska, Liron Lavi Turkenich; Microsoft), variable fonts from the Google Fonts repository `ofl/cascadiacode` |
| Base licence | SIL OFL 1.1, "Copyright (c) 2019 - Present, Microsoft Corporation, with Reserved Font Name Cascadia Code." |
| What the licence requires | A Modified Version may not use the Reserved Font Name. Tellurium Mono does not: the family, full, PostScript, typographic and variation names and every file name say Tellurium Mono. "Cascadia Code" appears only in the copyright notice (which the licence requires us to keep) and in the designer, manufacturer and description credits. A build check fails if the name turns up anywhere else. |
| This font | OFL 1.1, vendor `RZNT`, version 1.001. |

The font and `OFL.txt` retain Microsoft’s copyright and Reserved Font Name statement and add "Modifications (c) 2026 Rizonetech / Impossible OS".

## What improved compared with Cascadia Code

### 1. Ligatures are off by default, and one switch away

Cascadia Code turns its programming ligatures on by default, so `!=` shows as `≠`, `>=` as `≥`
and `=>` as an arrow. Many people like that in an editor, but in a terminal it hides what was
actually typed and can confuse anyone reading logs or copying commands. Microsoft ships a second
family, Cascadia Mono, with the ligatures removed altogether.

Tellurium Mono gives you both in one family. All 111 ligature lookups were moved from `calt`
(always on) to `dlig` (Discretionary Ligatures, off until an app turns it on). What stays in `calt`
is only what the text needs to be correct: the spacing fix after `ď` and the Arabic joining forms.
Shaping was compared with HarfBuzz: Tellurium Mono's default output is identical to Cascadia Mono's,
and with `dlig` on it is identical to Cascadia Code's default.

![Ligatures off by default, on with dlig](images/tellurium-ligatures.png)

Turning ligatures on:
- CSS: `font-variant-ligatures: discretionary-ligatures;` or `font-feature-settings: "dlig" 1;`
- VS Code: `"editor.fontLigatures": "'dlig'"`
- Windows Terminal profile: `"font": { "face": "Tellurium Mono", "features": { "dlig": 1 } }`
- kitty: `font_features TelluriumMono-Regular +dlig` (and the same for the other styles)

### 2. Block characters fit the line

Cascadia Code's block elements (`▀▄█▌▐`, the eighths, sextants and the other legacy pieces) were
drawn for the tall Windows GDI cell (descent 480, ascent 2226 units). But the font tells every
modern renderer (DirectWrite, FreeType, CoreText, browsers) to use its shorter typographic line,
1900 over 480. So in Windows Terminal with built-in glyphs off, VS Code, kitty, WezTerm or a browser,
full blocks ran 326 units past the top of the row (clipped or overlapping the row above, depending on the app) and the "half" blocks split the line about 60/40 instead of in
half. Bar charts, progress bars and TUI pixel art came out uneven.

Tellurium Mono rescales 595 block and legacy-computing glyphs to the line that is really used, so
`▀` and `▄` are exact halves and stacked rows meet with no gap or overlap.

### 3. Powerline built in

Cascadia Code's plain build has no Powerline symbols; Microsoft ships them in separate "PL" and
"NF" builds. Tellurium Mono includes all 20 (U+E0A0 to U+E0A3, U+E0B0 to U+E0BF): branch, line
number, padlock, column number, solid and thin arrows, half circles, triangles and slashes. They
are drawn for the typographic line at all three master weights, so they follow the weight axis.
The solid pieces bleed 60 units past their flat edge so prompt segments join without a hairline,
and the thin pieces stay inside the cell so they never touch the next row.

### 4. Legacy computing gaps filled

31 characters Cascadia Code lacked: the half and triangular shades (U+1FB8C to U+1FB8F,
U+1FB9C to U+1FB9F), inverse and half-inverse shades (U+1FB90 to U+1FB92, U+1FB94), the two
diagonal fills (U+1FB98, U+1FB99), the 16 diagonal line pieces (U+1FBA0 to U+1FBAF) and U+1FB81.
The shade pieces are cut from Cascadia's own shade, so they match it.

### 5. Prompt symbols

16 symbols that popular shell themes (Starship, oh-my-posh, Powerlevel10k, Oh My Zsh) use and
Cascadia Code lacked: `➜ ✔ ✘ ✗ ⚡ ⎇ ⇒ ⌘ ⌥ ⇧ ⎋ ⌫ ★ ☆ ⚙ ✚`. Like the Powerline pieces, most follow
the weight axis.

![The weight range](images/tellurium-weights.png)

## Coverage

Upright: 2,493 characters, including Latin (with Vietnamese), Greek, Cyrillic, Hebrew, Arabic,
the full box-drawing, block, Braille and Symbols for Legacy Computing sets (199 of them), Powerline
and the prompt symbols. Italic: 2,122 characters; like Cascadia Code, the italic has no Hebrew or
Arabic. 67 characters were added to each.

## OpenType features

| Feature | What it does |
|---|---|
| `dlig` | Programming ligatures (`->`, `=>`, `!=`, `===`, `<=`, `::`, `|>` and about 100 more). Off by default. |
| `calt` | Only the `ď` spacing fix and Arabic forms. Always on. |
| `zero`, `ss19` | Slashed zero instead of the dotted zero |
| `ss01` (Italic) | Cursive italic `f` and `l` (also `salt`) |
| `ss02` | `~=` drawn as `≠`. Works only with `dlig` on, because it changes a ligature. |
| `ss03` (Italic) | Serbian and Bulgarian Cyrillic forms in the italic |
| `ss20` | Alternative control-picture symbols (U+2400 block) |
| `frac`, `sups`, `subs`, `numr`, `dnom`, `ordn`, `case`, `locl` | From Cascadia Code, unchanged |

## Metric compatibility

There is no outline font called Terminal to match (it is a bitmap font), so there is nothing to be
metric-compatible with. What matters for a console is that nothing moves relative to Cascadia Code,
and nothing does: a script (`source/tools/verify_metrics.py`) confirms 0 changed advance widths in
both variable fonts, every new glyph on the same 1200-unit cell, and identical vertical metrics.
A terminal profile that used Cascadia Code at a given size gets the same grid with Tellurium Mono.

## How it was checked

- Every added glyph, plus the rescaled block range, rendered at weights 200, 400 and 700 in both
  slants with the cell outlined (`checks/tellurium-*.png`) and looked at one by one. The Light,
  SemiBold and ExtraLight Italic statics were spot-checked too.
- Terminal grid renders comparing Cascadia Code and Tellurium Mono with box frames, bar charts,
  Braille graphs, sextants, Powerline prompts, diagonals and shades, at Regular, Bold Italic and
  ExtraLight, to check that pieces join across rows and columns.
- Small sizes 9 to 16 px, Regular and Light (`checks/small-tel*.png`).
- HarfBuzz shaping: default output equals Cascadia Mono; `dlig` equals Cascadia Code; the `ď` context,
  Arabic joining, italic `dlig` and `ss01`, `zero`, and the weight-dependent dollar sign at 700 all work.
- Names, weight classes, style bits and style linking dumped for all 12 font files.
- OTS (the font sanitiser Chrome and Firefox use): pass, all 12 files.
- Fontbakery `check-universal` on the variable font: 5 FAILs, all also present in Cascadia Code
  itself: a GDEF class on U+0674, some letters without an upper or lower case partner, the
  usWinAscent and usWinDescent suggestion, nested components, and the `prep` dropout setting. They
  are left as they are, because fixing the win metrics would change the console cell on Windows.
  (Cascadia Code also fails a Macintosh name-record check; Tellurium Mono no longer carries those
  old records.) One more line was an ERROR because the online name check could not be reached from
  the build machine; it is not a font problem.

## Known rough edges

- **Legacy Windows console (conhost with GDI).** GDI uses the tall win metrics (2706 units) instead
  of the typographic line. There, rescaled blocks and Powerline pieces stop 326 units below the top
  of each row, so tall blocks and prompt segments show a thin gap above them. Windows Terminal,
  VS Code, browsers, Linux and macOS terminals all use the typographic line and are fine. In Windows
  Terminal, its own built-in box and block drawing is on by default and replaces the font's pieces
  anyway.
- New glyphs (Powerline, prompt symbols, the 31 legacy pieces) have no TrueType hinting. Cascadia
  Code's own glyphs keep theirs.
- `☆` and `⌫` get a little heavy at Bold.
- Cascadia's shade (`░▒▓`) is a diagonal hatch. Where rows meet, the hatch lines have tiny breaks,
  as in Cascadia Code.
- Picture characters U+1FBB0 and up and the newer octants are not added.
- Hebrew and Arabic are upright only, as in Cascadia Code.

## Install

Choose Tellurium Mono Variable for adjustable weight. Static names stay the same. Replace the previous variable files and update saved family names and CSS local() references. Filenames, specimen aliases and URLs stay the same. Impossible OS installs the static files only.

- **Windows** Select the files in `fonts/ttf` and choose Install for all users. Apps with variation support can also use the files in `fonts/variable`.
- **Windows Terminal:** Settings, profile, Appearance, Font face: Tellurium Mono.
- **Classic console:** add Tellurium Mono to the console font list (below), sign out and in, then
  pick it in the console window's Properties, Font tab.
- **macOS:** double-click the files and choose Install.
- **Linux:** copy to `~/.local/share/fonts/` (or `/usr/share/fonts/truetype/tellurium-mono/`), then run `fc-cache -f`.
- **Web:**

```css
@font-face { font-family: "Tellurium Mono"; src: url(TelluriumMono-Variable.woff2) format("woff2"); font-weight: 200 700; font-style: normal; }
@font-face { font-family: "Tellurium Mono"; src: url(TelluriumMono-VariableItalic.woff2) format("woff2"); font-weight: 200 700; font-style: italic; }
```

## Substitution rule

Tellurium Mono is the preferred generic monospace face on Impossible OS. The collection maps Terminal to Bismuth. Use the following standalone examples only for an outline fallback without Bismuth.

**fontconfig** (Linux and Impossible OS), for example `/etc/fonts/conf.d/30-impossible-tellurium-mono.conf`:

```xml
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <!-- Terminal -> Tellurium Mono, only when the real Terminal font is not installed -->
  <alias binding="same">
    <family>Terminal</family>
    <accept><family>Tellurium Mono</family></accept>
  </alias>
  <!-- Impossible OS default for the console, shells and the generic monospace family -->
  <alias binding="same">
    <family>monospace</family>
    <prefer><family>Tellurium Mono</family></prefer>
  </alias>
</fontconfig>
```

**Windows FontSubstitutes** overrides the collection mapping and can replace even an installed original. Use only where Terminal is absent.

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]
"Terminal"="Tellurium Mono"
```

**Classic console font list** (lets conhost offer Tellurium Mono; use the next free key name of
zeros, for example `000` or `0000`):

```
[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Console\TrueTypeFont]
"000"="Tellurium Mono"
```

## Building from source

See `../source/README.md`.

## Collection review (15 December 2026)

Changed when the ten families were checked against each other:

- The ExtraLight, Light and SemiBold static fonts now set the OS/2 REGULAR flag, because their style name is Regular inside their own family (as Argon, Germanium and Indium already do).
- The zip was rebuilt with one top folder, as for every family in the collection. It also picks up the current check and doc images, which were newer than the old zip.
- Checked by script afterwards: every other font table is byte for byte the same, and no outline or advance width changed.

The collection index is the [README](../../../README.md) at the repository root.
