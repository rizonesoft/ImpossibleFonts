# Cesium 2.002, features for Cyrillic text

Release 2.001 had Cyrillic kerning, accent anchors, capital spacing and figure styles, but listed them for Latin and Greek only. Cyrillic text was set without them. Release 2.002 lists every feature of the default script for Cyrillic as well. No outline and no advance changed.

## Render review

The sheets show the hinted desktop files through FreeType in all four styles, large and at every integer size from 9 through 16 px.

- [Kerning](kerning.png): words with open pairs, the released font above the new one, then a stress mark, old-style figures and the slashed zero.
- [Stress marks](stress.png): an acute over each vowel and its capital, then stressed words.

The gaps in ТАТУ, УДАР and ХОР close and the words read as evenly as the Latin ones. I saw no pair that touches and none that gapes, at any size shown. The acute stands over the middle of every vowel, and above the dots of ї and Ї.

## What the build corrected

- The recipe kerned л and љ like the Latin v, which slopes the other way. Once the kerning acted, л ran into the А before it in Алло. These two letters lost those pairs. All other released pairs act with their released values.
- і, ї and Ї had no accent anchor, so an acute stood beside them. Every Cyrillic vowel now places it, measured along the slope in the italics.
- The first correction used the Latin í for a stressed і. In both bold styles its acute stands about 55 units further left than over the other vowels. The acute now stands on the dotless i, whose anchor puts it where the others have it.

## Limits

- A stressed capital rises above the Windows line, as the accented Latin capitals of this font do.
- Kerned Cyrillic lines are shorter than in 2.001. An existing document in Cesium can break its lines at other words.
- The font has no small capitals for Cyrillic.

The [publication record](publication.json) ties the old and new hashes to the paths that `tools/cesium.py` promotes together. Restore an interrupted promotion with `python3 tools/cesium.py recover`. The publisher leaves conflicting edits in place for review.
