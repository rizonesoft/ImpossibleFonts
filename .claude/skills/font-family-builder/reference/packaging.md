# Packaging checklist

A family is finished when `scripts/package_check.py FAMILY_DIR family.json` passes and every
line below is true.

- [ ] fonts/ttf (or fonts/otf) with every style; fonts/variable if built; fonts/woff2 one per TTF
      (`make_web.py fonts/woff2 fonts/ttf/*.ttf`)
- [ ] source/: the build scripts as run, family.json, the base files or exact download links and
      versions. GPL bases: the sources must ship.
- [ ] The base licence file(s) at the family root; CHANGES-<Family>.txt for GUST/LPPL bases
- [ ] docs/README.md with every section of templates/family-README.md filled in (no `TODO:` or `{{...}}` left)
- [ ] docs/checks/: OTS report, fontbakery report (if run), names audit, metric check, glyph
      sheets, waterfalls
- [ ] docs/images/: before/after pictures for each claimed improvement
- [ ] specimen/index.html with fonts in specimen/f/ (`make_specimen.py`). No Google Fonts or CDN
      links; check_site.py passes
- [ ] samples/: a sample text file and rendered PNGs
- [ ] substitution/: `<priority>-<slug>.conf` and `<slug>.reg` (`make_substitution.py`), tested with
      test_fontconfig.py
- [ ] Symbol/icon fonts: docs/<slug>-mapping.csv and docs/<slug>-mapping.md (`symbol_cmap.py`'s
      write_mapping) plus a gaps list of slots with no glyph yet
- [ ] No private reference metrics (JSON with "widths") and no proprietary font file anywhere in
      the folder
- [ ] Version bumped everywhere (name IDs 3 and 5, head.fontRevision, README history, zip name)
- [ ] Zip: `package_check.py ... --zip OUT_DIR` makes `<FamilyNoSpaces>-<version>.zip` with one
      top folder

## Substitution files
- fontconfig: an `<alias binding="same">` per replaced name with `<accept>` the new family, so it
  is used only when the original isn't installed. Priority prefix 45-49 puts it before the distro's
  60-latin.conf. For a generic family (sans-serif, serif, monospace) add a `<prefer>` only if the
  user wants the family as a default.
- Windows: `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes` string values,
  `"Arial"="Argon"`. The .reg is UTF-16 or ASCII with CRLF line ends and starts with
  `Windows Registry Editor Version 5.00`. Warn in a comment: apply only where the original font
  is not installed, or it will replace the original system-wide.
- Never add a substitute for a font the system needs to draw its own interface (Marlett, Segoe UI
  on Windows) unless the user asks and the warning is clear.

## Collection level (when there are many families)
- One merged fontconfig file and one merged .reg; README and CHANGELOG; an index page linking
  every specimen; a collection zip; a repo zip with release assets split out.
- Files over 100 MB can't go in a GitHub repo; keep fonts like CJK and colour emoji as release
  assets. Uploads over about 500 MB may be refused, so split big zips.
- Only one session or person should edit the shared collection files at a time.
