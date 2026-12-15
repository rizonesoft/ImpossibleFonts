# Lessons: mistakes that happened and how to avoid them

1. **frac feature turned every figure into a numerator.** A naive `sub @figures by @numerators`
   in frac changes all digits. Make it contextual: only digits before a fraction slash become
   numerators, only digits after become denominators, and U+002F becomes U+2044 only between digits.
2. **Text replace corrupted names.** Replacing the base's family name across the name table
   produced "Argon is a trademark of Google" in ID 7 and a nonsense ID 10. Rewrite IDs 7-12 by
   hand (or remove them) and run names_audit.py every time.
3. **Coverage tables out of glyph order.** After renaming or adding glyphs, OTS rejected GPOS
   because Coverage tables weren't sorted by glyph ID. Rebuild layout tables through fontTools
   (compile after `font.setGlyphOrder`) and run OTS after every change.
4. **ttfautohint squashed box and block glyphs.** Its Windows-compatibility mode pulled cell
   glyphs off the grid. Ship those glyphs unhinted, or hint the font without
   `--windows-compatibility` and check waterfalls.
5. **GDI clipped descenders.** Windows clips anything outside usWinAscent/usWinDescent. Check the
   font's yMax/yMin against the win values; raise them or document the clipping.
6. **Stray mark anchors made glyphs zero-width.** An `_ogonek` (mark) anchor left on base glyphs
   made GDEF class them as marks, and respacing set them to zero width. Check GDEF classes before
   respacing; respace.py keeps marks at zero width only when GDEF says they are marks.
7. **Nested components broke statics.** Instancing a variable font left nested and scaled
   components that some renderers draw wrong. Flatten components in statics.
8. **fontbakery fails that came from the build, not the base.** Mac name records left in variable
   fonts and the fsSelection Regular bit on non-default instances both raised FAILs. Remove Mac
   names; set REGULAR only on the default.
9. **fc-match tests that lied.** In fc-match patterns a hyphen must be escaped (`sans\-serif`),
   and lang rules only apply with `binding="same"`. Use test_fontconfig.py, which isolates the
   config.
10. **Specimens that loaded Google Fonts.** A specimen must self-host every font it uses,
    including the page's own UI font. check_site.py catches external loads.
11. **Inherited fontbakery FAILs.** When metrics are copied from a reference on purpose, some
    FAILs are expected. Don't "fix" them (that would break the match); explain them.
12. **Width conflicts.** One glyph can serve two code points that the reference spaces
    differently. Use the majority width (respace.py does) and list the conflicts.
13. **A base under the wrong licence.** URW Gothic looked fine but is AGPL. Check the licence
    from the source repo before building, and prefer the same design under a font-friendly licence.
14. **Private data in a release.** Reference widths JSON nearly went into a zip.
    package_check.py fails when any JSON with "widths" and "vert" is in the folder.
15. **Big files.** A repo zip over ~500 MB was refused for upload, and GitHub refuses files over
    100 MB. Split release assets from the repo.
16. **Shared files edited by two sessions.** Only one owner edits shared collection files at a
    time; others report their lines to the owner.
17. **Claims that weren't checked.** "Not tested on Windows" is a fine sentence. "Works in Word"
    without a test is not.
