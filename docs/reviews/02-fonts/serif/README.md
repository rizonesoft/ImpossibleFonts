# Cyrillic in Platinum, Boron and Cerium 1.002

The coverage test fails on the 12 released 1.001 desktop files with `missing Cyrillic` and passes on all 24 new files. The 96 letters and the Ukrainian apostrophe are new. Every earlier character keeps its outline, advance and layout.

## Render review

The sheets show the hinted desktop files through FreeType: the 48 letter pairs, a line that mixes Latin and Cyrillic, then every integer size from 9 through 16 px in four languages.

- [Platinum](platinum.png), [Boron](boron.png) and [Cerium](cerium.png)

I saw no missing letters, touching pairs or clipped marks in these samples. Weight and x-height agree with the Latin letters on the same line in all four styles.

The first build squeezed letters that were too wide for the advance of the original font, and their upright strokes lost weight with them, by 24 percent in Љ of Boron Regular. The recipe now gives that weight back. The drawing test refuses the earlier result in every style that has narrowed letters.

Palatino Linotype gives many letters more room than the donor letters fill, so ъ, ы and ь of Platinum Italic stood apart from their words. Such letters now grow by up to 15 percent, at the same stroke weight. Those three still stand a little loose there, because their cells are up to 73 percent wider than the drawing.

The next sheets showed two more faults of that recipe. The tips of serifs stayed where they were while their stem moved, so vertical serif ends came out slanted. And an italic letter that leans out of its cell was never narrowed, so ж of Platinum Bold Italic ran into its neighbour in Їжак. The recipe now moves a tip with its stem and keeps a least bearing on each side. The new overhang check fails when ж moves by 60 units.

## Pairs that stood too close

The first review of the committed fonts measured the ink of each pair on every row and found pairs that overlap more than in the donor. A second measurement over all 9,216 pairs found them in 11 of the 12 styles, up to 160 units of 2048 in Гы of Boron Bold Italic. A letter that is narrowed or grown brings its ink closer to its neighbour, and the recipe only corrected pairs that the donor kerns. It now opens every other pair too: letters may stand as close as the donor's do, and letters that the donor keeps apart keep 12/1000 of an em, or the donor's own room where that is less. This room comes from kerning, so an app that does not kern still shows the narrow cells of the original. The spacing test measures all pairs, and it refuses the fonts of that review.

## Line box

The Windows clipping check of the third build found 17 letters outside the line box: Ў, Й, ц, щ and џ of Boron and Ѓ, Ќ, Ѝ, ц, щ and џ of Cerium. The donor sets its breve and its acute higher than our Latin accents. The recipe now moves such an accent down and shortens the tails, so no new letter passes the box, and the drawing test checks each one.

## Line breaks

[The kerning record](kerning.json) holds the sum of the kerning in one sentence of each language for the 12 styles. `tools/widths.py` sets the same sentences in Windows DirectWrite, in our font and in the installed original. Without kerning the advances and the line breaks agree at eight widths. With kerning ours must equal the record.

The [publication record](publication.json) ties the old and new hashes to the paths that `tools/serif.py` promotes together. Restore an interrupted promotion with `python3 tools/serif.py recover`. The publisher leaves conflicting edits in place for review.
