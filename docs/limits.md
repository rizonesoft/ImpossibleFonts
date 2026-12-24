<!-- guide: sources="tools/limits.py substitution/45-impossible-os-fonts.conf" digest=ac28d5ed2625c32a reviewed=2026-12-24 -->
# Limits

Every known limit of the collection, and why it stays. Each line says what you may notice, then the answer. The [family guides](../families/) describe the same limits in more detail, and a test keeps both lists the same length.

- **Kept** means the limit stays, for the reason given.
- **Planned** names the section of the plan that removes it.

## Whole collection

1. No native reader has reviewed the letters drawn or placed for Greek, Cyrillic, Hebrew, Arabic and Venda. **Kept.** The pages carry this note until a reader does. Reports are welcome in the [issues](https://github.com/rizonesoft/ImpossibleFonts/issues).
2. Old Windows apps that draw with GDI cut whatever rises above or falls below a font's line. **Kept.** The replaced font sets that line, and a taller one would move every line of a document. [Measured losses](reviews/02-fonts/windows/README.md) name each glyph. Browsers, DirectWrite, macOS and Linux do not cut.
3. Neodymium has three weights. Thin, DemiLight, Medium and Black are missing. **Kept.** The owner decided this on 2026-12-15. They would add about 80 MB.
4. Some families share a name with another typeface: Argon, Nickel, Platinum, Gold, Cesium, Copper, Manganese, Neon, Tungsten, Rhodium, Terbium, Iridium, Boron and Bismuth. Lutetium and Silicon are near one. **Kept.** The owner decided on 2026-12-15 that common names stay.
5. Excel has not been tested with Sulfur Symbol and Manganese Math. **Kept.** Excel cannot embed a font, so a test must install it for the whole Windows account. [Word](reviews/02-fonts/word/README.md) has been tested.
6. The Microsoft font files used for measuring are in no folder, ZIP or release. **Kept.** Their licence does not allow it, and only widths are read from them.
7. Barium follows Barlow's drawings, not D-DIN's. **Kept.** The only D-DIN copy available reserved its names and had 231 characters.
8. Helvetica Neue is not replaced. **Kept.** [Argon's guide](../families/argon/docs/README.md) tells how to add it. The shapes and widths differ.
9. Carbon, Titanium, Vanadium and Germanium do not set USE_TYPO_METRICS. **Kept.** The fonts they stand in for do not set it either.
10. Neon Regular and Neon Bitmap share a family name, so only one can be installed. **Kept.** An app asks for one name and gets the format that suits the system.
11. The vendor code RZNT is not confirmed with Microsoft. **Kept.** Registration is optional and changes nothing in use.
12. Weight names differ between families, such as Semilight in Selenium UI and Oblique in Vanadium. **Kept.** Each follows the font it stands in for, because documents ask by name.
13. Some family folders keep checker reports from version 1.000 that show an older vendor code. **Kept.** They record what was tested then. The [pack reports](rebuild.md#checking-the-installed-pack) are current.
14. On Linux, a rule file that is read after ours cannot replace our four default faces, only follow them. **Kept.** The number 45 puts our file before the user files. Remove the four `prefer` rules for the generic names near its end, or give your own file a lower number.

## Argon

1. Hebrew letters sit closer together, some touch in Bold, and a few rare letters overlap. **Kept.** Arial's advance widths decide the space, and new Hebrew drawings would be a new design.
2. Old Windows apps trim the tips of box drawing and of 55 to 92 rare characters per style. **Kept.** The GDI limits are Arial's, and a taller box would move every line.
3. Latin accents on the Hebrew form U+FB30 sit up to 131 units further left than in 1.000. **Kept.** Real text does not combine them.
4. Arrows, checks, stars and keys look light beside bold text and stay upright in italic. **Kept.** Arimo treats symbols the same way.
5. Punctuation raised by `case` can look slightly high or low beside some capitals. **Kept.** The shift comes from each outline. Tuning each pair by eye needs a type designer.
6. The midline ellipsis and the diameter sign look plain. **Kept.** Both are consistent with the other signs.
7. A date typed with slashes turns into a fraction when `frac` is on. **Kept.** That is how the feature works in most fonts. Leave it off for dates.
8. Small sizes on Windows are not as sharp as Arial's hand-tuned ones. **Kept.** ttfautohint does the hinting. Hand hinting is a specialist's work for each glyph.

## Argon Narrow

1. The italic leans at another angle than Arial Narrow's, and Bold has a wide no-break space. **Kept.** The angle belongs to the base drawings, and the space has Arial Narrow's own width.
2. The slash in Bold's slashed zero is a little short. **Kept.** A longer slash would fill the narrow counter.
3. Small raised and lowered figures look slightly mechanical at poster sizes. **Kept.** They are scaled from the figures with their weight corrected.
4. Figures in a column can shift by a few units. **Kept.** The base kerns them, and the kerning keeps the widths of running text.
5. Vietnamese, and Greek and Cyrillic beyond the WGL4 set, fall back to Argon. **Kept.** The base has no drawings for them, and Argon covers them.
6. A font checker reports its line metrics and its kerned figures. **Kept.** The values are Arial Narrow's on purpose.

## Argon Rounded

1. The ends of c, e, s and the tail of g are less round than straight stems. **Kept.** The rounding works on corners, and curved cuts have shallow ones.
2. Pressing B in Word makes a false bold. **Kept.** Arial Rounded MT Bold does the same, and documents depend on it.

## Barium

1. Some currency signs look like Arial's, and ₨ and ₧ are wide. **Kept.** They come from Argon, because the base has none.
2. Only the fifteen named styles exist, not every weight and width in between. **Kept.** Documents name those styles. A variable build would be a new product.

## Bismuth

1. Windows can pick another bitmap size when the display is scaled. **Kept.** Windows makes that choice, not the font.
2. Accented capitals and symbols are hard to tell apart at 4x6 and 6x8. **Kept.** There are not enough pixels, and Terminal has the same limit.
3. `m` and `w` keep some thin strokes in the heavy sizes. **Kept.** Thicker strokes would close the gaps.
4. A few wide symbols look cramped at 5x12. **Kept.** The cell is one pixel narrower than the base's.
5. The TTF and WOFF2 files look blocky away from their own pixel size. **Kept.** They hold bitmaps on purpose.
6. Linux lists the PCF files under "RZNT Bismuth". **Kept.** FreeType adds the maker's name to every PCF font.
7. Another typeface is also called Bismuth. **Kept.** The owner decided on 2026-12-15 that common names stay.

## Boron

1. Old Windows apps can cut stacked accents above, and cedillas and ogoneks below. **Kept.** The GDI limits are Bookman Old Style's, and other values would move lines.
2. Greek accents, superscripts and fractions may sit slightly off, and there is no polytonic Greek. **Kept.** They were placed by rule. No native reader has reviewed the Greek.
3. Box drawing and symbols look plainer than the letters. **Kept.** They are geometric so that cells join.
4. Small sizes on Windows are even, but not hand-tuned. **Kept.** ttfautohint does the hinting.

## Calcium

1. Letters at 9 to 12 px look slightly different from Caladea's. **Kept.** Caladea's hinting cannot survive the change of scale, so ttfautohint does it.
2. Some stacked capitals have smaller top accents. **Kept.** That keeps them inside the line on Windows.
3. Some symbols and currency signs are narrower, and ƒ and a few accents overhang. **Kept.** They have Cambria's widths.
4. Symbols stay upright in the italics. **Kept.** Checklists and tables line up that way.
5. Italic Ə looks like a turned italic e. **Kept.** It follows Caladea's own italic e.
6. The middle dot has another width than in 1.000. **Kept.** It is Cambria's width now.
7. No fi and fl ligatures in Regular and Bold. **Kept.** A ligature is narrower than its letters and would move line breaks.
8. Upright Bulgarian т keeps its plain form. **Kept.** The m-shaped form does not fit into the width of Cambria.
9. Armenian, polytonic Greek and some rare currency signs fall back to another font. **Kept.** The base has no drawings for them.

## Carbon

1. 26 added glyphs look slightly soft at 9 to 12 px. **Kept.** Carlito's hand hinting stays for the rest, and one autohinted font cannot hold both.
2. Symbols stay upright in the italics, except □. **Kept.** Checklists line up, and □ is Carlito's own drawing.
3. ₼, ₾ and some rare signs are missing, and ♩ has no width. **Kept.** The rare signs fall back, and ♩ keeps the measured width.
4. Some Greek pairs such as Λλ are not kerned. **Kept.** Kerning is copied from Latin look-alikes. A Greek type designer has not reviewed it.
5. Small capitals are the app's scaled ones. **Kept.** Carlito has no drawings for them.

## Cerium

1. Old Windows apps can cut stacked accents above, and cedillas and some Greek letters below. **Kept.** The GDI limits are Century Schoolbook's, and other values would move lines.
2. Greek accents, superscripts and fractions may sit slightly off, and there is no polytonic Greek. **Kept.** They were placed by rule. No native reader has reviewed the Greek.
3. Box drawing and symbols look plainer than the letters. **Kept.** They are geometric so that cells join.
4. Small sizes on Windows are even, but not hand-tuned. **Kept.** ttfautohint does the hinting.

## Cesium

1. Cyrillic has no Bulgarian or Serbian forms, no small capitals and no cursive italic forms. **Kept.** The letters are ours, and no native reader has reviewed them.
2. Old Windows apps can cut stacked accents, cedillas, some math signs and bold brackets. **Kept.** The GDI limits are Century Gothic's, and there is no room to lower them.
3. Greek accents and the Venda letters may sit slightly off. **Kept.** They were placed by rule. No native reader has reviewed them.
4. Box drawing and symbols look plainer than the letters and stay upright in the italics. **Kept.** They are geometric so that cells join.
5. Accents on Cyrillic capitals rise above the Windows line. **Kept.** The accented Latin capitals do the same at Century Gothic's line height.
6. Lines are slightly shorter with the optional `dlig` ligatures on. **Kept.** The feature is off unless an app turns it on.
7. Small sizes on Windows are even, but not hand-tuned. **Kept.** ttfautohint does the hinting.

## Cobalt Mono

1. New symbols look slightly soft at small sizes. **Kept.** Cousine's hand hinting stays for the letters, and one autohinted font cannot hold both.
2. Box characters mixed with text differ slightly from Courier New. **Kept.** They stand in the middle of the cell, which terminals need.
3. Prompt symbols look plain, and `☆` and `⌫` look heavy in Bold. **Kept.** They match the stem weight of the letters.
4. Octants and picture characters from U+1FBB0 fall back to another font. **Kept.** Few programs use them.
5. Box drawing stays upright in the italics. **Kept.** Terminals expect it.
6. A font checker reports three failures. **Kept.** They come from Cousine, and a change would alter its metrics.

## Copper

1. Old Windows apps can cut pixels from Ǻ, Ǽ, Ǿ and some stacked accents. **Kept.** The GDI limits are Comic Sans MS's.
2. G and a few other letters are not as wide as Comic Sans MS's. **Kept.** Stretching them would spoil the drawing.
3. Box drawing stays upright in the italics. **Kept.** Cells would not join otherwise.
4. Kerned text can differ from Comic Sans MS by a few units. **Kept.** The kerning belongs to the drawings.
5. Two lesser-known fonts are also called Copper. **Kept.** The owner decided on 2026-12-15 that common names stay.

## Francium

1. Symbols look like Arial's. **Kept.** They come from Argon, because the base has none.
2. Double box lines can show one-pixel gaps at very small sizes. **Kept.** The lines are thinner than a pixel there.
3. Francium Variable does not keep Franklin Gothic's widths. **Kept.** It is meant for web and design work. The static fonts keep the widths.

## Germanium

1. A type designer would refine a few small capitals at poster sizes. **Kept.** They are scaled from the capitals with their weight corrected.
2. In the variable font, small capitals have Regular's kerning at each weight. **Kept.** The difference is a few units.
3. Nine added characters come from the base's parts, and ≡ looks slightly small. **Kept.** They have Georgia's widths.
4. The division slash is narrow, and the spacing cedilla and ogonek have wide spaces. **Kept.** They have Georgia's widths.
5. Old Windows apps can cut edge pixels from accented capitals and low descenders. **Kept.** The GDI limits are Georgia's.
6. Upright Bulgarian т keeps its plain form. **Kept.** The m-shaped form does not fit into the width of Georgia.
7. Greek, Cyrillic and µ have no small capitals. **Kept.** The base has none, and nobody has reviewed drawings for them.
8. A combining mark that has no joined letter, like the one in q̀, can break a line elsewhere than Georgia. **Kept.** Georgia gives each such mark a space of its own beside the letter. Germanium places it on the letter.

## Gold

1. Old Windows apps can cut 26 to 42 rare characters above. **Kept.** A taller box would move every line. No Western or Central European letter is affected.
2. Vietnamese capitals can touch the descenders of the line above. **Kept.** The line height is Garamond's.
3. Text set in Garamond gets other line breaks. **Kept.** Gold follows EB Garamond's own spacing.
4. Some phonetic and archaic Greek characters are upright in italic text. **Kept.** EB Garamond has no italic drawings for them.
5. Small sizes on Windows are not hand-tuned, and the variable fonts are unhinted. **Kept.** ttfautohint hints the static fonts.

## Indium

1. Words with many capital I look spread out. **Kept.** The serifs tell I from l. `cv08` gives the plain form.
2. Ĳ (U+0132) has a plain I, but I and J typed apart have the serif I. **Kept.** Dutch text normally uses the two letters.
3. ⅙ and ⅚ have slightly more space on the right than ¼. **Kept.** The figures sit in the middle of equal cells.
4. Greek capital Iota with breathing marks stays plain. **Kept.** The other Greek capitals are plain too.
5. Any drawing fault of Inter 4.1 is also here. **Kept.** Indium changes default shapes and tables, not outlines.
6. Private code points give access to alternates. **Kept.** Inter has them. Type the features, not the code points.

## Iodine

1. Icons look like Windows 11's in Windows 10 apps. **Kept.** At 16 px the lines stay one pixel wide, as in Windows 11.

## Iridium

1. Arrows, suits and smileys look lighter than the letters. **Kept.** They come from Argon, because the base has none.
2. Double box lines can show one-pixel gaps at 9 to 11 px. **Kept.** The lines are thinner than a pixel there.
3. Text set in Anton looks shorter in Iridium. **Kept.** Iridium stands in for Impact, not for Anton.

## Lutetium Mono

1. Two accents typed over a letter that has no finished form with one of them, such as x, overlap. **Kept.** A second one would rise above Lucida Console's compact line, where Windows cuts it. Vietnamese is not affected, because its letters keep one finished accent.
2. Old Windows apps can cut the tops of accented capitals, and of i and j in Bold. **Kept.** The GDI limits are Lucida Console's compact line.
3. The obliques are slanted romans. **Kept.** Lucida Console has no italic either.

## Manganese Math

1. An equation is slightly wider or narrower than in Cambria Math. **Kept.** The widths are STIX's, which its math table needs.
2. Stretched ⇌ and ⇋ have light heads. **Kept.** The heads are STIX's own.
3. Word needs the font installed at startup, and embedding it alone gives blank equations. **Kept.** Word loads math fonts once. The limit is Word's.
4. 17 characters of the math range fall back to another font. **Kept.** STIX has no drawings for them.

## Molybdenum

1. Strokes can look different at other sizes and smoothing modes. **Kept.** Windows draws them. Placement holds.
2. The window at W is neutral, and unlisted symbols are empty. **Kept.** The original is a trademark, and Windows documents no use for the others.

## Neodymium

1. Polish, Czech, Turkish and Greek text falls back to another font. **Kept.** The base has 30 of 128 Latin Extended-A letters. Indium or Selenium UI takes over.
2. Old Windows apps show the UI faces with the taller line. **Kept.** A smaller Windows box would clip accents.
3. A font checker reports a name mismatch on all faces but JP. **Kept.** The faces share one outline table. Splitting it adds about 16 MB for each face.
4. No Mono faces in Light or in the variable collection. **Kept.** The base has none.
5. The three static collections take about 58 MB. **Kept.** The owner decided on 2026-12-15 to keep three weights. Four more would add about 80 MB.
6. Text gets other widths than in the Windows fonts. **Kept.** Each full-width character has the same cell, but the Latin letters differ.

## Neon

1. 265 of the newest emoji are blank without colour support. **Kept.** Noto Emoji has no one-colour drawing for them yet.
2. One-colour emoji differ from the colour art, and some rare flags show a neighbour. **Kept.** The drawings are Noto Emoji's.
3. The bitmap build shows ☺ in colour even with a text selector. **Kept.** That format has no outlines to switch to.
4. The bitmap build looks soft at very large sizes. **Kept.** It holds one size of 109 ppem. Use the COLRv1 build.
5. Emoji do not look like Segoe UI Emoji's. **Kept.** The art is Google's.

## Nickel Mono

1. Small letters and capitals are slightly smaller than Consolas's. **Kept.** They are Inconsolata's proportions in Consolas's cell.
2. Old Windows apps can cut 42 accented capitals and comma-below letters. **Kept.** The GDI limits are Consolas's, which clips too.
3. The optional `dlig` ligatures are wider than one cell. **Kept.** The feature is off unless an app turns it on.
4. The italics are slanted romans. **Kept.** Inconsolata has no italic.
5. ⇐ ⇒ ⇔ ❯ keep one weight in the variable font. **Kept.** The base draws them once.
6. Some renderers show a faint bright dot where box lines meet. **Kept.** The overlap prevents gaps in all the others.
7. Variable outlines keep overlaps. **Kept.** Renderers join them. The static files have none.
8. A font checker reports line metrics. **Kept.** The values are Consolas's on purpose.

## Platinum

1. Old Windows apps can cut stacked Vietnamese capitals and integral pieces. **Kept.** The GDI limits are Palatino Linotype's.
2. Math operators are smaller than Pagella's. **Kept.** They have Palatino Linotype's widths.
3. Added superscripts and fractions look about 8% lighter than ¹ ² ³. **Kept.** They are scaled from the figures.
4. Greek accents may sit slightly off, also when typed after a letter. **Kept.** They were placed by rule. No native reader has reviewed them.
5. Small sizes on Windows are even, but not hand-tuned. **Kept.** ttfautohint does the hinting.

## Rhodium Web

1. Pictures differ in style from Microsoft's, and two look heavy. **Kept.** They are Noto's drawings.
2. A few pictures are approximations. **Kept.** Unicode's table gives the meaning, not the exact look.
3. Screen readers and copying see letters. **Kept.** Webdings works the same way, and documents depend on it.
4. A web browser may not map plain letters to pictures. **Kept.** Write the code point, such as `&#xF07E;`.

## Selenium UI

1. Greek and some Latin letters are slanted in the italic, while Cyrillic is drawn. **Kept.** There is no open italic to match them, and a wider italic is not planned.
2. Some rare pairs could be spaced better. **Kept.** Kerning is generated and checked for collisions, not tuned by hand.
3. Arrows, checks and circles look geometric. **Kept.** They suit an interface.
4. The variable fonts look softer at small sizes on Windows. **Kept.** They have no hinting. Use the static fonts there.
5. Polytonic Greek falls back to another font. **Kept.** The base has only monotonic Greek.

## Silicon

1. Documents set in Sitka get other line breaks. **Kept.** Silicon keeps Source Serif 4's spacing.
2. Old Windows apps can cut ₍ ₎ below and Ǻ above in some faces. **Kept.** The loss is a few units.
3. Silicon Small is drawn for 8 pt, not 6 pt. **Kept.** It is the smallest size of Source Serif 4.
4. 42 circled numbers fall back to another font. **Kept.** Source Serif 4 has no drawings for them.
5. ⁺ ⁻ ⁼ look lighter than the figures beside them in Bold. **Kept.** They are scaled from the ordinary signs.
6. Small sizes are not hand-tuned, and the variable fonts are unhinted. **Kept.** ttfautohint hints the static fonts.

## Sulfur Symbol

1. Text looks slightly darker than in Symbol. **Kept.** The strokes are STIX's.
2. A small gap shows where ↑ or ↓ meets the vertical extender. **Kept.** The arrows have the right length for normal use.
3. The fraction slash reaches under its neighbours. **Kept.** It is meant to.
4. Excel has not been tested. **Kept.** Excel cannot embed a font, so a test must install it for the whole Windows account. Word shows all shared slots.

## Tellurium Mono

1. The old Windows console shows a thin gap above tall blocks. **Kept.** It uses the Windows limits, not the line. Windows Terminal is fine.
2. New symbols look slightly soft at small sizes. **Kept.** Cascadia Code's own hinting stays for the letters.
3. `☆` and `⌫` look heavy in Bold. **Kept.** They match the stem weight of the letters.
4. Shaded blocks show tiny breaks where rows meet. **Kept.** Cascadia Code draws them as a hatch.
5. Octants and picture characters from U+1FBB0 fall back to another font. **Kept.** Few programs use them.
6. Hebrew and Arabic stay upright in the italics. **Kept.** Cascadia Code has no slanted form, and Hebrew and Arabic seldom use one.

## Terbium

1. 40 to 70 characters per style can touch a neighbour in tight text. **Kept.** They have Trebuchet MS's widths.
2. Old Windows apps can cut accented capitals and some cedillas and ogoneks. **Kept.** The line height is Trebuchet MS's.
3. Italic ₣ has a wide gap on its right. **Kept.** It has Trebuchet MS's width.
4. ℅ looks slightly light. **Kept.** It is built from scaled letters.
5. Armenian, ₻ and ₾ fall back to another font. **Kept.** Fira Sans has no drawings for them.

## Thallium

1. 783 characters of Tahoma fall back to another font. **Kept.** DejaVu Sans has no drawings for them.
2. 182 to 315 glyphs per style overhang and can touch a neighbour in tight pairs. **Kept.** They have Tahoma's widths.
3. Old Windows apps can cut stacked Vietnamese capitals and some rare letters. **Kept.** The GDI limits are Tahoma's.
4. Bold figures and the percent sign look wide. **Kept.** Tahoma Bold's are wide too.
5. The obliques are slanted romans. **Kept.** Tahoma has no italic either.
6. Ten scaled symbols look slightly soft at small sizes. **Kept.** The other glyphs keep DejaVu's own hinting.

## Titanium

1. Small capitals look slightly heavy at poster sizes. **Kept.** They are scaled from the capitals with their weight corrected.
2. Fractions look slightly light in Bold. **Kept.** They come from Tinos's own raised figures.
3. Letters at 9 to 16 px look slightly different from Tinos's. **Kept.** ttfautohint replaced the hand hinting.
4. Greek and Cyrillic small capitals may look unusual to a native reader. **Kept.** No native reader has reviewed them.

## Tungsten Dings

1. Symbols differ in style from Microsoft's, and five look heavy. **Kept.** They are Noto's drawings.
2. A few hands and rosettes are approximations. **Kept.** Unicode's table gives the meaning, not the exact look.
3. Some slots share a drawing. **Kept.** Unicode's table gives them the same character.
4. Screen readers and copying see letters. **Kept.** Wingdings works the same way, and documents depend on it.
5. A web browser may not map plain letters to symbols. **Kept.** Write the code point, such as `&#xF04A;`.

## Vanadium

1. I and J stand in wide spaces, and some rare letters overlap. **Kept.** They have Verdana's widths.
2. Some rare combining marks can move slightly. **Kept.** DejaVu gives about 4,000 of them no anchor.
3. Old Windows apps can cut a pixel from stacked accents and some Bold descenders. **Kept.** The GDI limits are Verdana's.
4. Symbols look heavy in ExtraLight, and nearly all Arabic is missing there. **Kept.** DejaVu has no light drawings. The copied symbols are Book weight.
5. ExtraLight has no fractions or superscripts. **Kept.** DejaVu ExtraLight has no raised figures 5 to 9.
6. The obliques have no Arabic or N'Ko. **Kept.** Slanting those scripts is poor practice, so the upright takes over.
7. The few new glyphs look slightly soft at small sizes. **Kept.** DejaVu's hand hinting stays for the others.
8. ₾ and ⃀ fall back to another font. **Kept.** DejaVu Sans has no drawings for them.
9. A date typed with slashes turns into a fraction when `frac` is on. **Kept.** That is how the feature works. Leave it off for dates.
