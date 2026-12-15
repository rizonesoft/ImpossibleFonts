# font-family-builder (Claude Code skill)

A Claude Code skill for building font families from open-source bases: naming and licence
rules, metric matching (respacing to another font's widths and line spacing), symbol cmaps,
specimens, fontconfig and Windows substitution files, validation and packaging.

## Install
Copy the `font-family-builder` folder into one of:
- `~/.claude/skills/` (available in every project), or
- `<your repo>/.claude/skills/` (that repo only; commit it to share with your team).

Claude Code finds `SKILL.md` and uses the skill when a task matches its description. You can
also ask for it by name ("use the font-family-builder skill").

## Dependencies
Python 3.9 or newer, then:
```
pip install "fonttools[woff,unicode]" brotli uharfbuzz freetype-py skia-pathops ttfautohint-py opentype-sanitizer Pillow
```
Optional:
- `pip install fontbakery` for run_checks.sh's fontbakery step
- fontconfig (`fc-match`) for test_fontconfig.py (Linux/macOS with fontconfig installed)
- `zip` is not needed; package_check.py writes zips with Python

## Folder
```
SKILL.md                  what Claude reads first: rules, workflow, script index
reference/conventions.md  naming, name table, versions, folder layout, private data
reference/licences.md     what each base licence requires; proprietary fonts as references
reference/metric-matching.md  how to match widths and line spacing, and verify it
reference/validation.md   automated and by-eye checks
reference/packaging.md    release checklist, substitution files, collection-level notes
reference/special-families.md  symbol, icon, emoji, CJK, math, bitmap, derived, variable
reference/lessons.md      mistakes that happened and how to avoid them
scripts/                  the tools (each prints its usage when run without arguments)
templates/family.json     per-family settings used by the scripts
templates/family-README.md  README skeleton for a family
```

## Quick start
```
S=~/.claude/skills/font-family-builder/scripts
cp ~/.claude/skills/font-family-builder/templates/family.json myfamily.json   # edit it
python3 $S/new_family.py build myfamily.json
# ... build fonts into build/<slug>/fonts/ttf ...
python3 $S/make_web.py build/<slug>/fonts/woff2 build/<slug>/fonts/ttf/*.ttf
python3 $S/make_specimen.py build/<slug> myfamily.json
python3 $S/make_substitution.py myfamily.json build/<slug>/substitution
sh $S/run_checks.sh build/<slug> myfamily.json
python3 $S/package_check.py build/<slug> myfamily.json --zip dist
```

## Limits
- Respacing handles TrueType (glyf) fonts, static or variable with one axis whose default is
  the axis minimum. CFF/OTF and multi-axis variable fonts need conversion or other tools.
- Windows rendering, .fon files and Office layout can't be tested on Linux; test on Windows.
- No proprietary font data is included in this skill.
