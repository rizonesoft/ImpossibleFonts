# Nickel Mono 1.002

The coverage test fails on the retained 1.001 files with `missing Cyrillic` and passes on all 36 new files. The 96 letters bring each style from 1,295 to 1,391 characters.

## Render review

The sheets show the hinted desktop files through FreeType: the whole alphabet, a Russian sentence and a line of code, then every integer size from 9 through 16 px. The red б is the Serbian and Macedonian form.

- Upright: [styles](styles.png) and [sizes](sizes.png)
- Italic: [styles](styles-italic.png) and [sizes](sizes-italic.png)

I saw no missing letters, touching pairs or clipped marks in these samples. Stem weight and x-height agree with the Latin letters on the same line in every weight. In Bold and heavier, the open space inside ж, щ and ю becomes narrow at 9 and 10 px but the letters stay distinct. In the 9 px ExtraLight styles all letters, Latin and Cyrillic, turn pale grey. No native reader has reviewed the additions.

## Layout

Every letter takes one cell and the font has no kerning. Upright letters drawn from the donor stay at least 20 units inside the cell. The Latin K of the base passes the cell edge by 4 units in Black, and the Cyrillic К and Ќ share that drawing. Accents typed as separate characters give the same result as the single letters.

The [publication record](publication.json) ties the old and new hashes to the paths that `tools/nickel.py` promotes together. Restore an interrupted promotion with `python3 tools/nickel.py recover`. The publisher leaves conflicting edits in place for review.
