# Manganese Math build scripts

- `build_manganese.py`: builds Manganese Math from STIX Two Math 2.12. Usage:
  `python3 -I build_manganese.py STIXTwoMath-Regular.ttf ManganeseMath-Regular.ttf build-log.txt`.
  Cambria Math's layout values are written in it as plain numbers; it reads no Microsoft file.
  Needs fontTools and skia-pathops.
- `make_woff2.py`: writes the WOFF2 web font.
- `mathtest.html`, `arrows.html`: the MathML test pages used for the checks. They expect `before.ttf`
  (STIX Two Math) and `after.ttf` (Manganese Math) beside them.
- `gen_specimen.py` and `specimen_template.html`: write `../specimen/index.html`:
  `python3 -I gen_specimen.py ../fonts/ttf/ManganeseMath-Regular.ttf ../specimen/index.html`.

Get STIX Two Math from github.com/stipub/stixfonts or the `stix-fonts` npm package (version 2.12).
