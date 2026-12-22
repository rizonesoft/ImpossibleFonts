# Greek and Cyrillic in Barium, Copper, Iridium and Francium

The coverage test fails on the released fonts with `missing letters` and passes on all 68 new files. Barium and Iridium gain 165 characters, Copper 168 and Francium the 69 Greek ones. Every earlier character keeps its outline, advance and layout.

## Render review

The sheets show the hinted desktop files through FreeType: the whole alphabets, then every integer size from 9 through 16 px in Greek, Russian, Ukrainian, Bulgarian and Serbian.

- [Barium](barium.png), [Copper](copper.png), [Iridium](iridium.png) and [Francium](francium.png)

I saw no missing letters and no clipped marks in these samples. Weight and x-height agree with the Latin letters on the same line. Iridium is a poster face: below about 14 px its counters close up, in Latin as in Greek and Cyrillic.

## Faults that the sheets and the tests found

- The first outlines ran the wrong way round, so upright strokes thinned where they should have thickened. The drawing test now compares the ink of every letter with the donor's at 49 heights.
- Seven accented letters of Iridium passed the line box. The recipes now set the final line box before they fit the letters, and no new letter passes it.
- In the condensed and bold styles of Barium and in Iridium the apostrophe touched the dots of ї, as it does in the donor. Quotes now always keep the least room from the letters beside them. `test_apostrophe` measures 70 Ukrainian and Belarusian combinations with each of the two apostrophes, U+2019 and U+02BC, in every static style, and refused those builds.

## Spacing

Two characters that the release already had keep its spacing. The first build kerned such pairs, for example Δπ in Barium.

Kerning comes from the donor and opens the pairs that would otherwise stand closer than they do there. The spacing test measures every pair of letters. It allows 8 units of 2048, because it samples the outline and fits the donor's weight by itself. At weights between the masters of Francium's variable files it allows 16.

## Publication

The [publication record](publication.json) ties the old and new hashes to the paths that `tools/display.py` promotes together. Restore an interrupted promotion with `python3 tools/display.py recover`. The publisher leaves conflicting edits in place for review.
